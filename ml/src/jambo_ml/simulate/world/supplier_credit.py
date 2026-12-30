"""Buying on credit: owners who order before the money is in, and suppliers who stop trusting them.

Off by default. Without it a store has time to pay its bills and never uses it: an owner only
orders what the cash covers after everything that is owed and on order. So hardly a bill is ever
late, and it does not matter how long a supplier waits.

With it an owner also counts on some weeks of coming sales, as far as the suppliers allow. Sales
that do not come leave bills unpaid. A supplier who waits too long wants cash on delivery, and then
sends nothing until it is paid.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/SUPPLIER-CREDIT.md says why each is what it is.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from math import exp, inf, isfinite, log
from random import Random
from typing import Final, Literal

Standing = Literal["credit", "cash", "stopped"]

NO_CREDIT: Final = 0.2  # of owners never spend what they have not earned
WEEKS_AHEAD: Final = (1.0, 8.0)  # of coming sales that the others count on
# The most a supplier lets a store run up, in weeks of what the store was expected to buy there.
LIMIT_WEEKS: Final = (4.0, 16.0)
CASH_AFTER: Final = (5, 45)  # days late, until it wants cash on delivery
STOP_AFTER_MORE: Final = (10, 60)  # days on top of that, until it sends nothing any more
TRUST_DAYS: Final = (30, 180)  # without a bill that late, until there is credit again
SALES_DAYS: Final = 28  # an owner and a supplier judge what a shop takes by its last four weeks


@dataclass(frozen=True, slots=True)
class SupplierCredit:
    """How far one supplier trusts a store. Hidden: a store learns it by paying late."""

    limit_weeks: float
    cash_after: int
    stop_after: int
    trust_days: int

    def __post_init__(self) -> None:
        if (
            any(type(v) is not int for v in (self.cash_after, self.stop_after, self.trust_days))
            or type(self.limit_weeks) not in (int, float)
            or not isfinite(self.limit_weeks)
            or self.limit_weeks < 0
            or not 1 <= self.cash_after < self.stop_after
            or self.trust_days < 1
        ):
            raise ValueError(f"impossible supplier credit: {self!r}")


def weeks_ahead(seed: int, store_id: str) -> float:
    """The weeks of coming sales this owner spends before they are in. 0: none."""
    rng = Random(f"weeks-ahead-v1/{seed}/{store_id}")
    return 0.0 if rng.random() < NO_CREDIT else rng.uniform(*WEEKS_AHEAD)


def supplier_credit(seed: int, supplier_id: str) -> SupplierCredit:
    """One supplier's rule, the same for every store it sells to. Each part has its own stream."""

    def by_ratio(name: str, low: float, high: float) -> float:
        rng = Random(f"supplier-credit-v1/{seed}/{supplier_id}/{name}")
        return exp(rng.uniform(log(low), log(high)))

    cash_after = round(by_ratio("cash-after", *CASH_AFTER))
    return SupplierCredit(
        limit_weeks=by_ratio("limit", *LIMIT_WEEKS),
        cash_after=cash_after,
        stop_after=cash_after + round(by_ratio("stop-after", *STOP_AFTER_MORE)),
        trust_days=round(by_ratio("trust", *TRUST_DAYS)),
    )


def is_too_late(rule: SupplierCredit, today: date, oldest_due: date | None) -> bool:
    """Whether a bill is so late tonight that it costs the store its credit.

    oldest_due is when the oldest bill of this supplier that is still not paid fell due.
    """
    return oldest_due is not None and (today - oldest_due).days >= rule.cash_after


def standing(
    rule: SupplierCredit, today: date, *, oldest_due: date | None, last_late: date | None
) -> Standing:
    """How this supplier treats the store tonight. What it has on order still comes.

    last_late is the last evening on which is_too_late was true, tonight left out.
    """
    if is_too_late(rule, today, oldest_due):
        return "stopped" if (today - oldest_due).days >= rule.stop_after else "cash"
    if last_late is not None and (today - last_late).days < rule.trust_days:
        return "cash"
    return "credit"


def sales_of_a_week(taken_cents: int, days: int, *, planned_cents: float) -> float:
    """What the shop takes in a week, by its last SALES_DAYS days.

    days is how many of them the run has had, tonight included, and taken_cents what the shop took
    on those. For the days before the run it is what the owner had planned to take in a week: a run
    begins in the middle of a shop's life, and its suppliers have known it for years.
    """
    if not 0 <= days <= SALES_DAYS or not 0 <= planned_cents < inf:
        raise ValueError("impossible sales")
    return (taken_cents + planned_cents / 7 * (SALES_DAYS - days)) * 7 / SALES_DAYS


def credit_cents(weeks: float, weekly_sales_cents: float, limits: Iterable[int]) -> int:
    """What the owner may spend tonight on top of the cash, for all suppliers together.

    limits are those of the suppliers that give credit now. It is one sum, because a bill that can
    wait frees the cash for another supplier.
    """
    return min(int(weeks * max(0.0, weekly_sales_cents)), sum(limits))
