"""Latent supplier events. The runtime publishes each event once, only when due."""

from dataclasses import dataclass
from datetime import date, timedelta
from random import Random

from .merchant import Terms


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
) -> tuple[Fulfillment, ...]:
    if not all(
        0 <= p <= 1 for p in (delay_probability, split_probability, cancel_probability)
    ):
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
    events.append(
        Fulfillment(order.order_id + "/final", due, units - cancelled, cancelled)
    )
    return tuple(events)
