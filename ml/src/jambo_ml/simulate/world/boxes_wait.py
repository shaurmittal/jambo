"""Boxes that wait in the back until somebody has the time to unpack them.

Off by default. Without it a delivery is on the shelf before the first shopper of the day, however
large it is and however busy the shop.

With it a box is opened, checked and shelved in the time that shoppers leave free. On a full day it
waits, and before Christmas it can wait for days. Until then it is in the building and not for sale.
Some shops book a box in when it lands, by the slip on it, so the till says that there is one.
The others book it in when they unpack it.

Nothing waits for ever: after some days the owner does it at night.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/BOXES-WAIT.md says why each is what it is.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import exp, log
from random import Random
from typing import Final

A_LINE: Final = (0.5, 3.0)  # minutes for each size on the slip, by ratio
A_UNIT: Final = (0.4, 2.0)  # and for each unit: opened, checked, tagged and shelved, by ratio
OF_FREE_TIME: Final = (0.2, 0.8)  # that goes to boxes. The rest is cleaning, windows and waiting
AT_THE_DOOR: Final = 0.35  # of shops book a box in when it lands
LONGEST_DAYS: Final = (5, 21)  # that a box waits at most


@dataclass(frozen=True, slots=True)
class BoxesWait:
    """How one shop unpacks, the same for the whole run."""

    a_line: float
    a_unit: float
    of_free_time: float
    booked_at_the_door: bool
    longest_days: int

    def __post_init__(self) -> None:
        if (
            min(self.a_line, self.a_unit) < 0
            or not 0 < self.of_free_time <= 1
            or self.longest_days < 1
        ):
            raise ValueError(f"impossible back room: {self!r}")

    def minutes(self, units: int) -> float:
        return self.a_line + units * self.a_unit


@dataclass(frozen=True, slots=True)
class Box:
    """What came of one size and is not unpacked yet. The oldest comes first."""

    delivery_id: str
    units: int
    landed: int  # the number of the day
    minutes: float  # of work that are left


def boxes_wait(seed: int, store_id: str) -> BoxesWait:
    """One shop's draw. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"boxes-wait-v1/{seed}/{store_id}/{name}")

    def by_ratio(name: str, limits: tuple[float, float]) -> float:
        low, high = limits
        return exp(draw(name).uniform(log(low), log(high)))

    return BoxesWait(
        a_line=by_ratio("a-line", A_LINE),
        a_unit=by_ratio("a-unit", A_UNIT),
        of_free_time=draw("free-time").uniform(*OF_FREE_TIME),
        booked_at_the_door=draw("at-the-door").random() < AT_THE_DOOR,
        longest_days=draw("longest").randint(*LONGEST_DAYS),
    )


def unpack(
    rule: BoxesWait, boxes: Sequence[Box], free: Sequence[float], today: int
) -> tuple[dict[str, float], tuple[Box, ...]]:
    """What is on the shelf today, by the minutes since the opening, and what still waits.

    free: the minutes in each open hour in which somebody on the floor had no shopper, those of all
    of them together. A box that has waited as long as this owner lets it is there at the opening.
    """
    done, waiting = {}, []
    for box in boxes:
        if today - box.landed >= rule.longest_days:
            done[box.delivery_id] = 0.0
        else:
            waiting.append(box)
    for hour, minutes in enumerate(free):
        can = minutes * rule.of_free_time
        left = can
        while waiting and left > 0:
            box = waiting[0]
            took = min(left, box.minutes)
            left -= took
            if took < box.minutes:
                waiting[0] = Box(box.delivery_id, box.units, box.landed, box.minutes - took)
                break
            done[box.delivery_id] = 60 * (hour + (can - left) / can)
            waiting.pop(0)
    return done, tuple(waiting)
