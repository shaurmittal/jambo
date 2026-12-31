"""A deeper opening stock that the shop paid for, with stock_is_bought.

Without it stock_multiplier hands a shop its extra stock for nothing, which is what the reality
audit found (Agent 3, "stock is free"). With it two runs of one shop begin with the same wealth.
"""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING

SEED = 42
MONDAY = date(2026, 1, 5)
SHOPS = (0, 4, 7)


def cash_and_stock(index: int, options: WorldOptions) -> tuple[int, int]:
    """The opening cash, and the opening stock at what it cost."""
    scenario = world_store(SEED, index, MONDAY, 30, options)
    cost = {v.variant_id: v.cost_cents for v in scenario.variants}
    stock = sum(units * cost[name] for name, units in scenario.opening_units.items())
    return scenario.back_office.opening_cash, stock


def test_it_is_off_by_default() -> None:
    assert WorldOptions().stock_is_bought is False
    assert EVERYTHING.stock_is_bought is False
    scenario = world_store(SEED, 0, MONDAY, 30, EVERYTHING)
    assert "stock_is_bought_cents" not in scenario.source["resolved"]


@pytest.mark.parametrize("index", SHOPS)
def test_without_it_more_stock_is_a_gift(index: int) -> None:
    usual, tripled = (
        cash_and_stock(index, replace(EVERYTHING, stock_multiplier=x)) for x in (1.0, 3.0)
    )
    assert tripled[0] == usual[0]
    assert tripled[1] > 2 * usual[1]


@pytest.mark.parametrize("index", SHOPS)
@pytest.mark.parametrize("times", [0.3, 1.0, 3.0])
def test_with_it_every_depth_begins_with_the_same_wealth(index: int, times: float) -> None:
    usual = cash_and_stock(index, EVERYTHING)
    bought = replace(EVERYTHING, stock_multiplier=times, stock_is_bought=True)
    cash, stock = cash_and_stock(index, bought)
    assert cash + stock == sum(usual)
    resolved = world_store(SEED, index, MONDAY, 30, bought).source["resolved"]
    assert resolved["stock_is_bought_cents"] == stock - usual[1] == usual[0] - cash
