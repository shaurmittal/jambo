"""Owners who look at the books, and cut the hours of their staff when the store loses money.

Off by default. Without it the wages are for ever what the owner hoped to need on the first day.
A store that earns half of that pays for all of it, until its money is gone.

Every few weeks the owner puts what the store earned beside what it owed. It goes by the store's own
records and by nothing else. Rent stays, for that is a contract.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/CUTS-HOURS.md says why each is what it is.
"""

from dataclasses import dataclass, replace
from datetime import date
from random import Random
from typing import Final

from .fixed_costs import FixedCosts

NEVER_LOOKS: Final = 0.3  # of owners, as every owner today
LOOK_EVERY_DAYS: Final = (28, 91)
# What is taken off the usual hours after a loss, and given back when there is money for it again.
STEP_BPS: Final = (500, 3000)
# The least that keeps the door open, of the usual hours.
LEAST_BPS: Final = (3000, 9000)
ALL: Final = 10_000


@dataclass(frozen=True, slots=True)
class CutsHours:
    """How one owner sets the hours by what the store earns."""

    look_every_days: int | None  # None: never
    step_bps: int
    least_bps: int

    def __post_init__(self) -> None:
        if (
            (self.look_every_days is not None and type(self.look_every_days) is not int)
            or (self.look_every_days is not None and self.look_every_days < 1)
            or any(type(n) is not int or not 1 <= n <= ALL for n in (self.step_bps, self.least_bps))
        ):
            raise ValueError(f"impossible way to cut hours: {self!r}")


@dataclass(frozen=True, slots=True)
class Books:
    """What the store's own books say of the days since the owner last looked."""

    earned_cents: int  # sales less refunds, less what the goods had cost
    owed_cents: int  # rent, wages and all else that fell due, but no bill for goods
    wages_cents: int  # the part of it that was for the staff

    def __post_init__(self) -> None:
        if not 0 <= self.wages_cents <= self.owed_cents:
            raise ValueError(f"impossible books: {self!r}")


def cuts_hours(seed: int, store_id: str) -> CutsHours:
    """One owner's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"cuts-hours-v1/{seed}/{store_id}/{name}")

    never = draw("never-looks").random() < NEVER_LOOKS
    return CutsHours(
        look_every_days=None if never else draw("look-every").randint(*LOOK_EVERY_DAYS),
        step_bps=draw("step").randint(*STEP_BPS),
        least_bps=draw("least").randint(*LEAST_BPS),
    )


def looks_tonight(rule: CutsHours, first_day: date, day: date) -> bool:
    """Whether the owner takes the books out tonight. Never before one whole stretch of days."""
    days = (day - first_day).days
    return rule.look_every_days is not None and days > 0 and days % rule.look_every_days == 0


def hours_from_now_on(rule: CutsHours, hours_bps: int, books: Books) -> int:
    """The hours after a look at the books, of the usual ones. 10,000 is all of them.

    A loss takes a step off. A step comes back once the store would have earned enough to pay for
    it, so while the shop earns the same, an owner does not hire whom they send home at the next
    look. Sales do go up and down, and the hours then follow them.
    """
    if not rule.least_bps <= hours_bps <= ALL:
        raise ValueError(f"impossible hours: {hours_bps!r}")
    left = books.earned_cents - books.owed_cents
    if left < 0:
        return max(rule.least_bps, hours_bps - rule.step_bps)
    more = min(ALL, hours_bps + rule.step_bps)
    costs_more = books.wages_cents * (more - hours_bps) / hours_bps
    return more if left >= costs_more else hours_bps


def with_hours(costs: FixedCosts, hours_bps: int) -> FixedCosts:
    """The same rent and wages for these hours."""
    return replace(costs, wages_cents=round(costs.wages_cents * hours_bps / ALL))
