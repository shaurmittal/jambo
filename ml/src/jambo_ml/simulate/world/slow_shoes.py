"""An owner who sees that a shoe hardly sells does not refill it, so it runs out of sizes and goes.

Off by default. Without it every size that sells is put back, also of a shoe that sells once a month
and lies there for two years. A shoe left the shop only when a new one came and the owner dropped an
old one for it (range_drops.py, level_shelves.py). Until that evening the slowest was kept full.

With this an owner looks at what is there and on its way of a shoe, in all its sizes, and at what it
sold in the last LOOKS_BACK_DAYS days. When the one lasts longer than MOST_WEEKS of the other, they
put nothing back. Once enough of it has sold they do again. It is for all-year shoes that have been
on sale for that long. What is bought for a season follows season_buy in core_styles.py.

A founder's guide for independent shoe shops calls 13 to 20 weeks of stock usual and 26 and more a
shop that bought too much. That is about a whole shop and gave the middle of the range here. The
range, and how many owners never look, are OUR ASSUMPTION. Nothing was measured in a shop.
docs/world/SLOW-SHOES.md says what it changes.
"""

from dataclasses import dataclass
from math import exp, isfinite, log
from random import Random
from typing import Final

from .range_drops import LOOKS_BACK_DAYS

MOST_WEEKS: Final = (20.0, 40.0)  # by ratio, so 28 in the middle
NEVER_LOOKS: Final = 0.2  # of the owners


@dataclass(frozen=True, slots=True)
class SlowShoes:
    """How long a shoe may last before one owner stops refilling it. Hidden, like every habit."""

    most_weeks: float | None  # None: this owner refills whatever sells

    def __post_init__(self) -> None:
        weeks = self.most_weeks
        if weeks is not None and (not isfinite(weeks) or weeks <= 0):
            raise ValueError(f"impossible line for slow shoes: {self!r}")


def slow_shoes(seed: int, store_id: str) -> SlowShoes:
    """One owner's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    draw = f"slow-shoes-v1/{seed}/{store_id}"
    weeks = exp(Random(f"{draw}/weeks").uniform(*map(log, MOST_WEEKS)))
    return SlowShoes(None if Random(f"{draw}/never").random() < NEVER_LOOKS else weeks)


def is_slow(rule: SlowShoes, *, sold: int, there_or_coming: int) -> bool:
    """Whether this owner puts nothing back of this shoe tonight, by the store's own records.

    Both numbers are of all its sizes, and sold is of the last LOOKS_BACK_DAYS days. A shoe that is
    gone in every size is not slow: what the owner sees then is an empty place.
    """
    if any(type(units) is not int or units < 0 for units in (sold, there_or_coming)):
        raise ValueError("units must be whole numbers from 0")
    if rule.most_weeks is None:
        return False
    return there_or_coming * LOOKS_BACK_DAYS / 7 > rule.most_weeks * sold
