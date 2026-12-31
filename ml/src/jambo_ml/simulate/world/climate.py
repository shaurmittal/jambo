"""How hard the winters are where a shop stands, and when school begins there.

Off by default. Without it every shop minds the weather alike, and half of all goods that go with a
season are for the cold, in Los Angeles as in Toronto.

A time zone is wide, so shops in one differ: Miami and Boston have the same clock. Whoever has hard
winters sells more goods for the cold, and a cold week moves more of its shoppers. The weather
itself (place.py) stays the same for all shops of a region.

Hidden, but for what anybody can see: which goods the shop carries, and when school begins.
Every number is OUR ASSUMPTION, from general knowledge of the map, and none is looked up or fitted.
docs/world/DEPARTMENTS.md says why each is what it is.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from math import isfinite
from random import Random
from types import MappingProxyType
from typing import Final

from .business import Store

# From 0, no winter at all, to 1, the hardest that a shop of these regions has.
WINTERS: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {
        "America/Los_Angeles": (0.0, 0.5),  # San Diego to Seattle
        "America/New_York": (0.1, 0.9),  # Miami to Vermont
        "America/Toronto": (0.7, 1.0),
        "America/Vancouver": (0.3, 0.6),
    }
)
# Of the styles that go with a season, those for the cold: without a winter, and with the hardest.
FOR_THE_COLD: Final = (0.2, 0.65)
# What a warm or a cold spell does to the wish for such goods, against a shop in the middle.
MINDS_IT: Final = (0.4, 1.6)
# School begins here on the day after Labour Day. In the United States each district has its own.
AFTER_LABOR_DAY: Final = frozenset({"America/Toronto", "America/Vancouver"})
FIRST_SCHOOL_DAYS: Final = ((8, 5), (9, 8))


@dataclass(frozen=True, slots=True)
class Climate:
    """What the place of one shop does to its goods that go with a season."""

    winter: float

    def __post_init__(self) -> None:
        if not isfinite(self.winter) or not 0 <= self.winter <= 1:
            raise ValueError(f"impossible winter: {self!r}")

    @property
    def for_the_cold(self) -> float:
        """Of the styles that go with a season, how many are for the cold."""
        return _between(FOR_THE_COLD, self.winter)

    @property
    def minds_it(self) -> float:
        """How many times as much as a middling shop this one feels a warm or a cold day."""
        return _between(MINDS_IT, self.winter)


def _between(ends: tuple[float, float], part: float) -> float:
    low, high = ends
    return low + (high - low) * part


def climate(seed: int, store: Store) -> Climate:
    """The winters of one shop, the same for good."""
    if store.timezone not in WINTERS:
        raise ValueError(f"nobody has said how the winters are in {store.timezone}")
    draw = Random(f"climate-v1/{seed}/{store.store_id}")
    return Climate(draw.uniform(*WINTERS[store.timezone]))


def labor_day(year: int) -> date:
    """The first Monday of September, in both countries."""
    first = date(year, 9, 1)
    return first + timedelta(days=-first.weekday() % 7)


def school_begins(seed: int, store: Store, year: int) -> date:
    """The first day of school where the shop is. About the same day every year."""
    if store.timezone not in WINTERS:
        raise ValueError(f"nobody has said when school begins in {store.timezone}")
    if store.timezone in AFTER_LABOR_DAY:
        return labor_day(year) + timedelta(days=1)
    first, last = (date(year, *day) for day in FIRST_SCHOOL_DAYS)
    draw = Random(f"school-begins-v1/{seed}/{store.store_id}")
    day = first + timedelta(days=draw.randint(0, (last - first).days))
    # Never on a weekend, and never on the holiday.
    while day.weekday() >= 5 or day == labor_day(year):
        day += timedelta(days=1)
    return day
