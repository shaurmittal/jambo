"""Fewer people from one day on: a big neighbour leaves, the road is dug up, a brand sells direct.

Off by default. Without it a store has bad days, bad weeks and slow drifts, and all of them turn
round by themselves. Nothing ever happens to its street.

A store has at most one such loss. It says nothing about why: in the store's records all of them
look the same.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/LASTING-LOSS.md says why each is what it is.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from random import Random
from typing import Final

HAPPENS: Final = 0.3  # of stores, within the days below
# Days from the start of the run until it begins. Not in the first weeks: a store that was hit
# before it opened its books is just a quieter store.
BEGINS_AFTER: Final = (60, 730)
SHARE_LOST: Final = (0.15, 0.6)  # of the people who would have come
SUDDEN: Final = 0.5  # of losses are there from one day to the next
SETS_IN: Final = (14, 120)  # days until the others are complete
FOR_GOOD: Final = 0.5  # of losses never end
LASTS: Final = (60, 365)  # days from the beginning until the others start to come back


@dataclass(frozen=True, slots=True)
class LastingLoss:
    """What happens to one store. Hidden: its records only show that fewer people come."""

    begins: date
    share_lost: float
    sets_in_days: int  # 0: all of it on the first day
    ends: date | None  # from here on they come back, as slowly as they left. None: never

    def __post_init__(self) -> None:
        if (
            type(self.share_lost) not in (int, float)
            or not 0 < self.share_lost < 1
            or type(self.sets_in_days) is not int
            or self.sets_in_days < 0
            or (self.ends is not None and self.ends <= self.begins)
        ):
            raise ValueError(f"impossible lasting loss: {self!r}")


def lasting_loss(seed: int, store_id: str, first_day: date) -> LastingLoss | None:
    """What happens to this store, if anything. A longer run has the same loss."""

    def draw(name: str) -> Random:
        return Random(f"lasting-loss-v1/{seed}/{store_id}/{name}")

    if draw("happens").random() >= HAPPENS:
        return None
    begins = first_day + timedelta(days=draw("begins").randint(*BEGINS_AFTER))
    sudden, ending = draw("sets-in"), draw("ends")
    return LastingLoss(
        begins=begins,
        share_lost=draw("share").uniform(*SHARE_LOST),
        sets_in_days=0 if sudden.random() < SUDDEN else sudden.randint(*SETS_IN),
        ends=None
        if ending.random() < FOR_GOOD
        else begins + timedelta(days=ending.randint(*LASTS)),
    )


def share_that_comes(loss: LastingLoss | None, day: date) -> float:
    """How many of the usual visitors still come on this day, from 0 to 1."""
    if loss is None or day < loss.begins:
        return 1.0

    def done(since: date) -> float:
        days = (day - since).days + 1
        return min(1.0, days / loss.sets_in_days) if loss.sets_in_days else 1.0

    gone = done(loss.begins)
    if loss.ends is not None and day >= loss.ends:
        # They come back from wherever it had got to, also when it was not complete yet.
        lasted = (loss.ends - loss.begins).days
        reached = min(1.0, lasted / loss.sets_in_days) if loss.sets_in_days else 1.0
        gone = max(0.0, reached - done(loss.ends))
    return 1 - loss.share_lost * gone
