"""The bills of every month that are neither rent nor staff: energy, insurance, phone, software, the
accountant, advertising.

Off by default. Without it they are inside the rent and the wages, and since the rents are about
right they sat in the wages: the middle shop of the rebuilt world paid a quarter of what it sold to
its staff. Small Canadian shoe and clothing shops pay 17 to 20 of 100 dollars for labour, and 20 to
23 for all else (EM-002, EM-004). So staff looked dearer than they are, and sending them home saved
more than it could outside.

It makes no shop dearer that pays wages: the bill comes off the wages. It is the same every month
and does not fall with the hours or the sales. A family shop has no wages to take it from, and pays
it on top.

Nobody was found who measured these bills for small shoe shops. Energy is about 1.45 to 1.77 dollars
a square foot a year (R4-076), a small policy 136 dollars a month and more for the rest (R4-077),
and half of the shops of one state advertise for nothing (R4-066). The share is OUR ASSUMPTION: what
is left of those 20 to 23 once rent, cards, freight and the keeping of stock are paid.
"""

from dataclasses import replace
from random import Random
from typing import Final

from .fixed_costs import FixedCosts

SHARE: Final = (0.02, 0.09, 0.05)  # of what a usual shop like it sells: least, most, likeliest
WAGES_KEEP: Final = 0.6  # at least this much of the wages is for people


def overheads(seed: int, store_id: str, *, week_cents: float) -> int:
    """Cents a month, the same for the whole run."""
    if not isinstance(store_id, str) or not store_id.strip() or week_cents < 0:
        raise ValueError("missing store identity or impossible sales")
    share = Random(f"overheads-v1/{seed}/{store_id}").triangular(*SHARE)
    return round(week_cents * 365 / 7 / 12 * share / 100) * 100


def wages_without(costs: FixedCosts, a_month_cents: int) -> FixedCosts:
    """The same shop with wages that no longer hold these bills."""
    a_payday = round(a_month_cents * 12 / 365 * costs.pay_every)
    least = round(costs.wages_cents * WAGES_KEEP)
    return replace(costs, wages_cents=max(least, costs.wages_cents - a_payday))
