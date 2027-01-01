"""Shops too small to pay a normal rent, or too large for one owner, are left out of the world.

Two settings, both off by default: smallest_shop and largest_shop. Without the first a third of the
stores are made to sell less than a real storefront needs. Without the second a few sell so much
that their dollars drown those of all others.

A shop beyond a line is drawn again as another shop, with an id of its own. It is not moved to the
line, which would put many shops on one spot. A shop between the lines is the same shop as without
the settings. Only what a shop is made to sell counts, before its first day: one that later sells
less, or goes broke, stays in the world.

The founders named about 120,000 US dollars of sales a year for the smallest shop, and
3 to 5 million for the largest. Every other number is OUR ASSUMPTION. docs/world/SHOP-LIMITS.md
says why each is what it is.
"""

from collections.abc import Sequence
from math import isfinite
from random import Random
from typing import Final

from .business import Store
from .catalog import Variant

# Of sales a year, in US dollars. Each run draws a line of its own from each.
SMALLEST_DOLLARS: Final = (100_000, 140_000)
LARGEST_DOLLARS: Final = (3_000_000, 5_000_000)
# A shop sells this much of what it is asked for: sizes are missing, and some is sold for less.
# Read off this world on 29 December. With the rebuilt settings a shop sells less, and the runtime
# gives the share of settled_stock.py instead (is_left_out, sells).
SOLD_OF_ASKED: Final = 0.7
CAD_PER_USD: Final = 1.4
AGAIN: Final = 1_000_000  # far more stores than any run has


def smallest_year_cents(seed: int) -> int:
    """The sales in a year, in US cents, that the smallest shop of this run has."""
    return round(Random(f"smallest-shop-v1/{seed}").uniform(*SMALLEST_DOLLARS) * 100)


def largest_year_cents(seed: int) -> int:
    """The sales in a year, in US cents, that the largest shop of this run has."""
    return round(Random(f"largest-shop-v1/{seed}").uniform(*LARGEST_DOLLARS) * 100)


def made_to_sell_cents(store: Store, conversion: float, opening: Sequence[Variant]) -> float:
    """What would be sold in a year, in US cents, if everybody who asks got it at full price.

    conversion is the store's own (shopper.preferences), and opening the range it opens with,
    without what comes later, or a longer run would have other shops.
    """
    if not opening or any(row.store_id != store.store_id for row in opening):
        raise ValueError("the opening range of one store is needed")
    if not isfinite(conversion) or not 0 < conversion <= 1:
        raise ValueError("a share of the visits is needed")
    price = sum(row.price_cents for row in opening) / len(opening)
    year = store.weekly_visits * conversion * price * 365 / 7
    return year / CAD_PER_USD if store.currency == "CAD" else year


def is_left_out(
    seed: int,
    store: Store,
    conversion: float,
    opening: Sequence[Variant],
    *,
    smallest_shop: bool,
    largest_shop: bool,
    sells: float = SOLD_OF_ASKED,
) -> bool:
    """Whether another shop is drawn in the place of this one. The two are the settings.

    sells is how much a usual shop of this world sells of what it is asked for. The founders' lines
    are sales, so a share that is too high lets in shops that end far under the line.
    """
    if not isfinite(sells) or not 0 < sells <= 1:
        raise ValueError("a share of what it is asked for is needed")
    year = made_to_sell_cents(store, conversion, opening) * sells
    return (smallest_shop and year < smallest_year_cents(seed)) or (
        largest_shop and year > largest_year_cents(seed)
    )


def drawn_again(index: int, times: int) -> int:
    """The number that business() gets for the shop that is drawn in the place of store index.

    times says how often this place was drawn before. 0 is the store itself.
    """
    if type(index) is not int or type(times) is not int or not 0 <= index < AGAIN or times < 0:
        raise ValueError("a store number below a million is needed")
    return index + times * AGAIN
