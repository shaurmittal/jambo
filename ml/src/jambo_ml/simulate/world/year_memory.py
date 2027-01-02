"""An owner who remembers what a size sold in the year before the last weeks.

Off by default. Without it every owner judges a size by the last two to eight weeks and no more.
After a lucky month they order for that month, and the quiet one after it takes nothing back.

With it they go by both. What was seen in the year before counts as if they had seen it for so many
weeks with their own eyes, and never for more than the evenings on which the size was there. It is
for shoes that the owner sells all year. A seasonal shoe is bought by its last season
(core_styles.py), and the last month says nothing of it in another.

That owners compare with last year is OUR ASSUMPTION, and so is every number here. None was measured
in a store or taken from a dataset. docs/world/YEAR-MEMORY.md says why each is what it is.
"""

from dataclasses import dataclass
from math import isfinite
from random import Random
from typing import Final

YEAR_DAYS: Final = 364  # as far back as anybody looks, the last weeks included
WEEKS: Final = (4.0, 12.0)  # the year before counts as much as so many weeks
NEVER_LOOKS: Final = 0.3  # of the owners


@dataclass(frozen=True, slots=True)
class YearMemory:
    """How much one owner goes by the year before. Hidden, like every habit."""

    weeks: float | None  # None: this owner goes by the last weeks alone

    def __post_init__(self) -> None:
        if self.weeks is not None and (not isfinite(self.weeks) or self.weeks <= 0):
            raise ValueError(f"impossible memory: {self!r}")


@dataclass(frozen=True, slots=True)
class Before:
    """What one size sold before the weeks that the owner looks back on, by the store's records."""

    sold: int
    evenings: int  # of those days, the ones on which the size was there
    days: int  # since the first of them, up to the weeks the owner looks back on
    counts_as: int  # so many evenings, next to those of the last weeks

    def __post_init__(self) -> None:
        if (
            any(type(n) is not int for n in (self.sold, self.evenings, self.days, self.counts_as))
            or self.sold < 0
            or not 0 < self.counts_as <= self.evenings <= self.days
        ):
            raise ValueError(f"impossible year before: {self!r}")


def year_memory(seed: int, store_id: str) -> YearMemory:
    """One owner's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    draw = f"year-memory-v1/{seed}/{store_id}"
    weeks = Random(f"{draw}/weeks").uniform(*WEEKS)
    return YearMemory(None if Random(f"{draw}/never").random() < NEVER_LOOKS else weeks)


def what_it_sold_before(rule: YearMemory, *, sold: int, evenings: int, days: int) -> Before | None:
    """What this owner goes by besides the last weeks. None: there is nothing."""
    if min(sold, evenings) < 0 or days < evenings:
        raise ValueError("impossible year: nothing is below 0, and no more evenings than days")
    if rule.weeks is None or not evenings:
        return None
    return Before(sold, evenings, days, min(evenings, round(7 * rule.weeks)))
