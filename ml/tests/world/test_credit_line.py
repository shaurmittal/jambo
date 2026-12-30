"""A card or a credit line, for a month or two (docs/world/CREDIT-LINE.md)."""

from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.credit_line import (
    COUNTS_ON,
    KEEPS_WEEKS,
    LIMIT_MONTHS,
    MOST_DAYS,
    NO_DEBT,
    YEARLY_INTEREST,
    CreditLine,
    Debt,
    after,
    credit_line,
    free_cents,
    interest_cents,
    orders_with_cents,
    pays_back_cents,
    takes_cents,
)

TODAY = date(2026, 3, 12)
A_DAY = timedelta(days=1)
RULE = CreditLine(
    limit_cents=10_000,
    counts_on=0.5,
    most_days=40,
    yearly_interest=0.24,
    keeps_weeks=1.5,
    billing_day=12,
)
A_MONTH = 1_000_000.0


def lines(new: bool, stores: int = 2_000) -> list[CreditLine | None]:
    return [credit_line(42, f"store-{n}", A_MONTH, is_new=new) for n in range(stores)]


def test_most_shops_have_one_and_a_new_shop_less_often_and_a_smaller_one() -> None:
    known, new = lines(False), lines(True)
    assert mean(line is not None for line in known) == pytest.approx(0.7, abs=0.03)
    assert mean(line is not None for line in new) == pytest.approx(0.5, abs=0.04)
    # Who has one as a new shop has one as a known shop, with twice the limit.
    for old, young in zip(known, new, strict=True):
        if young is not None:
            assert old is not None
            assert young.limit_cents == pytest.approx(old.limit_cents / 2, abs=1)
            assert replace(young, limit_cents=0) == replace(old, limit_cents=0)


def test_each_number_is_in_its_range_and_reaches_both_ends_of_it() -> None:
    there = [line for line in lines(False) if line is not None]
    for low, high, drawn in (
        (*(A_MONTH * months for months in LIMIT_MONTHS), [x.limit_cents for x in there]),
        (*COUNTS_ON, [x.counts_on for x in there if x.counts_on]),
        (*MOST_DAYS, [x.most_days for x in there]),
        (*YEARLY_INTEREST, [x.yearly_interest for x in there]),
        (*KEEPS_WEEKS, [x.keeps_weeks for x in there]),
        (1, 28, [x.billing_day for x in there]),
    ):
        near = (high - low) * 0.02
        assert low <= min(drawn) <= low + near and high - near <= max(drawn) <= high
    assert mean(x.counts_on == 0 for x in there) == pytest.approx(0.4, abs=0.04)
    # Half as large a limit is as likely as twice as large a one.
    middle = (LIMIT_MONTHS[0] * LIMIT_MONTHS[1]) ** 0.5 * A_MONTH
    assert mean(x.limit_cents < middle for x in there) == pytest.approx(0.5, abs=0.04)


def test_the_line_depends_on_the_seed_and_the_store_and_on_nothing_else() -> None:
    assert credit_line(42, "store-1", A_MONTH) == credit_line(42, "store-1", A_MONTH)
    assert len({credit_line(seed, "store-1", A_MONTH) for seed in range(20)}) > 10
    twice = [credit_line(42, f"store-{n}", 2 * A_MONTH) for n in range(50)]
    for one, two in zip(lines(False, 50), twice, strict=True):
        assert (one is None) is (two is None)
        if one is not None:
            assert two.limit_cents == pytest.approx(2 * one.limit_cents, abs=2)


def test_a_bill_is_paid_with_it_only_when_the_bank_does_not_cover_it() -> None:
    def takes(bill: int, cash: int, debt: Debt = NO_DEBT) -> int:
        return takes_cents(RULE, debt, TODAY, bill_cents=bill, cash_cents=cash)

    assert takes(500, 500) == takes(500, 900) == 0
    assert takes(500, 499) == 1
    assert takes(500, 0) == 500
    # A bank below 0 is not mended with it.
    assert takes(500, -300) == 500
    # All that is missing or nothing.
    assert takes(10_400, 400) == 10_000
    assert takes(10_401, 400) == 0
    assert takes(500, 0, Debt(9_500, TODAY)) == 500
    assert takes(501, 0, Debt(9_500, TODAY)) == 0


