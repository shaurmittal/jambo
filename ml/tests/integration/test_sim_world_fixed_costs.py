"""Stores that owe rent and wages, with fixed_costs (ml/docs/world/FIXED-COSTS.md).

Without it a store pays for goods and for nothing else. With it a store owes rent every month and
wages every week or two, and one that stays behind for too long closes for good. The world says how
much, when, and when it is over. These tests hold the runtime to its part: every bill is in the
books, rent and wages go before suppliers, the owner's own money is used once and only when the
cash is short, and a store that closed has no rows afterwards.
"""

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_collections import PROPOSED
from test_sim_world_quarter import rows_of

from jambo_ml.experiments.synthetic_baselines import HORIZON, N_FOLDS, load_run, run_baselines
from jambo_ml.models.baselines import SeasonalNaive7
from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies, table_markdown
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import StoreClosing
from jambo_ml.simulate.observations.observed import ObservedPosting
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_hidden,
    read_manifest,
    read_observed,
    run_fingerprint,
    run_to_disk,
)
from jambo_ml.simulate.truth import closing_days
from jambo_ml.simulate.weekly import daily_sales_table
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.fixed_costs import FixedCosts, bills, fixed_costs

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
RULES = ("owner", "last_month", "weeks_of_stock")
FILE = "synthetic_hidden_closings.parquet"
OURS = ("landlord/", "staff/")

OFF = WorldOptions()
ON = WorldOptions(fixed_costs=True)
# The settings proposed for training with every habit, but not fixed_costs.
ALL_BUT = replace(
    PROPOSED,
    collections=True,
    catalog_habits=True,
    demand_habits=True,
    drawn_spells=True,
    owner_habits=True,
    supplier_habits=True,
    store_calendar=True,
    season_view=True,
    first_buys_by_sales=True,
    range_drops=True,
    style_markdowns=True,
    record_habits=True,
)
ALL = replace(ALL_BUT, fixed_costs=True)

# With seed 42 and every setting: store 274 has no money of its owner to fall back on and closes.
# The owner of store 223 helps out. Store 138 pays its way. All three are very small and quick.
CLOSES, HELPED, FINE = 274, 223, 138
LONG = 250


def source(index: int, options: WorldOptions = ON, days: int = 1) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, days, options).source


def drawn(index: int, options: WorldOptions = ALL) -> FixedCosts:
    return FixedCosts(**source(index, options)["resolved"]["fixed_costs"])


