"""One markdown for the whole shoe, with style_markdowns (ml/docs/world/STYLE-MARKDOWNS.md).

Without it an owner looks at every size alone, so size 8 can be 40% off while size 9 of the same
shoe keeps its price. With it a style in a colour gets one discount. The world says which shoe,
when and how deep. These tests hold the runtime to its part: the owner is told what is marked down
already, so that a size that comes back gets the tag of the others, and nothing else moves.
"""

import json
from collections import defaultdict
from collections.abc import Iterator, Mapping
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from itertools import pairwise
from pathlib import Path

import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_collections import PROPOSED
from test_sim_world_quarter import rows_of

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.style_markdowns import StyleMarkdowns, style_markdowns

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG = 330
RULES = ("owner", "last_month", "weeks_of_stock")

OFF = WorldOptions()
ON = WorldOptions(style_markdowns=True)
# The settings proposed for training with every habit and range_drops, but not style_markdowns.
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
)
ALL = replace(ALL_BUT, style_markdowns=True)
# Without campaigns a price that is not the list price is a markdown.
ONLY_MARKDOWNS = replace(ALL, campaigns=False)
EACH_SIZE_ALONE = replace(ONLY_MARKDOWNS, style_markdowns=False)
STORES = (0, 2, 22)


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


def live(index: int, options: WorldOptions = ALL, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=16)(live)


def shoe_of(variant_id: str) -> str:
    return variant_id.rpartition("/")[0]


def discounts_by_shoe(result: RunResult) -> dict[str, set[int]]:
    """Every discount a shoe ever had in one of its sizes."""
    found = defaultdict(set)
    for row in result.observed.price_changes:
        if row.discount_bps:
            found[shoe_of(row.variant_id)].add(row.discount_bps)
    return found


def tags(result: RunResult) -> Iterator[tuple[date, dict[str, dict[str, int]]]]:
    """What is off every size in the store, by shoe, on each open day.

    In the store: on the record at the last close, which is what the owner went by that evening,
    and launched by then.
    """
    launch = {row.variant_id: row.launch_day for row in result.observed.catalog}
    changes, records = defaultdict(list), defaultdict(dict)
    for row in result.observed.price_changes:
        changes[row.day].append(row)
    for row in result.observed.snapshots:
        records[row.day][row.variant_id] = row.recorded_units
    off: dict[str, int] = {}
    for before, today in pairwise(sorted(records)):
        off |= {row.variant_id: row.discount_bps for row in changes[today]}
        shoes = defaultdict(dict)
        for variant_id, units in records[before].items():
            if units > 0 and launch[variant_id] <= before:
                shoes[shoe_of(variant_id)][variant_id] = off.get(variant_id, 0)
        yield today, shoes


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.style_markdowns is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD


