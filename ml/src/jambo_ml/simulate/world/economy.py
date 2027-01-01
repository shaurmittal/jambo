"""Good times and bad: a slump that a whole country shares, and what happens to one town.

Off by default. Without it the shops of a region share good and bad months (place.py), and no year
is better than another. Nobody loses a job, and nobody moves in.

A slump reaches a shop in two ways: fewer people come, and those who come look for cheaper shoes.
It reaches some shops more than others, and a few sell more in one, because people who used to buy
elsewhere now come to them. Beside it a town has luck of its own: a large employer leaves or comes.

FOUND OUTSIDE (docs/world/THE-STREET.md has the pages): how long slumps and good times last (NBER,
1945 to 2026) and how much less US shoe shops took in the slump of 2008 and 2009 (US Census).
Every other number is OUR ASSUMPTION. Hidden: a shop's records only show that fewer people come.
"""

from bisect import bisect_right
from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache
from math import exp, isfinite, log
from random import Random
from types import MappingProxyType
from typing import Final

A_MONTH: Final = 30.44
# Months, short ones being commoner. Twelve slumps since 1945 took 2 to 18, the times between 12 to
# 128. About one month in seven falls into one, and since 1945 it was one in eight.
SLUMP_MONTHS: Final = (6, 18)
GOOD_MONTHS: Final = (24, 128)
# What a shop like others takes less at the worst, on a log scale. US shoe shops took 5% less in
# 2009 than in 2008, and 10 to 12% less in the worst months. A slump may be milder or worse.
DEPTH: Final = (0.04, 0.18)
# Months until it is as before. In 2010 US shoe shops had made good what 2009 took from them.
RECOVERS_MONTHS: Final = (6, 24)
BEST: Final = (0.0, 0.05)  # above the usual when good times have lasted for long
RIPE_MONTHS: Final = 48  # and that is after so many months
# How much of the slump of the United States Canada has.
CANADA: Final = (0.5, 1.2)
# How much of it reaches one shop. One shop in ten gains from bad times.
REACH: Final = (0.3, 1.7)
GAINS: Final = 0.1
GAINS_REACH: Final = (-0.6, 0.0)
# Of what is lost, the part that is people who stay away. The others come and buy cheaper shoes.
STAY_AWAY: Final = (0.5, 0.9)
# What one tenth less on the log scale adds to how much people mind a price (lifecycle.py).
MINDS: Final = 0.5
_BEGINS: Final = date(1990, 1, 1)

# What happens to the town of one shop within two years, by the share of shops.
TOWN: Final[Mapping[str, tuple[float, tuple[float, float]]]] = MappingProxyType(
    {
        "an employer leaves": (0.12, (-0.2, -0.04)),
        "an employer comes": (0.08, (0.03, 0.12)),
        "new homes": (0.08, (0.03, 0.15)),
    }
)
WITHIN_DAYS: Final = (30, 760)  # of the first day
TOWN_SETS_IN: Final = (60, 365)
TOWN_FOR_GOOD: Final = 0.6
TOWN_LASTS: Final = (365, 1200)  # days until the others begin to fade, as slowly as they came


@dataclass(frozen=True, slots=True)
class Spell:
    """One slump and the good times after it."""

    begins: date
    ends: date  # when it is at its worst
    depth: float
    recovers_days: int
    best: float  # of the good times that follow


@dataclass(frozen=True, slots=True)
class TownNews:
    """One thing that happened to a town. size is what it does to how many come, 0.1 for a tenth."""

    what: str
    begins: date
    size: float
    sets_in_days: int
    ends: date | None  # None: it stays

    def __post_init__(self) -> None:
        if (
            not isfinite(self.size)
            or not -1 < self.size < 1
            or self.sets_in_days < 1
            or (self.ends is not None and self.ends < self.begins + timedelta(self.sets_in_days))
        ):
            raise ValueError(f"impossible news: {self!r}")


@dataclass(frozen=True, slots=True)
class Economy:
    """What good and bad times do to one shop, the same for the whole run. Hidden."""

    reach: float
    stay_away: float
    town: tuple[TownNews, ...] = ()

    def __post_init__(self) -> None:
        if not isfinite(self.reach) or not -1 <= self.reach <= 3 or not 0 <= self.stay_away <= 1:
            raise ValueError(f"impossible economy: {self!r}")


