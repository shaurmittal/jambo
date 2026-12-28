"""Owners who cancel an order that is late.

Off by default. Without it every owner waits until the supplier delivers or cancels, however long.

The change is made to the supplier's plan for one order on the day it is placed (cancel_late). That
tells nobody anything early: what comes in time comes as before, and what would have come later
becomes a cancellation on the last day the owner waits. Nothing is received then or paid.

Every number is OUR ASSUMPTION. docs/world/LATE-ORDERS.md says why each is what it is.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import timedelta
from math import exp, log
from random import Random
from typing import Final

from .supply import Fulfillment, Order

NEVER_CANCELS: Final = 1 / 3  # of owners, as every owner today
# How many days after the promised day the others wait. Half as many is as likely as twice as many.
WAITS_DAYS: Final = (7, 90)


@dataclass(frozen=True, slots=True)
class LatePatience:
    """How long one owner waits for a late order. Hidden, like every habit."""

    days: int | None  # after the promised day. None: they never cancel

    def __post_init__(self) -> None:
        if self.days is not None and (type(self.days) is not int or self.days < 0):
            raise ValueError(f"impossible patience: {self!r}")


def late_patience(seed: int, store_id: str) -> LatePatience:
    """One owner's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"late-patience-v1/{seed}/{store_id}/{name}")

    if draw("never").random() < NEVER_CANCELS:
        return LatePatience(None)
    return LatePatience(round(exp(draw("days").uniform(*map(log, WAITS_DAYS)))))


def cancel_late(
    patience: LatePatience, order: Order, events: Sequence[Fulfillment]
) -> tuple[Fulfillment, ...]:
    """What happens to one order when its owner waits no longer than this.

    events is the supplier's whole plan for it, in the order of the days. The last event differs
    from the supplier's exactly when the owner cancelled.
    """
    planned = tuple(events)
    if sum(event.received + event.cancelled for event in planned) != order.units:
        raise ValueError("the events are not those of the whole order")
    if patience.days is None:
        return planned
    last_day = order.promised + timedelta(days=patience.days)
    in_time = tuple(event for event in planned if event.due <= last_day)
    waiting = order.units - sum(event.received + event.cancelled for event in in_time)
    if not waiting:
        return planned
    return (*in_time, Fulfillment(f"{order.order_id}/final", last_day, 0, waiting))
