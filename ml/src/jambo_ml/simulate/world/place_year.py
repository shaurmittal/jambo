"""The twelve months of one shop, by where it stands and what it sells.

Off by default. Without it two shops in three have a wave over the year whose best day is any day at
all (traffic.py), so a shop can be at its busiest in March for no reason, in Toronto as in
Los Angeles, and its owner never hears of it: season_view.py knows nothing of that wave.

With it there is no such wave. A shop's months follow the place. Ishnoor gave twelve numbers for
the Bay Area and twelve for Toronto and Waterloo (2 January 2027,
docs/realism-rebuild/17-founder-answers-2-january.md), as the middle of ranges and a direction to
start from. They lean on the US Census months of shoe shops, where December is twice January. A shop
between the two has something between them, by how hard its winters are (climate.py). February goes
by the country: refunds come in the USA, and in Canada the money goes into pensions.

The holidays of calendar.py stay as they are and shape the days. What is here moves whole months.
How far shops lie apart, how many stand at a campus and how many sell for running or for occasions
is OUR ASSUMPTION. docs/world/PLACE-YEAR.md says why each is what it is.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache
from math import exp, isfinite, log
from random import Random
from typing import Final

from .business import Store

Months = tuple[float, ...]

MILD: Final[Months] = (0.70, 0.78, 0.92, 0.98, 1.02, 1.00, 0.96, 1.12, 1.06, 1.00, 1.10, 1.36)
HARD: Final[Months] = (0.66, 0.64, 0.80, 0.92, 1.06, 1.04, 0.98, 1.14, 1.12, 1.04, 1.18, 1.42)
# The numbers are what a whole month sells against a mean month, so a short February is already low
# in them. A day of it is what has to come out of them (_a_day).
DAYS: Final[Months] = (31, 28.25, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31)
# One shop feels its year more than another: 1 is as above, and 0.5 a shop that is nearly flat.
FEELS: Final = (0.5, 1.5)
OWN_MONTHS: Final = 0.06  # how far a month of one shop is off for reasons of its own
# What some shops sell moves their months. Directions are the founder's, the sizes are ours.
RUNNING: Final[Months] = (0.90, 0.95, 1.15, 1.20, 1.15, 1.00, 1.10, 1.12, 1.08, 0.95, 0.85, 0.75)
OCCASIONS: Final[Months] = (0.95, 1.00, 1.05, 1.15, 1.15, 1.00, 0.85, 0.85, 1.10, 1.08, 0.98, 0.95)
RUNS: Final = 0.2  # of the shoe shops
DRESSES: Final = 0.4  # of the clothing shops
# A campus empties. With two terms from late May to the middle of August and around the new year.
TWO_TERMS: Final[Months] = (1.00, 1.05, 1.05, 1.05, 0.85, 0.65, 0.65, 1.15, 1.30, 1.10, 1.05, 0.80)
# With three, as in Waterloo, people move in three times and nobody is ever all gone.
THREE_TERMS: Final[Months] = (
    1.12,
    0.98,
    0.98,
    0.92,
    1.10,
    0.98,
    0.98,
    0.92,
    1.20,
    1.00,
    1.00,
    0.85,
)
AT_A_CAMPUS: Final = 0.08  # of the shops
HAS_THREE: Final = 0.25  # of those in Canada


def _level(months: Sequence[float]) -> Months:
    """The same months with a mean of 1."""
    mean = sum(months) / len(months)
    return tuple(month / mean for month in months)


def _a_day(months: Sequence[float]) -> Months:
    """What a day of each month has, of months that are given whole."""
    return _level([month / days for month, days in zip(months, DAYS, strict=True)])


def _is_a_year(months: Sequence[float]) -> bool:
    return len(months) == 12 and all(isfinite(month) and month > 0 for month in months)


@dataclass(frozen=True, slots=True)
class PlaceYear:
    """What a mean day of each month is in one shop, against its own mean day. Hidden."""

    months: Months  # with its holidays in them
    usual: Months  # of a middling shop in this place, which everybody in the trade knows
    sells_for: str | None  # "running", "occasions" or nothing of the kind
    campus: str | None  # "two terms", "three terms" or none

    def __post_init__(self) -> None:
        if not (_is_a_year(self.months) and _is_a_year(self.usual)):
            raise ValueError(f"impossible year of a place: {self!r}")


def usual_months(winter: float, currency: str) -> Months:
    """A mean day of each month in a middling shop where the winters are so hard, from 0 to 1."""
    return _a_day(_whole_months(winter, currency))


def _whole_months(winter: float, currency: str) -> Months:
    if not isfinite(winter) or not 0 <= winter <= 1:
        raise ValueError(f"impossible winter: {winter!r}")
    months = [exp((1 - winter) * log(a) + winter * log(b)) for a, b in zip(MILD, HARD, strict=True)]
    months[1] = (MILD if currency == "USD" else HARD)[1]
    return _level(months)


def place_year(seed: int, store: Store, winter: float) -> PlaceYear:
    """One shop's draw, the same for the whole run. Each part has a stream of its own."""

    def draw(name: str) -> Random:
        return Random(f"place-year-v1/{seed}/{store.store_id}/{name}")

    usual = _whole_months(winter, store.currency)
    feels = draw("feels").uniform(*FEELS)
    own = draw("own")
    months = [month**feels * exp(own.gauss(0, OWN_MONTHS)) for month in usual]
    sells_for, campus = None, None
    lot = draw("sells_for").random()
    if store.segment == "footwear" and lot < RUNS:
        sells_for, by = "running", RUNNING
    elif store.segment != "footwear" and lot < DRESSES:
        sells_for, by = "occasions", OCCASIONS
    if sells_for is not None:
        months = [month * more for month, more in zip(months, by, strict=True)]
    if draw("campus").random() < AT_A_CAMPUS:
        three = store.currency == "CAD" and draw("terms").random() < HAS_THREE
        campus, by = ("three terms", THREE_TERMS) if three else ("two terms", TWO_TERMS)
        months = [month * more for month, more in zip(months, by, strict=True)]
    return PlaceYear(_a_day(months), _a_day(usual), sells_for, campus)


def left_for_the_months(of_holidays: Sequence[float], months: Sequence[float]) -> Months:
    """What has to come on top of a shop's holidays so that its months are these."""
    if not (_is_a_year(of_holidays) and _is_a_year(months)):
        raise ValueError("a year has twelve months above nothing")
    return tuple(month / has for month, has in zip(months, of_holidays, strict=True))


@lru_cache(maxsize=4096)
def _middles(day: date) -> tuple[int, int, float]:
    """The two months whose middles lie around a day, and how far it is from one to the other."""
    begins = day.replace(day=15)
    if day < begins:
        begins = (begins - timedelta(days=20)).replace(day=15)
    ends = (begins + timedelta(days=20)).replace(day=15)
    return begins.month - 1, ends.month - 1, (day - begins).days / (ends - begins).days


def month_factor(months: Months, day: date) -> float:
    """What the months do to this day. It goes evenly from the middle of one to the next."""
    this, later, done = _middles(day)
    return months[this] ** (1 - done) * months[later] ** done
