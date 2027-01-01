"""An old shoe is less range and keeps nobody from the new ones, in a run (world/worn_range.py)."""

from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache
from statistics import mean

import pytest

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.choice import prepare_kinds

MONDAY = date(2026, 1, 5)
TWO_YEARS = 728


@lru_cache(maxsize=8)
def shop(worn: bool, index: int = 3, days: int = TWO_YEARS) -> StoreScenario:
    return world_store(42, index, MONDAY, days, replace(REBUILT, worn_range=worn))


def asks(scenario: StoreScenario, day: date) -> float:
    """The chance that a visitor asks for anything that day, over all sizes and kinds."""
    offers = scenario.demand._offers(day, {})
    weights = scenario.demand.store.size_weights
    return mean(
        sum(w * menu.conversion for w, menu in zip(weights, kind.menus, strict=True)) / sum(weights)
        for kind in offers.offers.values()
    )


@pytest.mark.parametrize("missing", ["goods", "core_styles", "demand_habits"])
def test_it_needs_shoes_that_age_and_the_pull_of_the_range(missing: str) -> None:
    given = {"goods": True, "demand_habits": True, "core_styles": True, "worn_range": True}
    given[missing] = False
    with pytest.raises(ValueError, match="worn_range"):
        WorldOptions(**given)


def test_the_first_day_is_what_every_later_range_is_held_against() -> None:
    demand = shop(True).demand
    assert demand.opening == demand.range_on(MONDAY)
    # Some shoes of the first day are not new any more, so there is less to want than without.
    assert sum(demand.opening) < sum(shop(False).demand.opening)
    assert demand.range_on(MONDAY + timedelta(days=700)) != demand.opening


def test_the_menu_of_a_day_hears_what_is_left_of_each_shoe(monkeypatch: pytest.MonkeyPatch) -> None:
    heard = []

    def menu(*args: object, **given: object) -> object:
        heard.append(given.get("left"))
        return prepare_kinds(*args, **given)

    monkeypatch.setattr(assembly, "prepare_kinds", menu)
    day = MONDAY + timedelta(days=700)
    demand = shop(True).demand
    demand._prepare(day, {})
    left, by_age = heard.pop(), demand.goods.left(day)
    assert left and all(0 < part < 1 for part in left.values())
    # A shoe that its supplier stopped is worn too, and an item has the larger of its losses.
    assert all(left[item] <= part for item, part in by_age.items())
    assert any(part < by_age.get(item, 1.0) for item, part in left.items())
    shop(False).demand._prepare(day, {})
    assert heard.pop() is None


def test_age_counts_without_last_years_models_too() -> None:
    options = replace(
        REBUILT, worn_range=True, carry_over=False, next_versions=False, keeps_up=False
    )
    demand = world_store(42, 3, MONDAY, 400, options).demand
    day = MONDAY + timedelta(days=399)
    by_age = demand.goods.left(day)
    assert by_age and demand.goods.last_years is None
    assert all(demand._left(day)[item] <= part for item, part in by_age.items())


@pytest.mark.parametrize("index", [1, 3, 5])
def test_fewer_are_lost_in_the_second_year(index: int) -> None:
    def second_to_first(worn: bool) -> float:
        days = [MONDAY + timedelta(days=28 * n + 3) for n in range(26)]
        found = [asks(shop(worn, index), day) for day in days]
        return sum(found[13:]) / sum(found[:13])

    assert second_to_first(False) < second_to_first(True)


def test_the_same_people_come_in_and_the_street_is_what_it_was() -> None:
    day = next(d for d in (MONDAY + timedelta(days=n) for n in range(400, 410)) if d.weekday() == 5)
    with_it, without = (shop(worn).demand for worn in (True, False))
    (today,) = [d for d in business_days(shop(True).store, MONDAY, 420) if d.day == day]
    assert with_it.requests_for(today, {}).visits == without.requests_for(today, {}).visits


def test_a_shorter_run_is_the_start_of_a_longer_one() -> None:
    short, longer = shop(True, 5, 90).demand, shop(True, 5, 400).demand
    assert short.opening == longer.opening
    for n in (0, 30, 89):
        day = MONDAY + timedelta(days=n)
        assert short._offers(day, {}) == longer._offers(day, {})


def test_a_run_with_it_adds_up() -> None:
    scenario = shop(True, 1, 60)
    ((observed, hidden),) = run_stores(run_id="worn", scenarios=[scenario])
    assert observed.sales
    assert not reconcile(observed, hidden)