def test_after_most_days_in_debt_nothing_more_is_taken_until_it_is_paid_back() -> None:
    debt = Debt(1_000, TODAY)
    assert free_cents(RULE, debt, TODAY + 39 * A_DAY) == 9_000
    assert orders_with_cents(RULE, debt, TODAY + 39 * A_DAY) == 4_000
    for later in (40, 41, 400):
        assert free_cents(RULE, debt, TODAY + later * A_DAY) == 0
        assert orders_with_cents(RULE, debt, TODAY + later * A_DAY) == -1_000
    later = TODAY + 50 * A_DAY
    # A part paid back does not begin the time again, all of it does.
    part = after(debt, later, paid_back_cents=999)
    assert part == Debt(1, TODAY) and free_cents(RULE, part, later) == 0
    assert free_cents(RULE, after(debt, later, paid_back_cents=1_000), later) == 10_000
    # More taken on a later evening is the same debt.
    assert after(debt, TODAY + A_DAY, taken_cents=5) == Debt(1_005, TODAY)
    assert after(NO_DEBT, later, taken_cents=5) == Debt(5, later)
    assert after(NO_DEBT, later) == NO_DEBT


def test_a_bill_paid_with_the_line_makes_no_room_for_more_orders() -> None:
    """With 300 in the bank and a bill of 800, whatever part of the line the owner orders with."""
    for part in (0.0, 0.5, 1.0):
        rule = replace(RULE, counts_on=part)
        before = 300 - 800 + orders_with_cents(rule, NO_DEBT, TODAY)
        taken = takes_cents(rule, NO_DEBT, TODAY, bill_cents=800, cash_cents=300)
        debt = after(NO_DEBT, TODAY, taken_cents=taken)
        assert 300 + taken - 800 + orders_with_cents(rule, debt, TODAY) == before


def test_what_comes_in_pays_it_back_but_for_a_cushion_and_what_is_late() -> None:
    def back(cash: int, late: int = 0, debt: int = 1_000) -> int:
        owed = Debt(debt, TODAY)
        return pays_back_cents(RULE, owed, cash_cents=cash, late_cents=late, a_week_cents=200.0)

    assert back(300) == back(-50) == 0
    assert back(301) == 1
    assert back(700, late=100) == 300
    assert back(9_999) == 1_000
    none = pays_back_cents(RULE, NO_DEBT, cash_cents=9_999, late_cents=0, a_week_cents=0.0)
    assert none == 0


def test_interest_comes_once_a_month_on_what_is_open() -> None:
    debt = Debt(5_000, TODAY - 300 * A_DAY)
    year = [interest_cents(RULE, debt, TODAY + n * A_DAY) for n in range(365)]
    assert [cents for cents in year if cents] == [100] * 12
    assert interest_cents(RULE, NO_DEBT, TODAY) == 0


def test_what_is_impossible_is_refused() -> None:
    for wrong in (
        {"limit_cents": -1},
        {"limit_cents": 1.0},
        {"counts_on": 1.1},
        {"counts_on": float("nan")},
        {"most_days": 0},
        {"billing_day": 29},
        {"billing_day": 0},
        {"yearly_interest": -0.1},
    ):
        with pytest.raises(ValueError, match="impossible credit line"):
            replace(RULE, **wrong)
    with pytest.raises(ValueError, match="impossible debt"):
        Debt(-1, TODAY)
    for wrong in ((1, None), (0, TODAY)):
        with pytest.raises(ValueError, match="first evening"):
            Debt(*wrong)
    for change in ({"taken_cents": -1}, {"paid_back_cents": 11}, {"paid_back_cents": -1}):
        with pytest.raises(ValueError, match="impossible change"):
            after(Debt(10, TODAY), TODAY, **change)
    with pytest.raises(ValueError, match="impossible month"):
        credit_line(42, "store-1", -1.0)
