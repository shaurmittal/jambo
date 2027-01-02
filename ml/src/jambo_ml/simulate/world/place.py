"""What the shops of one region share: weather that comes in spells, and good and bad weeks.

Weather used to be a fresh draw every three days, so a fortnight of rain was luck and a warm
autumn could not happen. Here every day leans on the days before it, and every season of a year
has a lean of its own. The same series says how many people come and which goods they want.

Every number is OUR ASSUMPTION unless a comment names a source.
"""

from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from math import exp, isfinite, sqrt
from random import Random
from typing import Final

# How much of today's weather is still there tomorrow. At 0.8 a spell lasts about a week.
KEEPS: Final = 0.8
# So far back nothing is left of a day: 0.8 to the power 30 is one part in a thousand.
LOOKS_BACK: Final = 30
# A whole season is warmer or colder than usual by this much of a day's ordinary spread.
SEASON_LEAN: Final = 0.5
# The trade of a region goes up and down by the month. The spread of a month, on a log scale.
TRADE_SPREAD: Final = 0.06


@lru_cache(maxsize=65536)
def _news(seed: int, region: str, what: str, day: int) -> float:
    return Random(f"place-v1/{seed}/{region}/{what}/{day}").gauss(0, 1)


def _spells(seed: int, region: str, what: str, day: date) -> float:
    """A number with spread 1 that changes a little every day. It needs no day before it."""
    last = day.toordinal()
    return sqrt(1 - KEEPS**2) * sum(
        KEEPS**back * _news(seed, region, what, last - back) for back in range(LOOKS_BACK)
    )


def _half_year(day: date) -> tuple[int, str]:
    """The cold half is October to March, and goes by the year in which it began."""
    if 4 <= day.month <= 9:
        return day.year, "warm-half"
    return (day.year if day.month >= 10 else day.year - 1), "cold-half"


@lru_cache(maxsize=4096)
def season_lean(seed: int, region: str, year: int, half: str) -> float:
    """How much warmer than usual this half-year is. Below 0 it is colder. Spread 1."""
    return Random(f"season-lean-v1/{seed}/{region}/{year}/{half}").gauss(0, 1)


@lru_cache(maxsize=8192)
def warmth(seed: int, region: str, day: date) -> float:
    """How much warmer than usual for the time of the year this day is. Spread about 1."""
    return _spells(seed, region, "warmth", day) + SEASON_LEAN * season_lean(
        seed, region, *_half_year(day)
    )


def warm_spell(seed: int, region: str, day: date) -> float:
    """The same without how warm the whole half-year is: only the days."""
    return _spells(seed, region, "warmth", day)


@lru_cache(maxsize=8192)
def fair_weather(seed: int, region: str, day: date) -> float:
    """From -1, nobody goes out, to 1, everybody does. In spells, and even over a year."""
    drawn = _spells(seed, region, "fair", day)
    # The part of a bell curve below the number, which is even from 0 to 1.
    below = 1 / (1 + exp(-1.702 * drawn))
    return 2 * below - 1


@lru_cache(maxsize=4096)
def trade(seed: int, region: str, day: date) -> float:
    """How well all shops of a region do this week, against an ordinary one. About 1.

    It goes from the middle of one month to that of the next in a straight line.
    """

    def level(month: int) -> float:
        # A month leans on the two before it: a bad spring does not end on one day.
        parts = [
            weight * _news(seed, region, "trade", 10_000_000 + month - back)
            for back, weight in enumerate((0.8, 0.5, 0.33))
        ]
        return TRADE_SPREAD * sum(parts)

    months = day.year * 12 + day.month - 1 + (day.day - 15) / 30.44
    whole = int(months // 1)
    part = months - whole
    return exp((1 - part) * level(whole) + part * level(whole + 1))


@dataclass(frozen=True, slots=True)
class PlaceRule:
    """How much the weather and the trade of its region reach one shop."""

    trade_reach: float

    def __post_init__(self) -> None:
        if not isfinite(self.trade_reach) or not 0 <= self.trade_reach <= 2:
            raise ValueError(f"impossible reach: {self!r}")


def place_rule(seed: int, store_id: str) -> PlaceRule:
    if not store_id.strip():
        raise ValueError("missing store identity")
    return PlaceRule(Random(f"place-rule-v1/{seed}/{store_id}").uniform(0.4, 1.6))
