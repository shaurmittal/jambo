"""The evening on which an owner sits down and orders from a brand.

Off by default. Without it each size of each shoe has an evening of its own on which its owner
looks at it. So a brand gets its order one line at a time, and the middle shop orders on 250 days
of a year.

With it most owners look at everything of one brand on the same evening of the week. Some do all
brands on one evening, and others have an evening for each brand. How often follows from the habit
that each owner has already (review_days in habits.py), in whole weeks. What sells fast is looked at
every week by all of them. A new shoe goes on the next order of its brand, if it still comes in time
for its first day. Some owners go on as before, and order whenever they notice that something is
gone.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/ORDER-DAYS.md says why each is what it is.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from random import Random
from types import MappingProxyType
from typing import Final, Literal

Kind = Literal["one evening", "by brand", "as they notice"]
KINDS: Final[Mapping[Kind, float]] = MappingProxyType(  # of owners
    {"one evening": 0.45, "by brand": 0.4, "as they notice": 0.15}
)


@dataclass(frozen=True, slots=True)
class OrderDays:
    """When one owner orders. Whoever has their orders can see it."""

    kind: Kind
    every_days: int

    def __post_init__(self) -> None:
        if (
            self.kind not in KINDS
            or type(self.every_days) is not int
            or self.every_days < 7
            or self.every_days % 7
        ):
            raise ValueError(f"impossible order days: {self!r}")

    @property
    def on_fixed_days(self) -> bool:
        return self.kind != "as they notice"


def order_days(seed: int, store_id: str, review_days: int) -> OrderDays:
    """One owner's way, the same for the whole run. review_days is how often they look today."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    if type(review_days) is not int or review_days < 1:
        raise ValueError("an owner looks every so many whole days")
    kind = Random(f"order-days-v1/{seed}/{store_id}/kind")
    # The nearest number of whole weeks, so that an order falls on the same weekday each time.
    weeks = max(1, (review_days + 3) // 7)
    return OrderDays(kind.choices(tuple(KINDS), tuple(KINDS.values()))[0], 7 * weeks)


def phase_of(rule: OrderDays, seed: int, store_id: str, supplier_id: str) -> int:
    """Where in the owner's weeks the evening of this brand lies, for decide() in merchant.py."""
    if not supplier_id.strip():
        raise ValueError("missing supplier identity")
    whose = "all" if rule.kind == "one evening" else f"brand/{supplier_id}"
    luck = Random(f"order-days-v1/{seed}/{store_id}/{whose}")
    return luck.randrange(rule.every_days)


def days_until(rule: OrderDays, phase: int, day: date) -> int:
    """How many days it is until this brand's next evening. 0: it is tonight."""
    return -(day.toordinal() + phase) % rule.every_days
