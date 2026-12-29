"""What an owner takes out of the shop to live on.

Off by default. Without it no owner is ever paid, every cent a shop earns stays in its bank for
stock, and most shops have more money there than they know what to do with.

An owner pays themselves once a month, after the rent, the wages and everybody who waits for money.
It is not a bill: with nothing in the bank they get nothing, and nobody closes a shop over it. And
a few times a year most of them take home what lies there beyond a cushion of their own.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/OWNER-PAY.md says why each is what it is.
"""

from dataclasses import dataclass
from datetime import date
from math import isfinite
from random import Random
from typing import Final

NO_PAY: Final = 0.1  # of owners live on something else
# Of what the owner's own plan leaves of the margin, once rent, wages and the bank are paid.
PAY_SHARE: Final = (0.3, 1.0)
LAST_PAY_DAY: Final = 28  # a day that every month has
# Of owners, how many pay themselves only from what is not owed to anybody yet. The others look at
# the balance, and pay themselves from the money for next week's bills.
MINDS_THE_BILLS: Final = 0.7
LEAVES_IT: Final = 0.2  # of owners never take home more than their pay
HOME_EVERY_DAYS: Final = (91, 182, 364)
# What stays in the bank then, in weeks of all that the shop pays: goods, rent, wages and the rest.
CUSHION_WEEKS: Final = (4.0, 26.0)
LOOKS_BACK_DAYS: Final = 91  # over which the owner sees what it pays in a week


@dataclass(frozen=True, slots=True)
class OwnerPay:
    """What one owner takes for themselves. The owner knows all of it."""

    pay_cents: int  # a month. 0: none
    pay_day: int  # of the month
    minds_the_bills: bool
    home_every_days: int | None  # None: they leave what is over in the shop
    cushion_weeks: float

    def __post_init__(self) -> None:
        every = self.home_every_days
        if (
            type(self.pay_cents) is not int
            or self.pay_cents < 0
            or type(self.pay_day) is not int
            or not 1 <= self.pay_day <= LAST_PAY_DAY
            or type(self.minds_the_bills) is not bool
            or (every is not None and (type(every) is not int or every < LOOKS_BACK_DAYS))
            or type(self.cushion_weeks) not in (int, float)
            or not isfinite(self.cushion_weeks)
            or self.cushion_weeks < 0
        ):
            raise ValueError(f"impossible pay: {self!r}")


def owner_pay(seed: int, store_id: str, left_by_plan_cents: float) -> OwnerPay:
    """One owner's draw, the same for the whole run. Each part has a stream of its own.

    left_by_plan_cents is what a month leaves by the owner's plan: the margin they expect
    (fixed_costs.expected_margin), less rent, wages and the loan. Below 0 there is no pay.
    """
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    if not isfinite(left_by_plan_cents):
        raise ValueError("a sum in cents is needed")

    def draw(name: str) -> Random:
        return Random(f"owner-pay-v1/{seed}/{store_id}/{name}")

    share = 0.0 if draw("no-pay").random() < NO_PAY else draw("pay").uniform(*PAY_SHARE)
    leaves = draw("leaves-it").random() < LEAVES_IT
    return OwnerPay(
        # In whole tens, as rents are.
        pay_cents=round(max(0.0, left_by_plan_cents) * share / 1000) * 1000,
        pay_day=draw("pay-day").randint(1, LAST_PAY_DAY),
        minds_the_bills=draw("minds-the-bills").random() < MINDS_THE_BILLS,
        home_every_days=None if leaves else draw("home-every").choice(HOME_EVERY_DAYS),
        cushion_weeks=draw("cushion").uniform(*CUSHION_WEEKS),
    )


def pay_tonight(
    rule: OwnerPay,
    day: date,
    *,
    cash_cents: int,
    late_cents: int,
    owed_cents: int,
    share: float = 1.0,
) -> int:
    """What the owner pays themselves tonight. On most days nothing.

    cash_cents is what is there once tonight's bills are paid. late_cents is every bill whose day
    has come and that is not paid, and owed_cents every bill there is, those included. share is
    below 1 for an owner who has cut their own pay (rescues.py).
    """
    if not 0 <= share <= 1 or not 0 <= late_cents <= owed_cents:
        raise ValueError("impossible pay or bills")
    if day.day != rule.pay_day:
        return 0
    free_cents = cash_cents - (owed_cents if rule.minds_the_bills else late_cents)
    return max(0, min(int(rule.pay_cents * share), free_cents))


def home_tonight(
    rule: OwnerPay, first_day: date, day: date, *, free_cents: int, paid_out_cents: int
) -> int:
    """What the owner takes home tonight of what is over. On most days nothing.

    free_cents is the cash less all that is owed, due or not, and less what is on order.
    paid_out_cents is all that the shop paid in the last LOOKS_BACK_DAYS days, without what its
    owner took.
    """
    if paid_out_cents < 0:
        raise ValueError("a shop cannot have paid less than nothing")
    days = (day - first_day).days
    if rule.home_every_days is None or days <= 0 or days % rule.home_every_days:
        return 0
    a_week = paid_out_cents * 7 / LOOKS_BACK_DAYS
    return max(0, free_cents - round(a_week * rule.cushion_weeks))
