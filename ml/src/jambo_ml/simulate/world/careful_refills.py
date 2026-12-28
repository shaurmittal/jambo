"""Owners who refill carefully, and buy more only of what has sold fast for a while.

Off by default. Without it one or two sales are taken for a pace that goes on, and the owner buys
two or three back.

Ishnoor's rule of 28 December 2026: "initially the shopkeeper should be sceptical and reorder back
in lesser quantities. if it is a fast mover and that too for a sustained period, only then does the
owner increase reorder number." The period is about 2 weeks, with exceptions.

The two weeks are his. Every other number is OUR ASSUMPTION, also how far stores are from the two
weeks. None was measured in a store or taken from a dataset. docs/world/CAREFUL-REFILLS.md says why
each is what it is.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from math import exp, isfinite, log
from random import Random
from typing import Final

# How many owners are never careful, and refill for the weeks to come from the first sale on.
NEVER_CAREFUL: Final = 0.1
# How long an item has to sell fast: the least, the most and the most likely number of days.
PROOF_DAYS: Final = (7, 42, 14)
# How many units of an item a week are fast, over all of its sizes. Low is likelier than high.
FAST_IS: Final = (0.5, 4.0)
# In a quiet store fewer are fast: this many times what the average item of the store sells.
TIMES_USUAL: Final = (1.0, 2.5)
# An item was sold out when this share of its sizes was, over the evenings of the second half.
SOLD_OUT: Final = 0.5


@dataclass(frozen=True, slots=True)
class CarefulRefills:
    """One owner's way of refilling. Hidden, like every habit."""

    proof_days: int
    fast_is: float  # units of an item a week
    times_usual: float  # or this many times the average item, if that is less

    def __post_init__(self) -> None:
        if (
            type(self.proof_days) is not int
            or self.proof_days < 2
            or any(
                type(number) not in (int, float) or not isfinite(number) or number <= 0
                for number in (self.fast_is, self.times_usual)
            )
        ):
            raise ValueError(f"impossible way of refilling: {self!r}")

    @property
    def later_days(self) -> int:
        """The days of the second half, tonight included. The first half has the odd day."""
        return self.proof_days // 2


@dataclass(frozen=True, slots=True)
class ItemSales:
    """One style in one colour that was on sale on all of the proof days, by the store's records."""

    style_id: str
    color: str
    earlier: int  # units sold in the first half
    later: int  # and in the second
    empty: float = 0.0  # share of its sizes that the record said were gone, over the second half

    def __post_init__(self) -> None:
        if any(type(units) is not int or units < 0 for units in (self.earlier, self.later)):
            raise ValueError("units sold must be whole numbers from 0")
        if not 0 <= self.empty <= 1:
            raise ValueError("the empty part of the shelf must be from 0 to 1")


def careful_refills(seed: int, store_id: str) -> CarefulRefills | None:
    """One owner's draw, the same for the whole run. None: this owner is never careful."""
    proof = proof_of_fast(seed, store_id)
    never = Random(f"careful-refills-v1/{seed}/{store_id}/never").random() < NEVER_CAREFUL
    return None if never else proof


def proof_of_fast(seed: int, store_id: str) -> CarefulRefills:
    """What this owner takes for a fast mover, careful with refills or not."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"careful-refills-v1/{seed}/{store_id}/{name}")

    least, most, usual = (log(days) for days in PROOF_DAYS)
    return CarefulRefills(
        proof_days=round(exp(draw("proof-days").triangular(least, most, usual))),
        fast_is=exp(draw("fast-is").uniform(*(log(units) for units in FAST_IS))),
        times_usual=draw("times-usual").uniform(*TIMES_USUAL),
    )


def fast_items(rule: CarefulRefills, items: Sequence[ItemSales]) -> frozenset[tuple[str, str]]:
    """The items that sold fast in both halves of the proof days. One good week is not enough.

    Fast is a number of units a week. In a busy store a shoe that sells steadily has shown that it
    sells, also when all the others do too. In a quiet store no shoe may sell that many, and there
    the best sellers are fast for that store. At least one unit has to go in each half.

    What sold fast and then sold out has not slowed down: an empty shelf sells nothing, and the
    owner sees that it is empty.
    """
    if len({(item.style_id, item.color) for item in items}) != len(items):
        raise ValueError("an item is listed twice")
    if not items:
        return frozenset()

    def enough(days: int, sold: int) -> float:
        usual = sold / len(items)
        return max(1, min(rule.fast_is * days / 7, rule.times_usual * usual))

    later = enough(rule.later_days, sum(item.later for item in items))
    earlier = enough(rule.proof_days - rule.later_days, sum(item.earlier for item in items))
    return frozenset(
        (item.style_id, item.color)
        for item in items
        if item.earlier >= earlier and (item.later >= later or item.empty >= SOLD_OUT)
    )


def most_to_order(*, sold: int, refilled: int, there_or_coming: int) -> int:
    """The most units of a size that a careful owner orders tonight.

    What was sold and not put back yet, over the whole run. A unit that a shopper brought back and
    that went on the shelf again is put back too. So a size never grows above what the
    store began with, and bad luck with the money is made good later. When there is nothing left
    and nothing on its way it is at least one, also when the last one was stolen.
    """
    if any(type(units) is not int or units < 0 for units in (sold, refilled)):
        raise ValueError("units must be whole numbers from 0")
    return max(sold - refilled, 1 if there_or_coming <= 0 else 0)
