"""Brands that raise their prices with a new season's list.

Off by default. Without it a style costs the shop and its customers the same on every day of a run,
and a style that comes after a year is as dear as if it had come on the first day.

A brand sends a new list once or twice a year. Some of its styles are a little dearer on it: mostly
the new ones, and far less often those that carry on. In a year of tariffs that is many more, at
every brand at once. Nothing gets cheaper again.

The founders said: once or twice a year, 3 to 7% on some styles, 1 to 2% a year on average, 3 to 4%
in a year of tariffs, and far less for what carries on. Every other number is OUR ASSUMPTION. None
was measured in a store or taken from a dataset. docs/world/PRICE-RISES.md says why each is what it
is.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, timedelta
from fractions import Fraction
from functools import lru_cache
from random import Random
from typing import Final

from .catalog_habits import CatalogHabits

TWICE: Final = 0.5  # of brands send two lists a year
SPRING: Final = (0, 58)  # the day of the year on which the list for spring is good: January and
FALL: Final = (181, 242)  # February, and for fall: July and August
BY_PERCENT: Final = (3, 7)  # what one style goes up by at a time
# Of a brand's new styles, how many are dearer than a year before. At 5% each that is 1 to 2% a year
# for all of them together, and 3 to 4% in a year of tariffs.
DEARER: Final = (0.2, 0.4)
DEARER_TARIFFS: Final = (0.6, 0.8)
TARIFFS: Final = 0.2  # of years are years of tariffs
CARRIES_ON: Final = 0.25  # times as often, for a style that the shops have already


@dataclass(frozen=True, slots=True)
class PriceList:
    """When one brand's new prices begin, as days of the year from 0, and how many styles go up."""

    days: tuple[int, ...]
    dearer: float  # of its new styles in a usual year
    dearer_tariffs: float  # and in a year of tariffs


@dataclass(frozen=True, slots=True)
class Rise:
    """From this day on one style is dearer by so many hundredths of a percent."""

    day: date
    bps: int


@lru_cache(maxsize=4096)
def price_list(seed: int, supplier_id: str) -> PriceList:
    """One brand's draw, the same for all its stores and for the whole run."""
    if not isinstance(supplier_id, str) or not supplier_id.strip():
        raise ValueError("missing supplier identity")

    def draw(name: str) -> Random:
        return Random(f"price-list-v1/{seed}/{supplier_id}/{name}")

    days = [draw("spring").randint(*SPRING), draw("fall").randint(*FALL)]
    if draw("twice").random() >= TWICE:
        days = [draw("which").choice(days)]
    place = draw("dearer").random()
    usual, tariffs = (low + place * (high - low) for low, high in (DEARER, DEARER_TARIFFS))
    return PriceList(tuple(days), usual, tariffs)


def year_of_tariffs(seed: int, year: int) -> bool:
    """Whether everything that comes from abroad gets dearer in this year, at every brand."""
    return Random(f"tariffs-v1/{seed}/{year}").random() < TARIFFS


def rises(
    seed: int,
    store_id: str,
    style_id: str,
    supplier_id: str,
    launch: date,
    *,
    first_day: date,
    days: int,
) -> tuple[Rise, ...]:
    """Every time that one style gets dearer within a run, the first one first.

    What a style costs is drawn as of first_day. One that comes later is on a newer list by then,
    so a rise can be before its launch. From the launch on it is a style that carries on.
    """
    rule, found = price_list(seed, supplier_id), []
    until = first_day + timedelta(days=days)
    for year in range(first_day.year, until.year + 1):
        a_year = rule.dearer_tariffs if year_of_tariffs(seed, year) else rule.dearer
        for number in rule.days:
            day = date(year, 1, 1) + timedelta(days=number)
            if not first_day < day < until:
                continue
            chance = a_year / len(rule.days) * (1 if day <= launch else CARRIES_ON)
            luck = Random(f"price-rise-v1/{seed}/{store_id}/{style_id}/{day}")
            if luck.random() < chance:
                low, high = BY_PERCENT
                found.append(Rise(day, luck.randint(100 * low, 100 * high)))
    return tuple(found)


def cost_on(cents: int, found: Iterable[Rise], day: date) -> int:
    """What the shop pays for one if it orders on this day. cents is as of the first day."""
    cost = Fraction(cents)
    for rise in found:
        if rise.day <= day:
            cost = cost * (10_000 + rise.bps) / 10_000
    return round(cost)


def price_on(cents: int, found: Iterable[Rise], day: date, habits: CatalogHabits) -> int:
    """What the tag says on this day, before any discount. cents is as of the first day.

    The brand says what it should cost, and the shop goes there in steps of its own: whole dollars,
    or the larger steps in which it prices what is dear. So a price keeps its ending.
    """
    for rise in found:
        if rise.day <= day:
            whole = habits.whole_from_cents
            step = 100 if whole is None or cents < whole else habits.whole_step_cents
            cents += round(Fraction(cents * rise.bps, 10_000 * step)) * step
    return cents
