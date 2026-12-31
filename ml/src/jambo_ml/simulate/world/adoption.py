"""An owner who is given advice on what to reorder, and does not always take it.

Off by default. Without it a simple buying rule (assembly_buying_rules.py) decides every refill of
a shop, on every evening, to the unit. That is no owner with an assistant: it is the assistant
alone in the shop. Whatever such a rule earns is what perfect obedience earns, and no product gets
that (reality audit, Agent 2, N-2; register issue RB-077).

With it the rule's refills are advice. The owner still has a plan of their own for the same
evening, which is what they would have ordered without any advice. Then:

    not looked at   Some evenings the owner does not open the advice. They order by their own plan.
    followed        A line of the advice is ordered as it stands.
    changed         Or the owner moves it towards their own number, some all the way.

What is measured and what is not (docs/world/ADOPTION.md has the sources):

    measured-adjacent  Store managers of a fashion chain took a pricing tool's advice as given in
                       61 of 100 decisions in the chain's own stores and 46 of 100 in franchised
                       ones. The share never went above 70 of 100.
    mechanism          People use a forecast more when they may change it, and order towards the
                       average of what they have seen.

Those are managers of a chain and prices, not owners and refills. So the shares here are drawn
from wide ranges around them, and how often an owner looks and how far they move a number are OUR
ASSUMPTION. Not built: trust that falls after advice that was seen to be wrong, and advice that is
worth less on a longer list.
"""

from dataclasses import dataclass
from datetime import date
from math import isfinite
from random import Random
from typing import Final

LOOKS: Final = (0.5, 1.0)  # of evenings, the owner opens the advice
FOLLOWS: Final = (0.25, 0.8, 0.5)  # of advised lines, taken as given: least, most, usual
OWN_WEIGHT: Final = (0.3, 1.0)  # of the way from the advice to their own number, for the others


@dataclass(frozen=True)
class Adoption:
    """How one owner takes advice. For good, and hidden: no record says what was advised."""

    looks: float
    follows: float
    own_weight: float

    def __post_init__(self) -> None:
        shares = (self.looks, self.follows, self.own_weight)
        if not all(type(x) in (int, float) and isfinite(x) and 0 <= x <= 1 for x in shares):
            raise ValueError(f"impossible adoption: {self!r}")


OBEDIENT: Final = Adoption(looks=1.0, follows=1.0, own_weight=0.0)


def adoption(seed: int, store_id: str) -> Adoption:
    """One owner's draw."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"adoption-v1/{seed}/{store_id}/{name}")

    return Adoption(
        looks=draw("looks").uniform(*LOOKS),
        follows=draw("follows").triangular(FOLLOWS[0], FOLLOWS[1], FOLLOWS[2]),
        own_weight=draw("own").uniform(*OWN_WEIGHT),
    )


def looks_tonight(how: Adoption, seed: int, store_id: str, day: date) -> bool:
    """Whether the owner opens the advice on this evening."""
    return Random(f"adoption-looks-v1/{seed}/{store_id}/{day}").random() < how.looks


def taken(
    how: Adoption, seed: int, store_id: str, day: date, variant_id: str, advised: int, own: int
) -> int:
    """How many units the owner orders of one line, given the advice and their own number.

    Either can be 0: advice to order what the owner would not have, or none for what they would.
    """
    if advised < 0 or own < 0:
        raise ValueError("units are never below 0")
    luck = Random(f"adoption-line-v1/{seed}/{store_id}/{day}/{variant_id}")
    if luck.random() < how.follows:
        return advised
    return round(advised + how.own_weight * (own - advised))
