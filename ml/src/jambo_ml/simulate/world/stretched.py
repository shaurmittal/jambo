"""Mistakes that come when it is busy, and with those who are new.

Off by default. Without it every kind of mistake has one chance per shop, on the busiest Saturday as
on the quietest morning, whoever is there.

With it a mistake is likelier the more there is to do for each person on the floor, and likelier
with somebody new. The shop's own chance stays what it was for a usual year at its usual hours, so
what changes is when mistakes happen, and to whom. There are more of them in all only when the owner
pays for fewer hours than usual, or when people are missing.

Hidden. Every number is OUR ASSUMPTION, held against docs/realism-rebuild/evidence/R1 where it can be.
docs/world/STRETCHED.md says why each is what it is.
"""

from collections.abc import Iterable
from dataclasses import dataclass, replace
from math import exp, log
from random import Random
from typing import Final

# How much likelier a mistake is with as much to do as there are hands, against an empty floor.
WHEN_FULL: Final = (1.5, 3.0)
WHEN_NEW: Final = (1.2, 2.0)  # and on somebody's first day, against later
MOST_LOAD: Final = 2.0  # it gets no worse than this
MOST: Final = 6.0  # times the shop's own chance, whatever comes together
STEPS: Final = 20  # to find what a usual year is divided by. No assumption, only arithmetic


@dataclass(frozen=True, slots=True)
class Stretched:
    """How the mistakes of one shop lean. Hidden."""

    when_full: float
    when_new: float
    usual: float = 1.0  # what times() has to be divided by, so that a usual year stays as it was

    def __post_init__(self) -> None:
        if min(self.when_full, self.when_new) < 1 or self.usual <= 0:
            raise ValueError(f"impossible way to make mistakes: {self!r}")

    def times(self, load: float, unlearned: float = 0.0) -> float:
        """How much likelier a mistake is now than on average.

        load: as load_by_hour has it. unlearned: 1 for somebody on their first day, 0 for somebody
        who knows the shop.
        """
        if load < 0 or not 0 <= unlearned <= 1:
            raise ValueError("impossible floor")
        busy = 1 + (self.when_full - 1) * min(load, MOST_LOAD)
        return min(MOST, busy * (1 + (self.when_new - 1) * unlearned) / self.usual)


def stretched(seed: int, store_id: str, usual: Iterable[tuple[float, float]]) -> Stretched:
    """One shop's draw. usual: how stretched the hours of a usual year are, and how many ask then.

    Each part has a stream of its own.
    """
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def by_ratio(name: str, limits: tuple[float, float]) -> float:
        low, high = limits
        luck = Random(f"stretched-v1/{seed}/{store_id}/{name}")
        return exp(luck.uniform(log(low), log(high)))

    rule = Stretched(by_ratio("when-full", WHEN_FULL), by_ratio("when-new", WHEN_NEW))
    year = list(usual)
    asks = sum(people for _, people in year)
    # times() stops at MOST after it has divided, so what to divide by is found step by step.
    for _ in range(STEPS if asks else 0):
        on_average = sum(people * rule.times(load) for load, people in year) / asks
        rule = replace(rule, usual=rule.usual * on_average)
    return rule
