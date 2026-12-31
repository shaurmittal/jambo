"""Shoppers who take the next size of the same shoe when theirs is gone.

Off by default. Without it whoever takes something else takes another shoe in their own size, and
nobody a size up or down. So the sales of a size only ever come from people who wear it, and a store
that is out of 9 sells no more of 10.

It changes what people take and never what they came for, so what they wanted stays what it was.
Hidden: a till shows a pair of 10 and not that they asked for 9. Every number is OUR ASSUMPTION.
None was measured in a store or taken from a dataset. docs/world/NEXT-SIZE.md says why each is what
it is.
"""

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from random import Random
from types import MappingProxyType
from typing import Final

from .business import Store
from .catalog import Variant
from .markdown_steps import shoe_of
from .size_runs import sizes_next_to

# Of the shoppers whose size is gone, how many would take the next one: the least and the most.
# Our shoes come in whole sizes only, and few feet fit two of those. A shirt is more forgiving.
TAKES_IT: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {"footwear": (0.0, 0.25), "apparel": (0.0, 0.5)}
)
# Half a size is half as far, so where shoes come in half sizes more people do.
TAKES_HALF_A_SIZE: Final = (0.1, 0.5)
# Of those, who goes a size up. The others go down.
UP: Final = (0.5, 0.95)


@dataclass(frozen=True, slots=True)
class NextSize:
    """How the shoppers of one store make do with another size. Hidden from the owner."""

    takes_it: float
    up: float

    def __post_init__(self) -> None:
        if not all(type(n) in (int, float) and 0 <= n <= 1 for n in (self.takes_it, self.up)):
            raise ValueError(f"impossible way to take the next size: {self!r}")


@dataclass(frozen=True, slots=True)
class Beside:
    """The two sizes beside one, of the same shoe. None: the shop does not have it."""

    below: str | None
    above: str | None


def next_size(seed: int, store: Store, *, half_sizes: bool = False) -> NextSize:
    """One store's draw, the same for the whole run. Each part has a stream of its own.

    half_sizes says that the store's shoes come in them (size_runs.py).
    """
    between = TAKES_IT[store.segment]
    if half_sizes and store.segment == "footwear":
        between = TAKES_HALF_A_SIZE

    def draw(name: str) -> Random:
        return Random(f"next-size-v1/{seed}/{store.store_id}/{name}")

    return NextSize(takes_it=draw("takes-it").uniform(*between), up=draw("up").uniform(*UP))


def sizes_beside(rows: Sequence[Variant]) -> dict[str, Beside]:
    """For every variant of a store the next size down and up of the same style and colour.

    A size that the shop leaves out stays left out: whoever wears 9 does not go to 11. In a shoe
    that comes in whole sizes only they do go from 9 to 10 (size_runs.py).
    """
    shoes: defaultdict[str, dict[int, str]] = defaultdict(dict)
    labels: defaultdict[str, dict[int, str]] = defaultdict(dict)
    for row in rows:
        if shoes[shoe_of(row.variant_id)].setdefault(row.size_index, row.variant_id) != (
            row.variant_id
        ):
            raise ValueError("a shoe has one size twice")
        labels[shoe_of(row.variant_id)][row.size_index] = row.size
    found = {}
    for shoe, sizes in shoes.items():
        for index, (below, above) in sizes_next_to(labels[shoe]).items():
            found[sizes[index]] = Beside(
                None if below is None else sizes[below], None if above is None else sizes[above]
            )
    return found


def makes_do(
    seed: int,
    store_id: str,
    rule: NextSize,
    visit_id: str,
    first: str,
    alternatives: tuple[str, ...],
    beside: Mapping[str, Beside],
) -> tuple[str, ...]:
    """What this shopper takes instead of first, in their order: the same shoe comes before others.

    visit_id has to name the day as well. A shopper has throws of their own, whatever is there. So
    whoever takes the next size in one store would do so in another that has more of them.
    """
    draw = Random(f"next-size-shopper-v1/{seed}/{store_id}/{visit_id}")
    if draw.random() >= rule.takes_it:
        return alternatives
    sizes = beside[first]
    other = sizes.above if draw.random() < rule.up else sizes.below
    if other is None:
        return alternatives
    return (other, *(one for one in alternatives if one != other))
