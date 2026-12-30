"""What a brand still has of a seasonal shoe in its season (ml/docs/world/HITS-AGAIN.md).

Without it nearly every refill of such a shoe comes. The world has the rule (brand_has in
world/hits_again.py) and tests of its own. These tests hold the runtime to its part: only a refill
of a truly seasonal shoe in its season is asked about, the answer goes by how wanted the shoe truly
is and by nothing that the store does, the store hears it as it hears every other "none left", and
with the setting off nothing moves.
"""

import json
from collections import Counter, defaultdict
from collections.abc import Sequence
from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of
from test_sim_world_wrong_boxes import the_money_adds_up

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit import dice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import NoneToSend, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_hidden,
    read_manifest,
    read_observed,
    run_fingerprint,
    run_to_disk,
    write_run,
)
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.core_styles import CoreRule, StyleSeasons, season_of
from jambo_ml.simulate.world.demand_habits import USUAL
from jambo_ml.simulate.world.hits_again import brand_has
from jambo_ml.simulate.world.lifecycle import lifecycle
from jambo_ml.simulate.world.supplier_stock import NoneLeft, SupplierStock
from jambo_ml.simulate.world.supply import Order

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)

# --- One shoe, by hand ---

# Its season began 30 days before the first day and lasts 120. Whoever orders a size of it asks a
# supplier who has everything, but for what a brand lacks of a seasonal shoe.
SEASON = 120
RULE = CoreRule(0.4, 0.0, 0.1, SEASON, 1.0, 1.0, 0.9)
BEGAN = MONDAY - 30 * DAY
AFTER = BEGAN + SEASON * DAY  # the day after the season
BEFORE = MONDAY - 200 * DAY
FULL = SupplierStock(runs_out=0.0, stops_a_year=0.0, half_life_days=100.0)
WANTED = 3.0


def item_of(row: Variant) -> tuple[str, str]:
    return row.style_id, row.color


def the_shoe(launch: date = BEFORE) -> tuple[Variant, ...]:
    rows = catalog(SEED, business(SEED, 1), MONDAY)
    first = [r for r in rows if (r.style_id, r.color) == (rows[0].style_id, rows[0].color)]
    return tuple(replace(r, launch=launch, cost_cents=1000, price_cents=2600) for r in first)


def shop(
    *,
    core: bool = False,
    called: bool = False,
    begins: date = BEGAN,
    launch: date = BEFORE,
    stock: SupplierStock = FULL,
    **changes: object,
) -> WorldBackOffice:
    """A shop with one shoe. It can truly be a core one, and its owner can take it for one."""
    rows, store = the_shoe(launch), business(SEED, 1)
    item = rows[0].style_id, rows[0].color
    styles = frozenset([item[0]])
    seasons = StyleSeasons(
        RULE, styles if core else frozenset(), styles if called else frozenset(), {item: begins}
    )
    usual = {
        "seed": SEED,
        "store_id": store.store_id,
        "currency": store.currency,
        "first_day": MONDAY,
        "rows": rows,
        "opening_cash": 100_000_000,
        "style_seasons": seasons,
        "stock_of": {row.supplier_id: stock for row in rows},
        "wanted_truly": {item: WANTED},
    }
    return WorldBackOffice(**(usual | changes))


def order_of(office: WorldBackOffice, name: str, day: date, units: int = 1) -> Order:
    terms = replace(office.terms[name], pack=1, minimum=1)
    return Order(f"{day}/{name}", name, day, units, terms)


def ask(office: WorldBackOffice, name: str, day: date = MONDAY, units: int = 1) -> NoneLeft | None:
    """Order some of one size. The answer that is on its way, or None: the brand has it."""
    order = order_of(office, name, day, units)
    _, schedule = office._place(order)
    said = office._answers.get(order.order_id)
    if said is not None:
        # The whole of it is called off within five days, and nothing ever comes.
        (event,) = schedule
        assert (event.received, event.cancelled) == (0, units)
        assert DAY <= event.due_day - day <= 5 * DAY
    return said


def ask_for_all(office: WorldBackOffice, day: date = MONDAY) -> list[NoneLeft | None]:
    return [ask(office, row.variant_id, day) for row in office.rows]


