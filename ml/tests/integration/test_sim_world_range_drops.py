"""Owners who drop slow items, with range_drops (ml/docs/world/RANGE-DROPS.md).

Without it a style stays in the range for ever. With it an owner looks at the range now and then
and drops some of what sells least, a style in a colour at a time. The world says when and what.
These tests hold the runtime to its part: the owner is shown the right records, a dropped item is
never ordered again whichever rule buys, and only the hidden layer says what was dropped.
"""

import json
from collections import defaultdict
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

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import RangeDrop
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_hidden,
    read_manifest,
    run_fingerprint,
    run_to_disk,
)
from jambo_ml.simulate.world.collections import LAUNCH_DAYS, collection_rule
from jambo_ml.simulate.world.range_drops import (
    LOOKS_BACK_DAYS,
    RangeItem,
    drop_rule,
    drops,
    is_review,
)

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
RULES = ("owner", "last_month", "weeks_of_stock")
FILE = "synthetic_hidden_range_drops.parquet"

OFF = WorldOptions()
ON = WorldOptions(range_drops=True)
# The settings proposed for training with every habit, but not range_drops.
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
)
ALL = replace(ALL_BUT, range_drops=True)

# With seed 42 and collections: store 22 brings some in and drops as many items as arrive. Store
# 0 brings none in and drops a few every 13 weeks. Store 3 brings some in and never drops.
ARRIVALS, NOTHING_NEW, NEVER = 22, 0, 3
LONG = 330


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


