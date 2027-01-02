"""What an owner expects of the seasons: more in December than in October, and less in January.

Off by default. Without a view an owner takes every coming month to be like the last weeks, as
every owner did before this file.

An owner knows the dates, which are public. How strongly the store feels a season is hidden, and
an owner only has an opinion on it. Some have a good one, some a bad one and some none at all. The
numbers here are OUR ASSUMPTION: none was measured in a store or taken from a dataset.
docs/world/SEASON-VIEW.md says why each is what it is.

A view is the owner's private judgement. It belongs in the private manifest and never among a
model's features.
"""

from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from math import exp, log
from random import Random
from typing import Final

from .business import Store
from .calendar import (
    RANGES,
    USUAL_CALENDAR,
    StoreCalendar,
    months_of,
    season_factor,
    season_ranges,
    with_months,
)
from .owner_types import OwnerType, stream

# The share of owners who see no season coming, as every owner today.
SEES_NOTHING: Final = 0.3
# How well the others know their own store: 0 is a guess that any owner of such a store could
# make, and 1 would be the truth. Nobody knows it exactly.
SIGHT: Final = (0.0, 0.9)
# Where a careful owner's draw goes when owners come as types (owner_types.py). "sees_nothing"
# happens when the stream's number is low, so fewer of the careful see nothing. How well the
# others see is drawn as before, and so are their guesses.
LEANS: Final = {"sees_nothing": 1}


@dataclass(frozen=True, slots=True)
class SeasonView:
    """One owner's opinion on the seasons of the trade. It is about nothing else."""

    currency: str  # the country, and so the dates
    believed: StoreCalendar  # only its seasons are looked at
    sight: float

    def __post_init__(self) -> None:
        if (
            type(self.believed) is not StoreCalendar
            or not isinstance(self.currency, str)
            or type(self.sight) not in (int, float)
            or not 0 <= self.sight <= 1
        ):
            raise ValueError(f"impossible view of the seasons: {self!r}")

    def percent(self, day: date, days_seen: int, days_ahead: int, start: date | None = None) -> int:
        """How busy the days to buy for will be, in percent of the days the owner has seen.

        The days seen end tonight. The days ahead begin tomorrow, or after start when that is
        later. It is in whole percents, so that no last digit of a computer decides an order.
        """
        if any(type(n) is not int or n < 1 for n in (days_seen, days_ahead)):
            raise ValueError("the days seen and the days ahead are at least one each")
        begin = day.toordinal() if start is None else max(day, start).toordinal()
        return _percent(self, day.toordinal(), days_seen, begin, days_ahead)


@lru_cache(maxsize=65536)
def _factor(view: SeasonView, day: int) -> float:
    return season_factor(view.believed, view.currency, date.fromordinal(day))


@lru_cache(maxsize=65536)
def _percent(view: SeasonView, day: int, days_seen: int, begin: int, days_ahead: int) -> int:
    seen = sum(_factor(view, day - n) for n in range(days_seen)) / days_seen
    ahead = sum(_factor(view, begin + n) for n in range(1, days_ahead + 1)) / days_ahead
    return round(100 * ahead / seen)


def season_view(
    seed: int, store: Store, calendar: StoreCalendar, owner: OwnerType | None = None
) -> SeasonView | None:
    """What this store's owner expects. None: they see no season coming, or there is none.

    For every season the owner has a guess of their own, drawn like a strength of any store of
    the country and trade. What they believe lies between that guess and the truth, and nearer
    the truth the better they see. Each part has a random stream of its own. With an owner's
    type the part named in LEANS leans with it.
    """
    if calendar == USUAL_CALENDAR:
        return None

    def draw(name: str) -> Random:
        key = f"season-view-v1/{seed}/{store.store_id}/{name}"
        return stream(key, owner, LEANS.get(name, 0))

    if draw("sees_nothing").random() < SEES_NOTHING:
        return None
    sight = draw("sight").uniform(*SIGHT)
    believed = {}
    for name, (low, high) in season_ranges(store).items():
        guess, truth = draw(name).uniform(log(low), log(high)), log(getattr(calendar, name))
        believed[name] = min(high, max(low, exp(sight * truth + (1 - sight) * guess)))
    first, last = (int(days) for days in RANGES["christmas_days"])
    guess = draw("christmas_days").randint(first, last)
    days = round(sight * calendar.christmas_days + (1 - sight) * guess)
    seasons = StoreCalendar(**believed, christmas_days=days)
    if calendar.months is not None and calendar.usual_months is not None:
        # Of the months everybody knows what is usual in their town. What is their own shop's
        # alone they see as well as they see the rest.
        own = months_of(calendar, store.currency)
        both = zip(own, calendar.usual_months, strict=True)
        seen = tuple(exp(sight * log(o) + (1 - sight) * log(u)) for o, u in both)
        seasons = with_months(seasons, store.currency, seen)
    return SeasonView(store.currency, seasons, sight)
