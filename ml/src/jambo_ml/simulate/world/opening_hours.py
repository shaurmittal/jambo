"""When a shop is really open: short Sundays, short winter days, and an owner who comes late.

Off by default. Without it a shop is open for the same hours on each of its days, and somebody
always turns the key on time.

The hours on the door are the longest of the year. Some shops have shorter ones on a Sunday or in
the quiet weeks after the holidays. And on some mornings nobody is there yet, or the owner shuts
early: seldom in a well-run shop, nearly every week in some. Part of the people who find the door
shut come at another hour of that day. The others do not.

Every number is OUR ASSUMPTION. Outside we only found that short-staffed shops shorten their hours
(docs/world/THE-STREET.md). A day on which a shop does not open at all is drawn elsewhere
(calendar.py, demand_habits.py). Hidden: a till has no line for a door that was shut.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from random import Random
from typing import Final

from .owner_types import OwnerType, stream

SHORT_SUNDAYS: Final = 0.55  # of shops
SUNDAY_LATER: Final = (1, 3)  # hours
SUNDAY_EARLIER: Final = (1, 3)
SHORT_WINTER: Final = 0.3  # of shops, from the second week of January to the end of February
WINTER_EARLIER: Final = (1, 2)
# Of days, those on which the door opens late or shuts early for no reason that is on it. Most
# shops hardly ever, some every week: the draw is squared.
SLIPS: Final = 0.2
SLIP_HOURS: Final = (1, 3)
# Of those who find the door shut, how many come at another hour of the day.
COMES_ANYWAY: Final = (0.3, 0.7)
LEAST_HOURS: Final = 4
# An owner who is careful in all else is there on time.
LEANS: Final = {"slips": -1}


@dataclass(frozen=True, slots=True)
class OpeningHours:
    """What one shop does, the same for the whole run. Hidden."""

    sunday_later: int
    sunday_earlier: int
    winter_earlier: int
    slips: float
    comes_anyway: float

    def __post_init__(self) -> None:
        if (
            min(self.sunday_later, self.sunday_earlier, self.winter_earlier) < 0
            or not 0 <= self.slips <= 1
            or not 0 <= self.comes_anyway <= 1
        ):
            raise ValueError(f"impossible hours: {self!r}")


def opening_hours(seed: int, store_id: str, owner: OwnerType | None = None) -> OpeningHours:
    """One shop's draw. With an owner type a careless owner comes late more often."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return stream(f"opening-hours-v1/{seed}/{store_id}/{name}", owner, LEANS.get(name, 0))

    sunday, winter = draw("sunday"), draw("winter")
    short, cold = sunday.random() < SHORT_SUNDAYS, winter.random() < SHORT_WINTER
    return OpeningHours(
        sunday_later=sunday.randint(*SUNDAY_LATER) if short else 0,
        sunday_earlier=sunday.randint(*SUNDAY_EARLIER) if short else 0,
        winter_earlier=winter.randint(*WINTER_EARLIER) if cold else 0,
        slips=SLIPS * draw("slips").random() ** 2,
        comes_anyway=draw("comes-anyway").uniform(*COMES_ANYWAY),
    )


def shut_hours(
    seed: int, store_id: str, rule: OpeningHours, day: date, hours: int
) -> tuple[int, int]:
    """How many hours later it opens on this day and how many earlier it shuts."""
    later = earlier = 0
    if day.weekday() == 6:
        later, earlier = rule.sunday_later, rule.sunday_earlier
    if (day.month == 1 and day.day >= 8) or day.month == 2:
        earlier += rule.winter_earlier
    slip = Random(f"opening-hours-v1/{seed}/{store_id}/{day}")
    if slip.random() < rule.slips:
        lost = slip.randint(*SLIP_HOURS)
        if slip.random() < 0.6:
            later += lost
        else:
            earlier += lost
    # Whatever comes together, it is open for some hours.
    most = max(0, hours - LEAST_HOURS)
    later = min(later, most)
    return later, min(earlier, most - later)


def visits_when_open(
    visits: Sequence[float], later: int, earlier: int, comes_anyway: float
) -> tuple[float, ...]:
    """The people of each hour. Nobody in the hours it is shut, and some of them in the others."""
    if not later and not earlier:
        return tuple(visits)
    last = len(visits) - earlier
    if later < 0 or earlier < 0 or later >= last:
        raise ValueError("a shop that is shut all day is not what this is for")
    there = sum(visits[later:last])
    missed = sum(visits) - there
    if not there:
        return tuple(0.0 for _ in visits)
    more = 1 + comes_anyway * missed / there
    return tuple(v * more if later <= hour < last else 0.0 for hour, v in enumerate(visits))
