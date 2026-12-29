"""How often a brand's boxes come on the day it promised, all causes together, by kind of brand.

Off by default. Each cause of a late box had a range of its own (supplier_habits.py), and nobody
ever looked at the sum. Together they made half of all pairs late, a fifth of them by more than two
weeks. A founder said that this only fits a crisis year or a badly run brand.

With it the sum is drawn first: how many of a brand's boxes are late, how many of those by more than
two weeks, and how many orders never come. Then it is shared out to the causes as the brand has them
today, so that a brand that mostly has bad fortnights still mostly has bad fortnights. And whether
something is missing in a box is thrown once for the box, not once for each size in it.

The middle of each range is the founder's answer. The width, the shares of the kinds and all the
rest are OUR ASSUMPTION. Nothing was measured in a store or taken from a dataset.
docs/world/SUPPLIER-KINDS.md says why each is what it is.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from functools import lru_cache
from math import exp, log
from random import Random
from types import MappingProxyType
from typing import Final, Literal

from .supplier_habits import SupplierHabits

Kind = Literal["established", "small", "badly run"]

KINDS: Final[Mapping[Kind, float]] = MappingProxyType(
    {"established": 0.55, "small": 0.40, "badly run": 0.05}
)
A_LONG_TIME: Final = 14  # days late
# Of 100 boxes: how many come after the promised day.
LATE: Final[Mapping[Kind, tuple[float, float]]] = MappingProxyType(
    {"established": (0.05, 0.26), "small": (0.14, 0.44)}
)
# Of the late ones: how many by more than two weeks.
VERY_LATE: Final[Mapping[Kind, tuple[float, float]]] = MappingProxyType(
    {"established": (0.12, 0.40), "small": (0.22, 0.50)}
)
# Of what is ordered: how much never comes, though the brand said yes.
NEVER: Final[Mapping[Kind, tuple[float, float]]] = MappingProxyType(
    {"established": (0.0, 0.04), "small": (0.0, 0.09)}
)
# Of the boxes: in how many something is missing, and how many of the sizes in such a box it is.
SHORT: Final[Mapping[Kind, tuple[float, float]]] = MappingProxyType(
    {"established": (0.05, 0.20), "small": (0.10, 0.35)}
)
SHORT_SIZES: Final = (0.1, 0.5)
# Of the boxes that a bad fortnight holds up, those that it holds up for more than two weeks. It
# follows from network.disruption: 3 to 35 days, times 0.25 to 1.75 for the box.
HELD_FOR_LONG: Final = 0.57
LATE_DAYS: Final = (2.0, 25.0)  # the most and the least that a brand is late by on average


@dataclass(frozen=True, slots=True)
class SupplierKind:
    """One brand, the same for all its stores. Hidden: a store learns it from its boxes."""

    kind: Kind
    habits: SupplierHabits
    short_boxes: float | None  # None: whether a size is missing is thrown for each size

    def __post_init__(self) -> None:
        if self.kind not in KINDS or not isinstance(self.habits, SupplierHabits):
            raise ValueError(f"impossible kind of supplier: {self!r}")
        if self.short_boxes is not None and not 0 <= self.short_boxes <= 1:
            raise ValueError("impossible share of short boxes")

    @property
    def carton_habits(self) -> SupplierHabits:
        """The habits for a carton of fixed sizes, which is a box by itself."""
        if self.short_boxes is None:
            return self.habits
        return replace(self.habits, split_probability=self.short_boxes)


@lru_cache(maxsize=4096)
def supplier_kind(seed: int, supplier_id: str, habits: SupplierHabits) -> SupplierKind:
    """The kind of one brand, with its habits (supplier_habits) made to fit it."""
    if not isinstance(supplier_id, str) or not supplier_id.strip():
        raise ValueError("missing supplier identity")

    def draw(name: str) -> Random:
        return Random(f"supplier-kind-v1/{seed}/{supplier_id}/{name}")

    kind = draw("kind").choices(tuple(KINDS), tuple(KINDS.values()))[0]
    if kind == "badly run":
        return SupplierKind(kind, habits, None)
    late = draw("late").uniform(*LATE[kind])
    very_late = draw("very-late").uniform(*VERY_LATE[kind])
    own, trouble = shared_out(late, habits.late_probability, habits.trouble_probability)
    never = draw("never").uniform(*NEVER[kind])
    cancels, drops = shared_out(
        never, habits.cancel_probability, trouble * habits.trouble_cancel_probability
    )
    return SupplierKind(
        kind,
        replace(
            habits,
            late_probability=own,
            late_days=_late_days(very_late, own, trouble),
            trouble_probability=trouble,
            cancel_probability=cancels,
            trouble_cancel_probability=min(1.0, drops / trouble) if trouble else 0.0,
            split_probability=draw("short-sizes").uniform(*SHORT_SIZES),
        ),
        draw("short").uniform(*SHORT[kind]),
    )


def shared_out(whole: float, first: float, second: float) -> tuple[float, float]:
    """Two chances that make up the whole together, one as large beside the other as before.

    Either one alone is enough, and they do not depend on each other. So it is what is left of a box
    on time that is shared out: (1 - first) * (1 - second) = 1 - whole.
    """
    if not (0 <= whole < 1 and 0 <= first < 1 and 0 <= second < 1):
        raise ValueError("impossible chances")
    parts = -log(1 - first), -log(1 - second)
    if sum(parts) == 0:
        return whole, 0.0
    stretch = -log(1 - whole) / sum(parts)
    return 1 - exp(-stretch * parts[0]), 1 - exp(-stretch * parts[1])


def _late_days(very_late: float, own: float, trouble: float) -> float:
    """How late the brand's own late boxes are on average, so that very_late of all are by a lot.

    What bad fortnights hold up is as late as it is. The days of the others are cut off at the ends
    of LATE_DAYS, so a brand that mostly has bad fortnights can be very late more often than that.
    """
    if own == 0:
        return LATE_DAYS[0]
    share = own / (own + trouble)
    of_own = (very_late - (1 - share) * HELD_FOR_LONG) / share
    low, high = LATE_DAYS
    if of_own <= exp(-A_LONG_TIME / (low - 0.5)):
        return low
    # A wait of supplier_habits.tail_days: more than 14 days with a chance of exp(-14 / mean).
    return min(high, 0.5 - A_LONG_TIME / log(of_own)) if of_own < 1 else high
