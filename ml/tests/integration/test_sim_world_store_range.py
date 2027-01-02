"""Stores with a range of their own, and a much lower floor under their traffic.

Without store_range the number of styles follows a store's traffic, from 6 to 24, so stores with
the same shoppers carry the same range. With it each store also draws how broad it is. Without
low_traffic_floor no store expects fewer than 30 to 40 requests a week. With it that is 4 to 6.
"""

import json
from collections.abc import Mapping
from dataclasses import fields, replace
from datetime import date
from functools import cache
from hashlib import sha256
from pathlib import Path

import pytest
from test_sim_world_quarter import the_money_adds_up

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import RangeDraw, catalog, drawn_range
from jambo_ml.simulate.world.shopper import preferences
from jambo_ml.simulate.world.suppliers import opening_cash_cents

SEED = 42
MONDAY = date(2026, 1, 5)
QUARTER = 90

COMMON = WorldOptions()
RANGE = WorldOptions(store_range=True)
FLOOR = WorldOptions(low_traffic_floor=True)
BOTH = WorldOptions(store_range=True, low_traffic_floor=True)
CASH = WorldOptions(store_range=True, low_traffic_floor=True, cash_for_range=True)
NAMES = ("store_range", "low_traffic_floor", "cash_for_range")
# Options that came after.
LATER = (
    "flexible_launch",
    "partial_refills",
    "sold_is_established",
    "flat_weekends_27",
    "collections",
    "steady_start",
    "demand_habits",
    "drawn_spells",
    "store_calendar",
    "season_view",
    "catalog_habits",
    "owner_habits",
    "supplier_habits",
    "first_buys_by_sales",
    "shop_sizes",
    "many_suppliers",
    "range_drops",
    "style_markdowns",
    "markdown_steps",
    "fixed_costs",
    "careful_refills",
    "core_styles",
    "baskets",
    "level_shelves",
    "late_patience",
    "one_back",
    "owner_types",
    "shopper_types",
    "lost_shoppers",
    "patient_shoppers",
    "comes_again",
    "next_size",
    "on_the_wall",
    "supplier_stock",
    "exchanges",
    "runs_small",
    "record_habits",
    "pays_by_record",
    "supplier_credit",
    "lasting_loss",
    "other_costs",
    "cuts_hours",
    "fair_beliefs",
    "rescues",
    "nearest_box",
    "order_days",
    "smallest_order",
    "price_rises",
    "season_orders",
    "hits_again",
    "staff_roster",
    "busy_floor",
    "able_staff",
    "stretched_mistakes",
    "boxes_wait",
    "owner_evenings",
    "seasonal_sells_out",
    "credit_line",
    "one_shipment",
    "supplier_kinds",
    "stock_counts",
    "wrong_rings",
    "wrong_boxes",
    "costs_of_sales",
    "new_openings",
    "smallest_shop",
    "largest_shop",
    "owner_pay",
)

# With seed 42: store 0 is above both floors and between the usual limits. Store 14 was drawn 59
# visits a week, under both floors. Store 26 was drawn 8 requests a week, under the usual floor
# only, and the narrowest range there is. Store 290 wanted a single style.
PLAIN, SPARSE, NARROW, TOO_NARROW = 0, 14, 26, 290

# Stores 0 to 3 for 60 days, as they were before the two settings. Store 1 is on the least number
# of styles, 2 on the most, and 3 is on the least and lifted by the usual floor. A change to the
# simulator that is meant to change every run changes this too. Then write the new one here.
SMALL_WORLD = "01f2c31df1ab96a822bc1920c1d32f77ca4d87344a3c6f71dcb9de12ae4fdccb"
# What the manifest said about stores 0 to 15 then.
SOURCES = "0735f2ee21c0e17e107c8b0bd4ec9f37bfea26f2cf3a925b8e3b0f7b9dc0ba49"


@cache
def source(index: int, options: WorldOptions) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


def resolved(index: int, options: WorldOptions) -> Mapping[str, object]:
    return source(index, options)["resolved"]


@cache
def lived(index: int, options: WorldOptions = BOTH, days: int = QUARTER) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


# --- Switched off ---


