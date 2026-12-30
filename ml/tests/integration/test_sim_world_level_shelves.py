"""Owners who keep the stock about level, with level_shelves (ml/docs/world/LEVEL-SHELVES.md).

Without it what is left of a dropped item stays until it is sold, and shelves fill up. With it the
leftovers leave the store some weeks later, a first buy is as deep as the store opened, and a store
opens with enough money. The world says when, how deep and how much. These tests hold the runtime
to its part: what leaves is in no sale, the money is in the books under a name of its own, and the
stock still adds up.
"""

import json
from collections import Counter, defaultdict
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

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.attacks import the_cash_explains_itself, the_record_explains_itself
from jambo_ml.simulate.audit.tables import Export
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import Clearance
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_hidden,
    read_manifest,
    run_fingerprint,
    run_to_disk,
)
from jambo_ml.simulate.world.collections import collection_rule
from jambo_ml.simulate.world.fixed_costs import FixedCosts
from jambo_ml.simulate.world.level_shelves import (
    LevelShelves,
    clearing_cents,
    is_cleared,
    level_shelves,
)
from jambo_ml.simulate.world.owner_types import OwnerType

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
RULES = ("owner", "last_month", "weeks_of_stock")
FILE = "synthetic_hidden_clearances.parquet"

OFF = WorldOptions()
# The least it can go with.
NEEDS = WorldOptions(range_drops=True, catalog_habits=True)
ON = replace(NEEDS, level_shelves=True)
# The settings proposed for training with every habit, but not level_shelves.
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
    fixed_costs=True,
    lost_shoppers=True,
)
ALL = replace(ALL_BUT, level_shelves=True)

# With seed 42: store 22 brings in collections and clears out what it dropped for them. Store 49
# brings none in and does it every 13 weeks. Store 0 drops items and never clears them out.
ARRIVALS, NOTHING_NEW, STAYS = 22, 49, 0
LONG = 330


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


