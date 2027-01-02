"""An older shop plans by what it sells: its goods, its money, its owner's pay (ONE-PLAN.md)."""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.new_openings import is_new_opening
from jambo_ml.simulate.world.settled_stock import SOLD_OF_ASKED

SEED, FIRST = 42, date(2026, 1, 5)
BY_SALES = replace(REBUILT, plans_by_sales=True)
HOPES = replace(REBUILT, plans_by_sales=False)


@pytest.fixture(scope="module")
def pairs() -> list[tuple]:
    return [
        tuple(world_store(SEED, index, FIRST, 7, options) for options in (HOPES, BY_SALES))
        for index in range(8)
    ]


def older(pairs: list[tuple]) -> list[tuple]:
    return [pair for pair in pairs if not is_new_opening(SEED, pair[0].store.store_id)]


def test_it_is_off_and_needs_a_shop_that_fits_its_sales() -> None:
    assert not WorldOptions().plans_by_sales
    with pytest.raises(ValueError, match="plans_by_sales is about"):
        WorldOptions(plans_by_sales=True)


def test_every_plan_of_an_older_shop_is_smaller_by_the_same_share(pairs: list[tuple]) -> None:
    assert len(older(pairs)) >= 5
    for hoped, now in older(pairs):
        was, is_ = hoped.back_office, now.back_office
        for plan in ("planned_goods_cents", "planned_sales_cents", "expected_margin"):
            assert getattr(is_, plan) == pytest.approx(getattr(was, plan) * SOLD_OF_ASKED)
        for name, cents in was.expected_buying.items():
            assert is_.expected_buying[name] == pytest.approx(cents * SOLD_OF_ASKED, abs=1)
        # The bills were by what it sells already.
        assert is_.fixed_costs == was.fixed_costs
        assert is_.every_month_cents == was.every_month_cents
        bills = was.planned_week_cents - was.planned_goods_cents
        assert is_.planned_week_cents - is_.planned_goods_cents == pytest.approx(bills)


def test_the_owner_of_an_older_shop_wants_no_more_and_begins_with_less(pairs: list[tuple]) -> None:
    less_cash = 0
    for hoped, now in older(pairs):
        was, is_ = hoped.back_office, now.back_office
        assert is_.owner_pay.pay_cents <= was.owner_pay.pay_cents
        assert is_.owner_pay.kind == was.owner_pay.kind
        assert is_.book.cash_cents <= was.book.cash_cents
        less_cash += is_.book.cash_cents < was.book.cash_cents
    assert less_cash >= 4


def test_a_new_opening_still_goes_by_what_its_owner_hoped(pairs: list[tuple]) -> None:
    new = [pair for pair in pairs if is_new_opening(SEED, pair[0].store.store_id)]
    assert new
    for hoped, now in new:
        for plan in ("planned_goods_cents", "planned_week_cents", "expected_margin", "owner_pay"):
            assert getattr(now.back_office, plan) == getattr(hoped.back_office, plan)
        assert now.back_office.book.cash_cents == hoped.back_office.book.cash_cents


def test_the_shop_and_its_shelves_are_the_same(pairs: list[tuple]) -> None:
    for hoped, now in pairs:
        assert hoped.store == now.store and hoped.opening_units == now.opening_units
        assert hoped.variants == now.variants


def test_the_money_for_the_shelves_goes_by_what_it_sells(pairs: list[tuple]) -> None:
    less = 0
    for hoped, now in older(pairs):
        was, is_ = (pair.source["resolved"]["start_money_cents"] for pair in (hoped, now))
        assert is_ <= was
        less += is_ < was
    assert less >= 3