@lru_cache(maxsize=16)
def lived(index: int, options: WorldOptions = ALL, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def closed_on(result: RunResult) -> date:
    (row,) = result.hidden.closings
    return row.day


def is_ours(posting: ObservedPosting) -> bool:
    return posting.reference.startswith(OURS)


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.fixed_costs is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    assert not (run_dir / "hidden" / FILE).exists()
    assert read_hidden(run_dir).closings == ()
    assert "Closed for good" not in measure_run(run_dir).to_markdown()


def test_without_an_owner_it_changes_nothing() -> None:
    nobody = replace(ALL_BUT, buying=False)
    off, on = (
        lived.__wrapped__(CLOSES, options, 230)
        for options in (nobody, replace(nobody, fixed_costs=True))
    )
    assert rows_of(on, "store-274", None) == rows_of(off, "store-274", None)
    assert on.hidden.closings == ()
    says = source(CLOSES, replace(nobody, fixed_costs=True))["resolved"]
    assert says == source(CLOSES, nobody)["resolved"]


# --- Written down ---


def test_the_draw_is_the_worlds_and_the_opening_cash_has_the_reserve() -> None:
    for index in range(12):
        scenario = world_store(SEED, index, MONDAY, 1, ON)
        rows = catalog(SEED, scenario.store, MONDAY, ON.styles, informed_opening=True)
        costs = fixed_costs(SEED, scenario.store, rows, scenario.demand.policy)
        says, without = scenario.source["resolved"], source(index, OFF)["resolved"]
        assert says["fixed_costs"] == asdict(costs)
        # The suppliers agreed to the same packs, so supplier_terms is the same as without.
        reserve = costs.opening_reserve_cents
        assert says == without | {
            "opening_cash_cents": without["opening_cash_cents"] + reserve,
            "fixed_costs": asdict(costs),
        }
    json.dumps(says)


def test_the_rent_does_not_depend_on_the_length_of_the_run() -> None:
    # A longer run hears of more collections, and none of those may raise the rent.
    for index in (CLOSES, 22):
        one, year = (source(index, ALL, days)["resolved"] for days in (1, 400))
        assert year["collections"]["styles_added"] >= one["collections"]["styles_added"]
        assert one["fixed_costs"] == year["fixed_costs"]
        assert one["opening_cash_cents"] == year["opening_cash_cents"]


def test_where_nothing_can_come_back_the_owner_reckons_with_no_returns() -> None:
    of_its_own = replace(ON, store_operation_rules=True)
    kinds = set()
    for index in range(12):
        scenario = world_store(SEED, index, MONDAY, 1, of_its_own)
        returns = scenario.source["resolved"]["operation_rules"]["returns"]
        kinds.add(returns)
        shoppers = scenario.demand.policy
        if not returns:
            shoppers = replace(shoppers, return_probability=0.0)
        rows = catalog(SEED, scenario.store, MONDAY, ON.styles, informed_opening=True)
        costs = fixed_costs(SEED, scenario.store, rows, shoppers)
        assert scenario.source["resolved"]["fixed_costs"] == asdict(costs)
    assert kinds == {True, False}
    # The run's own switch counts too. Store 0 pays rent, and expects to earn more without returns.
    with_returns, without = drawn(0, ON), drawn(0, replace(ON, returns=False))
    assert without.rent_cents > with_returns.rent_cents > 0


# --- The bills ---


@pytest.mark.parametrize("rule", RULES)
@pytest.mark.parametrize("index", [CLOSES, HELPED, FINE])
def test_every_bill_the_world_makes_is_in_the_books_and_no_other(index: int, rule: str) -> None:
    options = replace(ALL, buying_rule=rule)
    result, costs = lived(index, options), drawn(index, options)
    store = world_store(SEED, index, MONDAY, 1, options).store
    made = [
        (bill.day, bill.reference, bill.cents, bill.due)
        for evening in result.observed.cash
        for bill in bills(SEED, store, costs, evening.day)
    ]
    posted = [
        (row.day, row.reference, row.cents, row.due_day)
        for row in result.observed.postings
        if row.kind == "invoice" and is_ours(row)
    ]
    assert posted == made != []


@pytest.mark.parametrize("rule", RULES)
@pytest.mark.parametrize("index", [CLOSES, HELPED, FINE])
def test_they_are_paid_first_and_by_the_owner_only_when_the_cash_is_short(
    index: int, rule: str
) -> None:
    """Go through the books again, evening by evening, and pay every bill by the rules."""
    options = replace(ALL, buying_rule=rule)
    result, costs = lived(index, options), drawn(index, options)
    cash = source(index, options)["resolved"]["opening_cash_cents"]
    own, waiting = costs.own_money_cents, []
    evenings = {row.day: [] for row in result.observed.cash}
    for row in result.observed.postings:
        evenings[row.day].append(row)
    for day, rows in evenings.items():
        ours = [row for row in rows if is_ours(row)]
        suppliers = [row for row in rows if row.kind == "payment" and not is_ours(row)]
        cash += sum(row.cents for row in rows if row.kind == "sale")
        cash -= sum(row.cents for row in rows if row.kind == "refund")
        waiting += [row for row in ours if row.kind == "invoice"]
        expected, still = [], []
        for bill in waiting:
            if bill.cents <= cash:
                cash -= bill.cents
                expected.append(("payment", bill.reference, bill.cents))
            elif bill.day == day and bill.cents <= own:
                own -= bill.cents
                expected.append(("credit", bill.reference, bill.cents))
            else:
                still.append(bill)
        waiting = still
        settled = [(r.kind, r.reference, r.cents) for r in ours if r.kind != "invoice"]
        assert settled == expected, day
        if suppliers and expected:
            assert rows.index(suppliers[0]) > max(rows.index(r) for r in ours)
        cash -= sum(row.cents for row in suppliers)
    assert cash == result.observed.cash[-1].cash_cents


def test_the_three_stores_are_the_kinds_this_file_says_they_are() -> None:
    helped = {
        index: sum(row.kind == "credit" and is_ours(row) for row in lived(index).observed.postings)
        for index in (CLOSES, HELPED, FINE)
    }
    assert helped[HELPED] > 0 == helped[CLOSES] == helped[FINE]
    assert [len(lived(i).hidden.closings) for i in (CLOSES, HELPED, FINE)] == [1, 0, 0]
    assert drawn(CLOSES).own_money_cents == 0 < drawn(HELPED).own_money_cents


def test_what_the_owner_sets_aside_is_not_there_for_stock(monkeypatch: pytest.MonkeyPatch) -> None:
    asked = []
    plan = assembly_back_office.plan

    def listening(*arguments: object, **named: object) -> object:
        asked.append((arguments[2], named["due_cents"]))
        return plan(*arguments, **named)

    monkeypatch.setattr(assembly_back_office, "plan", listening)
    result, costs = lived.__wrapped__(FINE, ALL, 40), drawn(FINE)
    assert costs.set_aside_cents > 0
    owed = {row.day: row.payable_cents for row in result.observed.cash}
    assert asked == [(day, cents + costs.set_aside_cents) for day, cents in owed.items()]


@pytest.mark.parametrize("rule", RULES)
@pytest.mark.parametrize("index", [CLOSES, HELPED, FINE])
def test_stock_and_money_add_up(index: int, rule: str) -> None:
    result = lived(index, replace(ALL, buying_rule=rule))
    assert reconcile(result.observed, result.hidden) == ()
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0}
    moved = sum(signs[row.kind] * row.cents for row in result.observed.postings)
    owes = {"sale": 0, "refund": 0, "payment": -1, "invoice": 1, "credit": -1}
    owed = sum(owes[row.kind] * row.cents for row in result.observed.postings)
    last = result.observed.cash[-1]
    assert last.cash_cents == source(index, ALL)["resolved"]["opening_cash_cents"] + moved
    assert last.payable_cents == owed


