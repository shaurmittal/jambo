"""An owner's pay goes by what the shop's own books leave (docs/world/PAY-BY-BOOKS.md)."""

from dataclasses import replace

import pytest

from jambo_ml.simulate.world.owner_pay import PAY_DOLLARS, OwnerPay, lives_on_cents, owner_pay
from jambo_ml.simulate.world.pay_by_books import PayPlan, pay_by_books

DAYS = 91
MONTH = 365 / 12
RULE = OwnerPay("steady", 300_000, 5, ((1, 20),), 4.0, 1.0, True)
PLAN = PayPlan(lives_on_cents=500_000, planned_cents=300_000.0)


def pay(days: int, left: int, rule: OwnerPay = RULE, plan: PayPlan = PLAN) -> int:
    return pay_by_books(plan, rule, days, left).pay_cents


def test_on_the_first_day_it_is_the_plan() -> None:
    assert pay(0, 0) == RULE.pay_cents


def test_after_a_quarter_it_is_what_the_books_left() -> None:
    a_month = 120_000
    assert pay(DAYS, round(a_month * DAYS / MONTH)) == pytest.approx(a_month, abs=1000)


def test_in_between_the_days_to_come_are_as_planned() -> None:
    # Nothing was left in a third of the quarter.
    assert pay(30, 0) == pytest.approx(300_000 * 61 / 91, abs=1000)


def test_a_shop_that_leaves_nothing_pays_nothing() -> None:
    assert pay(DAYS, 0) == 0 and pay(DAYS, -5_000_000) == 0


def test_a_shop_that_leaves_more_pays_what_the_owner_lives_on_and_no_more() -> None:
    assert pay(DAYS, 10**9) == 500_000
    assert pay(DAYS, 10**9, plan=replace(PLAN, lives_on_cents=0)) == 0


def test_it_is_in_whole_tens_and_changes_nothing_else() -> None:
    for left in range(0, 3_000_000, 77_777):
        found = pay_by_books(PLAN, RULE, DAYS, left)
        assert found.pay_cents % 1000 == 0
        assert replace(found, pay_cents=RULE.pay_cents) == RULE


def test_who_takes_it_as_it_comes_looks_at_no_books() -> None:
    careless = replace(RULE, kind="as it comes")
    assert pay_by_books(PLAN, careless, DAYS, 0) is careless


def test_what_an_owner_lives_on_is_what_their_pay_was_drawn_from() -> None:
    nothing = 0
    for n in range(200):
        lives_on = lives_on_cents(3, f"store-{n}")
        assert owner_pay(3, f"store-{n}", 10**9).pay_cents == int(lives_on / 1000) * 1000
        nothing += lives_on == 0
        assert lives_on == 0 or 100 * PAY_DOLLARS[0] <= lives_on <= 100 * PAY_DOLLARS[1]
    assert 8 <= nothing <= 35


@pytest.mark.parametrize("days", [-1, 92])
def test_impossible_books_are_refused(days: int) -> None:
    with pytest.raises(ValueError):
        pay(days, 0)
    with pytest.raises(ValueError):
        PayPlan(lives_on_cents=-1, planned_cents=0.0)
    with pytest.raises(ValueError):
        PayPlan(lives_on_cents=1, planned_cents=float("nan"))