@pytest.fixture
def told(monkeypatch: pytest.MonkeyPatch) -> list[tuple]:
    """A brand that has nothing of any seasonal shoe, and all that it was asked."""
    asked = []

    def nothing(*about: object, appeal: float) -> bool:
        asked.append((*about, appeal))
        return False

    monkeypatch.setattr(assembly_back_office, "brand_has", nothing)
    return asked


def test_a_refill_is_asked_about_as_the_world_wants_it_and_the_answer_is_the_day_after(
    told: list[tuple],
) -> None:
    office = shop()
    assert ask_for_all(office) == [NoneLeft(AFTER)] * len(office.rows)
    row = office.rows[0]
    who = f"{row.supplier_id}/{row.store_id}/{row.style_id}/{row.color}"
    sizes = len(office.rows)
    assert told == [(SEED, who, BEGAN, place, sizes, WANTED) for place in range(sizes)]
    # The places count the sizes in which this shoe comes, from the smallest on. Some of the
    # store's run are missing here.
    assert [row.size_index for row in office.rows] == [0, 3, 4]


def test_some_sizes_are_left_and_the_others_are_not() -> None:
    """The world's own answers, for shoes that are wanted more and more."""
    kinds = Counter()
    for number in range(40):
        wanted = 0.5 + number / 4
        rows = tuple(replace(row, color=f"shade-{number}") for row in the_shoe())
        item = rows[0].style_id, rows[0].color
        seasons = StyleSeasons(RULE, frozenset(), frozenset(), {item: BEGAN})
        office = shop(rows=rows, style_seasons=seasons, wanted_truly={item: wanted})
        said = ask_for_all(office)
        who = f"{rows[0].supplier_id}/{rows[0].store_id}/{'/'.join(item)}"
        has = [
            brand_has(SEED, who, BEGAN, place, len(rows), appeal=wanted)
            for place in range(len(rows))
        ]
        assert said == [None if there else NoneLeft(AFTER) for there in has]
        kinds["all" if all(has) else "some" if any(has) else "none"] += 1
        # One answer for the season, whenever and how much of it is ordered.
        for day, units in ((MONDAY + 20 * DAY, 7), (AFTER - DAY, 30)):
            assert [ask(office, row.variant_id, day, units) for row in rows] == said
    assert min(kinds["all"], kinds["some"], kinds["none"]) > 3, kinds


def test_out_of_season_nobody_is_asked(told: list[tuple]) -> None:
    next_year = BEGAN.replace(year=2026)
    days = [AFTER - DAY, AFTER, next_year - DAY, next_year]
    said = [ask(shop(), the_shoe()[0].variant_id, day) for day in days]
    assert said == [NoneLeft(AFTER), None, None, NoneLeft(next_year + SEASON * DAY)]
    assert [season for _, _, season, *_ in told] == [BEGAN, next_year]


@pytest.mark.parametrize("called", [False, True], ids=["called seasonal", "called core"])
def test_it_goes_by_what_the_shoe_truly_is_and_not_by_what_its_owner_calls_it(
    called: bool, told: list[tuple]
) -> None:
    assert set(ask_for_all(shop(core=True, called=called))) == {None}
    assert told == []
    assert set(ask_for_all(shop(core=False, called=called))) == {NoneLeft(AFTER)}


def test_what_the_brand_makes_for_the_store_is_never_asked_about(
    told: list[tuple], monkeypatch: pytest.MonkeyPatch
) -> None:
    # The first buy of what comes in the season.
    office = shop(launch=MONDAY + 20 * DAY)
    name = office.rows[0].variant_id
    assert ask(office, name) is None
    assert told == []
    assert ask(office, name, MONDAY + 30 * DAY) == NoneLeft(AFTER)
    # The buy for the season, on the evening it is due.
    office = shop()
    office._season_due[name] = BEGAN
    assert ask(office, name) is None
    del office._season_due[name]
    assert ask(office, name, MONDAY + DAY) == NoneLeft(AFTER)
    # An order that goes out months ahead, for the next season.
    office = shop(season_orders=True)
    next_year = BEGAN.replace(year=2026)
    _, schedule = office._place_ahead(order_of(office, name, MONDAY, 5), next_year)
    assert office._answers == {} and sum(event.received for event in schedule) > 0
    assert len(told) == 2
    # But for a shoe that is not made any more, as before.
    monkeypatch.setattr(assembly_back_office, "none_left", lambda *_: NoneLeft(None))
    order = order_of(office, office.rows[1].variant_id, MONDAY)
    office._place_ahead(order, next_year)
    assert office._answers == {order.order_id: NoneLeft(None)}


