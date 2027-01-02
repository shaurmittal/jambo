"""Winters that are not alike: the day of the first snow, and a December without any.

Off by default. Without it a mild winter takes some 15 of 100 from what goods for the cold sell
(goods.py), and a hard one brings as much. Then hardly anybody can be caught with their boots.

With it goods for the cold wait for the first snow, or where there is none for the first great rain.
For three weeks after it many more people want them. Three kinds of winter come:

- a full one, with the snow of every year;
- a light one, whose ground is bare at Christmas. There is little snow, and it brings half as much;
- once in a generation one without any snow before the new year. Far fewer want such goods then.

Which it is is for a whole region, and goes by the same warmth as all its weather (place.py). But
where winters are harder the same one is a full one sooner: Ottawa is white when Toronto is not.

Over many winters goods for the cold sell as much as without this. So it adds no trade, it makes the
year a bet.

Ishnoor said on 2 January 2027 (docs/realism-rebuild/17-founder-answers-2-january.md, and 18 for how
often): two to four times as much in the first three weeks of snow, 40 to 60 of 100 less in a
December without. No snow at all before January in 3 to 5 winters of 100, and bare ground or very
little in 4 to 6 of 10 in the south of Ontario, fewer in colder towns. For rain 1.8 to 2.5 times.
How much of it one style feels and what a light winter brings is OUR ASSUMPTION.
docs/world/WINTERS.md says why each is what it is.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache
from math import exp, log
from random import Random
from statistics import NormalDist
from typing import Final

from .place import season_lean

USUALLY: Final = (11, 18)  # the middle of the trade's first snow
DAYS_BY_WARMTH: Final = 12  # later, for a winter that is warmer by one spread
DAYS_BY_LUCK: Final = 5
# Of all winters, the warmest so many have no snow before January.
NO_SNOW: Final = 0.04
# And so many more have little, where winters are as in Toronto and where they are as in Ottawa.
LITTLE_SNOW: Final = (0.55, 0.25)
AS_IN: Final = (0.7, 1.0)  # how hard the winters of those two are (climate.py)
HALF_AS_MUCH: Final = 0.5  # of the power, in a winter with little snow
LATE_DAYS: Final = (1, 35)  # into the new year
MORE: Final = (2.0, 4.0)  # times as many want such goods, by ratio
SNOW_DAYS: Final = 21
FADES_DAYS: Final = 7
LESS: Final = (0.4, 0.6)  # fewer want them while December has no snow
MISSED_FROM: Final = (12, 1)
RAIN: Final = 0.7  # of the power, where it only rains: 2.8 to the power 0.7 is about 2.1
FEELS: Final = (0.2, 1.0)  # a style. A lined boot feels all of it, and a cardigan little
# The season over which a normal winter comes to the same, in days.
SEASON: Final = 150


@dataclass(frozen=True, slots=True)
class Winter:
    """One winter of one region. Hidden until it is there."""

    first: date
    warmer: float  # the share of all winters that are colder than this one
    more: float
    less: float


@lru_cache(maxsize=4096)
def winter_of(seed: int, region: str, year: int) -> Winter:
    """The winter that begins in the autumn of this year."""

    def draw(name: str) -> Random:
        return Random(f"winters-v1/{seed}/{region}/{year}/{name}")

    lean = season_lean(seed, region, year, "cold-half")
    warmer = NormalDist().cdf(lean)
    if warmer > 1 - NO_SNOW:
        first = date(year, 12, 31) + timedelta(days=draw("late").randint(*LATE_DAYS))
    else:
        days = DAYS_BY_WARMTH * lean + draw("luck").gauss(0, DAYS_BY_LUCK)
        first = date(year, *USUALLY) + timedelta(days=round(max(-30.0, min(40.0, days))))
    more = exp(draw("more").uniform(*(log(end) for end in MORE)))
    return Winter(first, warmer, more, draw("less").uniform(*LESS))


def how_a_style_feels(seed: int, store_id: str, style_id: str, hard: float) -> float:
    """The power with which one style feels the snow, in a shop with winters so hard (0 to 1)."""
    own = Random(f"winters-style-v1/{seed}/{store_id}/{style_id}").uniform(*FEELS)
    return own * (RAIN + (1 - RAIN) * min(1.0, max(0.0, hard)))


def little_snow(hard: float) -> float:
    """How many winters of a place have little snow before January or none."""
    low, high = AS_IN
    part = min(1.0, max(0.0, (hard - low) / (high - low)))
    return LITTLE_SNOW[0] + part * (LITTLE_SNOW[1] - LITTLE_SNOW[0]) + NO_SNOW


def _in_a_usual_one(feels: float, hard: float) -> float:
    """What every day has less, so that the snow of many winters together adds no trade."""
    usual = exp(sum(log(end) for end in MORE) / 2)
    light = little_snow(hard)
    brings = light * usual ** (feels * HALF_AS_MUCH) + (1 - light) * usual**feels
    snow = SNOW_DAYS + FADES_DAYS / 2
    return SEASON / (SEASON - snow + snow * brings)


def snow_factor(seed: int, region: str, day: date, feels: float, hard: float) -> float:
    """How many times as many want a style for the cold today, for the snow or for want of it."""
    year = day.year if day.month >= 8 else day.year - 1
    winter = winter_of(seed, region, year)
    since = (day - winter.first).days
    calm = _in_a_usual_one(feels, hard)
    if since < 0:
        missed = winter.first.year > year and day >= date(year, *MISSED_FROM)
        return calm * ((1 - winter.less) ** feels if missed else 1.0)
    fades = min(1.0, max(0.0, 1 - (since - SNOW_DAYS + 1) / FADES_DAYS))
    light = winter.warmer > 1 - little_snow(hard)
    return calm * winter.more ** (feels * fades * (HALF_AS_MUCH if light else 1.0))
