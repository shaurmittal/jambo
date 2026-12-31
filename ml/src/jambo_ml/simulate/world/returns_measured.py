"""How much of what a shop sells comes back, drawn from what was measured in shops.

Off by default. Without it a shop draws its share between nothing and 40 of 100, any share as
likely as any other (shopper.py). In the audited run 5 shops of 12 had 19 to 36 of 100 pairs come
back. That is the rate of an online seller. Over a counter, where the shoe was tried on, it is a
few in a hundred:

    measured-adjacent  The middle UK shop: 5 of 100 (R2-020). All US shop sales in 2023, every
                       kind of goods: 10 of 100 by value (R1-087, R2-022, R2-023).
    retailer-estimate  One US independent: about 4 of 100 (R2-021).

None is a measurement of independent shoe or clothes shops as a group, so the range is wider than
the three numbers: 2 to 12 of 100, most often 5.

A shop with shopper types has some who bring a lot back, 30 to 80 of 100 of what they buy. With
this setting they bring back three times as often as the shop's usual shopper, and never more
than they did. The three is OUR ASSUMPTION.

The ids are those of docs/realism-rebuild/evidence.
"""

from random import Random
from typing import Final

RETURNS: Final = (0.02, 0.12, 0.05)  # of what is sold: least, most, usual
RETURNER_TIMES: Final = 3.0


def measured_returns(seed: int, store_id: str) -> float:
    """One shop's share of sales that come back. For good."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    least, most, usual = RETURNS
    return Random(f"returns-measured-v1/{seed}/{store_id}").triangular(least, most, usual)


def returner_share(usual: float, drawn: float) -> float:
    """How much a returner brings back in a shop whose usual shopper brings back this much."""
    return min(drawn, RETURNER_TIMES * usual)
