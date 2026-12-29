"""How an owner keeps the stock record right: a count of the whole shop, and a look at what is odd.

Off by default. Without it every size that has not sold for some weeks is counted, and counted again
a few weeks later, in every shop. So the record is right on nearly every day, and nine counts in ten
find nothing.

With it most owners count the whole shop once a year. Between those they look into a few odd items
an evening, the oddest first, and some never do. And when somebody asks for a size of which the till
says that there is one, and the shelf is empty, the staff often put that right the same day.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/STOCK-COUNTS.md says why each is what it is.
"""

from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass
from datetime import date
from math import exp, log
from random import Random
from types import MappingProxyType
from typing import Final

from .merchant import Snapshot

# How often a year the whole shop is counted, by the share of owners. The founders said once or
# twice (29 Dec 2026), and 7 in 100 on each side are the exceptions.
TIMES_A_YEAR: Final[Mapping[int, float]] = MappingProxyType({0: 0.07, 1: 0.5, 2: 0.36, 4: 0.07})
# After Christmas the shelves are emptiest and the shop is quiet: this share begins between these
# two days, and the others on any day.
AFTER_CHRISTMAS: Final = 0.6
QUIET_DAYS: Final = ((1, 2), (2, 28))
SIZES_A_MORNING: Final = (150, 1500)  # what is counted of a whole shop before it opens
NEVER_LOOKS: Final = 0.3  # of owners look into nothing between those
ODD_A_NIGHT: Final = (1, 20)  # the most that the others look into
WRITES_DOWN: Final = (0.2, 1.0)  # of the times that the till said one and the shelf had none
_YEAR: Final = 365


@dataclass(frozen=True, slots=True)
class StockCounts:
    """How one owner counts. The counts are in the store's records, and this rule is not."""

    times_a_year: int
    begins: int  # the day of a year of 365 on which the first of them begins
    sizes_a_morning: int
    odd_a_night: int
    writes_down: float

    def __post_init__(self) -> None:
        whole = (self.times_a_year, self.begins, self.sizes_a_morning, self.odd_a_night)
        if (
            any(type(n) is not int for n in whole)
            or not 0 <= self.times_a_year <= 12
            or not 0 <= self.begins < _YEAR
            or self.sizes_a_morning < 1
            or self.odd_a_night < 0
            or type(self.writes_down) not in (int, float)
            or not 0 <= self.writes_down <= 1
        ):
            raise ValueError(f"impossible stock counts: {self!r}")


def stock_counts(seed: int, store_id: str) -> StockCounts:
    """One owner's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"stock-counts-v1/{seed}/{store_id}/{name}")

    def by_ratio(name: str, limits: tuple[int, int]) -> int:
        low, high = limits
        return round(exp(draw(name).uniform(log(low), log(high))))

    when = draw("when")
    first, last = (date(2026, *day).toordinal() for day in QUIET_DAYS)
    quiet = when.random() < AFTER_CHRISTMAS
    begins = when.randint(first, last) if quiet else when.randrange(_YEAR)
    looks = draw("looks").random() >= NEVER_LOOKS
    return StockCounts(
        times_a_year=draw("times").choices(tuple(TIMES_A_YEAR), tuple(TIMES_A_YEAR.values()))[0],
        begins=begins % _YEAR,
        sizes_a_morning=by_ratio("a-morning", SIZES_A_MORNING),
        odd_a_night=by_ratio("a-night", ODD_A_NIGHT) if looks else 0,
        writes_down=draw("writes-down").uniform(*WRITES_DOWN),
    )


def of_the_whole_shop(rule: StockCounts, day: date, known: Iterable[str]) -> tuple[str, ...]:
    """The part of a whole count that is next after this evening. known is all the shop has.

    It goes shoe by shoe. On most evenings it is empty.
    """
    found: list[str] = []
    in_order = sorted(known)
    for n in range(rule.times_a_year):
        begins = rule.begins + n * _YEAR // rule.times_a_year
        done = (day.toordinal() - begins) % _YEAR * rule.sizes_a_morning
        found += in_order[done : done + rule.sizes_a_morning]
    return tuple(found)


def counts_tonight(
    rule: StockCounts,
    seed: int,
    day: date,
    *,
    odd: Collection[Snapshot],
    empty: Collection[str],
    known: Iterable[str],
) -> tuple[str, ...]:
    """What is counted before the shop opens again.

    odd is what the buying rule would like to have counted (Plan.recounts), without what was counted
    lately. empty is what somebody asked for today when the record said that there was some and the
    shelf had none. known is all the shop has.
    """
    if any(seen.as_of != day for seen in odd):
        raise ValueError("an owner looks at tonight's records")
    # Less than nothing cannot be on a shelf, and no till lets one overlook it.
    below = sorted(seen.variant_id for seen in odd if seen.recorded < 0)
    noticed = [
        name
        for name in sorted(empty)
        if Random(f"stock-counts-empty-v1/{seed}/{name}/{day}").random() < rule.writes_down
    ]
    # The oddest is what sold best until it stopped.
    others = sorted(
        (seen for seen in odd if seen.recorded >= 0),
        key=lambda seen: (-seen.sold_28d, -seen.days_since_sale, seen.variant_id),
    )
    looked_into = [seen.variant_id for seen in others[: rule.odd_a_night]]
    return tuple(
        dict.fromkeys((*below, *noticed, *looked_into, *of_the_whole_shop(rule, day, known)))
    )
