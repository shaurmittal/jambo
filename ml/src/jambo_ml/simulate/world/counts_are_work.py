"""A count takes hours that somebody is paid for, it can be wrong itself, and some count weekly.

Off by default. Without it a count of the whole shop (stock_counts.py) is free and always right. So
the day after it the till knows every pair, and nobody has a reason to count less.

With it somebody counts so many pairs an hour, and the shop pays them for it, or the owner does it
in the evening. Of a hundred sizes that are counted one to three are written down wrong, mostly by
one pair. And some owners have the shoes that sell best looked at once a week, a fifth of the range.

That a count is wrong 1 to 3 times in 100 and that a look at the best fifth pays is what a shop
owner's side says (Ishnoor, 1 January 2027), as the middle of a range. All the rest is OUR
ASSUMPTION. Nothing was measured in a store or taken from a dataset.
docs/world/COUNTS-ARE-WORK.md says why each is what it is.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from datetime import date
from math import ceil, exp, log
from random import Random
from typing import Final

PAIRS_AN_HOUR: Final = (150, 600)  # that one person counts, by ratio
WRONG: Final = (0.005, 0.035)  # of the sizes counted. Two shops in three are between 1 and 3%
BY_ONE: Final = 0.85  # of those are wrong by one pair, and the others by two
OVERLOOKS: Final = 0.6  # of those miss a pair that is there. The others count one twice
LOOKS_WEEKLY: Final = 0.35  # of owners have the best shoes counted once a week
BEST: Final = 0.2  # of the shoes


@dataclass(frozen=True, slots=True)
class CountsAreWork:
    """How one shop counts. Hidden: the owner knows the pace and not how often it is wrong."""

    pairs_an_hour: float
    wrong: float
    weekday: int | None  # on whose evening the best shoes are picked. None: nobody does it

    def __post_init__(self) -> None:
        if (
            not self.pairs_an_hour > 0
            or not 0 <= self.wrong <= 1
            or self.weekday not in (None, *range(7))
        ):
            raise ValueError(f"impossible way to count: {self!r}")

    def hours(self, pairs: int) -> float:
        """What it takes one person to count so many pairs."""
        if pairs < 0:
            raise ValueError("nobody counts less than nothing")
        return pairs / self.pairs_an_hour


def counts_are_work(seed: int, store_id: str) -> CountsAreWork:
    """One shop's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"counts-are-work-v1/{seed}/{store_id}/{name}")

    low, high = PAIRS_AN_HOUR
    weekly = draw("weekly").random() < LOOKS_WEEKLY
    return CountsAreWork(
        pairs_an_hour=exp(draw("pace").uniform(log(low), log(high))),
        wrong=draw("wrong").uniform(*WRONG),
        weekday=draw("weekday").randrange(7) if weekly else None,
    )


def best_shoes(
    rule: CountsAreWork, today: date, sold: Mapping[tuple[str, str], int]
) -> tuple[tuple[str, str], ...]:
    """The shoes of which every size is counted in the morning. On most evenings none.

    sold is what was sold lately of each shoe that the shop carries, by its own records: the style
    and the colour. Of a shoe that sold nothing nobody says that it sells best.
    """
    if today.weekday() != rule.weekday:
        return ()
    in_order = sorted(sold, key=lambda shoe: (-sold[shoe], shoe))
    return tuple(shoe for shoe in in_order[: ceil(BEST * len(in_order))] if sold[shoe] > 0)


def miscounted(
    rule: CountsAreWork, seed: int, store_id: str, day: date, counted: Iterable[str]
) -> dict[str, int]:
    """By how many pairs the count of each size is wrong this morning. Only those that are.

    It says nothing about what is there. Whoever knows the shelf has to see to it that an empty one
    is counted right, and that nobody writes down less than nothing.
    """
    found: dict[str, int] = {}
    for name in sorted(counted):
        luck = Random(f"counts-are-work-v1/{seed}/{store_id}/count/{day}/{name}")
        if luck.random() < rule.wrong:
            pairs = 1 if luck.random() < BY_ONE else 2
            found[name] = -pairs if luck.random() < OVERLOOKS else pairs
    return found
