"""Which seasonal hits an owner orders again in the season, and what the brand then still has.

Two settings, hits_again and seasonal_sells_out, both off by default. Without them an owner orders
a fixed share of what sells fast again, whatever the size of the hit: a shoe that is gone in four
weeks with twenty to go is left alone as often as one that sells a little faster than planned. And
the brand has nearly all of it.

The founders' answer of 30 December 2026: 9 to 10 of 10 owners try to get more of the first shoe
and 2 to 4 of 10 of one that sells 10 to 25% faster than planned. Of the first, 2 to 5 of 10 soon
get a full run of the core sizes, and the others get scraps or nothing. Over all hits, 30 to 40%
are ordered again.

The wish and what comes of it are two things. The wish goes by what the store's own records say:
the pairs that were there for the season, those that are sold and the days that are gone. What the
brand has goes by how wanted the shoe truly is, and never by what a store sells or orders. So two
buying rules meet the same gaps, as in supplier_stock.py. It is hidden until the brand says it.

Every other number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/HITS-AGAIN.md says why each is what it is.
"""

from datetime import date
from math import exp, isfinite, log
from random import Random
from typing import Final

# A hit that sells so many times as fast as planned is ordered again as often as the owner's own
# share of hits says (refilled_share in core_styles.py).
USUAL_PACE: Final = 1.25
# When the pace is twice as high, the odds are 2 to the power of this as high.
STEEP: Final = 3.0
# With fewer days left to sell the new box in, fewer owners take the trouble.
WORTH_DAYS: Final = 56
# A shoe that is gone before it could prove anything counts as a hit once so many pairs are sold.
LEAST_SOLD: Final = 3

# How often the brand still has every size of a usual seasonal shoe in its season.
FULL_RUN: Final = 0.6
# When a shoe is twice as wanted, the odds of a full run are 2 to the power of minus this as high.
WANTED_ELSEWHERE: Final = 0.8
# Of the shoes without a full run, those that are gone in every size.
ALL_GONE: Final = 0.4
# Of the others, how often one size is still there: a core size, and one at the ends of the run.
CORE_LEFT: Final = 0.25
ENDS_LEFT: Final = 0.75


def pace(*, sold: int, meant: int, days: int, season_days: int, depth: float) -> float:
    """How fast a shoe sells against its owner's plan. 1 is by plan, 0 is nothing sold.

    meant is all that was there for the season, sold or not. days have gone since it began or,
    when the shoe is sold out, had gone when it sold out. season_days is from there to the end.
    An owner who buys for a part of the season (depth in core_styles.py) means to be out by then.
    """
    if not (0 <= sold <= meant and days >= 1 and season_days >= 1 and 0 < depth < float("inf")):
        raise ValueError("impossible season")
    return (sold / meant) * min(1.0, depth) * season_days / days if meant else 0.0


def gone_early(*, sold: int, left: int) -> bool:
    """Whether a shoe is a hit without the usual proof: it is gone in every size.

    left is what is there and what is still to come for the season.
    """
    if sold < 0 or left < 0:
        raise ValueError("units must be whole numbers from 0")
    return left == 0 and sold >= LEAST_SOLD


def chance_to_ask(share: float, times: float, *, days_left: int) -> float:
    """How likely an owner wants more of a shoe that sells so many times as fast as planned.

    share is the owner's own, of all hits. days_left are those on which a new box could still sell.
    """
    if not 0 <= share <= 1 or not isfinite(times) or times < 0:
        raise ValueError("impossible hit")
    if times <= 1 or days_left <= 0:
        return 0.0
    worth = min(1.0, days_left / WORTH_DAYS)
    return worth * _tilted(share, STEEP * log(times / USUAL_PACE))


def asks_again(
    seed: int,
    store_id: str,
    item: tuple[str, str],
    season: date,
    share: float,
    times: float,
    *,
    days_left: int,
) -> bool:
    """Whether the owner tries to get more of this shoe tonight.

    There is one throw for a shoe and a season, whose first day season is. So it does not matter
    how often the owner looks, and who wants more of it wants no less when it sells faster still.
    """
    luck = Random(f"hits-again-v1/{seed}/{store_id}/{'/'.join(item)}/{season}").random()
    return luck < chance_to_ask(share, times, days_left=days_left)


def is_core_size(place: int, sizes: int) -> bool:
    """Whether a size is in the middle half of the run. place counts from 0, the smallest."""
    if not 0 <= place < sizes:
        raise ValueError("no such size")
    return abs(2 * place - (sizes - 1)) <= sizes / 2


def brand_has(seed: int, shoe: str, season: date, place: int, sizes: int, *, appeal: float) -> bool:
    """Whether the brand still has this size of a seasonal shoe, for a refill in its season.

    shoe names the brand, the store and the shoe. appeal is how wanted it truly is, 1 being a usual
    shoe (lifecycle.py). It is one answer for the season. What a brand lacks for other reasons
    (supplier_stock.py) comes on top.
    """
    if not isfinite(appeal) or appeal <= 0:
        raise ValueError("impossible appeal")
    is_core = is_core_size(place, sizes)
    draw = Random(f"brand-has-v1/{seed}/{shoe}/{season}")
    if draw.random() < _tilted(FULL_RUN, -WANTED_ELSEWHERE * log(appeal)):
        return True
    if draw.random() < ALL_GONE:
        return False
    luck = Random(f"brand-has-size-v1/{seed}/{shoe}/{season}/{place}").random()
    return luck < (CORE_LEFT if is_core else ENDS_LEFT)


def _tilted(share: float, by: float) -> float:
    """A share with its odds raised by so much on a log scale."""
    return share / (share + (1 - share) * exp(-by))
