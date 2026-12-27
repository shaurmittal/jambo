"""The five settings that make a generated shop hang together, each with its own switch.

A quiet shop carries a small range, its opening stock roughly knows what sells, its owner allows
for late deliveries, a trend can be turned off, and a small shop is not made to buy big packs.
The rules are the world's (ml/docs/world/HANDOFF.md). Here we check that the runtime asks for
them, that each can be switched off alone, and that the manifest says what a store really got.
"""

import json
from collections import Counter
from dataclasses import fields, replace
from datetime import date, timedelta
from functools import cache

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import Request, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.lifecycle import market

SEED = 42
MONDAY = date(2026, 1, 5)
QUARTER = 90
DAY = timedelta(days=1)
QUIET, BUSY = 14, 7  # with seed 42: 515 and 1,907 visits a week, and very few of 14's ask
SWITCHES = ("informed_opening", "wait_floor", "trends", "split_packs")

NORMAL = WorldOptions()


def store(index: int, options: WorldOptions = NORMAL, days: int = 1) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


@cache
def quarter_of(index: int, options: WorldOptions = NORMAL) -> RunResult:
    scenario = store(index, options, QUARTER)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def resolved(scenario: StoreScenario) -> dict[str, object]:
    return scenario.source["resolved"]


def styles_of(scenario: StoreScenario) -> set[str]:
    return {row.style_id for row in scenario.variants}


def without(name: str) -> WorldOptions:
    return replace(NORMAL, **{name: False})


# --- 1. The range follows the traffic ---


def test_a_quiet_store_carries_fewer_styles_than_a_busy_one() -> None:
    quiet, busy = styles_of(store(QUIET)), styles_of(store(BUSY))
    assert 1 < len(quiet) < len(busy)


def test_an_explicit_number_of_styles_is_the_same_in_every_store() -> None:
    ten = WorldOptions(styles=10)
    assert len(styles_of(store(QUIET, ten))) == len(styles_of(store(BUSY, ten))) == 10


# --- 2. The opening stock roughly knows what sells ---


def units_by_size(scenario: StoreScenario) -> Counter[int]:
    units: Counter[int] = Counter()
    for row in scenario.variants:
        units[row.size_index] += scenario.opening_units[row.variant_id]
    return units


def test_an_informed_opening_moves_stock_between_styles_and_adds_none() -> None:
    informed, blind = store(0), store(0, without("informed_opening"))
    assert informed.opening_units.keys() == blind.opening_units.keys()
    assert informed.opening_units != blind.opening_units
    assert units_by_size(informed) == units_by_size(blind)


def test_an_informed_opening_puts_more_where_shoppers_ask() -> None:
    def units_under_the_requests(scenario: StoreScenario) -> int:
        # One day of a busy store. Which shoppers come does not depend on the stock.
        (day,) = business_days(scenario.store, MONDAY, 1)
        requests = scenario.demand.requests_for(day, {}).requests
        assert len(requests) > 50
        return sum(scenario.opening_units[request.first_choice] for request in requests)

    blind = store(BUSY, without("informed_opening"))
    assert units_under_the_requests(store(BUSY)) > units_under_the_requests(blind)


def test_with_an_explicit_number_of_styles_the_opening_stock_is_never_informed() -> None:
    # The world's own rule. It keeps the first styles of a larger range equal to a smaller one.
    four = WorldOptions(styles=4)
    on, off = store(0, four), store(0, replace(four, informed_opening=False))
    assert on.opening_units == off.opening_units
    assert resolved(on)["informed_opening"] is resolved(off)["informed_opening"] is False


# --- 3. The owner allows for a late delivery, also after a punctual one ---


def test_the_wait_floor_only_matters_once_a_box_has_come_and_then_changes_the_orders() -> None:
    floor, bare = (
        quarter_of(BUSY, options).observed for options in (NORMAL, without("wait_floor"))
    )
    # Until a first box is there, both owners allow 1.3 times the promise.
    first_box = min(row.day for row in floor.receipts)

    def orders(observed: ObservedLog, before: date = date.max) -> list[tuple[str, int]]:
        return [(o.order_id, o.units) for o in observed.purchase_orders if o.day < before]

    assert orders(floor, first_box) == orders(bare, first_box) != []
    assert orders(floor) != orders(bare)


@pytest.mark.parametrize("floor", [True, False])
def test_a_new_run_keeps_the_choice_of_wait_floor(floor: bool) -> None:
    office = store(0, WorldOptions(wait_floor=floor)).back_office
    assert office.policy.allowance_floor is floor
    assert office.fresh().policy == office.fresh().fresh().policy == office.policy


# --- 4. Trends can be turned off ---


