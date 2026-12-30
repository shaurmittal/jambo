"""A run that begins with the shop's whole range on the shelf (ml/docs/world/STEADY-START.md).

Without it a third of every opening range goes on sale in the first 60 days, and the days before the
run count as days on which the shop took nothing. The world has the rule (world/catalog.py,
world/collections.py and world/supplier_credit.py). These tests hold the runtime to its part: the
range is made that way wherever it is made, what launches after the first day is a collection of the
shop's own for everybody who asks, a shop that exists already has the credit that its owner's plan
gives it and a new opening has not, and with the setting off nothing moves.
"""

import json
from collections import Counter
from collections.abc import Callable
from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of
from test_sim_world_wrong_boxes import the_money_adds_up

from jambo_ml.simulate import assembly, assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit import dice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.clock import local_day
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.collections import collection_rule, collections_in_run
from jambo_ml.simulate.world.costs_of_sales import is_new_opening
from jambo_ml.simulate.world.supplier_credit import SALES_DAYS, credit_cents, sales_of_a_week

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG, SHORT = 100, 60
SIXTY = MONDAY + 60 * DAY

OFF = WorldOptions(collections=True)
ON = replace(OFF, steady_start=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list. Its shop limits draw some stores again, so a store is asked
# for its id and never called by its place.
# Without season_orders: with it the list also has shoes that come after the run.
ALL_BUT = replace(EVERYTHING, steady_start=False, season_orders=False)
ALL = replace(ALL_BUT, steady_start=True)
IDS = ["alone", "with everything"]
# With seed 42. With everything on, the store in place 5 exists already and has a collection on day
# 53, and the one in place 1 is a new opening. Both owners spend sales ahead.
EXISTS, NEW = 5, 1
EARLY = 5, 53
# With collections alone this one hears on day 17 of a collection that comes on day 50.
HEARS_OF_IT = 107


@lru_cache(maxsize=64)
def store_at(index: int, options: WorldOptions, days: int = LONG) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


def live(index: int, options: WorldOptions, days: int = LONG) -> RunResult:
    scenario = store_at(index, options, days)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=16)(live)


def own_collections(scenario: StoreScenario, days: int = LONG) -> dict[date, int]:
    """The shop's own collections that it hears of in the run, by the world: styles by day."""
    # By the styles that were drawn, as catalog() does, and not by those the shop opens with.
    name, styles = scenario.store.store_id, scenario.source["resolved"]["styles_drawn"]
    rule = collection_rule(SEED, name)
    made = collections_in_run(SEED, name, rule, styles, MONDAY, days, steady_start=True)
    return {one.day: one.styles for one in made}


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().steady_start is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_switched_off_nobody_asks_for_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody counted the days before the run by the owner's plan")

    monkeypatch.setattr(assembly_back_office, "sales_of_a_week", never)
    told = listen_to_the_world(monkeypatch)
    for options in (OFF, ALL_BUT):
        scenario = world_store(SEED, EXISTS, MONDAY, 30, options)
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    assert told["catalog"]
    assert not any(steady for asked in told.values() for steady in asked)


def test_it_is_refused_without_collections() -> None:
    with pytest.raises(ValueError, match=r"steady_start is about .* It needs collections"):
        WorldOptions(steady_start=True)


# --- The range ---


def listen_to_the_world(monkeypatch: pytest.MonkeyPatch) -> dict[str, list[bool]]:
    """Whether each call that makes a range asks for a steady start. The manifest's collections
    are read from the range that was made, so they need no call of their own."""
    assembly._number_of_the_shop.cache_clear()
    told: dict[str, list[bool]] = {}
    for name in ("catalog",):
        usual, told[name] = getattr(assembly, name), []

        def asked(
            *about: object, _usual: Callable = usual, _told: list[bool] = told[name], **how: object
        ) -> object:
            _told.append(how.get("steady_start", False))
            return _usual(*about, **how)

        monkeypatch.setattr(assembly, name, asked)
    return told


