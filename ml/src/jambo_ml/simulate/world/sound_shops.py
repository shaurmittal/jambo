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

A loan is one that a bank would have given. It used to be a share of what the owner hoped to earn,
and took 5 to 25 of every 100 dollars sold from two shops of five. A bank wants a profit of 1.25
times what is paid back (R4-067), and hardly any shop has that for 5 of 100. Small retailers who owe
anything mostly owe 25,000 to 250,000 dollars (R4-040), the shops of one state far less (R4-028).
Over five to ten years with 7 to 11% of interest (R4-082, R4-083) that is about 1 to 6 of 100
dollars sold for a shop that sells half a million. The sum is ours, and so is LOAN.
"""

from dataclasses import replace
from random import Random
from typing import Final

from .fixed_costs import FixedCosts
from .other_costs import OtherCosts

PROFIT: Final = (-0.05, 0.15, 0.04)  # of sales: least, most, likeliest
LOST: Final = 0.15  # of sales: what markdowns and losses take off the margin on the tag
OTHERS: Final = 0.07  # of sales: cards, freight, a loan, keeping and unpacking stock
LOAN: Final = (0.005, 0.07, 0.02)  # of sales, what goes back to the bank: least, most, likeliest
LEAST, MOST = 0.12, 0.42  # of sales, rent and staff together


def sound_costs(
    seed: int,
    store_id: str,
    costs: FixedCosts,
    *,
    week_cents: float,
    tag_margin: float,
    on_top_cents: int = 0,
) -> FixedCosts:
    """The same rent and wages, both larger or smaller by one factor.

    week_cents is what a usual shop like this one sells in a week, tag_margin what is left of a sale
    at the full price. on_top_cents is what else falls due each month and is in neither: a family
    that draws no wages has nothing that its everyday bills could come out of.
    """
    if not store_id.strip() or week_cents < 0 or not tag_margin < 1:
        raise ValueError("missing store identity or impossible sales")
    a_year = costs.rent_cents * 12 + costs.wages_cents * 365 / costs.pay_every
    if a_year == 0 or week_cents == 0:
        return costs
    profit = Random(f"sound-shops-v1/{seed}/{store_id}").triangular(*PROFIT)
    on_top = on_top_cents * 12 / (week_cents * 365 / 7)
    can_pay = min(MOST, max(LEAST, tag_margin - LOST - OTHERS - profit - on_top))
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


def sound_loan(seed: int, store_id: str, others: OtherCosts, *, week_cents: float) -> OtherCosts:
    """The same shop with a loan that fits what it sells. Who has none gets none."""
    if not store_id.strip() or week_cents < 0:
        raise ValueError("missing store identity or impossible sales")
    if not others.loan_cents:
        return others
    share = Random(f"sound-loan-v1/{seed}/{store_id}").triangular(*LOAN)
    return replace(others, loan_cents=round(week_cents * 365 / 7 / 12 * share / 1000) * 1000)