def test_switched_off_nobody_draws_how_a_shoe_is_marked_down(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def never(*_: object) -> None:
        raise AssertionError("somebody asked how this owner marks a shoe down")

    monkeypatch.setattr(assembly_back_office, "style_markdowns", never)
    for options in (OFF, ALL_BUT):
        assert "style_markdowns" not in source(4, options)["resolved"]


@pytest.mark.parametrize("missing", ["buying", "markdowns"])
def test_without_an_owner_or_without_markdowns_it_changes_nothing(missing: str) -> None:
    without = replace(ALL_BUT, **{missing: False})
    on = replace(without, style_markdowns=True)
    assert rows_of(live(2, on, 200), "store-2") == rows_of(live(2, without, 200), "store-2")
    assert source(2, on)["resolved"] == source(2, without)["resolved"]


# --- Written down ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_has_what_the_store_drew(options: WorldOptions) -> None:
    for index in range(20):
        says = source(index, options)["resolved"]
        assert says["style_markdowns"] == asdict(style_markdowns(SEED, f"store-{index}"))
        without = source(index, replace(options, style_markdowns=False))["resolved"]
        assert says == without | {"style_markdowns": says["style_markdowns"]}
    json.dumps(says)


# --- What is marked down ---


@pytest.mark.parametrize("rule", RULES)
def test_a_shoe_has_one_discount_and_never_two(rule: str) -> None:
    options = replace(ONLY_MARKDOWNS, buying_rule=rule)
    one = [seen for index in STORES for seen in discounts_by_shoe(lived(index, options)).values()]
    assert len(one) >= 10
    assert all(len(seen) == 1 for seen in one)
    # Size by size, some shoes have two. So the line above says something.
    alone = replace(EACH_SIZE_ALONE, buying_rule=rule)
    each = [seen for index in STORES for seen in discounts_by_shoe(lived(index, alone)).values()]
    assert any(len(seen) > 1 for seen in each)


def test_every_size_in_the_store_has_the_same_tag_also_one_that_comes_back(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    whole = StyleMarkdowns(quiet_share=0.3, whole_share=1.0)
    monkeypatch.setattr(assembly_back_office, "style_markdowns", lambda *_: whole)
    came_back = 0
    for index in STORES:
        marked: dict[str, set[str]] = {}
        for today, shoes in tags(live(index, ONLY_MARKDOWNS)):
            for shoe, sizes in shoes.items():
                assert len(set(sizes.values())) == 1, (index, today, shoe, sizes)
            now = {shoe: set(sizes) for shoe, sizes in shoes.items() if any(sizes.values())}
            came_back += sum(len(now[shoe] - marked[shoe]) for shoe in now.keys() & marked.keys())
            marked = now
    assert came_back > 10


def test_some_owners_only_reduce_the_sizes_that_are_stuck(monkeypatch: pytest.MonkeyPatch) -> None:
    only_quiet = StyleMarkdowns(quiet_share=0.3, whole_share=0.0)
    monkeypatch.setattr(assembly_back_office, "style_markdowns", lambda *_: only_quiet)
    some_sizes_only = 0
    for _, shoes in tags(live(2, ONLY_MARKDOWNS)):
        for sizes in shoes.values():
            assert len(set(sizes.values()) - {0}) <= 1
            some_sizes_only += len(set(sizes.values())) == 2
    assert some_sizes_only


# --- What that does to the store ---


def test_until_the_first_markdown_nothing_is_different() -> None:
    # Most stores mark something down in the first week: the opening range has been on sale since
    # before the run, and what has no sale on the records looks stuck at once. Store 9 begins later.
    on, off = (live(9, options, 200) for options in (ONLY_MARKDOWNS, EACH_SIZE_ALONE))
    first = min(
        row.day for result in (on, off) for row in result.observed.price_changes if row.discount_bps
    )
    # The evening before, or before a closed day, is the first that can be different.
    last = first - 3 * DAY
    assert last > MONDAY + 7 * DAY
    assert rows_of(on, "store-9", last) == rows_of(off, "store-9", last)
    assert rows_of(on, "store-9") != rows_of(off, "store-9")


@pytest.mark.parametrize("rule", RULES)
@pytest.mark.parametrize("index", STORES)
def test_stock_and_money_add_up(index: int, rule: str) -> None:
    result = lived(index, replace(ALL, buying_rule=rule))
    assert reconcile(result.observed, result.hidden) == ()
    cash = result.observed.cash
    opening = source(index, ALL)["resolved"]["opening_cash_cents"]
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0}
    moved = sum(signs[row.kind] * row.cents for row in result.observed.postings)
    assert cash[-1].cash_cents == opening + moved
    assert min(row.cash_cents for row in cash) >= 0


@pytest.mark.parametrize("index", STORES)
def test_a_shorter_run_is_the_start_of_a_longer_one(index: int) -> None:
    short, long = live(index, ALL, 200), lived(index)
    name, last = f"store-{index}", MONDAY + 199 * DAY
    assert rows_of(short, name, last) == rows_of(long, name, last)


# --- What is hidden and what is not ---


def test_nothing_the_store_can_show_has_what_it_drew(tmp_path: Path) -> None:
    names = {field.name for field in fields(StyleMarkdowns)}
    columns = {column for table in EXPORTED.values() for column in table} | set(FEATURE_ALLOWLIST)
    assert not columns & names
    drawn = set(asdict(style_markdowns(SEED, "store-2")).values())
    tables = fields(lived(2).observed)
    values = {
        value
        for table in tables
        for row in getattr(lived(2).observed, table.name)
        for value in vars(row).values()
        if isinstance(value, float)
    }
    assert not drawn & values
    run_dir = make_dataset(Settings(SEED, 3, 40, MONDAY, ALL), "small", tmp_path)
    assert "quiet_share" in (run_dir / "manifest.json").read_text(encoding="utf-8")
    files = [f for f in export_run(run_dir, tmp_path / "export").rglob("*") if f.is_file()]
    assert files
    for file in files:
        content = file.read_bytes()
        assert not any(n.encode() in content for n in (*names, "style_markdowns")), file.name


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "3", "--days", "100", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--style-markdowns"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-style-markdowns"


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    arguments = [*SMALL_RUN, "--style-markdowns", "--check-repeat", "--out", str(tmp_path)]
    assert main(arguments) == 0
