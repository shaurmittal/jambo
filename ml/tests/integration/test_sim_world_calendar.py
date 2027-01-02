"""Every store with a calendar of its own (store_calendar), and what a wider range brings.

The calendar (world/calendar.py) has seasons, holidays that close a store, a week and good and bad
months. The shoppers and the runtime have to follow the same one. The pull of the range is a
demand habit (range_pull) and needs what the store opened with.
"""

import json
from collections.abc import Mapping
from dataclasses import asdict, replace
from datetime import date, timedelta
from functools import cache

import pytest

from jambo_ml.simulate.assembly import WorldDemand, WorldOptions, world_store
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import run_batch
from jambo_ml.simulate.generate import default_run_id, parse
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.calendar import holidays, store_calendar
from jambo_ml.simulate.world.season_view import season_view

SEED = 42
MONDAY = date(2026, 1, 5)
STORES = range(24)

OFF = WorldOptions()
ON = WorldOptions(store_calendar=True)
RULES = WorldOptions(store_traffic_rules=True)
ALL = WorldOptions(
    price_replay=True,
    store_product_rules=True,
    store_operation_rules=True,
    store_traffic_rules=True,
    cartons=True,
    supplier_bills=True,
    store_range=True,
    low_traffic_floor=True,
    cash_for_range=True,
    flexible_launch=True,
    partial_refills=True,
    sold_is_established=True,
    flat_weekends_27=True,
    collections=True,
    catalog_habits=True,
    demand_habits=True,
    drawn_spells=True,
    owner_habits=True,
    supplier_habits=True,
    store_calendar=True,
    season_view=True,
)
SEEING = replace(ON, season_view=True)


@cache
def scenario(index: int, options: WorldOptions = ON, days: int = 365) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


def shoppers(index: int, options: WorldOptions = ON) -> WorldDemand:
    demand = scenario(index, options).demand
    assert isinstance(demand, WorldDemand)
    return demand