def _by_ratio(rng: Random, limits: tuple[float, float]) -> float:
    low, high = limits
    return exp(rng.uniform(log(low), log(high)))


@lru_cache(maxsize=256)
def slumps(seed: int) -> tuple[Spell, ...]:
    """Every slump from 1990 to 2070, first to last. All shops of a run share them."""
    found: list[Spell] = []
    rng = Random(f"slumps-v1/{seed}")
    day = _BEGINS + timedelta(days=rng.uniform(0, GOOD_MONTHS[1]) * A_MONTH)
    while day.year < 2070:
        ends = day + timedelta(days=round(_by_ratio(rng, SLUMP_MONTHS) * A_MONTH))
        found.append(
            Spell(
                day,
                ends,
                rng.uniform(*DEPTH),
                round(_by_ratio(rng, RECOVERS_MONTHS) * A_MONTH),
                rng.uniform(*BEST),
            )
        )
        day = ends + timedelta(days=round(_by_ratio(rng, GOOD_MONTHS) * A_MONTH))
    return tuple(found)


@lru_cache(maxsize=65536)
def times(seed: int, currency: str, day: date) -> float:
    """How good the times are in one country, on a log scale. 0 is usual, below it is worse."""
    spells = slumps(seed)
    place = bisect_right([spell.begins for spell in spells], day) - 1
    if place < 0:
        return 0.0
    now = spells[place]
    after = (day - now.ends).days
    # What is left of the good times when a slump begins goes with its first days.
    before = _good(spells[place - 1], now.begins) if place else 0.0
    if after < 0:
        part = (day - now.begins).days / (now.ends - now.begins).days
        level = before * (1 - part) - now.depth * part**2  # slowly at first
    elif after < now.recovers_days:
        level = -now.depth * (1 - after / now.recovers_days)
    else:
        level = _good(now, day)
    if currency == "CAD" and level < 0:
        level *= Random(f"slumps-v1/{seed}/canada/{now.begins}").uniform(*CANADA)
    return level


def _good(spell: Spell, day: date) -> float:
    since = (day - spell.ends).days - spell.recovers_days
    return spell.best * min(1.0, max(0.0, since / (RIPE_MONTHS * A_MONTH)))


def economy(seed: int, store_id: str, first_day: date) -> Economy:
    """What one shop drew. A longer run has the same."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"economy-of-a-shop-v1/{seed}/{store_id}/{name}")

    reach = draw("reach")
    news = []
    for what, (chance, sizes) in TOWN.items():
        rng = draw(what)
        if rng.random() >= chance:
            continue
        begins = first_day + timedelta(days=rng.randint(*WITHIN_DAYS))
        sets_in, size = rng.randint(*TOWN_SETS_IN), rng.uniform(*sizes)
        stays, lasts = rng.random() < TOWN_FOR_GOOD, rng.randint(*TOWN_LASTS)
        ends = None if stays else begins + timedelta(days=max(lasts, sets_in))
        news.append(TownNews(what, begins, size, sets_in, ends))
    return Economy(
        reach=reach.uniform(*(GAINS_REACH if reach.random() < GAINS else REACH)),
        stay_away=draw("stay-away").uniform(*STAY_AWAY),
        town=tuple(news),
    )


def of_the_town(rule: Economy, day: date) -> float:
    """How many come for what happened to the town, against the usual."""
    share = 1.0
    for news in rule.town:
        if day < news.begins:
            continue
        there = min(1.0, ((day - news.begins).days + 1) / news.sets_in_days)
        if news.ends is not None and day >= news.ends:
            there = max(0.0, 1 - ((day - news.ends).days + 1) / news.sets_in_days)
        share *= 1 + news.size * there
    return share


def share_that_comes_out(rule: Economy, seed: int, currency: str, day: date) -> float:
    """How many of the usual visitors come on this day, for the economy alone."""
    here = times(seed, currency, day) * rule.reach
    return exp(here * rule.stay_away) * of_the_town(rule, day)


def minds_prices(rule: Economy, seed: int, currency: str, day: date) -> float:
    """What the times add to how much people of this shop mind a price. Above 0 in bad times."""
    # Also in a shop that gains: those who come to it from dearer ones are the ones who mind.
    here = times(seed, currency, day) * abs(rule.reach)
    return -here * (1 - rule.stay_away) * 10 * MINDS