def test_switched_off_a_small_world_is_the_one_it_was(tmp_path: Path) -> None:
    assert (COMMON.store_range, COMMON.low_traffic_floor) == (False, False)
    run_dir = make_dataset(Settings(SEED, 4, 60, MONDAY, COMMON), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD


def test_switched_off_the_manifest_says_what_it_said() -> None:
    before = []
    for index in range(16):
        now = dict(source(index, COMMON))
        # The options are all listed, so these are there now, as off.
        options = dict(now["options"])
        assert [options.pop(name) for name in (*NAMES, *LATER)] == [False] * (
            len(NAMES) + len(LATER)
        )
        assert options.pop("markdown_response_share") is None  # it came after too
        # The settings of the realism rebuild, all off.
        for name in (
            "owner_leaves plans_by_sales settled_mix pay_by_books slow_shoes year_memory "
            "place_year winters price_levels moves_on old_street fills_gaps older_range "
            "season_ends "
            "stocks_as_meant hopes_in_sales "
            "fits_its_sales sale_ladder steady_hours tired_owner quiet_hours wall_room pays_first "
            "goods tag_price price_elsewhere worn_range sale_draws local_trade stock_costs "
            "owner_hears supplier_ends_it counts_are_work shared_shoppers "
            "brand_turns brand_taste broken_runs line_sheets markdown_coin "
            "writes_off bad_spells keeps_up two_sellers "
            "always_follows settled_stock sound_shops sound_returns stock_is_bought reasoned_sales "
            "carry_over next_versions trades_calendar departments size_runs "
            "economy neighbours opening_hours known_dates mishaps overheads "
            "closeouts booking_discount brand_swaps thin_floor paid_cover"
        ).split():
            assert options.pop(name) is False
        assert options.pop("adviser") is None
        assert options.pop("price_level") == 1.0
        before.append(now | {"options": options})
    assert sha256(json.dumps(before, sort_keys=True).encode()).hexdigest() == SOURCES


# --- Switched on ---


@pytest.mark.parametrize("options", [RANGE, BOTH])
def test_the_store_lists_as_many_styles_as_its_manifest_says(options: WorldOptions) -> None:
    counts = set()
    for index in range(16):
        result = lived(index, options, days=1)
        (settings,) = result.manifest.scenario["stores"]
        listed = len({row.style_id for row in result.observed.catalog})
        assert settings["source"]["resolved"]["styles"] == listed
        assert (
            listed == drawn_range(SEED, world_store(SEED, index, MONDAY, 1, options).store).styles
        )
        counts.add(listed)
    assert len(counts) > 8


@pytest.mark.parametrize("options", [RANGE, FLOOR, BOTH])
def test_the_manifest_says_what_was_drawn_and_what_a_limit_moved(options: WorldOptions) -> None:
    moved = set()
    for index in (*range(32), TOO_NARROW):
        says = resolved(index, options)
        floor = (4, 6) if options.low_traffic_floor else (30, 40)
        store = business(SEED, index, floor_requests=floor)
        raised = store != business(SEED, index, traffic_floor=False)
        weekly = store.weekly_visits * preferences(SEED, store).conversion
        assert says["weekly_requests"] == weekly > 0
        if options.store_range:
            draw = drawn_range(SEED, store)
            assert says["range"] == {"factor": draw.factor, "wanted": draw.wanted}
            wanted = draw.wanted
        else:
            assert "range" not in says
            wanted = round(24 * weekly / 200)
        assert says["limits"] == {"styles": wanted != says["styles"], "traffic_floor": raised}
        assert json.loads(json.dumps(says)) == says
        moved.add(tuple(says["limits"].values()))
    # Every limit moves some of these stores and leaves others alone. Only a drawn range with
    # the usual floor has no store here that its own limits moved.
    assert {floor for _, floor in moved} == {True, False}
    assert {styles for styles, _ in moved} == ({False} if options == RANGE else {True, False})


def test_without_any_floor_the_lower_one_means_nothing() -> None:
    none, low = (replace(options, traffic_floor=False) for options in (COMMON, FLOOR))
    for index in (PLAIN, SPARSE):
        without, with_it = (world_store(SEED, index, MONDAY, 1, o) for o in (none, low))
        assert (without.store, without.variants) == (with_it.store, with_it.variants)
        assert without.opening_units == with_it.opening_units
        assert resolved(index, low)["limits"]["traffic_floor"] is False


def test_a_number_of_styles_for_every_store_is_no_limit_that_moved_one() -> None:
    says = resolved(SPARSE, replace(FLOOR, styles=5))
    assert (says["styles"], says["limits"]) == (5, {"styles": False, "traffic_floor": True})


def test_the_lower_floor_lets_quiet_stores_be_quiet_and_touches_no_other() -> None:
    usual, low = lived(PLAIN, COMMON, 14), lived(PLAIN, FLOOR, 14)
    assert (usual.observed, usual.hidden) == (low.observed, low.hidden)
    for index in (SPARSE, NARROW):
        usual, low = lived(index, COMMON, 28), lived(index, FLOOR, 28)
        assert 0 < 3 * len(low.hidden.outcomes) < len(usual.hidden.outcomes)


def test_a_range_of_its_own_leaves_who_walks_in_alone() -> None:
    usual, own = lived(PLAIN, COMMON, 14), lived(PLAIN, RANGE, 14)
    assert [row.visits for row in usual.hidden.traffic] == [
        row.visits for row in own.hidden.traffic
    ]
    assert usual.observed.catalog != own.observed.catalog


@pytest.mark.parametrize("index", [PLAIN, SPARSE, NARROW, TOO_NARROW])
def test_the_money_and_the_stock_add_up(index: int) -> None:
    result = lived(index)
    assert result.hidden.outcomes
    assert reconcile(result.observed, result.hidden) == ()
    # Six requests a week bring too few deliveries for one of them to be typed in wrong, and
    # the check of the money insists on having seen that.
    if index != TOO_NARROW:
        the_money_adds_up(result, f"store-{index}")


# --- What stays hidden ---


def test_nothing_the_store_can_see_says_how_broad_it_was_drawn() -> None:
    result = lived(PLAIN)
    says = resolved(PLAIN, BOTH)
    secrets = {says["range"]["factor"], says["weekly_requests"]}
    names = {field.name for field in fields(RangeDraw)} | {"range", "limits", *NAMES}
    columns = {column for table in EXPORTED.values() for column in table}
    values = set()
    for table in fields(ObservedLog):
        for row in getattr(result.observed, table.name):
            columns |= {column.name for column in fields(row)}
            values |= {value for value in vars(row).values() if isinstance(value, float)}
    assert len(columns) > 20
    assert not columns & names
    assert not values & secrets


# --- Refused ---


def test_a_drawn_range_and_a_given_number_of_styles_do_not_go_together(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(ValueError, match="store_range"):
        WorldOptions(styles=24, store_range=True)
    with pytest.raises(SystemExit) as stopped:
        parse([*SMALL_RUN, "--store-range", "--styles", "24"])
    assert stopped.value.code == 2
    message = capsys.readouterr().err
    assert "store_range draws a number of styles for each store" in message
    assert "Traceback" not in message


# --- Cash for the range ---


def test_cash_for_range_opens_a_store_with_enough_for_two_of_every_size() -> None:
    raised = set()
    for index in (*range(32), TOO_NARROW):
        store = business(SEED, index, floor_requests=(4, 6))
        rows = catalog(SEED, store, MONDAY, None, own_range=True)
        usual, two_of_each = opening_cash_cents(rows), 2 * sum(row.cost_cents for row in rows)
        says = resolved(index, CASH)
        assert says["opening_cash_cents"] == max(usual, two_of_each)
        assert says["opening_cash_floor_cents"] == two_of_each
        assert resolved(index, BOTH)["opening_cash_cents"] == usual
        assert "opening_cash_floor_cents" not in resolved(index, BOTH)
        raised.add(two_of_each > usual)
    # It lifts the stores that open with little and leaves the others alone.
    assert raised == {True, False}


def test_cash_for_range_changes_nothing_else_a_store_starts_with() -> None:
    for index in range(8):
        with_it, without = dict(resolved(index, CASH)), dict(resolved(index, BOTH))
        for name in ("opening_cash_cents", "opening_cash_floor_cents", "opening_pack_limit"):
            with_it.pop(name, None), without.pop(name, None)
        # The pack limit follows the cash, as the world's rule for it says.
        assert with_it == without
        assert lived(index, CASH, 1).observed.catalog == lived(index, BOTH, 1).observed.catalog


def test_a_store_without_an_owner_has_no_cash_to_raise() -> None:
    says = resolved(0, WorldOptions(buying=False, cash_for_range=True))
    assert "opening_cash_cents" not in says
    assert "opening_cash_floor_cents" not in says


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]
FLAGS = [
    (["--store-range"], RANGE, "-with-store-range"),
    (["--low-traffic-floor"], FLOOR, "-with-low-traffic-floor"),
    (["--store-range", "--low-traffic-floor"], BOTH, "-with-store-range-with-low-traffic-floor"),
    (
        ["--store-range", "--low-traffic-floor", "--cash-for-range"],
        CASH,
        "-with-store-range-with-low-traffic-floor-with-cash-for-range",
    ),
]


@pytest.mark.parametrize(("flags", "options", "name"), FLAGS)
def test_the_command_takes_each_alone_and_both_and_names_the_run(
    flags: list[str], options: WorldOptions, name: str
) -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, *flags])
    assert on.settings.options == options
    assert on.run_id == default_run_id(usual.settings) + name


@pytest.mark.parametrize("flags", [flags for flags, *_ in FLAGS])
def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path, flags: list[str]) -> None:
    # --check-repeat makes the second one in a fresh Python.
    assert main([*SMALL_RUN, *flags, "--check-repeat", "--out", str(tmp_path)]) == 0
    (run_dir,) = tmp_path.iterdir()
    report = (run_dir / "run_report.md").read_text(encoding="utf-8")
    # Only without a range of its own does a store's number of styles follow its traffic.
    assert ("styles: drawn for each store" in report) == ("--store-range" in flags)
    assert ("styles: as many as fit how busy" in report) == ("--store-range" not in flags)
