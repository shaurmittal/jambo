"""How much new a shop takes in, by how much of its range wears out.

One setting, keeps_up, off by default. Without it collections.py draws how many collections a shop
has and how much they bring, and neither knows anything of the shop. So a shop whose every shoe is
gone after a season may bring in nothing for years, and one that sells the same work boot for ever
may bring in most of its range again. One shop in five never takes in a new shoe at all.

With it a shop replaces about what wears out. How much that is follows from two things the shop has
already: how many of its styles go with a season (core_styles.py), and how many of those are
classics that come back (carry_over.py). Most owners bring in about that, some less and some more.
A few let their range run down, and half of those take in nothing.

With ends such a shop does not do so for ever (buys_again). It lets its range go for one to two
years, a part of them before the first day, and then it buys new shoes like all others.

It changes how much new there is and how many collections bring it. When they come, what is in them
and what they cost stays as it is. All of it is hidden. Every number is our assumption and none was
measured. docs/world/KEEPS-UP.md says more.
"""

from dataclasses import dataclass, replace
from datetime import date, timedelta
from random import Random
from typing import Final

from .carry_over import CLASSIC_KEEPS, FASHION_KEEPS, CarryRule
from .collections import A_YEAR, A_YEAR_WEIGHTS, CollectionRule, LessNew, collection_rule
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
# With ends: for how many days such a shop lets its range run down, from before the run on.
LETS_GO_DAYS: Final = (365, 730)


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


def _draw(seed: int, store_id: str, name: str) -> Random:
    return Random(f"keeps-up-v1/{seed}/{store_id}/{name}")


def keeps_up(
    seed: int, store_id: str, core: CoreRule, carry: CarryRule, *, ends: bool = False
) -> KeepsUp:
    """One shop's draw, the same for the whole run. Each part has a stream of its own.

    The dates, and how many collections there are, stay those of collection_rule. Only a shop that
    takes in new shoes and had no collection gets some. With ends this is the shop's way once it
    buys again, and buys_again says until when it does not.
    """

    def draw(name: str) -> Random:
        return _draw(seed, store_id, name)

    rule = collection_rule(seed, store_id)
    gone = wears_out(core, carry)
    if not ends and _lets_go(seed, store_id):
        part = _too_little(seed, store_id)
    else:
        part = draw("keeps-up").triangular(*KEEPS_UP)
    a_year = rule.a_year if part else 0
    if part and not a_year:
        a_year = draw("a-year").choices(A_YEAR[1:], A_YEAR_WEIGHTS[1:])[0]
    return KeepsUp(gone, part, replace(rule, a_year=a_year, renewed_share=min(1.0, part * gone)))


def _lets_go(seed: int, store_id: str) -> bool:
    return _draw(seed, store_id, "runs-down").random() < RUNS_DOWN


def _too_little(seed: int, store_id: str) -> float:
    """What such a shop replaces, of what wears out."""
    if _draw(seed, store_id, "nothing").random() < NOTHING:
        return 0.0
    return _draw(seed, store_id, "too-little").uniform(*TOO_LITTLE)


def buys_again(seed: int, store_id: str, way: KeepsUp, first_day: date) -> LessNew | None:
    """Until when a shop that let its range run down takes in less than its way. None: it did not.

    way is keeps_up with ends. The first day of the run is any day of the time that it lasts.
    """
    if not _lets_go(seed, store_id):
        return None
    lasts = _draw(seed, store_id, "lets-go").randint(*LETS_GO_DAYS)
    left = round(lasts * _draw(seed, store_id, "how-far").random())
    return LessNew(
        until=first_day + timedelta(days=left),
        part=min(1.0, _too_little(seed, store_id) / way.replaces),
    )