@lru_cache(maxsize=16)
def lived(index: int, options: WorldOptions = ALL, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def item_of(result: RunResult) -> dict[str, tuple[str, str]]:
    return {row.variant_id: (row.style_id, row.color) for row in result.observed.catalog}


def dropped_on(result: RunResult) -> dict[tuple[str, str], date]:
    return {(row.style_id, row.color): row.day for row in result.hidden.range_drops}


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.level_shelves is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    assert not (run_dir / "hidden" / FILE).exists()
    assert read_hidden(run_dir).clearances == ()
    assert "cleared out" not in measure_run(run_dir).to_markdown()


@pytest.mark.parametrize("missing", ["range_drops", "catalog_habits"])
def test_it_is_refused_without_what_it_needs(missing: str) -> None:
    with pytest.raises(ValueError, match="needs range_drops and catalog_habits"):
        replace(ON, **{missing: False})


def test_without_an_owner_it_changes_nothing() -> None:
    nobody = replace(ALL_BUT, buying=False)
    off, on = (
        lived.__wrapped__(ARRIVALS, options, 200)
        for options in (nobody, replace(nobody, level_shelves=True))
    )
    assert rows_of(on, "store-22", None) == rows_of(off, "store-22", None)
    says = source(ARRIVALS, replace(nobody, level_shelves=True))["resolved"]
    assert says == source(ARRIVALS, nobody)["resolved"]


# --- Written down, and the first day ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_has_what_the_store_drew(options: WorldOptions) -> None:
    more = 0
    for index in range(20):
        says = source(index, options)["resolved"]
        rule = level_shelves(SEED, f"store-{index}")
        assert says["level_shelves"].items() >= asdict(rule).items()
        assert says["range_drops"]["per_arrival"] == rule.per_arrival
        without = source(index, replace(options, level_shelves=False))["resolved"]
        # Rent and wages bring money of their own, on top of either.
        reserve = (
            FixedCosts(**says["fixed_costs"]).opening_reserve_cents if options.fixed_costs else 0
        )
        usual = without["opening_cash_cents"] - reserve
        opening = says["opening_cash_cents"] - reserve
        assert opening == max(usual, says["start_money_cents"])
        more += opening > usual
        assert without.keys() == says.keys() - {"level_shelves", "start_money_cents"}
    assert 0 < more < 20
    json.dumps(says)


def test_the_money_on_the_first_day_lasts_the_weeks_the_owner_drew() -> None:
    for index in range(20):
        scenario = world_store(SEED, index, MONDAY, 1, ON)
        says = scenario.source["resolved"]
        on_sale = [row for row in scenario.demand.rows if row.launch <= MONDAY]
        stock = sum(row.opening_units * row.cost_cents for row in on_sale)
        a_unit = sum(row.cost_cents for row in on_sale) / len(on_sale)
        guess = says["catalog_habits"]["traffic_guess"]
        a_week = scenario.store.weekly_visits * scenario.demand.policy.conversion * guess * a_unit
        weeks = (stock + says["start_money_cents"]) / a_week
        if says["start_money_cents"]:
            assert weeks == pytest.approx(says["level_shelves"]["start_weeks"], rel=1e-4)
        else:
            assert weeks >= says["level_shelves"]["start_weeks"] - 1e-4


def test_a_first_buy_is_as_deep_as_the_store_opened() -> None:
    for index in range(10):
        scenario = world_store(SEED, index, MONDAY, 1, ON)
        units = [row.opening_units for row in scenario.demand.rows if row.launch <= MONDAY]
        policy = scenario.back_office.policy
        assert float(policy.first_units) == pytest.approx(sum(units) / len(units))
        assert scenario.source["resolved"]["level_shelves"]["first_units"] == float(
            policy.first_units
        )
        assert world_store(SEED, index, MONDAY, 1, NEEDS).back_office.policy.first_units is None


def test_another_opening_stock_changes_neither_the_money_nor_the_depth() -> None:
    twice = replace(ON, stock_multiplier=2.0)
    for index in range(5):
        assert source(index, twice)["resolved"] == source(index)["resolved"]


# --- What leaves, and when ---


def test_the_three_stores_are_the_kinds_this_file_says_they_are() -> None:
    drawn = [level_shelves(SEED, f"store-{index}") for index in (ARRIVALS, NOTHING_NEW, STAYS)]
    assert [rule.clears_after_days is None for rule in drawn] == [False, False, True]
    assert all(rule.per_arrival for rule in drawn)
    renews = [collection_rule(SEED, f"store-{index}").a_year for index in (ARRIVALS, NOTHING_NEW)]
    assert renews[0] > 0 == renews[1]
    assert all(lived(index).hidden.range_drops for index in (ARRIVALS, NOTHING_NEW, STAYS))


@pytest.mark.parametrize("rule", RULES)
@pytest.mark.parametrize("index", [ARRIVALS, NOTHING_NEW])
def test_an_item_leaves_on_the_morning_after_the_evening_the_world_says(
    index: int, rule: str
) -> None:
    result = lived(index, replace(ALL, buying_rule=rule))
    items, dropped = item_of(result), dropped_on(result)
    drawn = level_shelves(SEED, f"store-{index}")
    first: dict[tuple[str, str], date] = {}
    for row in result.hidden.clearances:
        item = items[row.variant_id]
        assert is_cleared(drawn, dropped[item], row.day - DAY)
        first[item] = min(row.day, first.get(item, row.day))
    # Under a simple rule a small store may have sold the last pair before its item leaves.
    assert first or rule != "owner"
    last = result.observed.cash[-1].day
    assert min(dropped.values()) + (drawn.clears_after_days + 1) * DAY <= last
    left = {(row.day, row.variant_id): row.physical_units for row in result.hidden.balances}
    for item, evening in dropped.items():
        day = evening + (drawn.clears_after_days + 1) * DAY
        if day > last:
            assert item not in first
            continue
        sizes = [variant_id for variant_id, of in items.items() if of == item]
        # Every size of it is gone that night, but for one that a buyer brought back that day.
        back = Counter(r.variant_id for r in result.observed.returns if r.day == day)
        assert all(left[day, variant_id] <= back[variant_id] for variant_id in sizes)
        assert first.get(item, day) >= day


def test_what_comes_back_later_leaves_the_next_morning() -> None:
    result = lived(ARRIVALS)
    items, dropped = item_of(result), dropped_on(result)
    after = level_shelves(SEED, f"store-{ARRIVALS}").clears_after_days + 1
    snapshots = {(row.day, row.variant_id): row.recorded_units for row in result.observed.snapshots}
    last = result.observed.cash[-1].day
    gone = {(row.day, row.variant_id) for row in result.hidden.clearances}
    late = [
        (day, variant_id)
        for (day, variant_id), units in snapshots.items()
        if units > 0
        and day < last
        and items[variant_id] in dropped
        and day >= dropped[items[variant_id]] + after * DAY
    ]
    assert late
    assert all((day + DAY, variant_id) in gone for day, variant_id in late)


def test_an_owner_who_never_clears_anything_out_keeps_the_leftovers() -> None:
    result = lived(STAYS)
    assert dropped_on(result)
    assert result.hidden.clearances == ()
    assert all(row.kind != "clearing" for row in result.observed.postings)


def test_nothing_that_was_cleared_out_is_a_sale() -> None:
    result = lived(ARRIVALS)
    sold = Counter(row.variant_id for row in result.observed.sales)
    asked = Counter(row.fulfilled_variant for row in result.hidden.outcomes)
    assert sold == Counter({v: n for v, n in asked.items() if v is not None})
    assert sum(row.units for row in result.hidden.clearances) > 0
    # The change to the record is an adjustment, and only the hidden layer says why.
    why = {row.observed_event_id: row.cause for row in result.hidden.adjustment_causes}
    rows = [row for row in result.hidden.clearances if row.observed_event_id is not None]
    assert rows
    assert {why[row.observed_event_id] for row in rows} == {"cleared"}


# --- The money ---


@pytest.mark.parametrize("index", [ARRIVALS, NOTHING_NEW])
def test_the_money_is_booked_that_evening_and_is_the_worlds_price(index: int) -> None:
    result = lived(index)
    cost = {row.variant_id: row.cost_cents for row in result.observed.catalog}
    rule = level_shelves(SEED, f"store-{index}")
    due = {
        (row.day, f"clearing/{row.variant_id}/{row.day}"): cents
        for row in result.hidden.clearances
        if (cents := clearing_cents(rule, cost[row.variant_id], row.units))
    }
    booked = {
        (row.day, row.reference): row.cents
        for row in result.observed.postings
        if row.kind == "clearing"
    }
    assert booked == due
    assert booked


@pytest.mark.parametrize("rule", RULES)
@pytest.mark.parametrize("index", [ARRIVALS, NOTHING_NEW, STAYS])
def test_stock_and_money_add_up(index: int, rule: str) -> None:
    options = replace(ALL, buying_rule=rule)
    result = lived(index, options)
    assert reconcile(result.observed, result.hidden) == ()
    opening = source(index, options)["resolved"]["opening_cash_cents"]
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0, "clearing": 1}
    moved = sum(signs[row.kind] * row.cents for row in result.observed.postings)
    assert result.observed.cash[-1].cash_cents == opening + moved


