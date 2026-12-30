"""Owners who keep their shelves from filling up, and who bring enough money to start with.

Off by default. Without it every new style adds to the stock, because nothing makes room for it, and
the pairs that are left of a dropped item stay in the store for good.

An owner draws how many items go when new ones come, when the leftovers leave, and the money they
open with. The first buy of a style, while nothing tells yet what the store sells, is as deep as the
opening stock for every owner.

It goes by what an owner sees. Every number is OUR ASSUMPTION. None was measured in a store or taken
from a dataset. docs/world/LEVEL-SHELVES.md says why each is what it is.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from math import exp, isfinite, log
from random import Random
from typing import Final

from .catalog import Variant
from .owner_types import OwnerType, stream

# How many owners put one back after a single sale. The others buy for the weeks to come, as if it
# went on like that. A setting of its own (one_back), so that it can be measured alone.
ONE_BACK: Final = 0.5
# How many items go for each one that arrives, and how many owners in ten do that.
PER_ARRIVAL: Final = ((0.0, 1), (0.5, 3), (1.0, 6))
# How long after it was dropped the last pairs of an item leave, for most owners.
CLEARS_AFTER_DAYS: Final = (28, 182)
NEVER_CLEARS: Final = 0.1
# What somebody who buys leftovers in bulk pays, as a share of what they cost.
CLEARING_PCT: Final = (5, 50)
# Stock and money on the first day, in weeks of the sales the owner expects, at cost. An owner who
# opens with little on the shelf has the rest of it in the bank.
START_WEEKS: Final = (20.0, 45.0)
# Where a careful owner's draw goes when owners come as types (owner_types.py): more goes for each
# arrival, and they clear sooner. Who never clears is drawn as before (one in ten, so how soon says
# more), and so is the rest, which is no matter of care.
LEANS: Final = {"per-arrival": 1, "clears-after": -1}


@dataclass(frozen=True, slots=True)
class LevelShelves:
    """One owner's way of keeping the stock level. Hidden, like every habit."""

    per_arrival: float  # instead of the one of range_drops.py
    clears_after_days: int | None  # None: the leftovers stay until they are sold
    clearing_pct: int
    start_weeks: float

    def __post_init__(self) -> None:
        days = self.clears_after_days
        if (
            type(self.per_arrival) not in (int, float)
            or not 0 <= self.per_arrival <= 1
            or (days is not None and (type(days) is not int or days < 1))
            or type(self.clearing_pct) is not int
            or not 0 <= self.clearing_pct <= 100
            or type(self.start_weeks) not in (int, float)
            or not isfinite(self.start_weeks)
            or self.start_weeks < 0
        ):
            raise ValueError(f"impossible way of keeping shelves level: {self!r}")


def level_shelves(seed: int, store_id: str, owner: OwnerType | None = None) -> LevelShelves:
    """One store's draw, the same for the whole run. Each part has a stream of its own.

    With an owner's type the parts named in LEANS lean with it.
    """
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        key = f"level-shelves-v1/{seed}/{store_id}/{name}"
        return stream(key, owner, LEANS.get(name, 0))

    def by_ratio(name: str, ends: tuple[float, float]) -> float:
        """Half as much is as likely as twice as much."""
        return exp(draw(name).uniform(*map(log, ends)))

    shares, weights = zip(*PER_ARRIVAL, strict=True)
    never = draw("never-clears").random() < NEVER_CLEARS
    return LevelShelves(
        per_arrival=draw("per-arrival").choices(shares, weights)[0],
        clears_after_days=None if never else round(by_ratio("clears-after", CLEARS_AFTER_DAYS)),
        clearing_pct=draw("clearing").randint(*CLEARING_PCT),
        start_weeks=by_ratio("start-weeks", START_WEEKS),
    )


def puts_one_back(seed: int, store_id: str) -> bool:
    """Whether this owner buys one back after a single sale, and no more (Buyer.one_back)."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    return Random(f"level-shelves-v1/{seed}/{store_id}/one-back").random() < ONE_BACK


def is_cleared(rule: LevelShelves, dropped: date, today: date) -> bool:
    """Whether what is left of an item that was dropped on that evening leaves the store by now."""
    if today < dropped:
        raise ValueError("today is before the item was dropped")
    days = rule.clears_after_days
    return days is not None and (today - dropped).days >= days


def clearing_cents(rule: LevelShelves, unit_cost_cents: int, units: int) -> int:
    """What the store gets for its leftovers, in whole cents, rounded down."""
    if any(type(n) is not int or n < 0 for n in (unit_cost_cents, units)):
        raise ValueError("cost and units must be whole numbers from 0")
    return unit_cost_cents * units * rule.clearing_pct // 100


def usual_depth(opening: Sequence[Variant], first_day: date) -> Fraction | None:
    """The units of a size the store opens with, on average, of what is on sale that day.

    The owner knows no more of a new style than of these, so its first buy is as deep, as long as
    nothing tells what the store sells (Buyer.first_units). None: nothing is on sale yet.
    """
    units = [row.opening_units for row in opening if row.launch <= first_day]
    return Fraction(sum(units), len(units)) if any(units) else None


def start_cents(
    rule: LevelShelves, opening: Sequence[Variant], first_day: date, expected_weekly: float
) -> int:
    """The money the owner needs on the first day, beside the stock that is there.

    expected_weekly is how many units a week the owner expects to sell: the true number times the
    owner's guess (CatalogHabits.traffic_guess). The store opens with this or with what it would
    have anyway, whichever is more.
    """
    if not isfinite(expected_weekly) or expected_weekly < 0:
        raise ValueError("the expected sales must be a number from 0")
    on_sale = [row for row in opening if row.launch <= first_day]
    if not on_sale:
        return 0
    stock = sum(row.opening_units * row.cost_cents for row in on_sale)
    a_unit = sum(row.cost_cents for row in on_sale) / len(on_sale)
    return max(0, int(rule.start_weeks * expected_weekly * a_unit) - stock)
