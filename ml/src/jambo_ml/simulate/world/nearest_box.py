"""How many boxes an owner buys when what they expect to sell does not fill them.

Off by default. Without it every owner rounds up: 14 pairs expected and 12 in the box are 2 boxes.

With it a buy goes to the nearest number of boxes. Only for an everyday shoe, which sells in any
month, an owner now and then takes the box more. Both founders said so.

How often is OUR ASSUMPTION. docs/world/NEAREST-BOX.md says why.
"""

from fractions import Fraction
from random import Random
from typing import Final

ONE_MORE: Final = (0.0, 0.2)  # of the everyday shoes


def one_more_share(seed: int, store_id: str) -> float:
    """For how many of the everyday shoes this owner rounds up."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    return Random(f"nearest-box-v1/{seed}/{store_id}/share").uniform(*ONE_MORE)


def takes_one_more(seed: int, item: str, share: float) -> bool:
    """Whether the owner rounds up for this everyday shoe. item is a style in a colour."""
    return Random(f"nearest-box-item-v1/{seed}/{item}").random() < share


def nearest_boxes(units: Fraction, box: int) -> int:
    """The number of boxes that comes closest to these units. Half a box is a box."""
    return int(units / box + Fraction(1, 2))
