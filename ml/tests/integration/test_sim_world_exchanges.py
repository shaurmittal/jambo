"""Shoppers who bring a pair back for another size, with exchanges (ml/docs/world/EXCHANGES.md).

Without it every return is money back. With it some ask for the size beside it right after the
refund. The world says who and which. These tests hold the runtime to its part: nobody brings back
more than before, the checkout decides, no count of people has them, no other rule hears of them,
and no record of the store says that a refund and a sale belong together. What becomes of one
person, by hand, is in tests/core/test_sim_exchanges.py.
"""

import json
from collections import Counter
from dataclasses import asdict, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of

from jambo_ml.experiments.demand_scores import wanted_by_day
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import EXCHANGE, is_asked_again, is_first_ask
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_hidden,
    read_manifest,
    read_observed,
    run_fingerprint,
)
from jambo_ml.simulate.truth import daily_true_demand, weekly_true_demand
from jambo_ml.simulate.world.exchanges import asks_instead, exchanges
from jambo_ml.simulate.world.next_size import sizes_beside
from jambo_ml.simulate.world.operations import HAPPENS_IN, final_sale

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG, SHORT = 120, 60
STORES = 4

OFF = WorldOptions()
ON = WorldOptions(exchanges=True)
# With every setting beside it that is wired and that the audit goes by.
# The stores below were chosen by their numbers, so none of them is drawn again. And the rows of the
# till are laid beside what was really sold, so nothing is rung up wrong. Who is back for another
# size goes by the rule of exchanges alone here, so no shoe runs small.
NOT_AGAIN = {
    "smallest_shop": False,
    "largest_shop": False,
    "wrong_rings": False,
    "runs_small": False,
}
ALL_BUT = replace(EVERYTHING, **NOT_AGAIN, next_size=True, on_the_wall=True, exchanges=False)
ALL = replace(ALL_BUT, exchanges=True)
BOTH = [ON, ALL]
IDS = ["alone", "with everything"]


