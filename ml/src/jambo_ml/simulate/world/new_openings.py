"""What a shop that opened today does not have yet: people who know it, an owner who knows its
sales, and money to take out.

Off by default. Without it every shop is the same half-new shop. As many come on its first day as
ever will, its owner may think that twice as many come, and in the first January they take home what
Christmas left over, although the shop had no Christmas.

Which shops are new openings is costs_of_sales.is_new_opening. To a new one fewer people come at
first, and its owner takes no pay for some months and nothing home for a year. In a shop that exists
already the owner has seen how many come, and is seldom far off.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset. The founders
said that our shops are a mix of the two. docs/world/NEW-OPENINGS.md says why each is what it is.
"""

from dataclasses import dataclass, replace
from datetime import date
from random import Random
from typing import Final

from .catalog_habits import CatalogHabits
from .costs_of_sales import is_new_opening

# Of the people who come once the shop is known, those who come on its first day.
COME_AT_FIRST: Final = (0.3, 1.0)
KNOWN_AFTER_DAYS: Final = (90, 540)
# Of new owners take a pay from the first month on. The others wait up to this many days.
PAID_AT_ONCE: Final = 0.3
NO_PAY_DAYS: Final = (60, 365)
NOTHING_HOME_DAYS: Final = 365
# How much of a wrong guess at the number of shoppers is left once an owner has seen them come, and
# how much of an eye for what sells there is before.
STILL_WRONG: Final = 0.35
NEW_EYE: Final = 0.5


@dataclass(frozen=True, slots=True)
class NewOpening:
    """How one new shop begins. Its owner knows the last of the three."""

    come_at_first: float
    known_after_days: int
    no_pay_days: int

    def __post_init__(self) -> None:
        if (
            type(self.come_at_first) not in (int, float)
            or not 0 <= self.come_at_first <= 1
            or type(self.known_after_days) is not int
            or self.known_after_days < 1
            or type(self.no_pay_days) is not int
            or self.no_pay_days < 0
        ):
            raise ValueError(f"impossible new opening: {self!r}")


def new_opening(seed: int, store_id: str) -> NewOpening | None:
    """How this shop begins, or None for one that exists already. The same for the whole run."""
    if not is_new_opening(seed, store_id):
        return None

    def draw(name: str) -> Random:
        return Random(f"new-opening-v1/{seed}/{store_id}/{name}")

    pay = draw("pay")
    return NewOpening(
        come_at_first=draw("at-first").uniform(*COME_AT_FIRST),
        known_after_days=draw("known").randint(*KNOWN_AFTER_DAYS),
        no_pay_days=0 if pay.random() < PAID_AT_ONCE else pay.randint(*NO_PAY_DAYS),
    )


def share_that_knows(rule: NewOpening | None, first_day: date, day: date) -> float:
    """How many of the people who will come one day come on this one, from 0 to 1."""
    if day < first_day:
        raise ValueError("the shop is not open yet")
    if rule is None:
        return 1.0
    known = min(1.0, (day - first_day).days / rule.known_after_days)
    return rule.come_at_first + (1 - rule.come_at_first) * known


def what_the_owner_knows(rule: NewOpening | None, habits: CatalogHabits) -> CatalogHabits:
    """The habits an owner buys the opening stock with.

    Who has a shop already has seen how many come. Who opens one has not, and has a poorer eye for
    what these shoppers like. All else stays.
    """
    if rule is None:
        return replace(habits, traffic_guess=habits.traffic_guess**STILL_WRONG)
    return replace(habits, eye=None if habits.eye is None else habits.eye * NEW_EYE)


def takes_a_pay(rule: NewOpening | None, first_day: date, day: date) -> bool:
    """Whether the owner pays themselves yet."""
    return rule is None or (day - first_day).days >= rule.no_pay_days


def takes_home(rule: NewOpening | None, first_day: date, day: date) -> bool:
    """Whether the owner takes home what is over yet. Nobody does in the first year."""
    return rule is None or (day - first_day).days >= NOTHING_HOME_DAYS
