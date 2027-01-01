"""What breaks: repair bills that nobody planned for, and now and then a shop shut for days.

Off by default. Without it every bill of a shop comes on a day that its owner knew.

A few times a year something has to be repaired at once: the heating, a pipe, a lock, the till.
Seldom the building itself cannot be used (water, fire next door, no power), and the shop is shut
for some days in a row and pays a part of the damage itself.

It makes no shop dearer. What a usual year of this costs comes off the rent, which was drawn to be
all that it costs to be there (stock_costs.without_keeping does the same). So only the day changes
on which the money is needed, and the days on which nothing is sold are new.

What was found outside: a firm that handles repairs for American chains reports 1,100 to 1,300
dollars for a usual invoice, and one insurer 34,600 for a usual claim for water, of which most is
insured. Nobody was found who counts them for small shops. How often, how long and what the owner
pays are OUR ASSUMPTION (docs/world/THE-STREET.md). Not in it: stock that is ruined or stolen in one
night.
"""

from collections.abc import Iterator
from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache
from math import exp, log
from random import Random
from typing import Final

REPAIRS_A_YEAR: Final = (0.5, 5.0)  # mostly few, for half as many are as likely as twice as many
REPAIR_CENTS: Final = (250_00, 4_000_00)  # one bill, likewise
MOST_OF_A_RENT: Final = 1.0  # no single repair is dearer than this many months of rent
A_USUAL_RENT: Final = 0.08  # of sales, for the same limit where nobody pays any
SHUT_A_YEAR: Final = 0.06  # chance that the building cannot be used for some days
SHUT_DAYS: Final = (2, 14)
SHUT_CENTS: Final = (500_00, 8_000_00)  # what the insurance leaves to the owner
SHUT_AT_MOST: Final = 3.0  # months of rent
RENT_KEEPS: Final = 0.6  # at least this share of the rent is for the walls
LAST_DAY: Final = 28  # a day that every month has


def _middle(ends: tuple[float, float]) -> float:
    """The average of a draw by ratio between these ends."""
    low, high = ends
    return (high - low) / log(high / low)


def _by_ratio(luck: Random, ends: tuple[float, float]) -> float:
    return exp(luck.uniform(*map(log, ends)))


@dataclass(frozen=True, slots=True)
class Mishaps:
    """How often things break in one shop. Hidden: the owner sees the bills."""

    repairs_a_year: float
    shut_a_year: float = SHUT_A_YEAR

    def __post_init__(self) -> None:
        if not 0 <= self.repairs_a_year <= 12 or not 0 <= self.shut_a_year <= 1:
            raise ValueError(f"impossible mishaps: {self!r}")


@dataclass(frozen=True, slots=True)
class Mishap:
    day: date
    cents: int  # before what the rent allows (repair_bills)
    shut_days: int = 0  # from that day on


def mishaps(seed: int, store_id: str) -> Mishaps:
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    luck = Random(f"mishaps-v1/{seed}/{store_id}/often")
    return Mishaps(repairs_a_year=round(_by_ratio(luck, REPAIRS_A_YEAR), 3))


@lru_cache(maxsize=4096)
def _of_a_month(rule: Mishaps, seed: int, store_id: str, year: int, month: int) -> tuple:
    """At most one repair and one shut building in a month."""
    found = []
    luck = Random(f"mishaps-v1/{seed}/{store_id}/repair/{year}-{month}")
    if luck.random() < rule.repairs_a_year / 12:
        day = date(year, month, luck.randint(1, LAST_DAY))
        found.append(Mishap(day, round(_by_ratio(luck, REPAIR_CENTS))))
    luck = Random(f"mishaps-v1/{seed}/{store_id}/building/{year}-{month}")
    if luck.random() < rule.shut_a_year / 12:
        day = date(year, month, luck.randint(1, LAST_DAY))
        found.append(Mishap(day, round(_by_ratio(luck, SHUT_CENTS)), luck.randint(*SHUT_DAYS)))
    return tuple(found)


def _lately(rule: Mishaps, seed: int, store_id: str, day: date) -> Iterator[Mishap]:
    """Those of this month and the one before it."""
    for one in (day, day.replace(day=1) - timedelta(days=1)):
        yield from _of_a_month(rule, seed, store_id, one.year, one.month)


def is_shut(rule: Mishaps, seed: int, store_id: str, day: date) -> bool:
    """Whether the shop cannot open today because of the building."""
    return any(
        0 <= (day - one.day).days < one.shut_days for one in _lately(rule, seed, store_id, day)
    )


def repair_bills(
    rule: Mishaps, seed: int, store_id: str, day: date, *, rent_cents: int
) -> list[tuple[str, int]]:
    """Who wants how much today. A small shop has small damage, so the rent is a limit."""
    due = [
        ("premises/damage", min(one.cents, round(SHUT_AT_MOST * rent_cents)))
        if one.shut_days
        else ("premises/repair", min(one.cents, round(MOST_OF_A_RENT * rent_cents)))
        for one in _of_a_month(rule, seed, store_id, day.year, day.month)
        if one.day == day
    ]
    return [(name, cents) for name, cents in due if cents > 0]


def usual_month_cents(rule: Mishaps, rent_cents: int) -> int:
    """What all of it costs in a usual month, a little too much where the rent is a limit."""
    repair = min(_middle(REPAIR_CENTS), MOST_OF_A_RENT * rent_cents)
    damage = min(_middle(SHUT_CENTS), SHUT_AT_MOST * rent_cents)
    return round((rule.repairs_a_year * repair + rule.shut_a_year * damage) / 12)


def rent_without(rule: Mishaps, rent_cents: int) -> int:
    """The rent of the same shop when what breaks is billed on its own."""
    return max(round(rent_cents * RENT_KEEPS), rent_cents - usual_month_cents(rule, rent_cents))
