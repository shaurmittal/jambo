"""A shop has room for so many pairs. Above that a pair that is there is not always found.

Off by default. Without it any number of units fits, and whatever is on the shelf is found the
moment somebody asks. Three times the stock then only ever sells more, and nothing pushes back.

What a shop has room for goes by what its owner planned to keep in it, and not by what is in it:

    planned      the stock the shop opens with, or full shelves by the owner's own plan, whichever
                 is more. Full shelves are SHELF_WEEKS of the sales the owner expects
                 (owner_pay.py), which is also what the owner keeps the money for.
    comfortable  the same times the shop's own headroom, for good.

The opening stock alone would be wrong. A shop that opens thin fills up to two or three times that
in the ordinary course of its first year, and it was rented for the full shelves.

Up to the comfortable number nothing changes at all. Above it boxes stand on the floor and in the
wrong row, and a pair that is there is now and then not found while the shopper waits. The chance
grows in a straight line up to the shop's worst, and then stays there.

What is measured and what is not (docs/world/TIGHT-SPACE.md has the sources):

    measured           One shoe shop of 10,000 pairs had to keep some elsewhere at 3.8 pairs for
                       each square foot, and all of them fitted at 2.2.
    measured-adjacent  Chains keep 1.3 to 2.5 pairs for each square foot. At one chain, of books and
                       media, 16 of 100 items that customers asked staff for were there and were not
                       found.

No source has a number for how the chance grows, or for what a small shoe shop fails to find when
it is full. Those are OUR ASSUMPTION, and so is that plan. The ranges are wide on purpose.
"""

from dataclasses import dataclass
from math import exp, isfinite, log
from random import Random
from typing import Final

from .owner_pay import SHELF_WEEKS

HEADROOM: Final = (1.0, 1.9)  # comfortable over planned. By ratio
FULL_AT: Final = (1.2, 2.0)  # how far over comfortable the chance is at its worst
AT_WORST: Final = (0.03, 0.16)  # of the pairs that are there and asked for. By ratio


@dataclass(frozen=True)
class Room:
    """What one shop has room for. For good, and hidden: the owner has no such number."""

    planned_units: float
    headroom: float
    full_at: float
    at_worst: float

    def __post_init__(self) -> None:
        if not (
            all(
                isfinite(x)
                for x in (self.planned_units, self.headroom, self.full_at, self.at_worst)
            )
            and self.planned_units >= 0
            and self.headroom > 0
            and self.full_at > 1
            and 0 <= self.at_worst <= 1
        ):
            raise ValueError(f"impossible room: {self!r}")

    @property
    def comfortable_units(self) -> int:
        """Up to this many units, everything has its place."""
        return max(1, round(self.planned_units * self.headroom))

    def misses(self, units: int) -> float:
        """The chance that a pair that is there is not found, with so many units in the shop."""
        if type(units) is not int or units < 0:
            raise ValueError("units must be a whole number from 0")
        over = units / self.comfortable_units - 1
        if over <= 0:
            return 0.0
        return self.at_worst * min(1.0, over / (self.full_at - 1))


def planned_units(opening_units: int, expected_weekly: float) -> float:
    """What the owner planned to have in the shop, in units.

    opening_units is what the shop was drawn to open with, and expected_weekly how many units a week
    the owner expects to sell: the true number times the owner's guess.
    """
    if type(opening_units) is not int or opening_units < 0:
        raise ValueError("opening units must be a whole number from 0")
    if not isfinite(expected_weekly) or expected_weekly < 0:
        raise ValueError("the expected sales must be a number from 0")
    return max(float(opening_units), SHELF_WEEKS * expected_weekly)


def room(seed: int, store_id: str, planned: float) -> Room:
    """The room of one shop. planned is planned_units. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"tight-space-v1/{seed}/{store_id}/{name}")

    def by_ratio(name: str, ends: tuple[float, float]) -> float:
        """Half as much is as likely as twice as much."""
        return exp(draw(name).uniform(*map(log, ends)))

    return Room(
        planned_units=planned,
        headroom=by_ratio("headroom", HEADROOM),
        full_at=draw("full-at").uniform(*FULL_AT),
        at_worst=by_ratio("at-worst", AT_WORST),
    )


def is_found(rule: Room, seed: int, store_id: str, ask: str, variant_id: str, units: int) -> bool:
    """Whether a pair that is there is found for this shopper. units is what the shop holds today.

    ask names the request for good, so the same request for the same size meets the same luck in
    every run. What is found in a fuller shop is also found in an emptier one.
    """
    misses = rule.misses(units)
    if misses == 0:
        return True
    return Random(f"not-found-v1/{seed}/{store_id}/{ask}/{variant_id}").random() >= misses
