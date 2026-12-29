"""Shoppers who bring a pair back because it does not fit, and want another size.

Off by default. Without it every return is money back, and no size comes back more than another.
The records of a real shoe shop show a 9 sold, a 9 back and a 10 sold to one person who wanted one
pair.

It changes nobody's plan to bring something back, only what they want then. Whether the other size
is there is for the runtime. Hidden: a till has the return and the new sale, and not the reason.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/EXCHANGES.md says why each is what it is.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from random import Random
from types import MappingProxyType
from typing import Final

from .business import Store
from .next_size import Beside

# Of what comes back unworn, how much does so because of the size, by what the store sells.
FOR_THE_SIZE: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {"footwear": (0.2, 0.8), "apparel": (0.1, 0.6)}
)
TOO_SMALL: Final = (0.5, 0.9)  # of those. The others found it too large
TAKES_ANOTHER: Final = (0.3, 1.0)  # of those. The others only want their money


@dataclass(frozen=True, slots=True)
class Exchanges:
    """Why the shoppers of one store bring things back, and what they want then."""

    for_the_size: float
    too_small: float
    takes_another: float

    def __post_init__(self) -> None:
        shares = (self.for_the_size, self.too_small, self.takes_another)
        if not all(type(n) in (int, float) and 0 <= n <= 1 for n in shares):
            raise ValueError(f"impossible exchanges: {self!r}")


def exchanges(seed: int, store: Store) -> Exchanges:
    """One store's draw, the same for the whole run. Each part has a stream of its own."""

    def draw(name: str) -> Random:
        return Random(f"exchanges-v1/{seed}/{store.store_id}/{name}")

    return Exchanges(
        for_the_size=draw("for-the-size").uniform(*FOR_THE_SIZE[store.segment]),
        too_small=draw("too-small").uniform(*TOO_SMALL),
        takes_another=draw("takes-another").uniform(*TAKES_ANOTHER),
    )


def asks_instead(
    seed: int,
    store_id: str,
    rule: Exchanges,
    request_id: str,
    came_for: str,
    bought: str,
    beside: Mapping[str, Beside],
) -> str | None:
    """The size that somebody asks for who brings bought back unworn. None: only their money.

    came_for is their first choice of the day they bought it. Who left with the size beside it
    knows which one fits. beside is next_size.sizes_beside.
    """
    draw = Random(f"exchanges-shopper-v1/{seed}/{store_id}/{request_id}")
    if draw.random() >= rule.for_the_size or draw.random() >= rule.takes_another:
        return None
    sizes = beside[bought]
    if came_for in (sizes.below, sizes.above):
        return came_for
    return sizes.above if draw.random() < rule.too_small else sizes.below
