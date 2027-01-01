"""More shoes share the same shoppers, and an owner who buys for a season knows some of that.

Off by default (shared_shoppers). Without it an owner reads off what one shoe sells today and buys
as if every shoe of the next season would sell as much. In January a shop may have 176 sizes in
season and in April 620, with no more people in the door. Each then sells a third of what it did,
and the shop sits on nearly three times the stock. That was so in all four shops looked at on 2
January 2027, and an owner who knew no seasons at all did better.

Here the owner looks at the list: how many sizes sell now, and how many will be on offer in the
season they buy for. Most allow for a part of the difference, and some never think of it.

That most small shops keep no written budget for buying is in docs/reality-audit (R-024, there an
inference). How many think of it and how far is OUR ASSUMPTION. Nothing was measured in a store or
taken from a dataset. docs/world/SHARED-SHOPPERS.md says why each number is what it is.
"""

from dataclasses import dataclass
from math import isfinite
from random import Random
from typing import Final

NEVER_THINKS: Final = 0.2  # of the owners
ALLOWS_FOR: Final = (0.3, 1.0)  # of the difference, for the others. 1 is all of it


@dataclass(frozen=True, slots=True)
class SharedShoppers:
    """How far one owner allows for it. Hidden, like every habit."""

    allows_for: float

    def __post_init__(self) -> None:
        if not isfinite(self.allows_for) or not 0 <= self.allows_for <= 1:
            raise ValueError(f"impossible way to plan a season: {self!r}")

    def part(self, *, now: float, then: float) -> float:
        """What a size will sell in the season against now, when this many are on offer.

        now and then are sizes of shoes, on average over the days that each is about. With nothing
        to go by now the owner allows for nothing. It works both ways: fewer shoes sell more each.
        """
        if min(now, then) < 0:
            raise ValueError("there is no less than nothing on offer")
        return (now / then) ** self.allows_for if now and then else 1.0


def shared_shoppers(seed: int, store_id: str) -> SharedShoppers:
    """One owner's draw, the same for the whole run."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"shared-shoppers-v1/{seed}/{store_id}/{name}")

    if draw("never").random() < NEVER_THINKS:
        return SharedShoppers(0.0)
    return SharedShoppers(draw("allows-for").uniform(*ALLOWS_FOR))
