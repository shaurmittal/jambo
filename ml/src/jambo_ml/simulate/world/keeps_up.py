"""How much new a shop takes in, by how much of its range wears out.

One setting, keeps_up, off by default. Without it collections.py draws how many collections a shop
has and how much they bring, and neither knows anything of the shop. So a shop whose every shoe is
gone after a season may bring in nothing for years, and one that sells the same work boot for ever
may bring in most of its range again. One shop in five never takes in a new shoe at all.

With it a shop replaces about what wears out. How much that is follows from two things the shop has
already: how many of its styles go with a season (core_styles.py), and how many of those are
classics that come back (carry_over.py). Most owners bring in about that, some less and some more.
A few let their range run down, and half of those take in nothing.

It changes how much new there is and how many collections bring it. When they come, what is in them
and what they cost stays as it is. All of it is hidden. Every number is our assumption and none was
measured. docs/world/KEEPS-UP.md says more.
"""

from dataclasses import dataclass, replace
from random import Random
from typing import Final

from .carry_over import CLASSIC_KEEPS, FASHION_KEEPS, CarryRule
from .collections import A_YEAR, A_YEAR_WEIGHTS, CollectionRule, collection_rule
from .core_styles import CoreRule

# What a year takes from the wish for a style that sells all year: some are stopped by their brand.
CORE_LOSES: Final = 0.08
# Shops that let their range run down, and how much of what wears out such a shop still replaces.
# Half of them replace nothing.
RUNS_DOWN: Final = 0.12
NOTHING: Final = 0.5
TOO_LITTLE: Final = (0.1, 0.6)
# The same for all others: the least, the most and the likeliest.
KEEPS_UP: Final = (0.7, 1.4, 1.0)


@dataclass(frozen=True, slots=True)
class KeepsUp:
    """One shop's way. Hidden."""

    wears_out: float  # of the range in a year
    replaces: float  # of that
    rule: CollectionRule

    def __post_init__(self) -> None:
        if not (0 <= self.wears_out <= 1 and self.replaces >= 0):
            raise ValueError(f"impossible way to keep up: {self!r}")


def wears_out(core: CoreRule, carry: CarryRule) -> float:
    """What a year takes from the wish for this shop's range if nothing new comes."""
    classic, fashion = (1 - sum(part) / 2 for part in (CLASSIC_KEEPS, FASHION_KEEPS))
    seasonal = carry.classics * classic + (1 - carry.classics) * fashion
    return core.core_share * CORE_LOSES + (1 - core.core_share) * seasonal


def keeps_up(seed: int, store_id: str, core: CoreRule, carry: CarryRule) -> KeepsUp:
    """One shop's draw, the same for the whole run. Each part has a stream of its own.

    The dates, and how many collections there are, stay those of collection_rule. Only a shop that
    takes in new shoes and had no collection gets some.
    """

    def draw(name: str) -> Random:
        return Random(f"keeps-up-v1/{seed}/{store_id}/{name}")

    rule = collection_rule(seed, store_id)
    gone = wears_out(core, carry)
    if draw("runs-down").random() < RUNS_DOWN:
        none = draw("nothing").random() < NOTHING
        part = 0.0 if none else draw("too-little").uniform(*TOO_LITTLE)
    else:
        part = draw("keeps-up").triangular(*KEEPS_UP)
    a_year = rule.a_year if part else 0
    if part and not a_year:
        a_year = draw("a-year").choices(A_YEAR[1:], A_YEAR_WEIGHTS[1:])[0]
    return KeepsUp(gone, part, replace(rule, a_year=a_year, renewed_share=min(1.0, part * gone)))