def test_without_trends_only_the_days_of_a_trend_change() -> None:
    trendy, calm = store(BUSY), store(BUSY, without("trends"))

    def requests(scenario: StoreScenario, day: date) -> tuple[Request, ...]:
        (business_day,) = business_days(scenario.store, day, 1)
        return scenario.demand.requests_for(business_day, {}).requests

    same = Counter()
    for offset in range(0, 26 * 14, 14):  # one day in each fortnight of a year
        day = MONDAY + offset * DAY
        shocked = market(SEED, trendy.store.timezone, day).trend_factor != 1
        same[shocked, requests(trendy, day) == requests(calm, day)] += 1
    assert same[False, True] > 5 and same[False, False] == 0
    assert same[True, False] > 5


# --- 5. A small shop is not made to buy big packs ---


def test_split_packs_make_the_packs_of_a_small_shop_smaller_and_change_no_promise() -> None:
    split, whole = (
        resolved(store(QUIET, options))["supplier_terms"]
        for options in (NORMAL, without("split_packs"))
    )
    assert split.keys() == whole.keys()
    assert any(split[name]["pack"] < whole[name]["pack"] for name in whole)
    for name in whole:
        assert whole[name]["pack"] in (1, 6, 12)
        assert whole[name]["pack"] % split[name]["pack"] == 0
        assert split[name]["lead_days"] == whole[name]["lead_days"]


def test_the_pack_limit_and_the_cash_come_from_the_stock_before_the_multiplier() -> None:
    usual = resolved(store(QUIET))
    assert usual["opening_pack_limit"] >= 1
    assert resolved(store(QUIET, WorldOptions(stock_multiplier=0))) == usual
    assert resolved(store(QUIET, WorldOptions(stock_multiplier=50))) == usual


def test_without_split_packs_there_is_no_limit_and_the_same_cash() -> None:
    usual, whole = resolved(store(QUIET)), resolved(store(QUIET, without("split_packs")))
    assert whole["opening_pack_limit"] is None
    assert whole["opening_cash_cents"] == usual["opening_cash_cents"]


@pytest.mark.parametrize("index", [QUIET, BUSY])
def test_the_orders_of_a_run_follow_the_terms_in_its_manifest(index: int) -> None:
    result = quarter_of(index)
    (settings,) = result.manifest.scenario["stores"]
    terms = settings["source"]["resolved"]["supplier_terms"]
    assert result.observed.purchase_orders
    for order in result.observed.purchase_orders:
        agreed = terms[order.supplier_id]
        assert (order.promised_day - order.day).days == agreed["lead_days"]
        assert order.units % agreed["pack"] == 0
        assert order.units >= agreed["minimum"]


# --- What the manifest says ---


def test_the_manifest_has_the_settings_a_store_really_got() -> None:
    scenario = store(QUIET)
    settings = resolved(scenario)
    assert set(settings) == {
        "styles",
        "informed_opening",
        "trends",
        "price_replay",
        "wait_floor",
        "opening_cash_cents",
        "opening_pack_limit",
        "supplier_terms",
    }
    assert scenario.source["options"]["styles"] is None
    assert settings["styles"] == len(styles_of(scenario))
    assert (settings["informed_opening"], settings["trends"], settings["wait_floor"]) == (True,) * 3
    assert settings["opening_cash_cents"] == scenario.back_office.book.cash_cents > 0
    assert set(settings["supplier_terms"]) == {row.supplier_id for row in scenario.variants}
    assert json.loads(json.dumps(settings)) == settings


@pytest.mark.parametrize("name", ["informed_opening", "wait_floor", "trends"])
def test_the_manifest_says_which_of_them_is_off(name: str) -> None:
    normal, off = resolved(store(0)), resolved(store(0, without(name)))
    assert (normal[name], off[name]) == (True, False)


def test_a_store_without_an_owner_has_no_owners_settings_in_the_manifest() -> None:
    settings = resolved(store(0, WorldOptions(buying=False)))
    assert set(settings) == {"styles", "informed_opening", "trends", "price_replay"}


def test_none_of_these_settings_is_a_column_of_an_observed_table_or_of_an_export() -> None:
    named = {"resolved", *SWITCHES, *resolved(store(0))}
    columns = {
        column.name
        for table in fields(ObservedLog)
        for row in getattr(quarter_of(QUIET).observed, table.name)[:1]
        for column in fields(row)
    }
    assert len(columns) > 20
    assert not named & (columns | {column for table in EXPORTED.values() for column in table})


# --- Everything still adds up ---


@pytest.mark.parametrize("name", [None, *SWITCHES])
def test_the_stock_adds_up_with_all_of_them_on_and_with_each_one_off(name: str | None) -> None:
    result = quarter_of(QUIET, NORMAL if name is None else without(name))
    assert reconcile(result.observed, result.hidden) == ()


def test_store_6_counts_something_while_a_sale_of_it_is_still_to_be_keyed_in() -> None:
    """The check of the world's handoff: seed 42, store 6, 90 days from 2026-01-05."""
    result = quarter_of(6)
    assert reconcile(result.observed, result.hidden) == ()
    before_an_entry = [
        count
        for count in result.observed.adjustments
        for sale in result.observed.sales
        if sale.variant_id == count.variant_id and sale.at < count.at < sale.available_at
    ]
    assert before_an_entry