# --- A store that closes ---


def test_it_closes_when_the_oldest_bill_is_as_late_as_they_will_wait() -> None:
    result, costs = lived(CLOSES), drawn(CLOSES)
    settled = Counter(r.reference for r in result.observed.postings if r.kind != "invoice")
    unpaid = [
        row.due_day
        for row in result.observed.postings
        if row.kind == "invoice" and is_ours(row) and not settled[row.reference]
    ]
    assert closed_on(result) == min(unpaid) + costs.patience_days * DAY


def test_after_that_evening_the_store_has_no_rows_at_all() -> None:
    result = lived(CLOSES)
    last = closed_on(result)
    assert last < MONDAY + (LONG - 1) * DAY
    closes_at = {row.day: row.closes_at for row in result.observed.store_days}
    assert max(closes_at) == max(row.day for row in result.observed.cash) == last
    for log in (result.observed, result.hidden):
        for table in fields(log):
            for row in getattr(log, table.name):
                assert row.at <= closes_at[last], (table.name, row)
    # And the owner orders nothing on the way out.
    assert max(row.day for row in result.observed.purchase_orders) < last


def test_its_rows_are_those_of_a_run_that_stops_on_that_day() -> None:
    result = lived(CLOSES)
    days = (closed_on(result) - MONDAY).days + 1
    short = lived.__wrapped__(CLOSES, ALL, days)
    assert days < LONG
    assert short.observed == result.observed
    assert short.hidden == result.hidden


