"""Some brands get worse at delivering, and some get better, and it lasts.

Off by default. Without it a brand delivers on its last day as it did on its first: it has bad
fortnights, and always comes back to what it was. So nobody can ever notice that a brand is going
downhill, for it never does, and looking at last year is as good as looking at last month.

With it now and then something changes for good: a new warehouse, a new owner, somebody good who
left. From that day on its boxes are late, short or never sent more often than before, or less
often. All three go together. The prices, the days to pay and the days it promises stay.

A turn belongs to the brand and the date, so every shop that buys from it has it on the same day.
Turns from before the run are not told: what the brand is on the first day has them in it already.
Hidden. A shop sees only its boxes.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/THREE-SMALL-RULES.md says why each is what it is.
"""

from dataclasses import dataclass, replace
from datetime import date, timedelta
from functools import lru_cache
from math import exp, isfinite, log
from random import Random
from typing import Final

from .supplier_kinds import SupplierKind

IN_A_YEAR: Final = 0.2  # of brands have a turn
FOR_THE_WORSE: Final = 0.6  # of turns. Who delivers well already has less to gain
# How many times as likely a late box gets beside one on time, or the other way round for a turn to
# the better. Half as far is as likely as twice as far.
TIMES: Final = (1.5, 4.0)


@dataclass(frozen=True, slots=True)
class Turn:
    """One lasting change of one brand."""

    day: date
    times: float  # above 1 for the worse

    def __post_init__(self) -> None:
        if type(self.times) not in (int, float) or not isfinite(self.times) or self.times <= 0:
            raise ValueError(f"impossible turn: {self!r}")


@lru_cache(maxsize=16384)
def _turn_of(seed: int, supplier_id: str, year: int) -> Turn | None:
    luck = Random(f"brand-turns-v1/{seed}/{supplier_id}/{year}")
    if luck.random() >= IN_A_YEAR:
        return None
    first = date(year, 1, 1)
    day = first + timedelta(days=luck.randrange((date(year + 1, 1, 1) - first).days))
    low, high = TIMES
    worse = luck.random() < FOR_THE_WORSE
    times = exp(luck.uniform(log(low), log(high)))
    return Turn(day, times if worse else 1 / times)


def turns(seed: int, supplier_id: str, first_day: date, last_day: date) -> tuple[Turn, ...]:
    """The turns of one brand after the first day of a run, up to last_day, that day included."""
    if not isinstance(supplier_id, str) or not supplier_id.strip():
        raise ValueError("missing supplier identity")
    found = (_turn_of(seed, supplier_id, y) for y in range(first_day.year, last_day.year + 1))
    return tuple(turn for turn in found if turn and first_day < turn.day <= last_day)


def as_it_is_now(
    kind: SupplierKind, seed: int, supplier_id: str, first_day: date, today: date
) -> SupplierKind:
    """The brand with every turn up to today in it. The same object when there was none."""
    times = 1.0
    for turn in turns(seed, supplier_id, first_day, today):
        times *= turn.times
    if times == 1:
        return kind
    habits = kind.habits
    return replace(
        kind,
        habits=replace(
            habits,
            # A box cannot be late and early, and how often it is early stays.
            late_probability=min(
                1 - habits.early_probability, _as_likely(habits.late_probability, times)
            ),
            trouble_probability=_as_likely(habits.trouble_probability, times),
            cancel_probability=_as_likely(habits.cancel_probability, times),
        ),
        short_boxes=None if kind.short_boxes is None else _as_likely(kind.short_boxes, times),
    )


def _as_likely(chance: float, times: float) -> float:
    """The chance whose odds are so many times those of this one. 0 stays 0, and 1 stays 1."""
    return chance * times / (1 - chance + chance * times)
