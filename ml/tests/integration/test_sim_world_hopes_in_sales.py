"""The runtime gives a new owner a plan in sales, and leaves older shops alone."""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.new_openings import is_new_opening
from jambo_ml.simulate.world.settled_stock import (
    REALLY_SELLS,
    SOLD_OF_ASKED,
    WEEKS_OF_SALES,
    settled_weeks,
)

FIRST = date(2026, 1, 5)
OFF, ON = replace(REBUILT, hopes_in_sales=False), replace(REBUILT, hopes_in_sales=True)
SEEDS = (42, 7, 11)


@pytest.fixture(scope="module")
def pairs() -> list[tuple]:
    """Each shop as it was and with the setting. Who gets another shop is left out."""
    made = [
        (seed, *(world_store(seed, index, FIRST, 7, options) for options in (OFF, ON)))
        for seed in SEEDS
        for index in range(8)
    ]
    return [(seed, was, now) for seed, was, now in made if was.store == now.store]


def of(pairs: list[tuple], *, new: bool) -> list[tuple]:
    return [
        (was, now) for seed, was, now in pairs if is_new_opening(seed, was.store.store_id) is new
    ]


def test_it_is_off_and_needs_new_openings_and_plans_in_sales() -> None:
    assert not WorldOptions().hopes_in_sales
    with pytest.raises(ValueError, match="hopes_in_sales is about"):
        WorldOptions(hopes_in_sales=True)


def test_an_older_shop_is_the_same(pairs: list[tuple]) -> None:
    older = of(pairs, new=False)
    assert len(older) >= 12
    for was, now in older:
        assert was.opening_units == now.opening_units
        assert was.variants == now.variants
        assert was.back_office.fixed_costs == now.back_office.fixed_costs
        assert was.back_office.planned_week_cents == now.back_office.planned_week_cents
        assert was.back_office.book.cash_cents == now.back_office.book.cash_cents


def test_a_new_owner_plans_signs_and_stocks_for_what_such_a_shop_sells(
    pairs: list[tuple],
) -> None:
    new = of(pairs, new=True)
    assert len(new) >= 3
    for was, now in new:
        before, after = was.back_office, now.back_office
        assert after.planned_goods_cents == pytest.approx(
            before.planned_goods_cents * SOLD_OF_ASKED, rel=0.03
        )
        # Who pays less for the shop also plans less for its bills.
        bills = [each.planned_week_cents - each.planned_goods_cents for each in (before, after)]
        assert bills[1] < bills[0]
        if before.fixed_costs.rent_cents:
            assert after.fixed_costs.rent_cents < 0.6 * before.fixed_costs.rent_cents
        assert after.fixed_costs.wages_cents <= 0.8 * before.fixed_costs.wages_cents


def test_the_staff_and_the_small_bills_are_for_what_it_sells_too(pairs: list[tuple]) -> None:
    fewer = 0
    for was, now in of(pairs, new=True):
        before, after = (each.source["resolved"] for each in (was, now))
        assert after["overheads"]["a_month_cents"] == pytest.approx(
            before["overheads"]["a_month_cents"] * REALLY_SELLS, rel=0.05
        )
        assert after["staff_roster"]["places"] <= before["staff_roster"]["places"]
        fewer += after["staff_roster"]["places"] < before["staff_roster"]["places"]
    assert fewer >= 2


def test_unpaid_hours_go_by_what_it_sells_too(monkeypatch: pytest.MonkeyPatch) -> None:
    """Where nobody is paid, the hours of the family follow from the sales that _staff is told."""
    told, staff = [], assembly._staff

    def listens(*given: object) -> object:
        told.append(given[-1])
        return staff(*given)

    monkeypatch.setattr(assembly, "_staff", listens)
    for options in (OFF, ON):
        world_store(7, 0, FIRST, 7, options)
    assert is_new_opening(7, world_store(7, 0, FIRST, 7, ON).store.store_id)
    assert told[1] == pytest.approx(told[0] * REALLY_SELLS, rel=0.05)


def test_nobody_opens_with_empty_shelves(pairs: list[tuple]) -> None:
    """As many weeks of what it sells as an older shop that drew the same."""
    low, high = WEEKS_OF_SALES
    for was, now in of(pairs, new=True):
        drawn = was.back_office.catalog_habits.cover_weeks
        weeks = now.back_office.catalog_habits.cover_weeks
        assert weeks == pytest.approx(settled_weeks(drawn, of_sales=True))
        assert low <= weeks / SOLD_OF_ASKED <= high * 1.001
    # Who drew the fewest weeks has more on the shelves than with the plan of their hopes.
    lean = [
        pair for pair in of(pairs, new=True) if pair[0].back_office.catalog_habits.cover_weeks < 5
    ]
    assert lean
    for was, now in lean:
        assert sum(now.opening_units.values()) > sum(was.opening_units.values())
