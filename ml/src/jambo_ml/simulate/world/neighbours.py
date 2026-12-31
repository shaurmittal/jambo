"""The shops around a shop: similar ones that open, close and hold sales, and large ones that draw.

Off by default. Without it a shop is alone. A street can lose its people for good
(lasting_loss.py), but nobody says why, and nothing good ever comes from outside.

A similar shop that opens takes people away, most in its first weeks, and some of those who still
come mind the price more. Now and then it brings people to the street. A similar shop that closes
first sells out at any price, which hurts, and then leaves its customers to the others. A large shop
that brings people to the street, and is no rival, does it the other way round: its closing is a
slow loss over a year.

FOUND OUTSIDE (docs/world/THE-STREET.md has the pages): a supercenter within a mile took 16 to 17%
of a supermarket's sales, mostly in visits. After a Walmart closed the shops near by lost 5% in the
first month and 20% after a year, and those that had competed with it did better. None of it is
about shoe shops. How often anything happens, and every other number, is OUR ASSUMPTION.

Hidden here. A real owner sees a shop open across the street, so a model that is told of it on that
day learns nothing it could not know. No table says it yet.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from math import isfinite
from random import Random
from types import MappingProxyType
from typing import Final

OPENS: Final = "a similar shop opens"
CLOSES: Final = "a similar shop closes"
DRAW_OPENS: Final = "a large shop opens"
DRAW_CLOSES: Final = "a large shop closes"
# Of shops, how many see it within the days below, and what it does to how many come once it is all
# there. A similar shop that closes gives, after its sale.
KINDS: Final[Mapping[str, tuple[float, tuple[float, float]]]] = MappingProxyType(
    {
        OPENS: (0.25, (-0.2, -0.04)),
        CLOSES: (0.2, (0.03, 0.15)),
        DRAW_OPENS: (0.1, (0.03, 0.15)),
        DRAW_CLOSES: (0.12, (-0.3, -0.05)),
    }
)
WITHIN_DAYS: Final = (30, 760)  # of the first day
# Days until it is all there. A similar shop takes at once, and more while it is new.
SETS_IN: Final[Mapping[str, tuple[int, int]]] = MappingProxyType(
    {OPENS: (1, 21), CLOSES: (30, 180), DRAW_OPENS: (14, 120), DRAW_CLOSES: (240, 450)}
)
BRINGS_PEOPLE: Final = 0.15  # of similar shops that open are good for the street
BRINGS: Final = (0.01, 0.08)
NEW_FOR: Final = (28, 84)  # days in which everybody wants to see it
WHILE_NEW: Final = (1.2, 2.0)  # times as much as later
# Of the similar shops that open, how many close again, and after how many days.
FAILS: Final = 0.4
FAILS_AFTER: Final = (240, 1100)
SELLS_OUT_DAYS: Final = (35, 84)  # before a shop closes
SELLS_OUT: Final = (0.04, 0.2)  # of the people it takes in that time
# A shop has so many similar ones near by, and each holds a sale so often in 28 days.
RIVALS: Final = (3, 3, 2, 1, 1)  # how likely 0, 1, 2, 3 and 4 are
SALE_CHANCE: Final = (0.05, 0.3)
SALE_DAYS: Final = (3, 14)
SALE_TAKES: Final = (0.02, 0.1)
MINDS_A_RIVAL: Final = (0.05, 0.3)  # added to how much people mind a price while it is there
_BLOCK: Final = 28
_LEAST: Final = 0.3  # whatever comes together, so many of 1 still come


@dataclass(frozen=True, slots=True)
class Change:
    """One shop near by that opens or closes."""

    what: str
    begins: date  # the day it opens, or the first day it is shut
    size: float  # what it does to how many come once it is all there
    sets_in_days: int
    new_days: int = 0  # a similar shop that opens
    while_new: float = 1.0
    ends: date | None = None  # the first day on which a shop that opened is shut again
    sells_out_days: int = 0  # before a similar shop shuts
    sells_out: float = 0.0
    minds: float = 0.0  # added to how much people mind a price while a similar shop is there

    def __post_init__(self) -> None:
        if (
            self.what not in KINDS
            or not isfinite(self.size)
            or not -0.5 < self.size < 0.5
            or self.sets_in_days < 1
            or min(self.new_days, self.sells_out_days) < 0
            or not 0 <= self.sells_out < 1
            or not 1 <= self.while_new <= 2
            or not 0 <= self.minds <= 1
            or (self.ends is not None and self.ends <= self.begins)
        ):
            raise ValueError(f"impossible change: {self!r}")


@dataclass(frozen=True, slots=True)
class Neighbours:
    """What happens around one shop, the same for the whole run."""

    changes: tuple[Change, ...]
    rivals: int  # that were there on the first day
    sale_chance: float  # of each of them, in 28 days
    sale_takes: float


def neighbours(seed: int, store_id: str, first_day: date) -> Neighbours:
    """What one shop drew. A longer run has the same."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"neighbours-v1/{seed}/{store_id}/{name}")

    rivals = draw("rivals").choices(range(len(RIVALS)), RIVALS)[0]
    changes = []
    for what, (chance, sizes) in KINDS.items():
        rng = draw(what)
        # Nobody can close who was never there.
        if rng.random() >= chance or (what == CLOSES and not rivals):
            continue
        begins = first_day + timedelta(days=rng.randint(*WITHIN_DAYS))
        size, sets_in = rng.uniform(*sizes), rng.randint(*SETS_IN[what])
        if what == OPENS:
            good, fails = rng.random() < BRINGS_PEOPLE, rng.random() < FAILS
            brings, lasts = rng.uniform(*BRINGS), rng.randint(*FAILS_AFTER)
            new_days, while_new = rng.randint(*NEW_FOR), rng.uniform(*WHILE_NEW)
            days, takes = rng.randint(*SELLS_OUT_DAYS), rng.uniform(*SELLS_OUT)
            changes.append(
                Change(
                    what,
                    begins,
                    brings if good else size,
                    sets_in,
                    new_days=new_days,
                    while_new=while_new,
                    ends=begins + timedelta(days=lasts) if fails else None,
                    sells_out_days=days if fails else 0,
                    sells_out=takes if fails else 0.0,
                    minds=rng.uniform(*MINDS_A_RIVAL),
                )
            )
        elif what == CLOSES:
            days, takes = rng.randint(*SELLS_OUT_DAYS), rng.uniform(*SELLS_OUT)
            changes.append(
                Change(what, begins, size, sets_in, sells_out_days=days, sells_out=takes)
            )
        else:
            changes.append(Change(what, begins, size, sets_in))
    return Neighbours(
        tuple(changes),
        rivals,
        draw("sale-chance").uniform(*SALE_CHANCE),
        draw("sale-takes").uniform(*SALE_TAKES),
    )


