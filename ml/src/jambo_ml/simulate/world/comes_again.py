"""Shoppers who come back for a size that was gone.

Off by default. Without it whoever leaves with nothing is lost for good, so an empty shelf is always
a sale lost and never one that comes later.

Some look in again after a while and do not know whether it is there. Of others the store takes the
name, and calls them when a box brings what they asked for. Nobody waits for ever.

It goes by who left with nothing and by what came in, and never by what is on the shelf. Hidden: a
till does not know that somebody was here before. Every number is OUR ASSUMPTION. None was measured
in a store or taken from a dataset. docs/world/COMES-AGAIN.md says why each is what it is.
"""

from collections.abc import Collection, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from math import isfinite
from random import Random
from typing import Final

NOBODY_COMES: Final = 1 / 3  # of stores, as in every store today
SHARE: Final = (0.0, 0.6)  # in the others, of those who left with nothing
NO_NAMES: Final = 0.5  # of stores never take a name
NAMES: Final = (0.0, 0.8)  # in the others, of those who would come again
GAP_DAYS: Final = (3, 21)  # the longest until somebody looks in again
LONGEST_DAYS: Final = (7, 60)  # the longest that anybody still wants it
MOST_TIMES: Final = (1, 3)  # how often somebody asks again at most
# Whoever is called comes on one of the days after it, up to this one.
CALLED_DAYS: Final = 4


@dataclass(frozen=True, slots=True)
class ComesAgain:
    """How the shoppers of one store come back for what was gone. Hidden: nobody tells the owner."""

    share: float
    names: float
    gap_days: int
    longest_days: int
    most_times: int

    def __post_init__(self) -> None:
        shares, counts = (self.share, self.names), (self.gap_days, self.longest_days)
        if any(
            type(n) not in (int, float) or not isfinite(n) or not 0 <= n <= 1 for n in shares
        ) or any(type(n) is not int or n < 1 for n in (*counts, self.most_times)):
            raise ValueError(f"impossible way to come again: {self!r}")


@dataclass(frozen=True, slots=True)
class LetDown:
    """Somebody who left with nothing today, because their first choice was gone."""

    ask_id: str  # the id of the request, or Hoping.ask_id if they were here before
    variant_id: str


@dataclass(frozen=True, slots=True)
class Hoping:
    """Somebody who still wants what was gone."""

    visit_id: str  # of the day they first asked. The same person keeps it
    variant_id: str
    times: int  # which time it is that they ask again: 1 is the first
    until: date
    comes: date | None  # the day they mean to come. None: the store has their name and will call

    @property
    def ask_id(self) -> str:
        """The id of their next request. It tells one person who asks twice from two people."""
        return f"{self.visit_id}/again-{self.times}"


def comes_again(seed: int, store_id: str) -> ComesAgain:
    """One store's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"comes-again-v1/{seed}/{store_id}/{name}")

    share, names = draw("share"), draw("names")
    nobody, no_names = share.random() < NOBODY_COMES, names.random() < NO_NAMES
    return ComesAgain(
        share=0.0 if nobody else share.uniform(*SHARE),
        names=0.0 if no_names else names.uniform(*NAMES),
        gap_days=draw("gap").randint(*GAP_DAYS),
        longest_days=draw("longest").randint(*LONGEST_DAYS),
        most_times=draw("times").randint(*MOST_TIMES),
    )


def this_morning(
    hoping: Sequence[Hoping], today: date
) -> tuple[tuple[Hoping, ...], tuple[Hoping, ...]]:
    """Who comes again today, and who still waits. Ask it on days the store is open only.

    Whoever meant to come on a day the store was shut comes on the next one it is open.
    """
    wanting = [one for one in hoping if one.until >= today]
    comes = [one.comes is not None and one.comes <= today for one in wanting]
    return (
        tuple(one for one, now in zip(wanting, comes, strict=True) if now),
        tuple(one for one, now in zip(wanting, comes, strict=True) if not now),
    )


def tonight(
    seed: int,
    store_id: str,
    rule: ComesAgain,
    waiting: Sequence[Hoping],
    came: Sequence[Hoping],
    let_down: Sequence[LetDown],
    came_in: Collection[str],
    today: date,
) -> tuple[Hoping, ...]:
    """Who still wants something after the close.

    waiting and came are the two answers of this_morning. let_down is everybody who left with
    nothing today, those who came again too. came_in is the variants that a box brought today.

    Each shopper has throws of their own, so whoever is let down under two owners does the same.
    """
    if len({one.ask_id for one in let_down}) != len(let_down):
        raise ValueError("a shopper is there twice")

    def called(one: Hoping) -> Hoping:
        if one.comes is not None or one.variant_id not in came_in:
            return one
        draw = Random(f"comes-again-called-v1/{seed}/{store_id}/{one.ask_id}")
        return replace(one, comes=today + timedelta(days=draw.randint(1, CALLED_DAYS)))

    before = {one.ask_id: one for one in came}
    still = [called(one) for one in waiting]
    for person in let_down:
        known = before.get(person.ask_id)
        visit_id = person.ask_id if known is None else known.visit_id
        draw = Random(f"comes-again-shopper-v1/{seed}/{store_id}/{visit_id}")
        again, has_name = draw.random() < rule.share, draw.random() < rule.names
        until = today + timedelta(days=draw.randint(1, rule.longest_days))
        times = 1
        if known is not None:
            until, times = known.until, known.times + 1
        if not again or times > rule.most_times:
            continue
        gap = Random(f"comes-again-gap-v1/{seed}/{store_id}/{visit_id}/{times}")
        comes = None if has_name else today + timedelta(days=gap.randint(1, rule.gap_days))
        still.append(Hoping(visit_id, person.variant_id, times, until, comes))
    return tuple(one for one in still if one.until > today)