def test_the_hidden_row_is_of_the_close_of_the_stores_own_day() -> None:
    (row,) = lived(CLOSES).hidden.closings
    assert row.at == {r.day: r.at for r in lived(CLOSES).observed.cash}[row.day]
    assert row.event_id == f"evening/{row.day}"
    assert [field.name for field in fields(StoreClosing)] == [
        *("run_id", "store_id", "event_id", "sequence", "at", "day")
    ]


@pytest.mark.parametrize("index", [CLOSES, HELPED])
def test_a_shorter_run_is_the_start_of_a_longer_one(index: int) -> None:
    short, long = lived.__wrapped__(index, ALL, 150), lived(index)
    name, last = f"store-{index}", MONDAY + 149 * DAY
    assert rows_of(short, name, last) == rows_of(long, name, last)


# --- Who reads the run ---


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A run with the store that closes and one that does not."""
    scenarios = [world_store(SEED, index, MONDAY, LONG, ALL) for index in (FINE, CLOSES)]
    root = tmp_path_factory.mktemp("runs")
    return run_to_disk(run_id="on", seed=SEED, scenarios=scenarios, root=root)


def test_the_closing_is_in_the_hidden_layer_and_in_no_export(run_dir: Path, tmp_path: Path) -> None:
    (row,) = read_hidden(run_dir).closings
    assert (row.store_id, row.day) == (f"store-{CLOSES}", closed_on(lived(CLOSES)))
    assert read_manifest(run_dir)["tables"][f"hidden/{FILE}"] == 1
    assert [path.name for path in run_dir.rglob("*closings*")] == [FILE]

    # An export of a moment after the closing is not refused: the other store goes on.
    late = lived(FINE).observed.store_days[-1].opens_at
    exported = export_run(run_dir, tmp_path / "export", as_of=late)
    assert not list(exported.rglob("*closing*"))
    for table, columns in EXPORTED.items():
        path = exported / "observed" / f"synthetic_observed_{table}.parquet"
        assert pl.read_parquet(path).columns == list(columns)
    with pytest.raises(ValueError, match="The run ends before"):
        export_run(run_dir, tmp_path / "too-late", as_of=late + timedelta(hours=24))


def test_nothing_of_the_draw_can_become_a_feature() -> None:
    names = {field.name for field in fields(FixedCosts)} | {"closings", "closed_for_good"}
    columns = {column for table in EXPORTED.values() for column in table}
    assert not names & (columns | set(FEATURE_ALLOWLIST))


def test_the_sales_table_ends_with_the_store_and_not_with_zeros(run_dir: Path) -> None:
    table = daily_sales_table(run_dir, level="style_color")
    of_the_store = table.filter(pl.col("series_id").str.starts_with(f"store-{CLOSES}|"))
    assert of_the_store["date"].max() == closed_on(lived(CLOSES))


def test_a_closed_store_does_not_cut_the_backtest_short_for_the_others(
    run_dir: Path, tmp_path: Path
) -> None:
    run = load_run(run_dir, "style_color")
    assert run.folds[-1].test_end == MONDAY + (LONG - 1) * DAY
    run_baselines(run, [SeasonalNaive7()], results_dir=tmp_path)
    (saved,) = run.predictions_dir.glob("*.parquet")
    forecast = pl.read_parquet(saved).with_columns(
        store=pl.col("series_id").str.split("|").list.first()
    )
    # The store is forecast in the windows it saw to the end. It closed in the one after them.
    closed = closed_on(lived(CLOSES))
    whole = [fold.cutoff for fold in run.folds if fold.test_end <= closed]
    assert 0 < len(whole) < N_FOLDS
    of_the_store = forecast.filter(pl.col("store") == f"store-{CLOSES}")
    assert sorted(of_the_store["cutoff"].unique()) == whole
    assert of_the_store["date"].n_unique() == HORIZON * len(whole)
    others = forecast.filter(pl.col("store") == f"store-{FINE}")["date"]
    assert others.n_unique() == HORIZON * N_FOLDS


def test_the_report_counts_the_days_the_store_had(run_dir: Path) -> None:
    measures = measure_run(run_dir)
    stores = {store.store_id: store for store in measures.by_store}
    days = (closed_on(lived(CLOSES)) - MONDAY).days + 1
    assert measures.days == stores[f"store-{FINE}"].days == LONG
    assert stores[f"store-{CLOSES}"].days == days
    assert stores[f"store-{CLOSES}"].hidden.deferred_orders.evenings == days
    assert [s.closed_for_good for s in stores.values()] == [False, True]
    assert f"unpaid: store-{CLOSES} on day {days}. " in measures.to_markdown()


def test_the_policy_table_leaves_a_closed_store_out_and_says_so(
    run_dir: Path, tmp_path: Path
) -> None:
    def other(name: str, *indexes: int) -> Path:
        options = replace(ALL, buying_rule="weeks_of_stock")
        scenarios = [world_store(SEED, index, MONDAY, LONG, options) for index in indexes]
        return run_to_disk(run_id=name, seed=SEED, scenarios=scenarios, root=tmp_path)

    both = other("other", FINE, CLOSES)
    table = compare_policies([run_dir, both], labels=["owner", "weeks"])
    ruined = {policy: closing_days(run) for policy, run in (("owner", run_dir), ("weeks", both))}
    assert ruined["owner"] == {f"store-{CLOSES}": closed_on(lived(CLOSES))}

    # Only the other store is in the money, and that is what a run of it alone would say.
    ((owner, weeks),) = table.currencies.values()
    assert (table.stores, table.store_days, owner.stores) == (1, LONG, 1)
    # They are in two currencies, so the one that closed has no table, and is in the list above.
    assert (owner.closed_stores, weeks.closed_stores) == (0, 0)
    revenue = [
        sum(s.paid_cents for s in read_observed(run).sales if s.store_id == f"store-{FINE}")
        for run in (run_dir, both)
    ]
    assert [owner.revenue_cents, weeks.revenue_cents] == revenue

    # What the other one did is in a block of its own, for every policy.
    assert [(row.store_id, row.policy) for row in table.left_out] == [
        (f"store-{CLOSES}", "owner"),
        (f"store-{CLOSES}", "weeks"),
    ]
    for row, run in zip(table.left_out, (run_dir, both), strict=True):
        sales = [s for s in read_observed(run).sales if s.store_id == f"store-{CLOSES}"]
        assert row.revenue_cents == sum(s.paid_cents for s in sales) > 0
        assert row.closed_on == ruined[row.policy].get(f"store-{CLOSES}")
        assert row.until == (row.closed_on or MONDAY + timedelta(days=LONG - 1))

    text = table_markdown(table)
    day = closed_on(lived(CLOSES))
    assert f"- **owner**: 1. store-{CLOSES} on {day}" in text.split("| Number |")[0]
    assert "must not be compared line by line" in text


def test_the_policy_table_refuses_runs_of_which_no_store_is_left(tmp_path: Path) -> None:
    runs = [
        run_to_disk(
            run_id=name,
            seed=SEED,
            scenarios=[world_store(SEED, CLOSES, MONDAY, LONG, options)],
            root=tmp_path,
        )
        for name, options in (("one", ALL), ("two", replace(ALL, buying_rule="last_month")))
    ]
    with pytest.raises(ValueError, match=f"[Ee]very store closed.*store-{CLOSES} closed for good"):
        compare_policies(runs)


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it(tmp_path: Path) -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--fixed-costs"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-fixed-costs"
    # --check-repeat makes the second one in a fresh Python.
    assert main([*SMALL_RUN, "--fixed-costs", "--check-repeat", "--out", str(tmp_path)]) == 0
