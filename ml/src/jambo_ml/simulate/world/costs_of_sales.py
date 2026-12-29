"""Rent and staff as shares of what a shop sells.

Off by default. Without it both are shares of what the owner hopes to keep (fixed_costs.py). Shops
sell less than their owners hope, so the middle shop paid 22 of 100 dollars it sold for rent, which
no shop can.

A shop that exists already signed its lease long ago and pays what fits its sales. The owner of a
new opening signed for the sales they hope for, and that can be far too much. Staff is hired as one
goes, so in every shop it fits what the shop sells.

The founders named 5 to 12 of 100 dollars sold for rent and 15 to 25 for staff, with some shops
outside, and shops that mostly exist already. Every other number is OUR ASSUMPTION. None was
measured in a store or taken from a dataset. docs/world/COSTS-OF-SALES.md says why each is what
it is.
"""

from collections.abc import Sequence
from dataclasses import replace
from math import exp, log, sqrt
from random import Random
from typing import Final

from .business import Store
from .catalog import Variant
from .catalog_habits import USUAL, CatalogHabits
from .fixed_costs import FixedCosts
from .shopper import Preferences

# Of all shops, new openings. Each run draws its own share from this.
NEW_OPENINGS: Final = (0.1, 0.3)
# Of the dollars sold. The founders' ranges.
RENT: Final = (0.05, 0.12)
STAFF: Final = (0.15, 0.25)
# How many draws are inside them. Fewer finished shops are, since a shop sells more or less than the
# usual one.
INSIDE: Final = 0.95
# What a usual shop of this world sells of all that is asked for, at full price: sizes are missing,
# and some is sold for less. Seen in its own finished shops.
SELLS: Final = 0.62
NO_RENT: Final = 0.1  # of owners own the building, as in fixed_costs.py
NO_STAFF: Final = 0.1  # of shops are run by the family, who draw no wages here
_WIDTHS: Final = 1.96  # 95 of 100 draws of a bell curve are within this many of its widths


def is_new_opening(seed: int, store_id: str) -> bool:
    """Whether this shop opened on the first day of the run. The others exist already."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    share = Random(f"new-openings-v1/{seed}").uniform(*NEW_OPENINGS)
    return Random(f"new-opening-v1/{seed}/{store_id}").random() < share


def usual_week_cents(
    store: Store,
    rows: Sequence[Variant],
    shoppers: Preferences,
    *,
    habits: CatalogHabits = USUAL,
    hoped: bool,
) -> float:
    """The sales of a week, less what comes back: as a usual shop sells, or as its owner hopes.

    Hopes are a guess at how many will ask, and that everybody gets what they ask for. rows is the
    range the store opens with, without what comes later.
    """
    if not rows or any(row.store_id != store.store_id for row in rows):
        raise ValueError("rows of one store are needed")
    units = sum(row.opening_units for row in rows)
    price = sum(row.price_cents for row in rows) / len(rows)
    if units:
        price = sum(row.opening_units * row.price_cents for row in rows) / units
    asked = store.weekly_visits * shoppers.conversion * price * (1 - shoppers.return_probability)
    return asked * (habits.traffic_guess if hoped else SELLS)


def a_share(luck: Random, usual: tuple[float, float]) -> float:
    """Mostly inside the range, as often below it as above, and seldom far outside."""
    low, high = usual
    return sqrt(low * high) * exp(luck.gauss(0, log(high / low) / 2 / _WIDTHS))


def costs_of_sales(
    seed: int,
    store: Store,
    costs: FixedCosts,
    rows: Sequence[Variant],
    shoppers: Preferences,
    *,
    habits: CatalogHabits = USUAL,
) -> FixedCosts:
    """The same shop with another rent and other wages. All else is as fixed_costs drew it."""

    def draw(name: str) -> Random:
        return Random(f"costs-of-sales-v1/{seed}/{store.store_id}/{name}")

    sells = usual_week_cents(store, rows, shoppers, hoped=False)
    signed_for = sells
    if is_new_opening(seed, store.store_id):
        signed_for = usual_week_cents(store, rows, shoppers, habits=habits, hoped=True)
    rent, staff = draw("rent"), draw("staff")
    rent_share = 0.0 if rent.random() < NO_RENT else a_share(rent, RENT)
    staff_share = 0.0 if staff.random() < NO_STAFF else a_share(staff, STAFF)
    return replace(
        costs,
        rent_cents=round(signed_for * 365 / 7 / 12 * rent_share / 1000) * 1000,
        wages_cents=round(sells * costs.pay_every / 7 * staff_share),
    )