def test_the_range_is_made_that_way_wherever_it_is_made(monkeypatch: pytest.MonkeyPatch) -> None:
    """Also where a shop is left out for its size, or the same shop could be in one run and not in
    another by what it was going to sell later."""
    told = listen_to_the_world(monkeypatch)
    world_store(SEED, EXISTS, MONDAY, 30, ALL)
    # Place 5 is drawn again, so its range was made at least twice before the shop itself was.
    # All but one: the styles of the range are counted as it was drawn, without the setting.
    assert len(told["catalog"]) >= 5 and told["catalog"].count(False) == 1


@pytest.mark.parametrize("options", [ON, ALL], ids=IDS)
def test_the_whole_opening_range_is_there_and_what_comes_later_is_the_shops_own(
    options: WorldOptions,
) -> None:
    late = Counter()
    for index in range(12):
        scenario = store_at(index, options)
        without = store_at(index, replace(options, steady_start=False))
        assert scenario.store == without.store
        # The styles that were drawn, by which the collections are numbered and sized.
        styles = scenario.source["resolved"]["styles_drawn"]
        assert styles == without.source["resolved"]["styles"]
        launches: dict[date, set[str]] = {}
        there = set()
        for row in scenario.variants:
            if int(row.style_id.removeprefix("style-")) < styles:
                assert row.launch_day <= MONDAY
                there.add(row.style_id)
            else:
                launches.setdefault(row.launch_day, set()).add(row.style_id)
        # For the same money a small shop has fewer shoes, so a whole style can be missing. The
        # others keep their numbers, and the manifest says how many the shop opens with.
        assert scenario.source["resolved"]["styles"] == len(there)
        left_out = styles - len(there)
        assert "styles_drawn" not in without.source["resolved"]
        mine = own_collections(scenario)
        assert {day: len(names) for day, names in launches.items()} == mine
        said = scenario.source["resolved"]["collections"]
        assert said["arrival_days"] == [day.isoformat() for day in mine]
        assert said["styles_added"] == sum(mine.values())
        late["new"] += sum(MONDAY < day <= SIXTY for day in launches)
        late["before"] += any(MONDAY < row.launch_day <= SIXTY for row in without.variants)
        # Every shoe has pairs on the shelf, and none that comes later has.
        on_the_shelf = {
            row.style_id for row in scenario.variants if scenario.opening_units[row.variant_id]
        }
        assert on_the_shelf <= {f"style-{number}" for number in range(styles)}
        late["empty at first"] += len(there) - len(on_the_shelf)
        late["left out"] += left_out
        late["styles"] += styles
        json.dumps(scenario.source["resolved"])
    assert late["before"] >= 11 and 0 < late["new"] < 6
    assert late["empty at first"] < late["styles"] / 20
    assert 0 < late["left out"] < late["styles"] / 5, late


