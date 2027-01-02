"""An owner's pay goes by what the shop's own books leave, and not by the plan of the first day.

owner_pay.py draws a pay that is never more than a month leaves by the owner's plan, and it then
holds for the whole run. A shop that sells a fifth of what its owner planned went on with the pay of
one that sells half, and one that did better never paid more. The bank was all that stopped it.

With this the owner looks at the books of the last LOOKS_BACK_DAYS days on the day of their pay:
what the sales left after the goods, less rent, wages and the other bills. Days that the shop has
not had yet go by the plan, as weekly_spending does it. A month of that is the pay, and never more
than the owner lives on. Who takes money as it comes looks at no books, here as elsewhere.

No number here is new. docs/world/PAY-BY-BOOKS.md has the why and what it changed.
"""

from dataclasses import dataclass, replace
from math import isfinite

from .owner_pay import LOOKS_BACK_DAYS, OwnerPay

A_MONTH = 365 / 12


@dataclass(frozen=True, slots=True)
class PayPlan:
    """What one owner lives on, and what a month leaves by the plan of the first day, in cents."""

    lives_on_cents: float
    planned_cents: float

    def __post_init__(self) -> None:
        if not 0 <= self.lives_on_cents < float("inf") or not isfinite(self.planned_cents):
            raise ValueError("a pay goes by what somebody lives on and by a plan, in cents")


def pay_by_books(plan: PayPlan, rule: OwnerPay, days: int, left_cents: int) -> OwnerPay:
    """The same owner with the pay that the books allow tonight.

    days is how many of the last LOOKS_BACK_DAYS the shop has had, and left_cents what those days
    left, as for takes_nothing.
    """
    if type(days) is not int or not 0 <= days <= LOOKS_BACK_DAYS or type(left_cents) is not int:
        raise ValueError("impossible books")
    if rule.kind == "as it comes":
        return rule
    to_come = plan.planned_cents * (LOOKS_BACK_DAYS - days) / A_MONTH
    a_month = (left_cents + to_come) * A_MONTH / LOOKS_BACK_DAYS
    # In whole tens, as it was drawn.
    return replace(rule, pay_cents=int(min(plan.lives_on_cents, max(0.0, a_month)) / 1000) * 1000)
