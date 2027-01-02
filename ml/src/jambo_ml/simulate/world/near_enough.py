"""An order that is below a brand's smallest sum: fill it up, wait, or ask the rep.

Off by default. Without it an owner fills every order up as far as their own limit allows
(smallest_order.py), also one of 60 dollars at a brand that wants 500. So they buy pairs they did
not need, every time a single size runs out.

With it, by the answer of a shop owner's side (Ishnoor, 2 January 2027), as the middle of a range:

- An order that is nearly large enough is filled up, as before.
- One that is far below waits, and goes out with what else runs out of that brand.
- Once an order has waited for some weeks, whatever it is short of, the owner asks the rep to send
  it anyway. Reps often do that for whoever pays on time, and seldom for anybody else.

Ishnoor put "nearly" at 75 to 95 of 100. Where one owner draws the line, how long they wait, who
fills up whatever it is, and how often a rep says yes are OUR ASSUMPTION. Nothing was measured in a
store or taken from a dataset. docs/world/NEAR-ENOUGH.md says why each is what it is.
"""

from dataclasses import dataclass
from datetime import date
from math import isfinite
from random import Random
from typing import Final, Literal

Does = Literal["send", "fill", "wait", "ask"]

FILLS_ANYWAY: Final = 0.2  # of owners fill up whatever is missing
NEAR: Final = (0.55, 0.9)  # of the sum, from which the others fill up
ASKS_AFTER: Final = (14, 45)  # days that an order has waited
YES: Final = 0.6  # of the times that a rep is asked by a shop that pays on time
YES_LATE: Final = 0.15  # and by one that has a bill past its day


@dataclass(frozen=True, slots=True)
class NearEnough:
    """What one owner does with an order that is too small. For good, and hidden."""

    from_share: float
    asks_after: int

    def __post_init__(self) -> None:
        if (
            not isfinite(self.from_share)
            or not 0 <= self.from_share <= 1
            or type(self.asks_after) is not int
            or self.asks_after < 1
        ):
            raise ValueError(f"impossible owner: {self!r}")


def near_enough(seed: int, store_id: str) -> NearEnough | None:
    """One owner's draw, the same for the whole run. None: they fill up whatever is missing."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"near-enough-v1/{seed}/{store_id}/{name}")

    if draw("anyway").random() < FILLS_ANYWAY:
        return None
    return NearEnough(
        from_share=draw("near").uniform(*NEAR), asks_after=draw("asks").randint(*ASKS_AFTER)
    )


def what_they_do(
    rule: NearEnough, today: date, *, wanted_cents: int, least_cents: int, since: date | None
) -> Does:
    """What the owner does tonight with what they want of one brand.

    least_cents is the brand's smallest sum. since is the evening from which an order of this brand
    has waited, or the one on which the rep last said no. None: none waits.
    """
    if wanted_cents < 0 or least_cents < 0:
        raise ValueError("impossible order")
    if wanted_cents >= least_cents:
        return "send"
    if since is not None and (today - since).days >= rule.asks_after:
        return "ask"
    return "fill" if is_near(rule, wanted_cents, least_cents) else "wait"


def is_near(rule: NearEnough, wanted_cents: int, least_cents: int) -> bool:
    """Whether so little is missing that the owner fills it up. Also when a rep has said no."""
    return wanted_cents >= rule.from_share * least_cents


def rep_says_yes(
    seed: int, supplier_id: str, store_id: str, today: date, *, pays_late: bool
) -> bool:
    """Whether the brand sends an order that is too small, this one time."""
    if not supplier_id.strip() or not store_id.strip():
        raise ValueError("missing identity")
    luck = Random(f"near-enough-v1/{seed}/{supplier_id}/{store_id}/rep/{today.isoformat()}")
    return luck.random() < (YES_LATE if pays_late else YES)
