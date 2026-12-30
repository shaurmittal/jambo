"""Pairs that go back into the wrong box, and a till that is wrong before the first day.

Off by default. Without it a record goes wrong when a unit vanishes, a delivery is typed in wrong or
a sale is rung up as another size, and every shop opens its books with a perfect till. At a yearly
count about one record in ten is then wrong. The founders said 35 to 65 of 100.

Whoever tries on two sizes leaves two pairs and two boxes on the floor. Now and then a pair ends up
in the box of the size beside it. The shop then has one pair less of the one size and one more of
the other, by its boxes, and nobody writes that down. Clothes carry their size on themselves, so it
happens to them far less often.

A shop that exists already has done this since it last counted everything, and has lost a unit now
and then. So its till is wrong on the first day.

Hidden: neither the owner nor the till knows. Every number but the founders' is OUR ASSUMPTION. None
was measured in a store or taken from a dataset. docs/world/WRONG-BOXES.md says why each is what it
is.
"""

from bisect import bisect
from collections.abc import Mapping
from datetime import date
from itertools import accumulate
from math import exp, isfinite, log
from random import Random
from typing import Final

from .stock_counts import StockCounts
from .wrong_rings import Alike

NEVER: Final = 0.1  # of shops always look into the box before it goes back
OF_ASKS: Final = (0.01, 0.15)  # of the others, by ratio: half as many is as likely as twice as many
CLOTHES: Final = 0.3  # times as often, where the size is on the piece itself
LONGEST_WEEKS: Final = 156  # who never counts everything has done so for this long at most


def wrong_box_share(seed: int, store_id: str, *, shoes: bool) -> float:
    """Of a hundred people who ask, after how many a pair is in the wrong box. For good."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"wrong-boxes-v1/{seed}/{store_id}/{name}")

    if draw("never").random() < NEVER:
        return 0.0
    low, high = OF_ASKS
    return exp(draw("share").uniform(log(low), log(high))) * (1 if shoes else CLOTHES)


def put_back_as(
    share: float,
    seed: int,
    store_id: str,
    ask: str,
    asked_for: str,
    alike: Mapping[str, Alike],
    shelf: Mapping[str, int],
) -> tuple[str, str] | None:
    """The size a pair is of, and the size of the box it is in now. None: all is where it belongs.

    ask names the request for good, whatever else happens in the store. The pairs on the floor are
    the size they asked for and those beside it, as far as they are there once this shopper has
    left. shelf is what is really there.
    """
    luck = Random(f"wrong-box-v1/{seed}/{store_id}/{ask}")
    if luck.random() >= share:
        return None
    return _mixed_up(luck, asked_for, alike, shelf)


def _mixed_up(
    luck: Random, about: str, alike: Mapping[str, Alike], shelf: Mapping[str, int]
) -> tuple[str, str] | None:
    tried = (about, *alike[about].beside)
    which, where = luck.random(), luck.random()
    there = [name for name in tried if shelf[name] > 0]
    if len(tried) < 2 or not there:
        return None
    pair = there[int(which * len(there))]
    # Both are sizes of the same shoe, a size or two apart.
    others = [name for name in tried if name != pair]
    return pair, others[int(where * len(others))]


def weeks_since_a_count(rule: StockCounts, first_day: date) -> float:
    """How long before the first day the whole shop was counted last, by the owner's own habit."""
    if not rule.times_a_year:
        return LONGEST_WEEKS
    year = 365
    begins = (rule.begins + n * year // rule.times_a_year for n in range(rule.times_a_year))
    days = min((first_day.toordinal() - day) % year or year for day in begins)
    return days / 7


def wrong_at_first(
    share: float,
    seed: int,
    store_id: str,
    opening: Mapping[str, int],
    alike: Mapping[str, Alike],
    *,
    weeks: float,
    asks_a_week: float,
    lost_a_day: float,
) -> dict[str, int]:
    """What the till says on the first day of a shop that exists already.

    opening is what is really there, of all that is on sale by then, and stays as it is. weeks is
    weeks_since_a_count. lost_a_day is the chance that a unit on the shelf vanishes in a day.
    """
    if not all(isfinite(n) and n >= 0 for n in (weeks, asks_a_week, lost_a_day)):
        raise ValueError("impossible weeks before the first day")
    there = {name: units for name, units in opening.items() if units > 0}
    says = dict(opening)
    if not there:
        return says
    luck = Random(f"wrong-at-first-v1/{seed}/{store_id}")
    names = sorted(there)
    upto = list(accumulate(there[name] for name in names))
    # Who asks, asks for what there is much of.
    for _ in range(round(weeks * asks_a_week * share)):
        about = names[bisect(upto, luck.random() * upto[-1])]
        mixed = _mixed_up(luck, about, alike, opening)
        if mixed is None:
            continue
        # The pair is in the box it is in today. The till still knows it as what it is.
        real, today = mixed[1], mixed[0]
        if says[today] > 0:
            says[today] -= 1
            says[real] += 1
    for name in names:
        gone = Random(f"wrong-at-first-v1/{seed}/{store_id}/lost/{name}")
        kept = exp(-lost_a_day * weeks * 7)
        # Of a few more than are left today some are gone.
        says[name] += sum(gone.random() >= kept for _ in range(there[name]))
    return says
