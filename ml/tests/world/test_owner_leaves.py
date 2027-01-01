"""Shops that close because the owner stops, and not for want of money."""

from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.owner_leaves import (
    FALLS_ILL,
    LAST_DAYS,
    LAST_SALE_PCT,
    RETIRES,
    Leaving,
    chances,
    last_sale,
    leaves,
)

FIRST = date(2026, 1, 5)
A_YEAR = timedelta(days=365)


def some(seeds: range, stores: int = 40) -> list[Leaving]:
    return [leaves(seed, f"store-{i}", FIRST) for seed in seeds for i in range(stores)]


def test_each_run_has_its_own_chances_inside_the_ranges() -> None:
    drawn = [chances(seed) for seed in range(1000)]
    for place, (low, high) in enumerate((RETIRES, FALLS_ILL)):
        values = [row[place] for row in drawn]
        assert low <= min(values) and max(values) <= high
        assert mean(values) == pytest.approx((low + high) / 2, rel=0.03)
        assert max(values) - min(values) > 0.9 * (high - low)


def test_about_two_shops_in_a_hundred_leave_in_a_year() -> None:
    every = some(range(600))
    usual = mean(RETIRES) + mean(FALLS_ILL)
    for year in (1, 2, 5):
        # Who has left by then. It never goes by how long the run is.
        gone = mean(row.tells < FIRST + year * A_YEAR for row in every)
        assert gone == pytest.approx(1 - (1 - usual) ** year, rel=0.12)
    ill = [row for row in every if row.why == "illness"]
    share = mean(FALLS_ILL) / usual
    assert len(ill) / len(every) == pytest.approx(share, rel=0.1)


def test_who_retires_holds_a_last_sale_and_who_falls_ill_does_not() -> None:
    for row in some(range(40)):
        days = (row.closes - row.tells).days
        low, high = LAST_DAYS[row.why]
        assert low <= days <= high
        if row.why == "illness":
            assert row.sale_bps == 0 and last_sale(row, "store-0") is None
            continue
        assert LAST_SALE_PCT[0] * 100 <= row.sale_bps <= LAST_SALE_PCT[1] * 100
        sale = last_sale(row, "store-0")
        assert sale is not None
        assert sale.store_id == "store-0" and sale.bps == row.sale_bps
        # From the next morning until the evening on which the shop closes.
        assert sale.start == row.tells + timedelta(days=1)
        assert sale.stop == row.closes + timedelta(days=1)


def test_the_same_shop_leaves_on_the_same_day_and_others_on_others() -> None:
    assert leaves(1, "store-0", FIRST) == leaves(1, "store-0", FIRST)
    days = {row.tells for row in some(range(5))}
    assert len(days) > 150
    moved = leaves(1, "store-0", FIRST + A_YEAR)
    assert moved.tells - leaves(1, "store-0", FIRST).tells == A_YEAR


def test_what_cannot_be_is_refused() -> None:
    row = leaves(1, "store-0", FIRST)
    with pytest.raises(ValueError, match="store identity"):
        leaves(1, " ", FIRST)
    with pytest.raises(ValueError, match="closes before"):
        replace(row, closes=row.tells - timedelta(days=1))
    with pytest.raises(ValueError, match="last sale"):
        replace(row, sale_bps=10_001)
