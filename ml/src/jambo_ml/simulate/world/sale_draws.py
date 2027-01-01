"""A sale in the window that brings people in who would have walked past.

Off by default. Without it a cut price moves only those who are in the shop already, so a sale of
the whole shop is as quiet at the door as any other day.

FOUND OUTSIDE (R2-071: Lam and others, Marketing Science 2001, a Canadian clothing shop and a chain
in the United States that sells shoes; abstract only): price offers hardly change how many people
walk past and bring more of them in. The more of the shop is on offer the more come in, a clearance
brings in fewer than other sales of many things, and an offer on little may even do harm. How many
more come is not in the abstract. Every number here is OUR ASSUMPTION, and some shops draw almost
nothing.

Part of those who come for a sale would have come anyway in the weeks after it. An offer that has
been there for long is no news: only what is off beyond the cut that people are used to counts.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from math import isfinite
from random import Random
from typing import Final

DRAWS: Final = (0.0, 0.35, 0.10)  # more visitors with the whole shop at the cut of a usual sale
A_USUAL_CUT: Final = 2000  # basis points
MOST: Final = 1.5  # times that: half off draws no more than a cut of 30%
UNSEEN: Final = 0.10  # of the shoes on offer: with fewer, nobody notices from the street
CLEARANCE: Final = (0.2, 0.8)  # of what another sale draws, for shoes whose season is over
TAKEN: Final = (0.2, 0.8)  # of the people more, who would have come later
LATER_DAYS: Final = 28


@dataclass(frozen=True, slots=True)
class SaleDraws:
    """What a sale does at the door of one shop. Hidden."""

    draws: float
    clearance: float
    taken: float

    def __post_init__(self) -> None:
        if (
            any(not isfinite(n) or n < 0 for n in (self.draws, self.clearance, self.taken))
            or self.clearance > 1
            or self.taken > 1
        ):
            raise ValueError(f"impossible way of a sale at the door: {self!r}")


def sale_draws(seed: int, store_id: str) -> SaleDraws:
    """One shop's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"sale-draws-v1/{seed}/{store_id}/{name}")

    return SaleDraws(
        draws=draw("draws").triangular(*DRAWS),
        clearance=draw("clearance").uniform(*CLEARANCE),
        taken=draw("taken").uniform(*TAKEN),
    )


def more_come(rule: SaleDraws, shoes: Mapping[object, tuple[float, bool]]) -> float:
    """How many more come in today, as a part of a usual day.

    shoes has every shoe that the shop sells today: what is off its tag beyond what people are used
    to, in basis points, and whether its season is over.
    """
    if not shoes:
        return 0.0
    on_offer = sum(off > 0 for off, _ in shoes.values()) / len(shoes)
    if on_offer <= UNSEEN:
        return 0.0
    seen = sum(
        min(MOST, max(0.0, off) / A_USUAL_CUT) * (rule.clearance if over else 1.0)
        for off, over in shoes.values()
    )
    return rule.draws * seen / len(shoes)


def share_that_comes_for_it(rule: SaleDraws, more: Mapping[date, float], day: date) -> float:
    """Times as many people as without any sale. more has what each day so far has drawn."""
    after = sum(more.get(day - timedelta(days=n), 0.0) for n in range(1, LATER_DAYS + 1))
    return max(0.0, 1 + more.get(day, 0.0) - rule.taken * after / LATER_DAYS)