@lru_cache(maxsize=16)
def lived(index: int, options: WorldOptions = ALL, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def dropped_on(result: RunResult) -> dict[tuple[str, str], date]:
    """The evening each item was dropped, by style and colour. An item is dropped once."""
    rows = result.hidden.range_drops
    found = {(row.style_id, row.color): row.day for row in rows}
    assert len(found) == len(rows)
    return found


def ordered_after(result: RunResult, dropped: Mapping[tuple[str, str], date]) -> list[str]:
    """The orders for these items on the evening they were dropped or later."""
    item = {row.variant_id: (row.style_id, row.color) for row in result.observed.catalog}
    return [
        row.order_id
        for row in result.observed.purchase_orders
        if row.day >= dropped.get(item[row.variant_id], date.max)
    ]


def what_the_world_says(result: RunResult, index: int) -> set[tuple[date, str, str]]:
    """What goes on which evening, by the world's own functions.

    They are asked with what the store's records held at each close, read here from the rows of
    the run and not from the owner.
    """
    store_id = f"store-{index}"
    rule = drop_rule(SEED, store_id)
    renews = collection_rule(SEED, store_id).a_year > 0
    launch = {(row.style_id, row.color): row.launch_day for row in result.observed.catalog}
    item_of = {row.variant_id: (row.style_id, row.color) for row in result.observed.catalog}
    sales = defaultdict(list)
    for sale in result.observed.sales:
        sales[item_of[sale.variant_id]].append(sale)
    gone: dict[tuple[str, str], date] = {}
    for evening in result.observed.cash:
        today = evening.day
        here = {i: day for i, day in launch.items() if day <= today and i not in gone}
        arrived = None
        if renews:
            started = (today - MONDAY).days > LAUNCH_DAYS
            arrived = sum(day == today for day in here.values()) if started else 0
        if not is_review(rule, today, arrived=arrived):
            continue
        looks_from = today - (LOOKS_BACK_DAYS - 1) * DAY
        items = [
            RangeItem(
                *item,
                days_on_sale=(today - max(day, MONDAY, looks_from)).days + 1,
                units_sold=sum(
                    sale.units
                    for sale in sales[item]
                    if looks_from <= sale.day <= today and sale.available_at <= evening.at
                ),
            )
            for item, day in here.items()
        ]
        for item in drops(SEED, store_id, today, rule, items, arrived=arrived):
            gone[item] = today
    return {(day, *item) for item, day in gone.items()}


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.range_drops is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    # Not even an empty file: a run without the setting has the files it had.
    assert not (run_dir / "hidden" / FILE).exists()
    assert not any("range_drops" in name for name in read_manifest(run_dir)["tables"])
    assert read_hidden(run_dir).range_drops == ()


def test_without_an_owner_it_changes_nothing() -> None:
    nobody = replace(ALL_BUT, buying=False)
    off, on = (
        lived.__wrapped__(ARRIVALS, options, 200)
        for options in (nobody, replace(nobody, range_drops=True))
    )
    assert rows_of(on, "store-22", None) == rows_of(off, "store-22", None)
    assert on.hidden.range_drops == ()
    says = source(ARRIVALS, replace(nobody, range_drops=True))["resolved"]
    assert says == source(ARRIVALS, nobody)["resolved"]


# --- Written down ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_has_what_the_store_drew(options: WorldOptions) -> None:
    kinds = set()
    for index in range(20):
        says = source(index, options)["resolved"]
        assert says["range_drops"] == asdict(drop_rule(SEED, f"store-{index}"))
        kinds.add(says["range_drops"]["per_arrival"])
        without = source(index, replace(options, range_drops=False))["resolved"]
        assert says == without | {"range_drops": says["range_drops"]}
    assert kinds == {0.0, 0.5, 1.0}
    json.dumps(says)


# --- What is dropped, and when ---


def test_the_three_stores_are_the_kinds_this_file_says_they_are() -> None:
    renews = [collection_rule(SEED, f"store-{i}").a_year for i in (ARRIVALS, NOTHING_NEW, NEVER)]
    each = [drop_rule(SEED, f"store-{i}").per_arrival for i in (ARRIVALS, NOTHING_NEW, NEVER)]
    assert [number > 0 for number in renews] == [True, False, True]
    assert each[0] == 1.0 and each[1] > 0 and each[2] == 0


@pytest.mark.parametrize("index", [ARRIVALS, NOTHING_NEW, NEVER])
@pytest.mark.parametrize("rule", RULES)
def test_what_goes_is_what_the_world_says_of_the_stores_own_records(index: int, rule: str) -> None:
    result = lived(index, replace(ALL, buying_rule=rule))
    found = {(row.day, row.style_id, row.color) for row in result.hidden.range_drops}
    assert found == what_the_world_says(result, index)
    assert bool(found) == (index != NEVER)


def test_a_store_that_could_bring_in_collections_and_never_does_looks_every_13_weeks() -> None:
    """The setting is on, and this store's own habit is none. It is one of those without."""
    rule = drop_rule(SEED, f"store-{NOTHING_NEW}")
    for options in (ALL, replace(ALL, collections=False)):
        days = set(dropped_on(lived(NOTHING_NEW, options)).values())
        assert days
        assert all(is_review(rule, day, arrived=None) for day in days)


def test_an_owner_whose_store_never_gets_collections_looks_every_13_weeks_too() -> None:
    # Store 22 would look when one arrives. With collections off none ever does.
    options = replace(ALL, collections=False)
    days = set(dropped_on(lived(ARRIVALS, options)).values())
    assert days
    rule = drop_rule(SEED, f"store-{ARRIVALS}")
    assert all(is_review(rule, day, arrived=None) for day in days)


def test_the_hidden_row_is_of_the_close_of_the_stores_own_day() -> None:
    result = lived(ARRIVALS)
    closes = {row.day: row.at for row in result.observed.cash}
    assert result.hidden.range_drops
    for row in result.hidden.range_drops:
        assert row.at == closes[row.day]
        assert row.event_id == f"evening/{row.day}"
    assert [field.name for field in fields(RangeDrop)] == [
        *("run_id", "store_id", "event_id", "sequence", "at", "day", "style_id", "color")
    ]


# --- What that does to the store ---


@pytest.mark.parametrize("rule", RULES)
@pytest.mark.parametrize("index", [ARRIVALS, NOTHING_NEW])
def test_a_dropped_item_is_never_ordered_again(index: int, rule: str) -> None:
    result = lived(index, replace(ALL, buying_rule=rule))
    dropped = dropped_on(result)
    assert dropped
    assert ordered_after(result, dropped) == []
    # Without the setting the same items are ordered on. So the line above says something.
    assert ordered_after(lived(index, replace(ALL_BUT, buying_rule=rule)), dropped)


def test_what_is_left_of_a_dropped_item_is_still_sold_and_asked_for() -> None:
    result = lived(ARRIVALS)
    dropped = dropped_on(result)
    item = {row.variant_id: (row.style_id, row.color) for row in result.observed.catalog}
    later = [s for s in result.observed.sales if s.day > dropped.get(item[s.variant_id], date.max)]
    assert later


def test_until_the_first_drop_nothing_is_different() -> None:
    on, off = lived(ARRIVALS), lived(ARRIVALS, ALL_BUT)
    first = min(dropped_on(on).values())
    name = f"store-{ARRIVALS}"
    assert rows_of(on, name, first - DAY) == rows_of(off, name, first - DAY)
    assert rows_of(on, name) != rows_of(off, name)


@pytest.mark.parametrize("rule", RULES)
@pytest.mark.parametrize("index", [ARRIVALS, NOTHING_NEW, NEVER])
def test_stock_and_money_add_up(index: int, rule: str) -> None:
    result = lived(index, replace(ALL, buying_rule=rule))
    assert reconcile(result.observed, result.hidden) == ()
    cash = result.observed.cash
    opening = source(index, ALL)["resolved"]["opening_cash_cents"]
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0}
    moved = sum(signs[row.kind] * row.cents for row in result.observed.postings)
    assert cash[-1].cash_cents == opening + moved


