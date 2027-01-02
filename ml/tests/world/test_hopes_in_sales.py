"""A new owner signs for the sales they hope for (docs/world/HOPES-IN-SALES.md)."""

from dataclasses import replace
from random import Random

from jambo_ml.simulate.world.costs_of_sales import SELLS
from jambo_ml.simulate.world.fixed_costs import FixedCosts
from jambo_ml.simulate.world.hopes_in_sales import signed_for_sales
from jambo_ml.simulate.world.settled_stock import REALLY_SELLS, SOLD_OF_ASKED

COSTS = FixedCosts(
    rent_cents=500_000,
    rent_day=1,
    wages_cents=200_000,
    pay_every=14,
    payday_phase=0,
    set_aside=0.5,
    months_in_bank=1.0,
    own_money_months=0.0,
    patience_days=60,
)


def test_the_rent_and_the_wages_go_by_sales_and_nothing_else_moves() -> None:
    now = signed_for_sales(COSTS)
    assert abs(now.rent_cents - 500_000 * SELLS * REALLY_SELLS) <= 500
    assert now.rent_cents % 1000 == 0
    assert now.wages_cents == round(200_000 * REALLY_SELLS)
    assert replace(now, rent_cents=500_000, wages_cents=200_000) == COSTS


def test_no_rent_and_no_staff_stay_none() -> None:
    now = signed_for_sales(replace(COSTS, rent_cents=0, wages_cents=0))
    assert (now.rent_cents, now.wages_cents) == (0, 0)


def test_the_two_ways_of_counting_agree() -> None:
    """Dollars (rent) and pairs (plan) are about the same share of what is asked for."""
    assert abs(SELLS * REALLY_SELLS - SOLD_OF_ASKED) < 0.06


def test_a_dearer_lease_stays_dearer() -> None:
    dice = Random(1)
    rents = sorted(dice.randrange(100_000, 2_000_000, 1000) for _ in range(50))
    now = [signed_for_sales(replace(COSTS, rent_cents=rent)).rent_cents for rent in rents]
    assert now == sorted(now)
