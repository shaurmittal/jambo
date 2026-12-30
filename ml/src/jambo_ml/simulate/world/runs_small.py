"""Shoes that run small or large.

Off by default. Without it a 9 is a 9 in every shoe, so all styles sell the same sizes, and what
does not fit comes back by chance and no more of one shoe than of another.

Of some styles many people need the size beside their own. Most find out in the shop and ask for
that one, so such a style sells larger or smaller sizes than all the others. The rest pay for their
own size, and many of them are back within two weeks for the other.

It changes which size of a shoe somebody wants and never which shoe, or whether they come. Hidden:
the owner sees only which sizes sell and what comes back. Every number is OUR ASSUMPTION. None was
measured in a store or taken from a dataset. docs/world/RUNS-SMALL.md says why each is what it is.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from random import Random
from types import MappingProxyType
from typing import Final

from .business import Store
from .next_size import Beside

# Of the styles, how many run small or large, by what the store sells.
OFF_SIZE: Final[Mapping[str, float]] = MappingProxyType({"footwear": 0.25, "apparel": 0.35})
SMALL: Final = 0.7  # of those. The others run large
NEED_THE_OTHER: Final = (0.3, 0.9)  # of who wants such a style
FIND_OUT: Final = (0.5, 0.95)  # of those in the shop, before they pay. By store
COME_BACK: Final = (0.5, 1.0)  # of the others. By store
WITHIN_DAYS: Final = (1, 14)  # they do so


@dataclass(frozen=True, slots=True)
class Fit:
    """How one style fits: how many of its shoppers need another size than their own."""

    needs: float  # 0: it is true to size
    larger: bool = True  # it runs small, and they need the next size up

    def __post_init__(self) -> None:
        if type(self.needs) not in (int, float) or not 0 <= self.needs <= 1:
            raise ValueError(f"impossible fit: {self!r}")


@dataclass(frozen=True, slots=True)
class Fitting:
    """How the shop's shoppers find out. The same for all its styles."""

    find_out: float
    come_back: float

    def __post_init__(self) -> None:
        if not all(
            type(n) in (int, float) and 0 <= n <= 1 for n in (self.find_out, self.come_back)
        ):
            raise ValueError(f"impossible fitting: {self!r}")


@dataclass(frozen=True, slots=True)
class Asks:
    """Which size of the shoe one shopper asks for, and when they are back for the other."""

    size: str
    back_after_days: int | None = None  # None: what they do is as it would have been
    back_for: str | None = None


def fits(seed: int, store: Store, style_ids: Iterable[str]) -> dict[str, Fit]:
    """How each style of the store fits, for good. Every style has a draw of its own."""
    found = {}
    for style_id in style_ids:
        draw = Random(f"runs-small-v1/{seed}/{store.store_id}/{style_id}")
        off, small, needs = draw.random(), draw.random(), draw.uniform(*NEED_THE_OTHER)
        found[style_id] = Fit(needs if off < OFF_SIZE[store.segment] else 0.0, small < SMALL)
    return found


def fitting(seed: int, store_id: str) -> Fitting:
    """One store's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str, between: tuple[float, float]) -> float:
        return Random(f"fitting-v1/{seed}/{store_id}/{name}").uniform(*between)

    return Fitting(draw("find-out", FIND_OUT), draw("come-back", COME_BACK))


def asks_for(
    seed: int,
    store_id: str,
    rule: Fitting,
    fit: Fit,
    visit_id: str,
    wanted: str,
    beside: Mapping[str, Beside],
) -> Asks:
    """Which size this shopper asks for. wanted is the shoe they like, in their own size.

    visit_id has to name the day as well. beside is next_size.sizes_beside. Where the shop has no
    such size of the shoe, they take their own and make do.
    """
    draw = Random(f"fitting-shopper-v1/{seed}/{store_id}/{visit_id}")
    needs, finds_out, back = draw.random(), draw.random(), draw.random()
    sizes = beside[wanted]
    other = sizes.above if fit.larger else sizes.below
    if needs >= fit.needs or other is None:
        return Asks(wanted)
    if finds_out < rule.find_out:
        return Asks(other)
    if back >= rule.come_back:
        return Asks(wanted)
    return Asks(wanted, draw.randint(*WITHIN_DAYS), other)