def test_what_the_brand_lacks_for_other_reasons_is_said_first(told: list[tuple]) -> None:
    """A shoe that is not made any more, and a size whose next run comes in some weeks."""
    out = SupplierStock(runs_out=1.0, stops_a_year=0.0, half_life_days=100.0)
    office = shop(stock=out)
    name = office.rows[0].variant_id
    said = [ask(office, name, MONDAY + n * DAY) for n in range(80)]
    others = [answer for answer in said if answer != NoneLeft(AFTER)]
    assert others and len(told) == 80 - len(others) > 0


@pytest.mark.parametrize("rule", ["owner", "last_month", "weeks_of_stock"])
def test_every_way_of_buying_meets_the_same_brand(rule: str) -> None:
    said = []
    for number in range(10):
        rows = tuple(replace(row, color=f"shade-{number}") for row in the_shoe())
        seasons = StyleSeasons(RULE, frozenset(), frozenset(), {item_of(rows[0]): BEGAN})
        office = shop(
            rows=rows,
            style_seasons=seasons,
            wanted_truly={item_of(rows[0]): 8.0},
            buying_rule=rule,
        )
        said.append([answer is None for answer in ask_for_all(office)])
        who = f"{rows[0].supplier_id}/{rows[0].store_id}/{'/'.join(item_of(rows[0]))}"
        assert said[-1] == [
            brand_has(SEED, who, BEGAN, place, len(rows), appeal=8.0) for place in range(len(rows))
        ]
    assert [True] * len(rows) in said and [False] * len(rows) in said


def test_the_store_hears_it_when_the_brand_answers_and_not_before(told: list[tuple]) -> None:
    office = shop()
    name = office.rows[0].variant_id
    _, (event,) = office._place(order_of(office, name, MONDAY))
    assert office._more_from == {}
    ((order, due),) = office._coming[event.due_day]
    delivery = office._settle(order, due, event.due_day)
    assert delivery.answer == NoneToSend(AFTER) and delivery.received == 0


def test_without_it_no_brand_is_asked(told: list[tuple]) -> None:
    assert set(ask_for_all(shop(wanted_truly=None))) == {None}
    assert told == []


def test_it_is_off_by_default_and_refused_without_what_it_needs() -> None:
    assert WorldOptions().seasonal_sells_out is False
    both = r"^seasonal_sells_out is about .* It needs core_styles and supplier_stock"
    for others in (
        {},
        {"core_styles": True},
        {"on_the_wall": True, "supplier_stock": True},
    ):
        with pytest.raises(ValueError, match=both):
            WorldOptions(seasonal_sells_out=True, **others)
    for missing in ("style_seasons", "stock_of"):
        with pytest.raises(ValueError, match="needs to know"):
            shop(**{missing: None})


# --- In a world ---

