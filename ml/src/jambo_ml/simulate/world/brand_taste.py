"""Some brands are wanted more than others, so a brand says something about a shoe nobody sold yet.

Off by default. Without it how wanted a shoe is has nothing to do with who makes it (register issue
RB-101). Then nobody can know anything about a new shoe, no owner and no Jambo, and a shop that
drops a brand loses no more than its number of shoes.

With it a run draws how much of the difference between shoes goes with their brand, and each brand
a standing. It does not change how wanted any shoe is, nor how many of each there are: it only says
which brand makes which shoe. A brand that people like gets more of the good ones. So the shoppers,
the prices and the stock stay what they were, and only the name on the box moves.

What a brand is worth is hidden. The name of the brand is not: a shop learns from its own sales
which ones sell. A shoe keeps its brand however long the run is, for each is thrown by itself.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/THREE-SMALL-RULES.md says why each is what it is.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from functools import lru_cache
from math import exp, isfinite, sqrt
from random import Random
from typing import Final

# Of the difference between shoes, on a log scale, the part that goes with the brand. One for a run.
# It begins at nothing: nobody has measured it for shoe shops.
GOES_WITH_THE_BRAND: Final = (0.0, 0.4)
# Of a brand's standing, the part that is the same in every shop of the run. The rest is the town's.
SAME_EVERYWHERE: Final = 0.7
# No standing and no shoe counts for more than this many usual differences.
MOST: Final = 2.5


@dataclass(frozen=True, slots=True)
class BrandTaste:
    """How much brands say about shoes in one run. Hidden."""

    part: float  # from 0 (nothing) to below 1

    def __post_init__(self) -> None:
        if type(self.part) not in (int, float) or not 0 <= self.part < 1:
            raise ValueError(f"impossible part for the brand: {self!r}")

    @property
    def pull(self) -> float:
        """How strongly a liked brand draws a good shoe, so that the brand explains this part."""
        return sqrt(self.part / (1 - self.part))


def brand_taste(seed: int) -> BrandTaste:
    """One draw for the run, the same for all its shops."""
    return BrandTaste(Random(f"brand-taste-v1/{seed}/part").uniform(*GOES_WITH_THE_BRAND))


@lru_cache(maxsize=16384)
def standing_of(seed: int, store_id: str, supplier_id: str) -> float:
    """How much better than a usual brand this one is liked here: 0 is usual, and 1 is a lot."""
    if not store_id.strip() or not supplier_id.strip():
        raise ValueError("missing store or supplier identity")
    everywhere = Random(f"brand-taste-v1/{seed}/{supplier_id}").gauss(0, 1)
    here = Random(f"brand-taste-v1/{seed}/{supplier_id}/{store_id}").gauss(0, 1)
    both = sqrt(SAME_EVERYWHERE) * everywhere + sqrt(1 - SAME_EVERYWHERE) * here
    return _at_most(both)


def maker_of(
    rule: BrandTaste,
    seed: int,
    store_id: str,
    style_id: str,
    liked: float,
    brands: Sequence[tuple[str, float]],
) -> str:
    """Which brand makes this shoe.

    liked is how wanted the shoe is beside a usual one, in usual differences: 0 is usual. brands are
    those the shop buys from, with the share of its range that each has (CatalogHabits.suppliers).
    """
    if not isfinite(liked):
        raise ValueError("how wanted a shoe is has to be a number")
    if not brands or any(share < 0 for _, share in brands) or not any(s for _, s in brands):
        raise ValueError("a shop needs a brand to buy from")
    good = _at_most(liked)
    weights = [
        share * exp(rule.pull * good * standing_of(seed, store_id, name)) for name, share in brands
    ]
    luck = Random(f"brand-taste-v1/{seed}/{store_id}/{style_id}/maker")
    return luck.choices([name for name, _ in brands], weights=weights)[0]


def _at_most(number: float) -> float:
    return min(MOST, max(-MOST, number))
