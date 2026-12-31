"""What an owner has saved for the goods of the season to come (ml/docs/world/OWNER-PAY.md)."""

from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.owner_pay import (
    SEASON_AHEAD_DAYS,
    OwnerPay,
    goods_to_come,
    opening_cents,
    season_cents,
)

D = date(2026, 1, 5)
JULY = date(2026, 7, 1)
STEADY = OwnerPay(
    kind="steady", pay_cents=0, pay_day=10, home_on=(), cushion_weeks=4.0, more_stock=1.0
)
ROWS = catalog(42, business(42, 0), D, styles=2)
ITEMS = sorted({(row.style_id, row.color) for row in ROWS})


# --- What has to be there already ---


def test_what_sells_until_then_pays_for_a_part() -> None:
    # Ten weeks of 100 come back before a bill of 5,000.
    assert season_cents([(70, 5000)], goods_cents=100) == 4000
    assert season_cents([(70, 1000)], goods_cents=100) == 0
    assert season_cents([], goods_cents=100) == 0
    assert season_cents([(70, 5000)], goods_cents=0) == 5000


def test_the_worst_day_counts_and_not_the_last() -> None:
    # 900 short after a week. By the second bill there is enough again.
    assert season_cents([(7, 1000), (140, 500)], goods_cents=100) == 900
    # Two bills on one day are one, in whatever order they are told.
    assert season_cents([(70, 2000), (14, 500), (70, 3000)], goods_cents=100) == 4500
    assert season_cents([(14, 500), (70, 3000), (70, 2000)], goods_cents=100) == 4500
    # A late bill that is told first hides no early one.
    assert season_cents([(140, 500), (7, 1000)], goods_cents=100) == 900
    assert season_cents([(999, 500), (7, 1000)], goods_cents=100) == 900


def test_nobody_looks_further_ahead_than_half_a_year() -> None:
    assert 180 <= SEASON_AHEAD_DAYS <= 184
    assert season_cents([(SEASON_AHEAD_DAYS, 9000)], goods_cents=0) == 9000
    assert season_cents([(SEASON_AHEAD_DAYS + 1, 9000)], goods_cents=0) == 0


@pytest.mark.parametrize("bill", [(-1, 5), (5, -1), (5, 1.5)])
def test_an_impossible_bill_is_refused(bill: tuple[int, int]) -> None:
    with pytest.raises(ValueError, match="a bill is for a day"):
        season_cents([bill], goods_cents=100)
    with pytest.raises(ValueError, match="a week costs"):
        season_cents([], goods_cents=-1)


# --- What it is that comes ---


def test_a_new_style_and_the_next_season_of_an_old_one_are_bought() -> None:
    new, old = ITEMS[0], ITEMS[1]
    assert new[0] != old[0] or new[1] != old[1]
    launch, begins = D + timedelta(40), D + timedelta(60)
    rows = [
        replace(row, launch=launch if (row.style_id, row.color) == new else D - timedelta(9))
        for row in ROWS
        if (row.style_id, row.color) in (new, old)
    ]

    def comes(have: dict[str, int], starts: dict, today: date = D) -> list[tuple[int, int]]:
        return goods_to_come(rows, today, starts=starts, units=2.5, have=have)

    news = [row for row in rows if row.launch == launch]
    olds = [row for row in rows if row.launch < D]
    assert news and olds
    as_new = [(40, round(2.5 * row.cost_cents)) for row in news]
    assert comes({}, {}) == as_new
    # A new style begins on its own first day, whatever its season says.
    assert comes({}, {new: D + timedelta(90)}) == as_new
    # An old one is bought again when its season is still to come, and not when it is on.
    assert comes({}, {old: D}) == comes({}, {old: D - timedelta(1)}) == as_new
    both = sorted(as_new + [(60, round(2.5 * row.cost_cents)) for row in olds])
    assert sorted(comes({}, {old: begins})) == both
    # What is there or on order comes off, and too much of one size pays for no other.
    one = olds[0]
    left = sorted(comes({one.variant_id: 2}, {old: begins}))
    assert sum(cents for _, cents in both) - sum(cents for _, cents in left) == 2 * one.cost_cents
    assert len(comes({one.variant_id: 99}, {old: begins})) == len(both) - 1
    # On the day itself it is no longer to come.
    assert comes({}, {}, launch) == []
    assert comes({}, {}, launch - timedelta(1)) == [(1, cents) for _, cents in as_new]


def test_an_impossible_depth_is_refused() -> None:
    with pytest.raises(ValueError, match="some units deep"):
        goods_to_come(ROWS, D, starts={}, units=-1, have={})


# --- The bank on the first day ---


def opens(
    coming: int, day: date = JULY, stock: int = 2000, rule: OwnerPay = STEADY, new: bool = False
) -> int:
    week = {"goods_cents": 100, "bills_cents": 50, "stock_cents": stock}
    return opening_cents(rule, day, coming_cents=coming, is_new=new, **week)


def test_the_bank_holds_what_the_season_will_take() -> None:
    assert opens(0) == 600
    assert opens(5000) == 5600
    # The first buys fill the shelves as well, so only the larger of the two is there.
    assert opens(0, stock=500) == opens(1500, stock=500) == 2100
    assert opens(1600, stock=500) == 2200


def test_what_christmas_left_is_a_part_of_it() -> None:
    # 420 more are there after the holidays. They are the first of what the season takes.
    assert opens(0, D) == opens(420, D) == 1020
    assert opens(421, D) == 1021
    assert opens(5000, D) == opens(5000) == 5600


def test_not_for_a_new_opening_nor_for_who_takes_it_as_it_comes() -> None:
    assert opens(5000, new=True) == 600
    assert opens(5000, rule=replace(STEADY, kind="as it comes")) == 600
    assert opens(5000, rule=replace(STEADY, kind="into stock")) == 5600


@pytest.mark.parametrize("cents", [-1, 1.5])
def test_an_impossible_sum_to_come_is_refused(cents: float) -> None:
    with pytest.raises(ValueError, match="what is to come"):
        opens(cents)