def _of_one(change: Change, day: date) -> float:
    """How many come for this one change, against the usual."""
    share = 1.0
    shuts = change.ends if change.what == OPENS else change.begins
    if (
        change.sells_out_days
        and shuts is not None
        and shuts - timedelta(days=change.sells_out_days) <= day < shuts
    ):
        share *= 1 - change.sells_out
    if day < change.begins:
        return share
    there = min(1.0, ((day - change.begins).days + 1) / change.sets_in_days)
    if change.what == OPENS and (day - change.begins).days < change.new_days:
        there *= change.while_new
    if change.ends is not None and day >= change.ends:
        there = 0.0
    return share * (1 + change.size * there)


def _sales_today(seed: int, store_id: str, around: Neighbours, day: date) -> int:
    """How many of the similar shops hold a sale on this day."""
    block, place = divmod(day.toordinal(), _BLOCK)
    found = 0
    for rival in range(_open_on(around, day)):
        rng = Random(f"neighbours-sale-v1/{seed}/{store_id}/{rival}/{block}")
        if rng.random() < around.sale_chance:
            days = rng.randint(*SALE_DAYS)
            begins = rng.randint(0, _BLOCK - days)
            found += begins <= place < begins + days
    return found


def _open_on(around: Neighbours, day: date) -> int:
    """Those of the first day that are still there. Each has a number, and the last one closes."""
    return around.rivals - sum(c.what == CLOSES and day >= c.begins for c in around.changes)


def share_that_comes_by(seed: int, store_id: str, around: Neighbours, day: date) -> float:
    """How many of the usual visitors come on this day, for the shops around alone."""
    share = (1 - around.sale_takes) ** _sales_today(seed, store_id, around, day)
    for change in around.changes:
        share *= _of_one(change, day)
    return max(_LEAST, share)


def minds_a_rival(around: Neighbours, day: date) -> float:
    """What a similar shop that has opened adds to how much people mind a price."""
    return sum(
        change.minds
        for change in around.changes
        if change.what == OPENS
        and change.begins <= day
        and (change.ends is None or day < change.ends)
    )
