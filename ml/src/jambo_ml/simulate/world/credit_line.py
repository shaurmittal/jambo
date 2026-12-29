"""A card or a credit line: money that a shop can use for a month or two when it is short.

Off by default. Without it a shop that is short has what is in its bank, the patience of its
suppliers and the owner's own savings. A founder said what comes before an owner gives up their pay
or lets the shelves wait: they stretch what they owe for one to two months, also with cards and a
credit line, until that slack is used up.

It is slack and no gift. It costs interest, money that comes in pays it back first, and who is still
in debt after some weeks takes no more until it is paid back.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset or a survey.
docs/world/CREDIT-LINE.md says why each is what it is.
"""

from dataclasses import dataclass
from datetime import date
from math import exp, isfinite, log
from random import Random
from typing import Final

HAS_ONE: Final = 0.7  # of shops that exist already
NEW_HAS_ONE: Final = 0.5  # of those that have just opened
LIMIT_MONTHS: Final = (0.25, 1.5)  # of all that the shop pays in a month
NEW_LIMIT: Final = 0.5  # of that, for a shop that nobody knows yet
NEVER_COUNTS_ON_IT: Final = 0.4  # of owners order only with money that is there
COUNTS_ON: Final = (0.3, 1.0)  # of the line, that the others order with
MOST_DAYS: Final = (30, 60)  # in debt, until the owner takes no more
YEARLY_INTEREST: Final = (0.10, 0.30)
KEEPS_WEEKS: Final = (1.0, 2.0)  # of all that the shop pays, before anything is paid back
LAST_BILLING_DAY: Final = 28


@dataclass(frozen=True, slots=True)
class CreditLine:
    """One shop's line and how its owner uses it. Hidden: the records only show what was used."""

    limit_cents: int
    counts_on: float
    most_days: int
    yearly_interest: float
    keeps_weeks: float
    billing_day: int

    def __post_init__(self) -> None:
        shares = self.counts_on, self.yearly_interest, self.keeps_weeks
        if (
            any(type(v) is not int for v in (self.limit_cents, self.most_days, self.billing_day))
            or any(type(v) not in (int, float) or not isfinite(v) or v < 0 for v in shares)
            or self.limit_cents < 0
            or self.counts_on > 1
            or self.most_days < 1
            or not 1 <= self.billing_day <= LAST_BILLING_DAY
        ):
            raise ValueError(f"impossible credit line: {self!r}")


@dataclass(frozen=True, slots=True)
class Debt:
    """What is open on the line, and since which evening something is."""

    open_cents: int = 0
    since: date | None = None

    def __post_init__(self) -> None:
        if type(self.open_cents) is not int or self.open_cents < 0:
            raise ValueError(f"impossible debt: {self!r}")
        if (self.open_cents > 0) is not (self.since is not None):
            raise ValueError("a debt has a first evening, and no debt has none")


NO_DEBT: Final = Debt()


def credit_line(
    seed: int, store_id: str, a_month_cents: float, *, is_new: bool = False
) -> CreditLine | None:
    """The line of one shop, the same for the whole run. None: it has none.

    a_month_cents is all that the owner plans to pay in a month, the goods too. Each part has dice
    of its own.
    """
    if not isfinite(a_month_cents) or a_month_cents < 0:
        raise ValueError("impossible month")

    def dice(name: str) -> Random:
        return Random(f"credit-line-v1/{seed}/{store_id}/{name}")

    if dice("has-one").random() >= (NEW_HAS_ONE if is_new else HAS_ONE):
        return None
    low, high = LIMIT_MONTHS
    months = exp(dice("limit").uniform(log(low), log(high))) * (NEW_LIMIT if is_new else 1)
    counts = dice("counts-on")
    return CreditLine(
        limit_cents=round(a_month_cents * months),
        counts_on=0.0 if counts.random() < NEVER_COUNTS_ON_IT else counts.uniform(*COUNTS_ON),
        most_days=dice("most-days").randint(*MOST_DAYS),
        yearly_interest=dice("interest").uniform(*YEARLY_INTEREST),
        keeps_weeks=dice("keeps").uniform(*KEEPS_WEEKS),
        billing_day=dice("billing-day").randint(1, LAST_BILLING_DAY),
    )


def free_cents(rule: CreditLine, debt: Debt, today: date) -> int:
    """What the owner would still take tonight. Nothing once the debt is most_days old."""
    if debt.since is not None and (today - debt.since).days >= rule.most_days:
        return 0
    return max(0, rule.limit_cents - debt.open_cents)


def orders_with_cents(rule: CreditLine, debt: Debt, today: date) -> int:
    """What the owner counts on when they order tonight, on top of the bank. It can be below 0.

    It is their part of the whole line, less what is open: a bill that was paid with the line has
    left the bank as it was, and must not make room for more orders.
    """
    may_take = debt.since is None or (today - debt.since).days < rule.most_days
    return (int(rule.counts_on * rule.limit_cents) if may_take else 0) - debt.open_cents


def takes_cents(
    rule: CreditLine, debt: Debt, today: date, *, bill_cents: int, cash_cents: int
) -> int:
    """What the owner takes for one bill that is due and that the bank does not cover.

    All that is missing or nothing: a part of it would not pay the bill.
    """
    missing = bill_cents - max(0, cash_cents)
    return missing if 0 < missing <= free_cents(rule, debt, today) else 0


def pays_back_cents(
    rule: CreditLine, debt: Debt, *, cash_cents: int, late_cents: int, a_week_cents: float
) -> int:
    """What goes back tonight: all that the bank has over what is late and the owner's cushion."""
    over = cash_cents - late_cents - int(rule.keeps_weeks * max(0.0, a_week_cents))
    return min(debt.open_cents, max(0, over))


def interest_cents(rule: CreditLine, debt: Debt, today: date) -> int:
    """The interest billed tonight, once a month, for a month on what is open. 0: none is.

    Like a card: who has paid all of it back by then pays none.
    """
    if today.day != rule.billing_day:
        return 0
    return round(debt.open_cents * rule.yearly_interest / 12)


def after(debt: Debt, today: date, *, taken_cents: int = 0, paid_back_cents: int = 0) -> Debt:
    """The debt once that much more was taken, or paid back."""
    if taken_cents < 0 or not 0 <= paid_back_cents <= debt.open_cents + taken_cents:
        raise ValueError("impossible change of a debt")
    left = debt.open_cents + taken_cents - paid_back_cents
    return Debt(left, debt.since or today) if left else NO_DEBT
