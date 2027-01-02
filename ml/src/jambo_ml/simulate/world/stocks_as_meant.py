"""One person decides how much a shop holds, how many shoes it has and how much spare it keeps.

Off by default. Those were three dice, as if three people ran the shop. The weeks an owner means to
hold (cover_weeks) made the first day and nothing after it: a year later the stock of 67 older shops
went with what their owner meant by 0.15, and with how many shoes they have for what they sell by
0.60. So owners who mean to hold 10 weeks held as much as all others.

With this the place an owner has among all owners in the weeks they mean to hold is their place too
in the number of shoes of a shop of their kind, and in the spare that they keep of a size that
sells. Who wants a full shop has many shoes and a deep back room, who wants a lean one has few.

No range changes and no number is new: over many shops there are as many wide ranges and as many
large spares as before. They are only with other people. docs/world/STOCKS-AS-MEANT.md says more.
"""

from math import log

from .catalog_habits import RANGES as CATALOG_RANGES
from .habits import RANGES as OWNER_RANGES


def place_among_owners(cover_weeks: float) -> float:
    """Where an owner who drew these weeks of stock stands among all: 0 the leanest, 1 the fullest.

    cover_weeks is as catalog_habits drew it, by ratio, before anything was made of it.
    """
    low, high = CATALOG_RANGES["cover_weeks"]
    if not low * 0.999 <= cover_weeks <= high * 1.001:
        raise ValueError(f"no owner draws {cover_weeks} weeks of stock")
    return min(1.0, max(0.0, log(cover_weeks / low) / log(high / low)))


def spare_pct(place: float) -> int:
    """The safety margin of an owner in this place (OwnerHabits.margin_pct)."""
    if not 0 <= place <= 1:
        raise ValueError("a place from 0 to 1 is needed")
    low, high = OWNER_RANGES["margin_pct"]
    return round(low + place * (high - low))