def test_what_launches_after_the_first_day_is_no_part_of_the_opening_range(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """For who tells core shoes from seasonal ones."""
    until, usual = [], assembly.style_seasons

    def asked(*about: object) -> object:
        until.append(about[-1])
        return usual(*about)

    monkeypatch.setattr(assembly, "style_seasons", asked)
    for options in (ALL, ALL_BUT):
        world_store(SEED, EXISTS, MONDAY, LONG, options)
    assert until == [MONDAY, SIXTY]


def test_a_collection_of_the_first_60_days_makes_room_like_any_other(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An owner drops some of the range for what arrives, and never for the opening range."""
    heard: dict[date, int | None] = {}
    usual = assembly_back_office.is_review

    def asked(rule: object, today: date, *, arrived: int | None) -> bool:
        heard[today] = arrived
        return usual(rule, today, arrived=arrived)

    monkeypatch.setattr(assembly_back_office, "is_review", asked)
    index, number = EARLY
    day = MONDAY + number * DAY
    for options in (ALL, ALL_BUT):
        heard.clear()
        live(index, options, SHORT)
        arrived = {evening: count for evening, count in heard.items() if count}
        steady = options.steady_start
        assert arrived.keys() == ({day} if steady else set())
        assert heard[MONDAY] == 0
    launched = {
        (row.style_id, row.color)
        for row in store_at(index, ALL, SHORT).variants
        if row.launch_day == day
    }
    live(index, ALL, SHORT)
    assert heard[day] == len(launched) > 0


# --- The credit ---


def weekly_sales(
    index: int, options: WorldOptions, monkeypatch: pytest.MonkeyPatch
) -> tuple[list[float], RunResult, StoreScenario]:
    """What the suppliers think the shop takes in a week, evening after evening."""
    heard = []

    def asked(weeks: float, weekly_sales_cents: float, limits: list[int]) -> int:
        heard.append(weekly_sales_cents)
        return credit_cents(weeks, weekly_sales_cents, limits)

    monkeypatch.setattr(assembly_back_office, "credit_cents", asked)
    result = live(index, options, SHORT)
    monkeypatch.undo()
    return heard, result, store_at(index, options, SHORT)


def taken_by_day(result: RunResult) -> list[int]:
    taken: Counter[date] = Counter()
    for row in result.observed.postings:
        if row.kind in ("sale", "refund"):
            taken[row.day] += row.cents if row.kind == "sale" else -row.cents
    return [taken[MONDAY + n * DAY] for n in range(SHORT)]


def the_plan(scenario: StoreScenario) -> float:
    """What the owner planned to take: the goods of a week, at the price and not at the cost."""
    styles = scenario.source["resolved"]["styles"]
    opening = [
        row for row in scenario.variants if int(row.style_id.removeprefix("style-")) < styles
    ]
    prices = sum(row.list_price_cents for row in opening)
    return (
        scenario.back_office.planned_goods_cents * prices / sum(row.cost_cents for row in opening)
    )


def test_a_shop_that_exists_has_the_credit_of_its_plan_on_the_first_evening(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    heard, result, scenario = weekly_sales(EXISTS, ALL, monkeypatch)
    taken, plan = taken_by_day(result), the_plan(scenario)
    assert not is_new_opening(SEED, scenario.store.store_id) and plan > 0
    assert heard == [
        pytest.approx(
            sales_of_a_week(
                sum(taken[max(0, n + 1 - SALES_DAYS) : n + 1]),
                min(n + 1, SALES_DAYS),
                planned_cents=plan,
            )
        )
        for n in range(SHORT)
    ]
    assert heard[0] > 0.9 * plan
    # After four weeks nobody asks for a plan any more.
    assert heard[SALES_DAYS - 1] == pytest.approx(sum(taken[:SALES_DAYS]) / 4)


@pytest.mark.parametrize(
    ("index", "options"),
    [(NEW, ALL), (NEW, ALL_BUT), (EXISTS, ALL_BUT)],
    ids=["a new opening", "without it", "one that exists, without it"],
)
def test_nobody_knows_a_new_opening_yet_and_without_the_setting_nobody_knows_any_shop(
    index: int, options: WorldOptions, monkeypatch: pytest.MonkeyPatch
) -> None:
    heard, result, scenario = weekly_sales(index, options, monkeypatch)
    assert is_new_opening(SEED, scenario.store.store_id) is (index == NEW)
    taken = taken_by_day(result)
    assert heard == [sum(taken[max(0, n + 1 - SALES_DAYS) : n + 1]) / 4 for n in range(SHORT)]


def test_the_plan_is_there_without_an_owner_who_takes_a_pay(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The plan of the goods was only ever worked out for the owner's pay. It is the same one."""
    alone = replace(ON, supplier_credit=True)
    paid = replace(alone, fixed_costs=True, owner_pay=True)
    first = [weekly_sales(0, options, monkeypatch) for options in (alone, paid)]
    plan = the_plan(first[1][2])
    for heard, result, _ in first:
        today = taken_by_day(result)[0]
        assert heard[0] == pytest.approx(sales_of_a_week(today, 1, planned_cents=plan))


# --- A run with it is a run like any other ---


@pytest.mark.parametrize("options", [ON, ALL], ids=IDS)
@pytest.mark.parametrize("index", [NEW, EXISTS])
def test_it_adds_up_and_a_shorter_run_is_the_start_of_a_longer_one(
    index: int, options: WorldOptions
) -> None:
    scenario, result = store_at(index, options), lived(index, options)
    assert reconcile(result.observed, result.hidden) == ()
    the_money_adds_up(result, scenario.source["resolved"]["opening_cash_cents"])
    one, two = (live(index, options, SHORT) for _ in range(2))
    assert one == two
    name, last = scenario.store.store_id, MONDAY + (SHORT - 1) * DAY
    rows = [rows_of(run, name, last) for run in (one, result)]
    # A run can only say who came back for a markdown while it lasted.
    for part in rows:
        part["waiting_shoppers"] = [
            replace(row, came_back_day=None) for row in part["waiting_shoppers"]
        ]
    assert rows[0] == rows[1]


def test_no_two_stores_and_no_two_effects_share_its_dice() -> None:
    made = dice.dice_of_stores(SEED, 5, 40, MONDAY, ALL)
    assert dice.shared_by_stores(made, SEED) == {}
    assert dice.used_in_two_places(made) == {}
    assert all(any(name.startswith("steady-start-v1/") for name in names) for names in made)


# --- What is hidden ---


def test_a_shop_hears_of_an_early_collection_when_it_is_told_and_not_before() -> None:
    index = HEARS_OF_IT
    scenario, result = store_at(index, ON), lived(index, ON)
    zone, heard = scenario.store.timezone, 0
    listed = {row.variant_id: local_day(row.at, zone) for row in result.observed.catalog}
    for row in scenario.variants:
        if row.announced_day is not None and row.launch_day <= SIXTY:
            heard += 1
            assert MONDAY < row.announced_day <= listed[row.variant_id] < row.launch_day
    assert heard
    first = {row.variant_id for row in result.observed.opening_stock}
    assert all(listed[name] == MONDAY for name in first)


def test_nothing_a_store_can_show_names_the_setting(tmp_path: Path) -> None:
    """Its launches are in the catalog, as every shop's are. The word is nowhere, and no table has
    a column more."""
    schemas = []
    for number, (name, options) in enumerate((("one", ALL), ("two", ALL_BUT))):
        run_dir = make_dataset(Settings(SEED, 3, 45, MONDAY, options), name, tmp_path)
        exported = export_run(run_dir, tmp_path / f"export-{number}")
        files = [p for top in (run_dir / "observed", exported) for p in top.rglob("*")]
        tables = {}
        for path in (path for path in files if path.is_file()):
            if path.suffix != ".parquet":
                assert "steady" not in path.read_text(encoding="utf-8"), path
                continue
            table = pl.read_parquet(path)
            for column in table.select(pl.col(pl.String)).columns:
                assert not table[column].str.contains("steady").any(), (path, column)
            tables[f"{path.is_relative_to(exported)}/{path.name}"] = table.schema
        schemas.append(tables)
        manifest = json.loads((run_dir / "manifest.json").read_text("utf-8"))
        assert {s["source"]["options"]["steady_start"] for s in manifest["scenario"]["stores"]} == {
            options.steady_start
        }
    assert schemas[0] == schemas[1] and schemas[0]
    assert not [name for name in FEATURE_ALLOWLIST if "steady" in name]


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_makes_the_same_files_twice(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    on = parse([*SMALL_RUN, "--collections", "--steady-start"])
    assert on.settings.options == ON
    assert on.run_id == default_run_id(on.settings) and "steady-start" in on.run_id
    with pytest.raises(SystemExit):
        parse([*SMALL_RUN, "--steady-start"])
    assert "steady_start is about" in capsys.readouterr().err
    # --check-repeat makes the second one in a fresh Python.
    arguments = [*SMALL_RUN, "--collections", "--steady-start", "--check-repeat"]
    assert main([*arguments, "--out", str(tmp_path)]) == 0
