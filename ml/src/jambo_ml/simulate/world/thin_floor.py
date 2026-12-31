"""Fewer hands sell less, also when nobody has to wait, and somebody is paid for every hour.

Two settings, both off by default.

thin_floor. In busy_floor the hours of the staff only matter to a shopper who finds nobody free. In
the shops that were studied they matter sooner: a tenth fewer hours went with 1.5 to 6.5 of 100
fewer sales near the usual staffing (R2-013, R2-014, R7-084), because people who are looking get
help, and because things lie where they belong (R2-047). Here a day with fewer hours on the floor
than the shop usually has wins fewer of the same shoppers, and a day with more wins somewhat more.
How much differs widely from shop to shop, with some near nothing (R2-016). A usual day sells what
it sold before.

paid_cover. Without it the owner covers every hour that nobody else does, for nothing, for as many
hours as it takes, and when the owner is away a stranger opens the door for nothing too. Retail
owners work 54 hours a week on average (R7-050) and about 39 in the smallest firms of another survey
(R7-051). Here the hours beyond what this owner can work, and those of whoever stands in, are paid
like any other hour. What a usual year has of them is in the wages already.

The ranges lean on chains of clothing shops and on surveys of all trades, and none is about shops
like these. That the effect of fewer hours is a power of them is OUR ASSUMPTION, and so is where in
the studied range a shop lies. docs/world/THIN-FLOOR.md says more.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from random import Random
from typing import Final

from .people import OWNER, STANDS_IN, Shift

# Of the sales that go with one of 100 fewer hours: least, most, likeliest. The queue of busy_floor
# comes on top, with about 0.05 to 0.15, so that both together are within 0.15 to 0.65.
GOES_WITH_HOURS: Final = (0.0, 0.5, 0.2)
LEAST: Final = 0.3  # of the usual shoppers are won however few hours there are. The queue does more
OWNER_CAN: Final = (38, 72, 54)  # hours a week on the floor: least, most, likeliest


@dataclass(frozen=True, slots=True)
class ThinFloor:
    """How one shop's sales go with the hours on its floor. Hidden."""

    goes_with_hours: float

    def __post_init__(self) -> None:
        if not 0 <= self.goes_with_hours <= 1:
            raise ValueError(f"impossible floor: {self!r}")


def thin_floor(seed: int, store_id: str) -> ThinFloor:
    luck = _draw(seed, store_id, "goes-with-hours")
    return ThinFloor(goes_with_hours=luck.triangular(*GOES_WITH_HOURS))


def owner_can(seed: int, store_id: str) -> float:
    """The hours a week that this owner can be on the floor."""
    return _draw(seed, store_id, "owner-can").triangular(*OWNER_CAN)


def _draw(seed: int, store_id: str, name: str) -> Random:
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    return Random(f"thin-floor-v1/{seed}/{store_id}/{name}")


def won_with(rule: ThinFloor, hours: float, usual: float) -> float:
    """How many of the shoppers of a usual day are won with these hours on the floor. 1: as many."""
    if hours < 0 or usual <= 0:
        raise ValueError(f"impossible hours: {hours} of {usual}")
    return max(LEAST, (hours / usual) ** rule.goes_with_hours)


def hours_of(shifts: Iterable[Shift]) -> int:
    return sum(shift.ends - shift.starts for shift in shifts)


def usual_hours(days: Mapping[date, Sequence[Shift]]) -> tuple[float, ...]:
    """The hours on the floor on each day of the week from Monday on. 0: the shop is shut."""
    found = []
    for weekday in range(7):
        each = [hours_of(shifts) for day, shifts in days.items() if day.weekday() == weekday]
        found.append(sum(each) / len(each) if each else 0.0)
    return tuple(found)


def cover_hours(days: Mapping[date, Sequence[Shift]], can: float) -> float:
    """The hours for which the shop has to find somebody: a stand-in's, and the owner's too many.

    An owner's limit goes by the calendar week. A week that is only partly there has its part of it.
    """
    stood_in, own, there = 0, {}, {}
    for day, shifts in days.items():
        monday = day - timedelta(days=day.weekday())
        there[monday] = there.get(monday, 0) + 1
        own.setdefault(monday, 0)
        for shift in shifts:
            if shift.person_id == STANDS_IN:
                stood_in += shift.ends - shift.starts
            elif shift.person_id == OWNER:
                own[monday] += shift.ends - shift.starts
    too_many = sum(max(0.0, hours - can * there[monday] / 7) for monday, hours in own.items())
    return stood_in + too_many
