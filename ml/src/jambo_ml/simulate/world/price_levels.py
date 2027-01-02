"""What a shop asks for its goods as a whole, and why some ask far less or far more.

Off by default. Without it a shop draws its middle markup from 1.6 to 3.2 times cost, half as much
as likely as twice as much. So one in four asks under 1.9 and one in five over 2.8, and nothing
about the shop says why: its staff, its rent and its shoppers are as anybody's.

With it most shops sell brands that everybody can look up, and ask 2.2 to 2.5 times cost in the
middle. The two ends stay, and each has a reason:

- a shop that asks little lives by a cheap place or by shelves that serve themselves;
- a shop that asks much sells its own label, which costs nothing elsewhere.

Ishnoor said on 2 January 2027 what the levels are and what each end lives by
(docs/realism-rebuild/20-markups.md), as middles of ranges. How many shops are of each kind, and how
much less such a place or such a staff costs, is OUR ASSUMPTION. Nothing was measured in a store.
docs/world/PRICE-LEVELS.md says why each is what it is.
"""

from dataclasses import dataclass
from math import exp, isfinite, log
from random import Random
from typing import Final, Literal

Kind = Literal["brands", "cheap place", "self-service", "own label"]

LITTLE: Final = 0.10  # of the shops ask little
MUCH: Final = 0.07  # and sell their own label
BRANDS: Final = (1.95, 2.35, 2.75)  # least, likeliest, most: half of them from 2.2 to 2.5
ASKS_LITTLE: Final = (1.6, 1.9)
OWN_LABEL: Final = (2.8, 3.6)
# What is left of the usual rent and the usual wages. Both are a share of what the goods bring, so
# they are less for a shop that asks little before any of this.
CHEAP_PLACE: Final = (0.4, 0.9)
SELF_SERVICE: Final = (0.7, 0.5)


@dataclass(frozen=True, slots=True)
class PriceLevel:
    """How one shop prices, the same for good. Hidden, but for its tags."""

    kind: Kind
    markup: float
    rent: float = 1.0
    wages: float = 1.0

    def __post_init__(self) -> None:
        numbers = self.markup, self.rent, self.wages
        if not all(isfinite(n) and n > 0 for n in numbers) or self.markup <= 1:
            raise ValueError(f"impossible price level: {self!r}")


def price_level(seed: int, store_id: str) -> PriceLevel:
    """One shop's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"price-level-v1/{seed}/{store_id}/{name}")

    def by_ratio(ends: tuple[float, float]) -> float:
        return exp(draw("markup").uniform(*(log(end) for end in ends)))

    kind = draw("kind").random()
    if kind < LITTLE:
        if draw("reason").random() < 0.5:
            return PriceLevel("cheap place", by_ratio(ASKS_LITTLE), *CHEAP_PLACE)
        return PriceLevel("self-service", by_ratio(ASKS_LITTLE), *SELF_SERVICE)
    if kind >= 1 - MUCH:
        return PriceLevel("own label", by_ratio(OWN_LABEL))
    least, likeliest, most = BRANDS
    return PriceLevel("brands", draw("markup").triangular(least, most, likeliest))
