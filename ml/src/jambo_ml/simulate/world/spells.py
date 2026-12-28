"""Stretches of time that begin on no fixed day: a trend, a mood, a good month.

Time is cut into spells of a drawn length, one after the other without a gap. Which spell a day
is in follows from the seed, the name and the day alone. No day needs the spells since day one,
because they are drawn for 3,000 days at a time and kept.
"""

from bisect import bisect_right
from functools import lru_cache
from math import exp, log
from random import Random
from typing import Final

_STRETCH: Final = 3000


@lru_cache(maxsize=1024)
def _starts(
    kind: str, seed: int, who: str, limits: tuple[int, int], stretch: int
) -> tuple[int, ...]:
    """The first day of each spell in one stretch of days. The stretches fit end to end."""
    low, high = limits
    rng = Random(f"{kind}-spells-v1/{seed}/{who}/{stretch}")
    day = stretch * _STRETCH
    end = day + _STRETCH
    starts = [day]
    while end - day > high:
        length = min(high, int(exp(rng.uniform(log(low), log(high + 1)))))
        # Leave enough for the last spell, which ends with the stretch.
        day += min(length, end - day - low)
        starts.append(day)
    return tuple(starts)


@lru_cache(maxsize=1024)
def _offset(kind: str, seed: int, who: str) -> int:
    """The stretches begin on another day for every seed and name."""
    return Random(f"{kind}-spells-v1/{seed}/{who}/offset").randrange(_STRETCH)


def spell(kind: str, seed: int, who: str, limits: tuple[int, int], day: int) -> tuple[int, int]:
    """The day numbers on which this day's spell began and on which the next one begins.

    who is what the spells belong to: a region or a store. limits are the shortest and the
    longest a spell lasts, short ones being commoner. The longest has to be at least twice the
    shortest, so that every stretch can be filled.
    """
    moved = day + _offset(kind, seed, who)
    stretch = moved // _STRETCH
    starts = _starts(kind, seed, who, limits, stretch)
    n = bisect_right(starts, moved)
    end = starts[n] if n < len(starts) else (stretch + 1) * _STRETCH
    return starts[n - 1] - moved + day, end - moved + day


def forget() -> None:
    """Empty the caches. Only for tests: no answer depends on what is in them."""
    _starts.cache_clear()
    _offset.cache_clear()
