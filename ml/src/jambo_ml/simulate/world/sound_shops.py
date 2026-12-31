"""A shop that has been there for years pays what it can pay.

Rent, staff and margin used to be drawn apart from each other. So a shop could keep 35 of 100
dollars and owe 45 for rent and staff from its first day, and no advice could save it. Such a shop
closed long ago. Here the rent and the staff of a shop that exists already fit what it keeps of its
sales, less its other costs and a profit or a small loss of its own. A new opening stays as it was:
its owner signed for what they hoped, and that can be hopeless.

Afterwards shops still lose money: by what they buy, by a bad year, by a street that empties. Only
losses that were there before the first decision are gone, mostly.

Independent shoe and clothing shops keep 3 to 7 of 100 dollars before the owner's pay, and an
estimated 15 to 35 of 100 lose money in a year (EM-002, EM-004, EM-006 in
docs/rebuild/evidence/money.md). LOST and OTHERS are read off this world's own shops (seeds 42 and
7, 13 shops that exist already) and have to be looked at again when prices or costs change.
"""

from dataclasses import replace
from random import Random
from typing import Final

from .fixed_costs import FixedCosts

PROFIT: Final = (-0.05, 0.15, 0.04)  # of sales: least, most, likeliest
LOST: Final = 0.15  # of sales: what markdowns and losses take off the margin on the tag
OTHERS: Final = 0.07  # of sales: cards, freight, a loan, keeping and unpacking stock
LEAST, MOST = 0.12, 0.42  # of sales, rent and staff together


def sound_costs(
    seed: int, store_id: str, costs: FixedCosts, *, week_cents: float, tag_margin: float
) -> FixedCosts:
    """The same rent and wages, both larger or smaller by one factor.

    week_cents is what a usual shop like this one sells in a week, tag_margin what is left of a sale
    at the full price.
    """
    if not store_id.strip() or week_cents < 0 or not tag_margin < 1:
        raise ValueError("missing store identity or impossible sales")
    a_year = costs.rent_cents * 12 + costs.wages_cents * 365 / costs.pay_every
    if a_year == 0 or week_cents == 0:
        return costs
    profit = Random(f"sound-shops-v1/{seed}/{store_id}").triangular(*PROFIT)
    can_pay = min(MOST, max(LEAST, tag_margin - LOST - OTHERS - profit))
    # A family that draws no wages, or that owns the building, has the more left for it.
    owed = a_year / (week_cents * 365 / 7)
    factor = (
        min(1.0, can_pay / owed)
        if not (costs.rent_cents and costs.wages_cents)
        else (can_pay / owed)
    )
    return replace(
        costs,
        rent_cents=round(costs.rent_cents * factor / 1000) * 1000,
        wages_cents=round(costs.wages_cents * factor),
    )
