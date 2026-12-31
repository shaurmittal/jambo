"""Repairs nobody planned for, and a building that cannot be used."""

from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.mishaps import (
    SHUT_DAYS,
    Mishaps,
    is_shut,
    mishaps,
    rent_without,
    repair_bills,
    usual_month_cents,
)

FIRST = date(2026, 1, 1)
DAYS = [FIRST + timedelta(days=n) for n in range(730)]
RENT = 5_000_00


def test_the_bills_of_many_shops_come_to_what_was_taken_off_the_rent() -> None:
    billed = taken = 0
    for n in range(300):
        shop, rule = f"store-{n}", mishaps(42, f"store-{n}")
        billed += sum(
            cents for day in DAYS for _, cents in repair_bills(rule, 42, shop, day, rent_cents=RENT)
        )
        taken += 24 * (RENT - rent_without(rule, RENT))
    assert billed == pytest.approx(taken, rel=0.12)


def test_a_shut_building_is_shut_for_days_in_a_row_and_has_one_bill() -> None:
    rule = Mishaps(repairs_a_year=0, shut_a_year=1.0)
    for shop in ("store-1", "store-2", "store-3"):
        shut = [day for day in DAYS if is_shut(rule, 42, shop, day)]
        bills = [d for d in DAYS if repair_bills(rule, 42, shop, d, rent_cents=RENT)]
        assert shut
        assert set(bills) <= set(shut)
        begins = [d for d in shut if d - timedelta(days=1) not in shut and d > FIRST]
        for day in begins:
            length = next(n for n in range(60) if day + timedelta(days=n) not in shut)
            assert length >= SHUT_DAYS[0]
            assert day in bills


def test_shops_differ_and_a_shop_where_nothing_breaks_pays_the_old_rent() -> None:
    assert len({mishaps(42, f"store-{n}") for n in range(30)}) == 30
    calm = Mishaps(repairs_a_year=0, shut_a_year=0)
    assert not any(is_shut(calm, 42, "store-1", day) for day in DAYS)
    assert not any(repair_bills(calm, 42, "store-1", day, rent_cents=RENT) for day in DAYS)
    assert rent_without(calm, RENT) == RENT


def test_a_small_shop_has_small_bills() -> None:
    rule = Mishaps(repairs_a_year=12, shut_a_year=0)
    bills = [c for d in DAYS for _, c in repair_bills(rule, 42, "store-1", d, rent_cents=600_00)]
    assert len(bills) == 24
    assert max(bills) == 600_00
    assert usual_month_cents(rule, 600_00) == 600_00
    assert rent_without(rule, 600_00) == 360_00


@pytest.mark.parametrize("wrong", [{"repairs_a_year": -1}, {"repairs_a_year": 13}])
def test_impossible_ones_are_refused(wrong: dict[str, float]) -> None:
    with pytest.raises(ValueError, match="impossible"):
        Mishaps(**wrong)
    with pytest.raises(ValueError, match="identity"):
        mishaps(42, " ")
