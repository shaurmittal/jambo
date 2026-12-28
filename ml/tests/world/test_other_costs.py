"""Loans, card fees, freight and a rent that goes up (docs/world/OTHER-COSTS.md)."""

from datetime import date

import pytest

from jambo_ml.simulate.world.other_costs import (
    CARD_FEE_BPS,
    FREIGHT_BPS,
    HAS_LOAN,
    LOAN_SHARE,
    NO_FREIGHT,
    NO_RISE,
    RISE_BPS,
    OtherCosts,
    other_bills,
    other_costs,
    rent_now,
)

COSTS = OtherCosts(
    card_fee_bps=250,
    freight_bps=500,
    loan_cents=80_000,
    loan_day=15,
    loan_payments=3,
    rise_bps=1000,
    lease_month=4,
)


def owed(day: date, sales: int = 0, goods: int = 0, paid: int = 0) -> list[tuple[str, int]]:
    return other_bills(COSTS, day, sales_cents=sales, goods_cents=goods, payments_made=paid)


def test_fees_come_on_the_first_for_what_went_before() -> None:
    assert owed(date(2026, 3, 1), sales=1_000_000, goods=400_000) == [
        ("bank/cards", 25_000),
        ("carrier/freight", 20_000),
    ]
    assert owed(date(2026, 3, 2), sales=1_000_000, goods=400_000) == []
    assert owed(date(2026, 3, 1)) == []  # nobody bills for nothing


def test_a_loan_is_paid_until_it_is_over() -> None:
    assert owed(date(2026, 3, 15), paid=2) == [("bank/loan", 80_000)]
    assert owed(date(2026, 3, 15), paid=3) == []
    assert owed(date(2026, 3, 14), paid=0) == []


def test_the_rent_goes_up_once_a_year() -> None:
    first = date(2026, 1, 5)

    def rent(day: date) -> int:
        return rent_now(COSTS, 100_000, first, day)

    assert rent(date(2026, 3, 31)) == 100_000
    assert rent(date(2026, 4, 1)) == 110_000
    assert rent(date(2027, 3, 1)) == 110_000
    assert rent(date(2027, 4, 1)) == 121_000
    # A run that begins after the lease day does not raise the rent for the year before.
    assert rent_now(COSTS, 100_000, date(2026, 4, 2), date(2026, 12, 1)) == 100_000


def test_what_stores_draw() -> None:
    drawn = [other_costs(42, f"store-{n}", 100_000.0) for n in range(2000)]
    assert drawn == [other_costs(42, f"store-{n}", 100_000.0) for n in range(2000)]

    def share(found: list[bool]) -> float:
        return sum(found) / len(found)

    assert abs(share([c.loan_cents > 0 for c in drawn]) - HAS_LOAN) < 0.04
    assert abs(share([c.freight_bps == 0 for c in drawn]) - NO_FREIGHT) < 0.04
    assert abs(share([c.rise_bps == 0 for c in drawn]) - NO_RISE) < 0.04
    assert all(CARD_FEE_BPS[0] <= c.card_fee_bps <= CARD_FEE_BPS[1] for c in drawn)
    assert all(FREIGHT_BPS[0] <= c.freight_bps <= FREIGHT_BPS[1] for c in drawn if c.freight_bps)
    assert all(RISE_BPS[0] <= c.rise_bps <= RISE_BPS[1] for c in drawn if c.rise_bps)
    a_month = 100_000 * 52 / 12
    low, high = (share * a_month for share in LOAN_SHARE)
    assert all(low - 1000 <= c.loan_cents <= high + 1000 for c in drawn if c.loan_cents)
    # An owner who expects nothing gets no loan.
    assert other_costs(42, "store-0", 0.0).loan_cents == 0


@pytest.mark.parametrize("wrong", [{"card_fee_bps": -1}, {"loan_day": 29}, {"lease_month": 0}])
def test_impossible_costs_are_refused(wrong: dict[str, int]) -> None:
    right = {name: getattr(COSTS, name) for name in OtherCosts.__slots__}
    with pytest.raises(ValueError, match="impossible other costs"):
        OtherCosts(**right | wrong)