def test_leftovers_that_bring_nothing_are_not_in_the_books(monkeypatch: pytest.MonkeyPatch) -> None:
    def worthless(seed: int, store_id: str, owner: OwnerType | None = None) -> LevelShelves:
        return replace(level_shelves(seed, store_id, owner), clearing_pct=0)

    monkeypatch.setattr("jambo_ml.simulate.assembly.level_shelves", worthless)
    result = lived.__wrapped__(ARRIVALS)
    assert result.hidden.clearances
    assert all(row.kind != "clearing" for row in result.observed.postings)
    assert reconcile(result.observed, result.hidden) == ()


# --- What it is for ---


def test_what_is_left_of_dropped_items_does_not_pile_up() -> None:
    def leftovers(options: WorldOptions) -> int:
        result = lived(ARRIVALS, options)
        items, dropped = item_of(result), dropped_on(result)
        last = result.observed.cash[-1].day
        return sum(
            row.physical_units
            for row in result.hidden.balances
            if row.day == last and dropped.get(items[row.variant_id], last) < last - 200 * DAY
        )

    assert leftovers(ALL_BUT) > 0
    assert leftovers(ALL) == 0


@pytest.mark.parametrize("index", [ARRIVALS, NOTHING_NEW])
def test_a_shorter_run_is_the_start_of_a_longer_one(index: int) -> None:
    long = lived(index)
    days = (long.hidden.clearances[0].day - MONDAY).days + 20
    short = lived.__wrapped__(index, ALL, days)
    name, last = f"store-{index}", MONDAY + (days - 1) * DAY
    assert short.hidden.clearances
    assert rows_of(short, name, last) == rows_of(long, name, last)


