"""An owner who drops slow items: when they look at the range, and what goes.

Off by default. Without it a style stays in the range for ever, as it did in every store before
this file.

The owner goes by the store's own records and a taste of their own. An item that was out of stock
sold little, so an owner will sometimes drop what shoppers still ask for. That is wanted: it is
the demand that a till never sees.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/RANGE-DROPS.md says why each is what it is.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from math import exp
from random import Random
from typing import Final

from .owner_types import OwnerType, stream

# How many items go for each one that arrives: none, half or as many. Each is as likely.
PER_ARRIVAL: Final = (0.0, 0.5, 1.0)
# In a store that brings in nothing new, the share of its range that goes at one look, for an
# owner who drops one for one. An owner who drops half drops half of this.
TRIMMED: Final = Fraction(1, 20)
# How far an owner's liking counts against the sales. At 1, an item they love counts as if it sold
# 2.7 times as much, and one they hate as if it sold 2.7 times less.
TASTE: Final = (0.0, 1.0)
# The sales the owner looks at: 13 weeks. Without collections it is also the time between looks.
LOOKS_BACK_DAYS: Final = 91
# What has been on sale for less than eight weeks stays.
NEW_DAYS: Final = 56
# No owner drops the last few items: a store opens with at least six styles.
KEEPS: Final = 6
# Where a careful owner's draw goes when owners come as types (owner_types.py): more goes for each
# arrival, and their own liking counts for less against the sales.
LEANS: Final = {"per-arrival": 1, "taste": -1}


@dataclass(frozen=True, slots=True)
class DropRule:
    """One owner's way with slow items. Hidden: the records only show what is not reordered."""

    per_arrival: float
    taste: float
    phase: int  # which days are for looking, in a store without collections

    def __post_init__(self) -> None:
        if (
            type(self.per_arrival) not in (int, float)
            or not 0 <= self.per_arrival <= 1
            or type(self.taste) not in (int, float)
            or not 0 <= self.taste <= 5
            or type(self.phase) is not int
            or not 0 <= self.phase < LOOKS_BACK_DAYS
        ):
            raise ValueError(f"impossible drop rule: {self!r}")


@dataclass(frozen=True, slots=True)
class RangeItem:
    """One style in one colour, as the store's own records show it tonight."""

    style_id: str
    color: str
    # Days on sale among the last 13 weeks, tonight included, and never more than the records go
    # back. With stock or without: the owner does not think of that here.
    days_on_sale: int
    units_sold: int  # of all its sizes, in those days

    def __post_init__(self) -> None:
        if (
            type(self.days_on_sale) is not int
            or not 1 <= self.days_on_sale <= LOOKS_BACK_DAYS
            or type(self.units_sold) is not int
            or self.units_sold < 0
        ):
            raise ValueError(f"impossible range item: {self!r}")

    @property
    def pace(self) -> Fraction:
        """What it sold in a day. Half a unit is added, so that a liking also tells two items
        apart that did not sell at all."""
        return Fraction(2 * self.units_sold + 1, 2 * self.days_on_sale)


def drop_rule(seed: int, store_id: str, owner: OwnerType | None = None) -> DropRule:
    """One store's draw, the same for the whole run. Each part has a stream of its own.

    With an owner's type the two parts named in LEANS lean with it.
    """
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        key = f"range-drops-v1/{seed}/{store_id}/{name}"
        return stream(key, owner, LEANS.get(name, 0))

    return DropRule(
        per_arrival=draw("per-arrival").choice(PER_ARRIVAL),
        taste=draw("taste").uniform(*TASTE),
        phase=draw("phase").randrange(LOOKS_BACK_DAYS),
    )


def is_review(rule: DropRule, day: date, *, arrived: int | None) -> bool:
    """Whether the owner looks at the range tonight.

    arrived is how many items (a style in a colour) of a new collection went on sale today. None
    is for a store that brings in no collections. It looks every 13 weeks.
    """
    if arrived is None:
        return (day.toordinal() + rule.phase) % LOOKS_BACK_DAYS == 0
    return arrived > 0


def drops(
    seed: int,
    store_id: str,
    day: date,
    rule: DropRule,
    items: Sequence[RangeItem],
    *,
    arrived: int | None,
    room: int = 0,
) -> tuple[tuple[str, str], ...]:
    """The items to drop tonight, by style and colour. Ask on a review only.

    items is everything on sale that is not dropped yet, with what arrived today. What sold least
    a day goes first, as this owner's liking has it. Nothing goes that is new, or that sells
    better than half of the range, and the last few always stay. room is how many places are empty
    already, because a shoe went back to its brand since the last look: so many fewer have to go.
    """
    if len({(item.style_id, item.color) for item in items}) < len(items):
        raise ValueError("an item is there twice")
    each = Fraction(rule.per_arrival)
    wanted = each * (TRIMMED * len(items) if arrived is None else arrived)
    # A half is rounded up or down by chance.
    luck = Random(f"range-drops-half-v1/{seed}/{store_id}/{day}").random()
    count = int(wanted) + (luck < wanted - int(wanted))
    count -= room
    slower = sorted(items, key=lambda item: (item.pace, item.style_id, item.color))
    slower = slower[: len(items) // 2]

    def liked(item: RangeItem) -> tuple[float, str, str]:
        name = f"range-drops-liking-v1/{seed}/{store_id}/{item.style_id}/{item.color}"
        liking = exp(rule.taste * Random(name).uniform(-1, 1))
        return float(item.pace) * liking, item.style_id, item.color

    old = sorted((item for item in slower if item.days_on_sale >= NEW_DAYS), key=liked)
    count = max(0, min(count, len(items) - KEEPS))
    return tuple(sorted((item.style_id, item.color) for item in old[:count]))
