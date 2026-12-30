"""Refills an owner can only pay for in part."""

from dataclasses import replace
from datetime import date, timedelta
from itertools import product

import pytest

from jambo_ml.simulate.world.buying import Buyer, Line, Plan, buyer, plan
from jambo_ml.simulate.world.merchant import Snapshot, Terms

D = date(2026, 1, 1)
WHOLE = Buyer(1, 0, 4, 0)
PART = replace(WHOLE, partial_refills=True)
S = Snapshot("s/a", D, 0, 0, 0, 0, 100_000)
T = Terms(100, 6, 8, 7)  # packs of 6 and a minimum of 8, so the smallest order is 12
# 112 units in 28 days are 4 a day. Eight days to cover are 32 units, or 36 in whole packs.
BEST = Line(replace(S, variant_id="s/best", sold_28d=112), T)
GOOD = Line(replace(S, variant_id="s/good", sold_28d=84), T)  # wants 24
EMPTY = Line(replace(S, variant_id="s/empty"), T)  # an empty shelf, wants 12
LAUNCH = Line(replace(S, variant_id="s/new"), T, D + timedelta(days=7))  # wants 24
LATE = Line(replace(S, variant_id="s/late"), T, D)  # wants 24


def buy(*lines: Line, cash: int, policy: Buyer = PART) -> Plan:
    return plan(42, "s", D, lines, policy, cash_cents=cash, due_cents=0, reserved_cents=0)


def units(result: Plan) -> dict[str, int]:
    return {order.variant_id: order.units for order in result.orders}


def test_off_is_the_usual_and_leaves_a_refill_it_cannot_pay_in_full() -> None:
    assert Buyer(1, 0, 4, 0).partial_refills is False
    assert buyer(42, "s").partial_refills is False
    result = buy(BEST, cash=3599, policy=WHOLE)
    assert (result.orders, result.deferred, result.trimmed) == ((), ("s/best",), ())
    assert result.remaining_cents == 3599


@pytest.mark.parametrize("cash", [3600, 100_000])
def test_with_money_for_everything_the_two_answers_are_the_same(cash: int) -> None:
    assert buy(BEST, cash=cash) == buy(BEST, cash=cash, policy=WHOLE)
    assert units(buy(BEST, cash=cash)) == {"s/best": 36}


@pytest.mark.parametrize(
    ("cash", "ordered"), [(3599, 30), (3000, 30), (2999, 24), (1799, 12), (1200, 12)]
)
def test_a_trimmed_order_is_the_most_whole_packs_the_money_buys(cash: int, ordered: int) -> None:
    result = buy(BEST, cash=cash)
    assert units(result) == {"s/best": ordered}
    assert T.valid(ordered)
    assert result.remaining_cents == cash - 100 * ordered >= 0
    assert (result.trimmed, result.deferred) == (("s/best",), ())


@pytest.mark.parametrize("cash", [0, 600, 1199])
def test_less_than_the_suppliers_minimum_is_put_off_as_before(cash: int) -> None:
    # 600 cents pay for a pack of 6, and the supplier sells no fewer than 8.
    assert buy(BEST, cash=cash) == buy(BEST, cash=cash, policy=WHOLE)
    assert buy(BEST, cash=cash).deferred == ("s/best",)


def test_the_best_seller_is_served_first_and_an_empty_shelf_last() -> None:
    lines = (EMPTY, GOOD, BEST)
    result = buy(*lines, cash=5000)
    assert units(result) == {"s/best": 36, "s/good": 12}
    assert (result.trimmed, result.deferred) == (("s/good",), ("s/empty",))
    assert result == buy(*reversed(lines), cash=5000)
    assert units(buy(*lines, cash=2500)) == {"s/best": 24}


def test_an_empty_shelf_already_asks_for_the_least_a_supplier_sells() -> None:
    # So there is nothing to trim: it is bought whole or put off.
    assert units(buy(EMPTY, cash=1200)) == {"s/empty": 12}
    short = buy(EMPTY, cash=1199)
    assert (short.orders, short.deferred, short.trimmed) == ((), ("s/empty",), ())


@pytest.mark.parametrize("flexible", [False, True])
@pytest.mark.parametrize("cash", [0, 1199, 1200, 2399, 2400, 3000, 4799, 4800])
def test_first_buys_are_left_alone(cash: int, flexible: bool) -> None:
    whole, part = (replace(policy, flexible_launch=flexible) for policy in (WHOLE, PART))
    result = buy(LAUNCH, LATE, cash=cash, policy=part)
    assert result == buy(LAUNCH, LATE, cash=cash, policy=whole)
    assert result.trimmed == ()


def test_unfunded_has_what_was_trimmed_after_the_rest() -> None:
    capped = Line(replace(S, variant_id="s/capped", budget_cents=0), T)
    result = buy(BEST, GOOD, capped, cash=3000)
    assert (result.deferred, result.capped_refills, result.trimmed) == (
        ("s/good",),
        ("s/capped",),
        ("s/best",),
    )
    assert result.unfunded == ("s/good", "s/capped", "s/best")


def test_the_money_always_covers_it_and_nothing_is_in_two_lists() -> None:
    lines = (BEST, GOOD, EMPTY, LAUNCH, LATE)
    trimmed = 0
    for cash, flexible in product(range(0, 14_000, 150), (False, True)):
        result = buy(*lines, cash=cash, policy=replace(PART, flexible_launch=flexible))
        spent = sum(order.units * order.terms.unit_cents for order in result.orders)
        assert result.remaining_cents == cash - spent >= 0
        assert all(order.terms.valid(order.units) for order in result.orders)
        assert not set(result.deferred) & set(result.trimmed)
        assert set(result.trimmed) <= units(result).keys()
        trimmed += len(result.trimmed)
    assert trimmed > 10


@pytest.mark.parametrize("wrong", [1, 0, None, "yes"])
def test_the_switch_is_yes_or_no(wrong: object) -> None:
    with pytest.raises(ValueError, match="invalid buyer policy"):
        replace(WHOLE, partial_refills=wrong)
