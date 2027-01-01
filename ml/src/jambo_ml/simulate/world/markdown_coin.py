"""A coin for first markdowns, so that what a markdown does can be learned at all.

Off by default (markdown_coin), and no habit of shops: it is an experiment that a made-up shop runs.
Owners cut what has stopped selling. So whoever compares a shoe before and after its first cut, or
cut shoes with the others, measures the owner's eye and not the cut. In the checker's trial the
first way said 1.1 times as many sales, and a coin 2.4 times.

Here a coin is tossed for a shoe on the evening on which it would get its first markdown, once in
its life and for all its sizes. Half of them are cut, as without the coin. The others keep their
price for 13 weeks, and then the owner does as they like. Nothing else of the shop changes: the
owner does not know why, and orders, drops and clears as before.
"""

from collections.abc import Container, Hashable, Iterable, Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from random import Random
from typing import Final

KEEPS_ITS_PRICE: Final = 0.5  # of the shoes. Half is what says most with the fewest shoes
WAITS: Final = timedelta(weeks=13)  # as long as the 13 weeks that are looked at afterwards


@dataclass(frozen=True, slots=True)
class Toss:
    """One shoe on the evening of its coin. free_on: when it may be cut. None: it was cut."""

    style_id: str
    color: str
    bps: int  # the largest first markdown that the owner had in mind for one of its sizes
    free_on: date | None


def tossed(
    seed: int,
    store_id: str,
    today: date,
    proposed: Mapping[str, int],
    shoe_of: Mapping[str, tuple[str, str]],
    known: Container[Hashable],
) -> list[Toss]:
    """The coins of tonight: one for each shoe that gets a markdown and is not in known.

    proposed has the markdown of each variant, and known the shoes that had a coin or a markdown.
    """
    most: dict[tuple[str, str], int] = {}
    for name, bps in proposed.items():
        shoe = shoe_of[name]
        if bps and shoe not in known:
            most[shoe] = max(bps, most.get(shoe, 0))
    return [
        Toss(*shoe, bps, today + WAITS if _keeps(seed, store_id, shoe) else None)
        for shoe, bps in sorted(most.items())
    ]


def _keeps(seed: int, store_id: str, shoe: tuple[str, str]) -> bool:
    dice = Random(f"markdown-coin-v1/{seed}/{store_id}/{shoe[0]}/{shoe[1]}")
    return dice.random() < KEEPS_ITS_PRICE


def still_waits(tosses: Iterable[Toss], today: date) -> frozenset[tuple[str, str]]:
    """The shoes that keep their price tonight because of a coin of an earlier evening."""
    return frozenset(
        (toss.style_id, toss.color)
        for toss in tosses
        if toss.free_on is not None and today < toss.free_on
    )