@pytest.mark.parametrize("index", [ARRIVALS, NOTHING_NEW])
def test_a_shorter_run_is_the_start_of_a_longer_one(index: int) -> None:
    short, long = lived.__wrapped__(index, ALL, 200), lived(index)
    name, last = f"store-{index}", MONDAY + 199 * DAY
    assert any(row.day <= last for row in long.hidden.range_drops)
    assert rows_of(short, name, last) == rows_of(long, name, last)


# --- What is hidden and what is not ---


def test_no_table_of_the_store_says_that_an_item_was_dropped() -> None:
    on, off = lived(ARRIVALS), lived(ARRIVALS, ALL_BUT)
    values: set[object] = set()
    for table in fields(ObservedLog):
        rows = getattr(on.observed, table.name)
        kinds = {type(row) for row in getattr(off.observed, table.name)}
        assert {type(row) for row in rows} <= kinds
        values |= {value for row in rows for value in vars(row).values()}
    text = " ".join(value for value in values if isinstance(value, str))
    assert "drop" not in text and "evening/" not in text
    says = source(ARRIVALS, ALL)["resolved"]["range_drops"]
    assert says["taste"] not in values
    assert not {"per_arrival", "taste", "phase", "dropped"} & (
        {column for table in EXPORTED.values() for column in table} | set(FEATURE_ALLOWLIST)
    )


def test_the_hidden_table_is_saved_read_back_and_in_no_export(tmp_path: Path) -> None:
    scenario = world_store(SEED, NOTHING_NEW, MONDAY, 200, ALL)
    run_dir = run_to_disk(run_id="on", seed=SEED, scenarios=[scenario], root=tmp_path)
    rows = read_hidden(run_dir).range_drops
    assert rows
    assert [replace(row, run_id="run-1") for row in rows] == [
        row for row in lived(NOTHING_NEW).hidden.range_drops if row.day < MONDAY + 200 * DAY
    ]
    assert read_manifest(run_dir)["tables"][f"hidden/{FILE}"] == len(rows)
    assert [path.name for path in run_dir.rglob("*range_drops*")] == [FILE]

    exported = export_run(run_dir, tmp_path / "export")
    assert not list(exported.rglob("*drop*"))
    assert "drop" not in (exported / "export.json").read_text(encoding="utf-8")
    for table, columns in EXPORTED.items():
        path = exported / "observed" / f"synthetic_observed_{table}.parquet"
        assert pl.read_parquet(path).columns == list(columns)


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--range-drops"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-range-drops"


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    # --check-repeat makes the second one in a fresh Python. In 100 days every store without
    # collections looks at its range once.
    small = [*SMALL_RUN[:3], "4", "--days", "100", *SMALL_RUN[6:]]
    arguments = [*small, "--range-drops", "--check-repeat", "--out", str(tmp_path)]
    assert main(arguments) == 0
    (run_dir,) = tmp_path.iterdir()
    assert read_hidden(run_dir).range_drops


def test_the_files_do_not_depend_on_how_many_stores_are_made_at_a_time(tmp_path: Path) -> None:
    settings = Settings(SEED, 5, 100, MONDAY, ON)
    one = make_dataset(settings, "one", tmp_path, jobs=1)
    four = make_dataset(settings, "four", tmp_path, jobs=4)
    assert read_hidden(one).range_drops
    assert run_fingerprint(one) == run_fingerprint(four) == run_fingerprint(one, jobs=3)
