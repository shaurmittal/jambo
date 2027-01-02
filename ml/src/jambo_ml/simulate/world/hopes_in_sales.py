"""A new owner hopes for sales, and not for people who ask.

Off by default. A shop here sells about half of what it is asked for (settled_stock.py). Older
owners know that, and new ones were left out because they sign for what they hope. But that half is
how this world counts and no hope. No rent and no loan is agreed on people who ask and do not buy.
So in the trial none of 22 new owners sold what they had planned, and the middle one sold 0.45.

With this the plan of a new owner, the first stock, the rent and the staff are in what such a shop
sells. What the owner hopes on top (traffic_guess) stays whole, and so does their poorer eye.

Their first stock is as many weeks of that as older shops hold (settled_stock.py). It was 3 to 40
weeks for new ones alone, so a third of them opened with less than five weeks on the shelves. A
franchise of running shops asks for 12 to 21 (R4-093).

There is no number of its own in here. docs/world/HOPES-IN-SALES.md says what it changes.
"""

from dataclasses import replace

from .costs_of_sales import SELLS
from .fixed_costs import FixedCosts
from .settled_stock import REALLY_SELLS


def signed_for_sales(costs: FixedCosts) -> FixedCosts:
    """The rent and the wages of a new opening, by what it hopes to sell.

    costs is what costs_of_sales gives a new opening: a rent by all that its owner hopes to be
    asked for, and wages by what a usual shop sells, before that was read again.
    """
    return replace(
        costs,
        # Rents are agreed in whole tens.
        rent_cents=round(costs.rent_cents * SELLS * REALLY_SELLS / 1000) * 1000,
        wages_cents=round(costs.wages_cents * REALLY_SELLS),
    )
