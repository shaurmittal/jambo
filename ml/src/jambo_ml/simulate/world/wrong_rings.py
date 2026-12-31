"""A pair that is rung up at the till as another size or colour of the same shoe.

Off by default. Without it the till always knows what went out of the door, and a record goes wrong
only when a unit vanishes, a box is typed in wrong or a sale is keyed in late.

With it now and then the wrong box is scanned or the wrong line is touched. One mistake makes two
wrong records: the size that left is still there by the till, and the one that did not leave is
missing. The sale in the books is of a size that nobody bought.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/WRONG-RINGS.md says why each is what it is.
"""

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from math import exp, log
from random import Random
from typing import Final

from .catalog import Variant
from .size_runs import sizes_next_to

NEVER: Final = 0.25  # of stores: they scan every tag and it is always the right one
OF_SALES: Final = (0.001, 0.04)  # the least and the most of the others, few of them near the most
SIZE: Final = 0.7  # of mistakes are in the size. The others are in the colour
NEXT_TO_IT: Final = 0.8  # of the wrong sizes are one up or down. The others are any of the shoe


@dataclass(frozen=True, slots=True)
class Alike:
    """What one item can be mistaken for, in a fixed order: the same style and nothing else."""

    beside: tuple[str, ...] = ()  # the same colour, a size up or down
    sizes: tuple[str, ...] = ()  # the same colour, further away
    colors: tuple[str, ...] = ()  # the same size


def wrong_share(seed: int, store_id: str) -> float:
    """Of a hundred sales of this store, how many are rung up wrong, as a share. For good."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    if Random(f"wrong-rings-v1/{seed}/{store_id}/never").random() < NEVER:
        return 0.0
    low, high = OF_SALES
    return exp(Random(f"wrong-rings-v1/{seed}/{store_id}/share").uniform(log(low), log(high)))


def all_alike(rows: Sequence[Variant]) -> dict[str, Alike]:
    """For every variant of a store what it can be mistaken for.

    Only what came to the store on the same day: nobody rings up what the till does not know yet.
    """
    styles: defaultdict[tuple[str, date], list[Variant]] = defaultdict(list)
    for row in rows:
        styles[row.style_id, row.launch].append(row)
    found = {}
    for same_style in styles.values():
        same_style.sort(key=lambda row: (row.color, row.size_index))
        next_to = {
            color: sizes_next_to({x.size_index: x.size for x in same_style if x.color == color})
            for color in {x.color for x in same_style}
        }
        for row in same_style:
            same_color = [x for x in same_style if x.color == row.color and x is not row]
            near = [x for x in same_color if x.size_index in next_to[row.color][row.size_index]]
            found[row.variant_id] = Alike(
                tuple(x.variant_id for x in near),
                tuple(x.variant_id for x in same_color if x not in near),
                tuple(
                    x.variant_id
                    for x in same_style
                    if x.size_index == row.size_index and x.color != row.color
                ),
            )
    return found


def rung_up_as(
    share: float, seed: int, store_id: str, sale: str, bought: str, alike: Mapping[str, Alike]
) -> str:
    """What the till is told when this item is sold: nearly always the item itself.

    sale names the sale for good, whatever else happens in the store. A mistake is made of the shoe
    in hand, so the till may well say that there is none left of what it is told.
    """
    luck = Random(f"wrong-ring-v1/{seed}/{store_id}/{sale}")
    if luck.random() >= share:
        return bought
    other = alike[bought]
    in_the_size, next_to_it, which = luck.random() < SIZE, luck.random() < NEXT_TO_IT, luck.random()
    of_size = (other.beside, other.sizes) if next_to_it else (other.sizes, other.beside)
    order = (*of_size, other.colors) if in_the_size else (other.colors, *of_size)
    # A shoe in one colour is mistaken in the size, and one in one size in the colour.
    names = next((names for names in order if names), (bought,))
    return names[int(which * len(names))]
