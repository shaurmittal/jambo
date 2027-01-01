"""Stock that costs money: the rule on its own."""

from collections import Counter
from datetime import date

import pytest

from jambo_ml.simulate.world.stock_costs import (
    BackRoom,
    chance_not_found,
    stock_bills,
    stock_rule,
)

DAY = date(2026, 3, 7)
ASKS = [(f"r{n}", 12) for n in range(60)] + [(f"q{n}", 10) for n in range(2)]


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
