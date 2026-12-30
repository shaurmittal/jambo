"""What a store orders from a supplier on one evening travels together.

Off by default. Without it each size on an order is late, early or cut in two by itself, so an
order of ten sizes arrives on three or four days, a week or more apart, and as often on a Sunday as
on a Tuesday.

With it the supplier packs one box for the evening, and one later box for whatever is missing in
the first. The odds of a single size stay what they are (supplier_habits.py): how often it is late
and by how much, how often a rest follows and how often it is called off. Some suppliers send a part
of the sizes apart, from another warehouse. Most bring nothing on a weekend.

Hidden, like every plan of a supplier. Every number is OUR ASSUMPTION. None was measured in a store
or taken from a dataset. docs/world/SHIPMENTS.md says why each is what it is.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache
from random import Random
from types import MappingProxyType
from typing import Final

from .supplier_habits import SupplierHabits, tail_days
from .supply import LONGEST_DELAY_DAYS, LONGEST_REST_DAYS, Fulfillment, Order

ALL_IN_ONE: Final = 0.4  # of suppliers send nothing apart
APART: Final = (0.02, 0.4)  # of the sizes, by the others
# The days of the week without a box, Monday being 0, by the share of suppliers.
NO_BOX_ON: Final[Mapping[tuple[int, ...], float]] = MappingProxyType(
    {(5, 6): 0.6, (6,): 0.3, (): 0.1}
)


@dataclass(frozen=True, slots=True)
class Ships:
    """How one supplier sends its goods. The same for all its stores."""

    apart: float
    no_box_on: tuple[int, ...]

    def __post_init__(self) -> None:
        if (
            type(self.apart) not in (int, float)
            or not 0 <= self.apart <= 1
            or len({day for day in self.no_box_on if day in range(7)}) != len(self.no_box_on)
            or len(self.no_box_on) > 6
        ):
            raise ValueError(f"impossible way to ship: {self!r}")


@lru_cache(maxsize=4096)
def ships(seed: int, supplier_id: str) -> Ships:
    """One supplier's draw, for good. Each part has a stream of its own."""
    if not isinstance(supplier_id, str) or not supplier_id.strip():
        raise ValueError("missing supplier identity")

    def draw(name: str) -> Random:
        return Random(f"ships-v1/{seed}/{supplier_id}/{name}")

    return Ships(
        apart=0.0 if draw("all-in-one").random() < ALL_IN_ONE else draw("apart").uniform(*APART),
        no_box_on=draw("no-box-on").choices(tuple(NO_BOX_ON), tuple(NO_BOX_ON.values()))[0],
    )


def on_a_box_day(rule: Ships, day: date, placed: date) -> date:
    """The nearest day on which this supplier brings a box, the later one of two as near.

    Never the day of the order or one before it.
    """
    for away in range(8):
        for near in (day + timedelta(days=away), day - timedelta(days=away)):
            if near > placed and near.weekday() not in rule.no_box_on:
                return near
    raise AssertionError("there is a box day in every week")


def shipped(
    seed: int,
    supplier_id: str,
    order: Order,
    habits: SupplierHabits,
    *,
    hold_days: int = 0,
    cancelled: bool = False,
    short_boxes: float | None = None,
) -> tuple[Fulfillment, ...]:
    """What the supplier does with one line of an evening's order. Use it instead of supply.

    hold_days is how long a bad fortnight holds up the whole box, and cancelled is whether it costs
    this line (network.py). At most two events, as in supply.

    short_boxes is in how many of its boxes something is missing (supplier_kinds.py). Only in such a
    box is there a throw for each size. None: there is one in every box.
    """
    if short_boxes is not None and not 0 <= short_boxes <= 1:
        raise ValueError("impossible share of short boxes")
    rule = ships(seed, supplier_id)

    def line(name: str) -> Random:
        return Random(f"shipment-line-v1/{seed}/{order.order_id}/{name}")

    store_id = order.variant_id.partition("/")[0]
    box = f"{seed}/{store_id}/{supplier_id}/{order.placed}"
    if line("apart").random() < rule.apart:
        box += f"/{order.order_id}"
    first, rest = _days(box, order, habits, hold_days)
    is_short = short_boxes is None or Random(f"short-box-v1/{box}").random() < short_boxes
    first_day, rest_day = (
        on_a_box_day(rule, order.promised + timedelta(days=late), order.placed)
        for late in (first, rest)
    )
    if cancelled:
        return (Fulfillment(order.order_id + "/final", first_day, 0, order.units),)
    called_off = line("cancel").random() < habits.cancel_probability
    split, units = line("split"), order.units
    events = []
    if units > 1 and is_short and split.random() < habits.split_probability:
        in_the_first = split.randint(1, units - 1)
        events.append(Fulfillment(order.order_id + "/partial", first_day, in_the_first, 0))
        units -= in_the_first
        first_day = max(rest_day, on_a_box_day(rule, first_day + timedelta(days=1), first_day))
        called_off = called_off or line("never").random() < habits.rest_never_probability
    lost = units if called_off else 0
    events.append(Fulfillment(order.order_id + "/final", first_day, units - lost, lost))
    return tuple(events)


def _days(box: str, order: Order, habits: SupplierHabits, hold_days: int) -> tuple[int, int]:
    """How many days after the promise the box comes, and the box with what was missing in it."""

    def draw(name: str) -> Random:
        return Random(f"shipment-v1/{box}/{name}")

    timing = draw("timing")
    luck, late = timing.random(), 0
    most_early = min(habits.early_days_most, order.terms.lead_days - 1)
    if luck < habits.late_probability:
        late = tail_days(timing, habits.late_days, LONGEST_DELAY_DAYS)
    elif luck < habits.late_probability + habits.early_probability and most_early:
        late = -timing.randint(1, most_early)
    late += round(hold_days * draw("hold").uniform(0.25, 1.75))
    rest = late + tail_days(draw("rest"), habits.rest_days, LONGEST_REST_DAYS)
    # As in network.py: what would come later than the limit comes on some day of the last 30.
    last = draw("limit").randint(LONGEST_DELAY_DAYS - 29, LONGEST_DELAY_DAYS)
    if late > LONGEST_DELAY_DAYS:
        late = last
    return late, rest if rest <= LONGEST_DELAY_DAYS else last
