"""Latent supplier events. The runtime publishes each event once, only when due."""

from dataclasses import dataclass
from datetime import date, timedelta
from random import Random

from .merchant import Terms
from .supplier_habits import SupplierHabits, tail_days

# How late a box can be, and how long the rest of an order can take, by a supplier's own habits.
# Assumptions, like the ranges of the habits: far enough out to be rare for every supplier.
LONGEST_DELAY_DAYS = 120
LONGEST_REST_DAYS = 90

_SAME_FOR_ALL = (0.25, 0.2, 0.05)  # late, split and cancelled, without habits


@dataclass(frozen=True)
class Order:
    order_id: str
    variant_id: str
    placed: date
    units: int
    terms: Terms

    def __post_init__(self) -> None:
        if not self.order_id or not self.variant_id or not self.terms.valid(self.units):
            raise ValueError("invalid order identity, pack or minimum")

    @property
    def promised(self) -> date:
        return self.placed + timedelta(days=self.terms.lead_days)


@dataclass(frozen=True)
class Fulfillment:
    event_id: str
    due: date
    received: int
    cancelled: int


def supply(
    seed: int,
    order: Order,
    *,
    delay_probability: float = 0.25,
    split_probability: float = 0.2,
    cancel_probability: float = 0.05,
    habits: SupplierHabits | None = None,
) -> tuple[Fulfillment, ...]:
    """What the supplier will do with one order. With habits, by its own and not the usual odds."""
    if habits is not None:
        if (delay_probability, split_probability, cancel_probability) != _SAME_FOR_ALL:
            raise ValueError("give a supplier's habits or probabilities, not both")
        return _by_habit(seed, order, habits)
    if not all(0 <= p <= 1 for p in (delay_probability, split_probability, cancel_probability)):
        raise ValueError("invalid probability")
    key = f"supply-v1/{seed}/{order.order_id}"
    delay = Random(key + "/delay")
    due = order.promised
    if delay.random() < delay_probability:
        due += timedelta(days=delay.randint(1, 28))
    split = Random(key + "/split")
    units = order.units
    events = []
    if units > 1 and split.random() < split_probability:
        partial = split.randint(1, units - 1)
        events.append(Fulfillment(order.order_id + "/partial", due, partial, 0))
        units -= partial
        due += timedelta(days=split.randint(1, 14))
    cancelled = units if Random(key + "/cancel").random() < cancel_probability else 0
    events.append(Fulfillment(order.order_id + "/final", due, units - cancelled, cancelled))
    return tuple(events)


def _by_habit(seed: int, order: Order, habits: SupplierHabits) -> tuple[Fulfillment, ...]:
    """At most two events, because the purchase ledger knows /partial and /final and no third."""

    def draw(name: str) -> Random:
        return Random(f"supply-habits-v1/{seed}/{order.order_id}/{name}")

    timing = draw("timing")
    luck = timing.random()
    due = order.promised
    # Even an early box comes the day after its order at the soonest.
    most_early = min(habits.early_days_most, order.terms.lead_days - 1)
    if luck < habits.late_probability:
        due += timedelta(days=tail_days(timing, habits.late_days, LONGEST_DELAY_DAYS))
    elif luck < habits.late_probability + habits.early_probability and most_early:
        due -= timedelta(days=timing.randint(1, most_early))
    units = order.units
    events = []
    cancelled = draw("cancel").random() < habits.cancel_probability
    split = draw("split")
    if units > 1 and split.random() < habits.split_probability:
        partial = split.randint(1, units - 1)
        events.append(Fulfillment(order.order_id + "/partial", due, partial, 0))
        units -= partial
        due += timedelta(days=tail_days(split, habits.rest_days, LONGEST_REST_DAYS))
        cancelled = cancelled or draw("never").random() < habits.rest_never_probability
    lost = units if cancelled else 0
    events.append(Fulfillment(order.order_id + "/final", due, units - lost, lost))
    return tuple(events)
