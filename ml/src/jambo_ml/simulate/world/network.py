"""Hidden supply shocks shared by supplier and promised dispatch period."""

from dataclasses import dataclass, replace
from datetime import date, timedelta
from functools import lru_cache
from random import Random

from .supply import Fulfillment, Order, supply


@dataclass(frozen=True, slots=True)
class Disruption:
    hold_days: int = 0
    shutdown: bool = False
    cancellation_risk: float = 0.0

    def __post_init__(self) -> None:
        if (
            not 0 <= self.cancellation_risk <= 1
            or type(self.hold_days) is not int
            or self.hold_days < 0
            or type(self.shutdown) is not bool
        ):
            raise ValueError("invalid disruption")


@lru_cache(maxsize=4096)
def disruption(seed: int, supplier_id: str, promised: date) -> Disruption:
    if not supplier_id:
        raise ValueError("missing supplier")
    key = f"network-v2/{seed}/{supplier_id}"
    risk = Random(key).choice((0.0, 0.08, 0.25))
    rng = Random(f"{key}/{promised.toordinal() // 14}")
    if rng.random() >= risk:
        return Disruption()
    return Disruption(rng.randint(3, 35), cancellation_risk=0.15)


def deliveries(
    seed: int,
    supplier_id: str,
    order: Order,
    *,
    override: Disruption | None = None,
    delay_probability: float = 0.25,
    split_probability: float = 0.2,
    cancel_probability: float = 0.05,
) -> tuple[Fulfillment, ...]:
    """Use instead of supply. Never expose the future schedule to the merchant."""
    if not supplier_id:
        raise ValueError("missing supplier")
    events = supply(
        seed,
        order,
        delay_probability=delay_probability,
        split_probability=split_probability,
        cancel_probability=cancel_probability,
    )
    shock = override if override is not None else disruption(seed, supplier_id, order.promised)
    delta = timedelta(days=shock.hold_days)
    # One line may still ship after other lines in its block were cancelled.
    if shock.shutdown or (
        shock.cancellation_risk
        and Random(f"network-line-v2/{seed}/{supplier_id}/{order.order_id}").random()
        < shock.cancellation_risk
    ):
        return (Fulfillment(order.order_id + "/final", order.promised + delta, 0, order.units),)
    return tuple(replace(e, due=e.due + delta) for e in events)
