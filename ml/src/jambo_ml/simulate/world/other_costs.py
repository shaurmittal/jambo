"""Money that leaks away: a loan to pay back, card fees, freight, and a rent that goes up.

Off by default. Without it a store pays for goods, rent and wages, and keeps everything else, so
most stores get rich and few of their orders are hard.

It goes with fixed_costs.py, whose rent it raises. Nobody can put these bills off: they are paid
with the rent and the wages, before any supplier.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/OTHER-COSTS.md says why each is what it is.
"""

from dataclasses import dataclass
from datetime import date
from math import isfinite
from random import Random
from typing import Final

CARD_FEE_BPS: Final = (100, 350)  # of all sales, the few in cash included
NO_FREIGHT: Final = 0.3  # of stores have suppliers who all pay the freight
FREIGHT_BPS: Final = (100, 800)  # of what the goods cost
HAS_LOAN: Final = 0.4
LOAN_SHARE: Final = (0.03, 0.2)  # of the margin the owner expects, a month
LOAN_PAYMENTS: Final = (6, 60)  # still to pay when the run begins
NO_RISE: Final = 0.2  # of stores have a rent that stays, or no landlord who raises it
RISE_BPS: Final = (100, 1000)  # a year
LAST_LOAN_DAY: Final = 28  # a day that every month has


@dataclass(frozen=True, slots=True)
class OtherCosts:
    """What one store pays besides goods, rent and wages. The owner knows all of it."""

    card_fee_bps: int
    freight_bps: int
    loan_cents: int  # a month. 0: no loan
    loan_day: int  # of the month
    loan_payments: int
    rise_bps: int  # what the rent goes up by, once a year
    lease_month: int  # on the first of it

    def __post_init__(self) -> None:
        whole = [getattr(self, name) for name in self.__slots__]
        if (
            any(type(value) is not int or value < 0 for value in whole)
            or max(self.card_fee_bps, self.freight_bps, self.rise_bps) > 10_000
            or not 1 <= self.loan_day <= LAST_LOAN_DAY
            or not 1 <= self.lease_month <= 12
        ):
            raise ValueError(f"impossible other costs: {self!r}")


def other_costs(seed: int, store_id: str, expected_margin: float) -> OtherCosts:
    """One store's draw, the same for the whole run. Each part has a stream of its own.

    expected_margin is what the owner expects to keep in a week once the goods are paid for
    (fixed_costs.expected_margin). A bank lends by that.
    """
    if not isfinite(expected_margin):
        raise ValueError("a margin in cents is needed")

    def draw(name: str) -> Random:
        return Random(f"other-costs-v1/{seed}/{store_id}/{name}")

    freight, loan, rise = draw("freight"), draw("loan"), draw("rise")
    a_month = max(0.0, expected_margin) * 52 / 12
    share = loan.uniform(*LOAN_SHARE) if loan.random() < HAS_LOAN else 0.0
    return OtherCosts(
        card_fee_bps=draw("cards").randint(*CARD_FEE_BPS),
        freight_bps=0 if freight.random() < NO_FREIGHT else freight.randint(*FREIGHT_BPS),
        loan_cents=round(a_month * share / 1000) * 1000,
        loan_day=draw("loan-day").randint(1, LAST_LOAN_DAY),
        loan_payments=draw("loan-payments").randint(*LOAN_PAYMENTS),
        rise_bps=0 if rise.random() < NO_RISE else rise.randint(*RISE_BPS),
        lease_month=draw("lease").randint(1, 12),
    )


def other_bills(
    costs: OtherCosts, day: date, *, sales_cents: int, goods_cents: int, payments_made: int
) -> list[tuple[str, int]]:
    """Who wants how much today. Fees and freight come on the first of the month.

    sales_cents and goods_cents are what was sold, and what came in at cost, since the last such
    bill. A refund gives no fee back.
    """
    due = []
    if day.day == 1:
        due.append(("bank/cards", sales_cents * costs.card_fee_bps // 10_000))
        due.append(("carrier/freight", goods_cents * costs.freight_bps // 10_000))
    if day.day == costs.loan_day and payments_made < costs.loan_payments:
        due.append(("bank/loan", costs.loan_cents))
    return [(name, cents) for name, cents in due if cents > 0]


def rent_now(costs: OtherCosts, rent_cents: int, first_day: date, day: date) -> int:
    """The month's rent on this day. It has gone up on each lease day after the run began."""
    rent = rent_cents
    for year in range(first_day.year, day.year + 1):
        if first_day < date(year, costs.lease_month, 1) <= day:
            rent = rent * (10_000 + costs.rise_bps) // 10_000
    return rent