@lru_cache(maxsize=16)
def lived(index: int, options: WorldOptions = ON, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def exchanged(result: RunResult) -> list:
    return [row for row in result.hidden.outcomes if row.event_id.endswith(EXCHANGE)]


def saved(options: WorldOptions, stores: int, days: int, root: Path) -> Path:
    return make_dataset(Settings(SEED, stores, days, MONDAY, options), "saved", root)


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return saved(ALL, STORES, LONG, tmp_path_factory.mktemp("all"))


@pytest.fixture(scope="module")
def result(run_dir: Path) -> RunResult:
    return RunResult(read_manifest(run_dir), read_observed(run_dir), read_hidden(run_dir))


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.exchanges is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD
    assert daily_true_demand(small, level="variant")["exchange_requests"].sum() == 0


# --- Written down ---


def test_the_manifest_has_the_three_numbers_the_store_drew() -> None:
    for index in range(20):
        on, off = (world_store(SEED, index, MONDAY, 1, options) for options in (ON, OFF))
        says = on.source["resolved"]
        assert says == off.source["resolved"] | {"exchanges": asdict(exchanges(SEED, on.store))}
        assert says["exchanges"].keys() == {"for_the_size", "too_small", "takes_another"}
    json.dumps(says)


# --- Who asks, and what they get ---


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_the_world_says_who_asks_for_what_and_the_shelf_what_they_get(
    options: WorldOptions,
) -> None:
    got = missed = 0
    for index in range(STORES):
        result = lived(index, options)
        scenario = world_store(SEED, index, MONDAY, LONG, options)
        rule, beside = exchanges(SEED, scenario.store), sizes_beside(scenario.demand.rows)
        rows = {row.event_id: row for row in result.hidden.outcomes}
        sales = {row.event_id: row for row in result.observed.sales}
        refunds = {row.event_id: row for row in result.observed.returns}
        should = {}
        for why in result.hidden.return_reasons:
            bought, refund = rows[why.request_id], refunds[why.observed_event_id]
            assert not why.request_id.endswith(EXCHANGE)  # nobody exchanges twice
            wants = asks_instead(
                SEED,
                scenario.store.store_id,
                rule,
                why.request_id,
                bought.first_choice,
                why.variant_id,
                beside,
            )
            if refund.restocked and wants is not None:
                should[why.request_id + EXCHANGE] = (why.at, wants)
        assert {row.event_id: (row.at, row.first_choice) for row in exchanged(result)} == should
        for row in exchanged(result):
            assert (row.alternatives, row.return_after_days) == ((), None)
            if row.fulfilled_variant is None:
                missed += 1
                continue
            got += 1
            sale = sales[row.sale_event_id]
            assert (sale.variant_id, sale.at) == (row.first_choice, row.at)
    assert got > missed > 0


def test_nobody_brings_back_more_than_before_and_everybody_wants_what_they_wanted() -> None:
    """Without an owner nothing answers to the sales, so until the first exchange all is equal."""
    for index in range(STORES):
        off, on = (lived(index, replace(options, buying=False)) for options in (OFF, ON))
        begun = min(row.at for row in exchanged(on)).replace(microsecond=0)
        for table in ("outcomes", "return_reasons"):
            # With it a return has a part of a second on its time, and is the same return.
            before = [
                [replace(row, at=row.at.replace(microsecond=0)) for row in rows if row.at < begun]
                for rows in (getattr(one.hidden, table) for one in (off, on))
            ]
            assert before[0] == before[1] and before[0]
        first = [row for row in on.hidden.outcomes if is_first_ask(row.event_id)]
        assert [(r.event_id, r.at, r.first_choice, r.return_after_days) for r in first] == [
            (r.event_id, r.at, r.first_choice, r.return_after_days) for r in off.hidden.outcomes
        ]
        came = [
            [(row.day, row.visits, row.requests) for row in r.hidden.traffic] for r in (off, on)
        ]
        assert came[0] == came[1]


def test_a_store_that_takes_nothing_back_has_no_exchanges() -> None:
    result = lived(0, replace(ON, returns=False))
    assert result.observed.returns == () and exchanged(result) == []


def test_more_shops_are_final_sale_with_it_and_they_are_the_same_ones_and_some_more() -> None:
    """A shop that swaps no size takes nothing back at all, so a run with swaps has more such."""
    # Each run draws its own share of such shops. Seed 7 drew many more than two in ten.
    seed = 7
    assert final_sale(seed) > 0.3
    rules = replace(OFF, store_operation_rules=True)
    took_back = [
        [
            world_store(seed, index, MONDAY, 1, options).source["resolved"]["operation_rules"][
                "returns"
            ]
            for index in range(300)
        ]
        for options in (rules, replace(rules, exchanges=True))
    ]
    shares = [took.count(False) / len(took) for took in took_back]
    assert shares[0] == pytest.approx(1 - HAPPENS_IN, abs=0.06)
    assert shares[1] == pytest.approx(final_sale(seed), abs=0.06)
    assert shares[1] > shares[0]
    assert not any(on for off, on in zip(*took_back, strict=True) if not off)
    # And a shop that takes nothing back has nobody who asks for another size.
    index = took_back[1].index(False)
    scenario = world_store(seed, index, MONDAY, SHORT, replace(rules, exchanges=True))
    result = run_batch(run_id="run-1", seed=seed, scenarios=[scenario], code_revision="test")
    assert not exchanged(result) and not result.observed.returns


def test_no_other_rule_hears_of_it(result: RunResult) -> None:
    hidden = result.hidden
    swaps = {(row.store_id, row.event_id) for row in exchanged(result)}
    assert swaps
    assert not [row for row in hidden.outcomes if f"{EXCHANGE}/" in row.event_id]
    for table in ("not_on_the_wall", "unspoken_wishes", "waiting_shoppers"):
        for row in getattr(hidden, table):
            assert EXCHANGE not in getattr(row, "visit_id", row.event_id)
    # The traffic has the people who came in and asked for something, and none of these.
    asked = Counter(
        row.store_id for row in hidden.outcomes if not row.event_id.endswith((EXCHANGE, "/2"))
    )
    alone = {(row.store_id, row.event_id) for row in hidden.outcomes}
    for store_id, event_id in alone:
        if event_id.endswith("/2") and (store_id, event_id.removesuffix("/2")) not in alone:
            asked[store_id] += 1  # they said nothing of the first thing they wanted
    came = Counter()
    for row in hidden.traffic:
        came[row.store_id] += row.requests
    assert came == asked


# --- How it counts ---


def test_the_answer_key_has_them_apart_and_the_score_has_them_all(
    run_dir: Path, result: RunResult
) -> None:
    swaps = exchanged(result)
    days = daily_true_demand(run_dir, level="variant")
    assert days["exchange_requests"].sum() == len(swaps)
    asked = days["first_choice_requests"].sum()
    silent = sum(row.asked_for is None for row in result.hidden.not_on_the_wall)
    assert asked == sum(is_first_ask(row.event_id) for row in result.hidden.outcomes) + silent
    assert wanted_by_day(run_dir, level="variant")["wanted"].sum() == asked + len(swaps)

    whole = set(weekly_true_demand(run_dir)["week_start"])
    in_weeks = [
        row for row in swaps if _day(result, row) - _day(result, row).weekday() * DAY in whole
    ]
    assert weekly_true_demand(run_dir)["exchange_requests"].sum() == len(in_weeks) > 0

    hidden = measure_run(run_dir).hidden
    assert hidden.asked_for_an_exchange == len(swaps)
    assert hidden.got_the_exchange == sum(row.fulfilled_variant is not None for row in swaps)
    first = [row for row in result.hidden.outcomes if is_first_ask(row.event_id)]
    assert hidden.requests == len(first)
    assert hidden.unmet_first_choices == sum(row.walked_away or row.substituted for row in first)
    again = {
        (row.store_id, row.event_id.rpartition("/")[0])
        for row in result.hidden.outcomes
        if is_asked_again(row.event_id)
    }
    assert hidden.people_who_came_again == len(again) > 0


def _day(result: RunResult, row: object) -> date:
    """The local day of a hidden row, by the refund of the same moment."""
    return next(
        back.day
        for back in result.observed.returns
        if (back.store_id, back.at) == (row.store_id, row.at)
    )


def test_two_owners_still_meet_the_same_people_so_they_can_be_compared(tmp_path: Path) -> None:
    """Who has something to bring back goes by the shelf, so the asks are in no count of requests.
    What they bought and brought back is in the money, as every sale and return is.
    """
    runs = [
        make_dataset(Settings(SEED, 2, SHORT, MONDAY, options), rule, tmp_path)
        for rule in ("owner", "last_month")
        for options in [replace(ON, buying_rule=rule)]
    ]
    table = compare_policies(runs)
    assert table.store_days_with_other_requests == 0
    for run, rows in zip(runs, zip(*table.currencies.values(), strict=True), strict=True):
        observed, hidden = read_observed(run), read_hidden(run)
        first = [row for row in hidden.outcomes if is_first_ask(row.event_id)]
        assert len(first) < len(hidden.outcomes)
        assert sum(row.requests for row in rows) == len(first)
        assert sum(row.lost_requests for row in rows) == sum(row.walked_away for row in first)
        assert sum(row.units_sold for row in rows) == len(observed.sales)
        assert sum(row.refund_cents for row in rows) == sum(
            row.refund_cents for row in observed.returns
        )


# --- A run with it is a run like any other ---


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_stock_adds_up_and_a_shorter_run_is_the_start_of_a_longer_one(
    options: WorldOptions,
) -> None:
    last, swaps = MONDAY + (SHORT - 1) * DAY, 0
    for index in range(STORES):
        whole = lived(index, options)
        assert reconcile(whole.observed, whole.hidden) == ()
        begun = lived(index, options, SHORT)
        swaps += len(exchanged(begun))
        rows = [rows_of(one, f"store-{index}", last) for one in (begun, whole)]
        # A run can only say who came back for a markdown while it lasted.
        for one in rows:
            one["waiting_shoppers"] = [
                replace(row, came_back_day=None) for row in one["waiting_shoppers"]
            ]
        assert rows[0] == rows[1]
    assert swaps


def test_fewer_stores_are_the_same_stores(result: RunResult, tmp_path: Path) -> None:
    made = saved(ALL, 2, LONG, tmp_path)
    few = RunResult(read_manifest(made), read_observed(made), read_hidden(made))
    for index in range(2):
        assert rows_of(few, f"store-{index}") == rows_of(result, f"store-{index}")


# --- What is hidden and what is not ---


def test_nothing_of_it_is_in_an_observed_row_an_export_or_a_feature(
    run_dir: Path, tmp_path: Path
) -> None:
    exported = export_run(run_dir, tmp_path / "export")
    own = {"exchanges", "for_the_size", "too_small", "takes_another", "exchange_requests"}
    files = [*(run_dir / "observed").iterdir(), *(p for p in exported.rglob("*") if p.is_file())]
    for path in files:
        if path.suffix == ".parquet":
            table = pl.read_parquet(path)
            assert not own & set(table.columns), path
            words = [table[name] for name, kind in table.schema.items() if kind == pl.String]
            assert not any(word.str.contains("exchange").any() for word in words), path
        else:
            assert "exchange" not in path.read_text(encoding="utf-8"), path
    for table, columns in EXPORTED.items():
        path = exported / "observed" / f"synthetic_observed_{table}.parquet"
        assert pl.read_parquet(path).columns == list(columns)
    assert not own & set(FEATURE_ALLOWLIST)


def test_a_sale_in_an_exchange_has_a_part_of_a_second_as_any_other_sale_has(
    result: RunResult,
) -> None:
    """It is made at the moment of the refund. On the whole second every time, it would be the one
    kind of sale that a look at the clock tells apart (the audit's A-EXCH)."""
    # A store numbers its own rows, so the number alone is not one sale.
    swapped = {(row.store_id, row.sale_event_id) for row in exchanged(result) if row.sale_event_id}
    sales = result.observed.sales
    in_exchange = [sale for sale in sales if (sale.store_id, sale.event_id) in swapped]
    others = [sale for sale in sales if (sale.store_id, sale.event_id) not in swapped]
    assert len(in_exchange) == len(swapped) > 20
    for some in (in_exchange, others):
        assert sum(sale.at.microsecond == 0 for sale in some) <= len(some) / 1000
    # The refund is at that moment, and so the two are still one visit to whoever looks.
    refunds = {(row.store_id, row.at) for row in result.observed.returns}
    assert all((sale.store_id, sale.at) in refunds for sale in in_exchange)


def test_without_it_a_refund_is_on_the_whole_second_as_it_was() -> None:
    assert all(row.at.microsecond == 0 for row in lived(0, OFF).observed.returns)
    assert lived(0, OFF).observed.returns


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_makes_the_same_files_twice(tmp_path: Path) -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--exchanges"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-exchanges"
    # --check-repeat makes the second one in a fresh Python.
    assert main([*SMALL_RUN, "--exchanges", "--check-repeat", "--out", str(tmp_path)]) == 0
    (made,) = tmp_path.iterdir()
    assert "| Got the other size |" in measure_run(made).to_markdown()