def resolved(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return scenario(index, options).source["resolved"]


def test_it_is_off_unless_asked_for_and_then_says_nothing() -> None:
    assert OFF.store_calendar is False
    assert "store_calendar" not in resolved(0, OFF)


def test_without_special_days_there_is_no_calendar() -> None:
    options = replace(ON, conditions=False)
    without = replace(OFF, conditions=False)
    assert "store_calendar" not in resolved(0, options)
    assert scenario(0, options).closed_days == scenario(0, without).closed_days


def test_the_manifest_says_what_the_store_drew() -> None:
    for index in STORES:
        says = resolved(index)["store_calendar"]
        assert json.loads(json.dumps(says)) == says
        drawn = asdict(store_calendar(SEED, scenario(index).store))
        # Without place_year there are no months, and the manifest is what it was before them.
        assert drawn.pop("months") is None and drawn.pop("usual_months") is None
        assert says == drawn | {"week": list(drawn["week"]), "closed_on": list(drawn["closed_on"])}


def test_a_store_whose_days_are_all_alike_gets_a_calendar_that_knows_it() -> None:
    options = replace(RULES, store_calendar=True)
    differ = 0
    for index in STORES:
        store = scenario(index, options).store
        weekly = resolved(index, options)["traffic_rules"]["weekly"]
        seen = store if weekly else replace(store, weekend_weight=1.0)
        week = resolved(index, options)["store_calendar"]["week"]
        assert week == list(store_calendar(SEED, seen).week)
        differ += week != list(store_calendar(SEED, store).week)
    assert differ > 0  # in some stores it matters


def test_nobody_comes_on_a_day_the_calendar_keeps_the_store_shut() -> None:
    by_holiday, by_weekday = 0, 0
    for index in STORES:
        made = scenario(index)
        calendar = store_calendar(SEED, made.store)
        for day in business_days(made.store, MONDAY, 365):
            if not calendar.closes(made.store.currency, day.day):
                continue
            assert day.day in made.closed_days
            assert made.demand.requests_for(day, {}).visits == 0
            holiday = day.day in holidays(made.store.currency, day.day.year)
            by_holiday += holiday
            by_weekday += not holiday
    assert by_holiday > 20
    assert by_weekday > 50


def test_a_store_that_feels_christmas_is_busier_before_it() -> None:
    """The same days with and without the calendar, added up over the stores that feel it."""
    days = [date(2026, 12, 15) + timedelta(days=n) for n in range(8)]
    with_it, without = 0, 0
    for index in STORES:
        if resolved(index)["store_calendar"]["christmas"] < 1.5:
            continue
        for day in business_days(scenario(index).store, days[0], len(days)):
            with_it += shoppers(index).requests_for(day, {}).visits
            without += shoppers(index, OFF).requests_for(day, {}).visits
    assert with_it > 1.3 * without > 0


def test_a_wider_range_brings_requests_only_through_the_habit() -> None:
    """The visitors stay the same, and so does the first day, which has the opening range."""
    options = replace(OFF, demand_habits=True, collections=True)
    more = 0
    for index in range(8):
        pulled = shoppers(index, options)
        assert pulled.habits.range_pull > 0
        assert pulled.opening is not None
        alone = replace(pulled, opening=None)
        first, *_, last = business_days(pulled.store, MONDAY, 330)
        assert pulled.requests_for(first, {}) == alone.requests_for(first, {})
        for day in business_days(pulled.store, last.day, 14):
            with_it, without = pulled.requests_for(day, {}), alone.requests_for(day, {})
            assert with_it.visits == without.visits
            more += len(with_it.requests) - len(without.requests)
    assert more > 0
    assert shoppers(0, OFF).opening is None


# --- Owners who see a season coming ---


def test_without_a_calendar_nobody_sees_a_season_coming() -> None:
    assert OFF.season_view is False
    assert "season_view" not in resolved(0)
    for index in STORES:
        made = scenario(index, replace(OFF, season_view=True))
        assert made.back_office.policy == scenario(index, OFF).back_office.policy
        assert made.source["resolved"]["season_view"] is None


def test_the_owner_goes_by_the_view_that_was_drawn_and_the_manifest_has_it() -> None:
    seen = 0
    for index in STORES:
        made = scenario(index, SEEING)
        view = season_view(SEED, made.store, store_calendar(SEED, made.store))
        # A run starts with a fresh owner, who has to have it too.
        assert made.back_office.policy.seasons == view
        assert replace(made.back_office).policy.seasons == view
        says = resolved(index, SEEING)["season_view"]
        if view is None:
            assert says is None
            continue
        seen += 1
        assert says["sight"] == view.sight
        assert says["christmas"] == view.believed.christmas
        assert says["christmas_days"] == view.believed.christmas_days
        assert json.loads(json.dumps(says)) == says
    assert 10 < seen < len(STORES)


def test_the_view_changes_orders_and_never_who_comes_or_what_they_want() -> None:
    differ = 0
    for index in range(8):
        runs = [
            run_batch(
                run_id="run-1",
                seed=SEED,
                scenarios=[world_store(SEED, index, date(2026, 11, 2), 50, options)],
                code_revision="test",
            )
            for options in (ON, SEEING)
        ]
        visits = [[row.visits for row in run.hidden.traffic] for run in runs]
        assert visits[0] == visits[1]
        orders = [
            [(row.order_id, row.units) for row in run.observed.purchase_orders] for run in runs
        ]
        if resolved(index, SEEING)["season_view"] is None:
            assert orders[0] == orders[1]
        else:
            differ += orders[0] != orders[1]
        assert reconcile(runs[1].observed, runs[1].hidden) == ()
    assert differ >= 3


def test_a_simple_rule_follows_no_season_and_the_manifest_does_not_say_it_does() -> None:
    simple = replace(SEEING, buying_rule="last_month")
    assert all(resolved(index, simple)["season_view"] is None for index in STORES)


def test_a_simple_rule_with_first_buys_by_sales_follows_the_season_and_says_so() -> None:
    """A first buy by sales asks the owner's view of the seasons, also under a simple rule."""
    simple = replace(SEEING, buying_rule="last_month", first_buys_by_sales=True)
    for index in STORES:
        expected = resolved(index, replace(SEEING, first_buys_by_sales=True))["season_view"]
        assert resolved(index, simple)["season_view"] == expected
    assert any(resolved(index, simple)["season_view"] is not None for index in STORES)


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_every_store_reconciles(options: WorldOptions) -> None:
    for index in range(6):
        made = [scenario(index, options, 200)]
        result = run_batch(run_id="run-1", seed=SEED, scenarios=made, code_revision="test")
        assert reconcile(result.observed, result.hidden) == ()
        observed = repr(result.observed)
        for word in ("christmas", "calendar", "boxing", "swing", "drift", "sight"):
            assert word not in observed


def test_it_has_a_flag_and_a_place_in_the_name() -> None:
    words = ["--seed", "42", "--stores", "1", "--days", "7", "--first-day", "2026-01-05"]
    settings = parse([*words, "--store-calendar"]).settings
    assert settings.options == ON
    assert default_run_id(settings).endswith("with-store-calendar")
