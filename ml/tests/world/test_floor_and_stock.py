"""Staff who have no time, and stock that costs money: the two rules on their own."""

from collections import Counter
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.floor_staff import FloorStaff, floor_rule, sellers_on, share_helped
from jambo_ml.simulate.world.stock_costs import (
    BackRoom,
    chance_not_found,
    stock_bills,
    stock_rule,
)

DAY = date(2026, 3, 7)
ASKS = [(f"r{n}", 12) for n in range(60)] + [(f"q{n}", 10) for n in range(2)]


def test_a_quiet_hour_is_always_served_and_a_full_one_is_not() -> None:
    rule = floor_rule(42, "store-1", asks_an_hour=6)
    gone = FloorStaff(42, "store-1", rule).who_walks_out(DAY, ASKS, 1.0)
    assert gone and all(name.startswith("r") for name in gone)


@pytest.mark.parametrize("load", [1.5, 3, 10])
def test_more_shoppers_are_a_smaller_share_but_never_fewer_helped(load: float) -> None:
    rule = floor_rule(42, "store-1", asks_an_hour=6)
    room = rule.one_seller * 2
    helped = [asks * share_helped(rule, asks, 2) for asks in (round(room), round(room * load))]
    assert helped[0] <= helped[1] < room * load


def test_fewer_hours_never_help_more_people() -> None:
    staff = FloorStaff(42, "store-1", floor_rule(42, "store-1", asks_an_hour=20))
    assert staff.who_walks_out(DAY, ASKS, 1.0) < staff.who_walks_out(DAY, ASKS, 0.3)


def test_people_are_ill_or_gone_on_some_days_and_the_owner_is_always_there() -> None:
    rule = floor_rule(7, "store-3", asks_an_hour=30)
    days = [DAY + timedelta(days=n) for n in range(365)]
    there = [sellers_on(7, "store-3", rule, day, 1.0) for day in days]
    assert rule.sellers > 1 and max(there) == rule.sellers and min(there) < rule.sellers
    assert min(sellers_on(7, "store-3", rule, day, 0.0) for day in days) == rule.owner_alone


def test_stock_is_billed_once_a_month_and_more_of_it_costs_more() -> None:
    rule = stock_rule(42, "store-1", 1000)
    given = {"shipments": 3, "came_in": 50}
    assert stock_bills(rule, DAY, units=1000, at_cost=50_000_00, **given) == []
    first = DAY.replace(day=1)
    usual = dict(stock_bills(rule, first, units=1000, at_cost=50_000_00, **given))
    triple = dict(stock_bills(rule, first, units=3000, at_cost=150_000_00, **given))
    assert "premises/outside" not in usual and triple["premises/outside"] > 0
    assert triple["premises/keeping"] == pytest.approx(3 * usual["premises/keeping"], abs=3)


def test_a_fuller_room_hides_more_and_nothing_hides_in_an_empty_one() -> None:
    rule = stock_rule(42, "store-1", 1000)
    assert chance_not_found(rule, 0) == 0
    asks = [f"r{n}" for n in range(3000)]
    room = BackRoom(42, "store-1", rule)
    few, many = room.not_found(500, asks), room.not_found(4000, asks)
    assert few < many
    assert Counter(name in many for name in asks)[True] / 3000 == pytest.approx(
        chance_not_found(rule, 4000), abs=0.03
    )