OFF = WorldOptions(core_styles=True, on_the_wall=True, supplier_stock=True)
ON = replace(OFF, seasonal_sells_out=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list.
ALL_BUT = replace(EVERYTHING, hits_again=True, seasonal_sells_out=False)
ALL = replace(ALL_BUT, seasonal_sells_out=True)
BOTH, IDS = [ON, ALL], ["alone", "with everything"]
LONG, SHORT = 120, 70
# With seed 42 the owners in these places are told in the first 70 days that a brand has none.
PLACE, PLACE_WITH_ALL = 2, 1


def run_again(options: WorldOptions, days: int) -> tuple[StoreScenario, RunResult]:
    place = PLACE_WITH_ALL if options.fixed_costs else PLACE
    scenario = world_store(SEED, place, MONDAY, days, options)
    result = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    return scenario, result


lived = lru_cache(maxsize=16)(run_again)


def truly_wanted(scenario: StoreScenario, row: Variant) -> float:
    demand = scenario.source["resolved"].get("demand_habits") or {}
    spread = {"spread": demand["appeal_spread"]} if demand else {}
    return lifecycle(SEED, row.store_id, row.style_id, row.color, **spread).appeal


def the_brands_answer(scenario: StoreScenario, variant_id: str, day: date) -> date | None:
    """The day a brand names for a refill of this size, worked out from the world alone.

    None: the shoe is a core one or out of season, or the brand has the size.
    """
    office = scenario.back_office
    row, known = office._row[variant_id], office.style_seasons
    if row.style_id in known.core:
        return None
    start, end = season_of(known.begins[item_of(row)], known.rule.season_days, day)
    mine = [r for r in office.rows if item_of(r) == item_of(row)]
    sizes = [r.variant_id for r in sorted(mine, key=lambda r: r.size_index)]
    appeal = truly_wanted(scenario, row)
    who = f"{row.supplier_id}/{row.store_id}/{row.style_id}/{row.color}"
    has = brand_has(SEED, who, start, sizes.index(variant_id), len(sizes), appeal=appeal)
    return None if start > day or has else end + DAY


def sold_out(scenario: StoreScenario, result: RunResult) -> Sequence[tuple[str, date, date]]:
    """The answers that only this setting can give: the size, the order's day, the day named."""
    placed = {row.order_id: row.day for row in result.observed.purchase_orders}
    found = []
    for row in result.observed.supplier_answers:
        day = placed[row.order_id]
        if row.more_from_day and row.more_from_day == the_brands_answer(
            scenario, row.variant_id, day
        ):
            found.append((row.variant_id, day, row.more_from_day))
    return found


def test_the_brand_goes_by_how_much_shoppers_truly_want_the_shoe() -> None:
    for options in BOTH:
        scenario, _ = lived(options, LONG)
        assert scenario.back_office.wanted_truly == {
            item_of(row): truly_wanted(scenario, row) for row in scenario.back_office.rows
        }
    # With everything on, this store's shoppers do not have the usual taste for hits.
    spread = scenario.source["resolved"]["demand_habits"]["appeal_spread"]
    assert spread != USUAL.appeal_spread


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_a_store_is_told_and_waits_for_the_day_after_the_season(options: WorldOptions) -> None:
    scenario, result = lived(options, LONG)
    said = sold_out(scenario, result)
    assert said
    heard = defaultdict(list)
    for row in result.observed.supplier_answers:
        if row.more_from_day:
            heard[row.variant_id].append((row.day, row.more_from_day))
    for order in result.observed.purchase_orders:
        for day, back in heard[order.variant_id]:
            # What goes out months ahead for the next season waits for nothing.
            is_ahead = options.season_orders and order.promised_day > back
            assert is_ahead or not day <= order.day < back
    # Without it fewer orders are refused, and the store lives another life.
    other, without = lived(replace(options, seasonal_sells_out=False), LONG)
    assert not sold_out(other, without)
    assert without.observed.receipts != result.observed.receipts


@pytest.mark.parametrize("options", BOTH, ids=IDS)
def test_it_adds_up_and_a_shorter_run_is_the_start_of_a_longer_one(options: WorldOptions) -> None:
    scenario, result = lived(options, LONG)
    assert reconcile(result.observed, result.hidden) == ()
    the_money_adds_up(result, scenario.source["resolved"]["opening_cash_cents"])
    one, two = (run_again(options, SHORT) for _ in range(2))
    assert one[1] == two[1] and sold_out(*one)
    name, last = scenario.store.store_id, MONDAY + (SHORT - 1) * DAY
    rows = [rows_of(run, name, last) for run in (one[1], result)]
    # A run can only say who came back for a markdown while it lasted.
    for part in rows:
        part["waiting_shoppers"] = [
            replace(row, came_back_day=None) for row in part["waiting_shoppers"]
        ]
    assert rows[0] == rows[1]


@pytest.mark.parametrize("rule", ["last_month", "weeks_of_stock"])
def test_another_way_of_buying_hears_the_same_answers(rule: str) -> None:
    """The shop orders other things on other days. What the brand has is the same."""
    scenario, result = run_again(replace(ON, buying_rule=rule), LONG)
    said = sold_out(scenario, result)
    assert said
    first, _ = lived(ON, LONG)
    assert all(the_brands_answer(first, name, day) == back for name, day, back in said)


def test_a_run_with_such_answers_survives_the_disk(tmp_path: Path) -> None:
    scenario, result = run_again(ON, SHORT)
    streamed = run_to_disk(
        run_id="run-1", seed=SEED, scenarios=[scenario], root=tmp_path / "a", code_revision="test"
    )
    assert sold_out(scenario, result)
    assert read_observed(streamed) == result.observed
    assert read_hidden(streamed) == result.hidden
    saved_whole = write_run(result, tmp_path / "b")
    assert run_fingerprint(streamed) == run_fingerprint(saved_whole)


def test_a_small_world_without_it_is_the_one_it_was(tmp_path: Path) -> None:
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_no_two_stores_and_no_two_effects_share_its_dice() -> None:
    made = dice.dice_of_stores(SEED, 3, LONG, MONDAY, ALL)
    assert dice.shared_by_stores(made, SEED) == {}
    assert dice.used_in_two_places(made) == {}
    names = {name.partition("/")[0] for store in made for name in store}
    assert {"brand-has-v1", "brand-has-size-v1"} <= names


def test_nothing_a_store_can_show_tells_how_wanted_a_shoe_truly_is(tmp_path: Path) -> None:
    """The brand's answer is the row that supplier_stock has. No table has a column more."""
    schemas = []
    for number, (name, options) in enumerate((("one", ALL), ("two", ALL_BUT))):
        run_dir = make_dataset(Settings(SEED, 2, LONG, MONDAY, options), name, tmp_path)
        exported = export_run(run_dir, tmp_path / f"export-{number}")
        assert not list(exported.rglob("*answer*"))
        wanted = {
            value
            for index in range(2)
            for value in world_store(
                SEED, index, MONDAY, LONG, ALL
            ).back_office.wanted_truly.values()
        }
        assert len(wanted) > 20
        files = [p for top in (run_dir / "observed", exported) for p in top.rglob("*")]
        tables = {}
        for path in (path for path in files if path.is_file()):
            if path.suffix != ".parquet":
                assert "sells_out" not in path.read_text(encoding="utf-8"), path
                continue
            table = pl.read_parquet(path)
            for column in table.select(pl.col(pl.Float64)).columns:
                assert not wanted & set(table[column].to_list()), (path, column)
            tables[f"{path.is_relative_to(exported)}/{path.name}"] = table.schema
        schemas.append(tables)
        stores = [store["source"] for store in read_manifest(run_dir)["scenario"]["stores"]]
        assert {store["options"]["seasonal_sells_out"] for store in stores} == {
            options.seasonal_sells_out
        }
        assert all("seasonal_sells_out" not in store["resolved"] for store in stores)
        json.dumps(stores)
    # Which table has rows can differ, and what a table looks like cannot.
    assert schemas[0] and all(
        schemas[0][name] == schemas[1][name] for name in schemas[0].keys() & schemas[1].keys()
    )
    assert not [name for name in FEATURE_ALLOWLIST if "wanted" in name or "appeal" in name]


SMALL_RUN = ["--seed", "42", "--stores", "1", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_makes_the_same_files_twice(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    needs = ["--core-styles", "--on-the-wall", "--supplier-stock"]
    arguments = [*SMALL_RUN, *needs, "--seasonal-sells-out"]
    on = parse(arguments)
    assert on.settings.options == ON
    assert on.run_id == default_run_id(on.settings) and "seasonal-sells-out" in on.run_id
    with pytest.raises(SystemExit):
        parse([*SMALL_RUN, "--seasonal-sells-out"])
    assert "seasonal_sells_out is about" in capsys.readouterr().err
    # --check-repeat makes the second one in a fresh Python.
    assert main([*arguments, "--check-repeat", "--out", str(tmp_path)]) == 0