def test_the_owner_goes_by_the_record_and_never_by_the_shelf(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """What the owner names for tomorrow is worked out here from the store's own rows alone."""
    named: dict[date, tuple[str, ...]] = {}
    usual = assembly_back_office.WorldBackOffice._leftovers

    def noted(self, today, visible):  # noqa: ANN001, ANN202
        named[today] = usual(self, today, visible)
        return named[today]

    monkeypatch.setattr(assembly_back_office.WorldBackOffice, "_leftovers", noted)
    result = lived.__wrapped__(ARRIVALS)
    items, dropped = item_of(result), dropped_on(result)
    drawn = level_shelves(SEED, f"store-{ARRIVALS}")
    record: dict[date, dict[str, int]] = defaultdict(dict)
    for row in result.observed.snapshots:
        record[row.day][row.variant_id] = row.recorded_units
    for today, variants in named.items():
        expected = set()
        for variant_id, units in record[today].items():
            evening = dropped.get(items[variant_id])
            if evening is None or evening > today or not is_cleared(drawn, evening, today):
                continue
            if (today - evening).days == drawn.clears_after_days or units > 0:
                expected.add(variant_id)
        assert set(variants) == expected
    assert any(named.values())


# --- What is hidden and what is not ---


def test_the_hidden_table_is_saved_read_back_and_in_no_export(tmp_path: Path) -> None:
    scenario = world_store(SEED, ARRIVALS, MONDAY, LONG, ALL)
    run_dir = run_to_disk(run_id="on", seed=SEED, scenarios=[scenario], root=tmp_path)
    rows = read_hidden(run_dir).clearances
    assert [replace(row, run_id="run-1") for row in rows] == list(lived(ARRIVALS).hidden.clearances)
    assert read_manifest(run_dir)["tables"][f"hidden/{FILE}"] == len(rows)
    assert [field.name for field in fields(Clearance)] == [
        *("run_id", "store_id", "event_id", "sequence", "at", "day", "variant_id", "units"),
        "observed_event_id",
    ]

    measures = measure_run(run_dir)
    assert measures.hidden.units_cleared == sum(row.units for row in rows)
    assert "Units cleared out" in measures.to_markdown()
    # A clearing is no count, so the counts are those that somebody made.
    recounts = [r for r in lived(ARRIVALS).hidden.adjustment_causes if r.cause == "recount"]
    assert measures.observed.counts.counts == len(recounts)

    exported = export_run(run_dir, tmp_path / "export")
    assert not list(exported.rglob("*clear*"))
    for table, columns in EXPORTED.items():
        path = exported / "observed" / f"synthetic_observed_{table}.parquet"
        assert pl.read_parquet(path).columns == list(columns)
    # Somebody with only the export can still explain every change to the stock and the money.
    for check in (the_record_explains_itself, the_cash_explains_itself):
        assert check(Export(exported)).verdict == "holds"
    drawn = {field.name for field in fields(LevelShelves)}
    assert not drawn & ({c for columns in EXPORTED.values() for c in columns})
    assert not drawn & set(FEATURE_ALLOWLIST)


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]
FLAGS = ["--range-drops", "--catalog-habits"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = (parse([*SMALL_RUN, *FLAGS, *more]) for more in ([], ["--level-shelves"]))
    assert on.settings.options == ON
    assert on.run_id == default_run_id(on.settings) != usual.run_id
    assert "level-shelves" in on.run_id


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    small = [*SMALL_RUN[:3], "6", "--days", "220", *SMALL_RUN[6:], *FLAGS]
    arguments = [*small, "--level-shelves", "--check-repeat", "--out", str(tmp_path)]
    assert main(arguments) == 0
    (run_dir,) = tmp_path.iterdir()
    assert read_hidden(run_dir).clearances


def test_the_files_do_not_depend_on_how_many_stores_are_made_at_a_time(tmp_path: Path) -> None:
    settings = Settings(SEED, 5, 200, MONDAY, ON)
    one = make_dataset(settings, "one", tmp_path, jobs=1)
    four = make_dataset(settings, "four", tmp_path, jobs=4)
    assert read_hidden(one).clearances
    assert run_fingerprint(one) == run_fingerprint(four) == run_fingerprint(one, jobs=3)
