"""Hidden supply shocks shared by supplier and promised dispatch period."""

from dataclasses import dataclass, replace
from datetime import date, timedelta
from functools import lru_cache
from random import Random
from typing import Final

from .shipments import shipped
from .spells import spell
from .supplier_habits import SupplierHabits
from .supply import LONGEST_DELAY_DAYS, Fulfillment, Order, supply

# With own_spells, the shortest and the longest time for which a brand is as it is, in days. Short
# ones are commoner. A time is 14 days on average, as long as one of the fortnights without it, so
# a brand gets into trouble as often as before. Our assumption.
SPELL_DAYS: Final = (4, 35)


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
def disruption(
    seed: int,
    supplier_id: str,
    promised: date,
    *,
    habits: SupplierHabits | None = None,
    own_spells: bool = False,
) -> Disruption:
    """What holds up what this brand promised for this day, if anything does.

    Without own_spells trouble lasts for one of the fortnights of the calendar, which begin on the
    same days for every brand. With it each brand has spells of its own (docs/world/BAD-SPELLS.md).
    Every spell is a bad one with the brand's trouble_probability, whatever its length, so a brand
    is in trouble for the same share of its days either way.
    """
    if not supplier_id:
        raise ValueError("missing supplier")
    if own_spells:
        if habits is None:
            raise ValueError("a brand's own bad spells go by its habits")
        began, _ = spell("network", seed, supplier_id, SPELL_DAYS, promised.toordinal())
        rng = Random(f"network-spell-v1/{seed}/{supplier_id}/{began}")
        if rng.random() >= habits.trouble_probability:
            return Disruption()
        return Disruption(rng.randint(3, 35), cancellation_risk=habits.trouble_cancel_probability)
    if habits is not None:
        rng = Random(f"network-habits-v1/{seed}/{supplier_id}/{promised.toordinal() // 14}")
        if rng.random() >= habits.trouble_probability:
            return Disruption()
        return Disruption(rng.randint(3, 35), cancellation_risk=habits.trouble_cancel_probability)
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
    habits: SupplierHabits | None = None,
    one_shipment: bool = False,
    short_boxes: float | None = None,
    own_spells: bool = False,
) -> tuple[Fulfillment, ...]:
    """Use instead of supply. Never expose the future schedule to the merchant.

    With one_shipment all that a store orders from a supplier on one evening travels together
    (shipments.py). It needs the supplier's habits. short_boxes is for such a box only. With
    own_spells a brand's trouble begins and ends on days of its own (disruption).
    """
    if not supplier_id:
        raise ValueError("missing supplier")
    if one_shipment:
        if habits is None:
            raise ValueError("a shipment goes by the supplier's own habits")
        shock = override or disruption(
            seed, supplier_id, order.promised, habits=habits, own_spells=own_spells
        )
        return shipped(
            seed,
            supplier_id,
            order,
            habits,
            hold_days=shock.hold_days,
            cancelled=shock.shutdown or _lost_to(shock, seed, supplier_id, order),
            short_boxes=short_boxes,
        )
    if short_boxes is not None:
        raise ValueError("a box is only short as a whole with one_shipment")
    events = supply(
        seed,
        order,
        delay_probability=delay_probability,
        split_probability=split_probability,
        cancel_probability=cancel_probability,
        habits=habits,
    )
    shock = (
        override
        if override is not None
        else disruption(seed, supplier_id, order.promised, habits=habits, own_spells=own_spells)
    )
    hold = shock.hold_days
    if habits is not None:
        # The trouble is shared, but each order sits it out for a time of its own. Otherwise one
        # late box would tell how late every other box of that fortnight is.
        own = Random(f"network-habits-hold-v1/{seed}/{supplier_id}/{order.order_id}")
        hold = round(hold * own.uniform(0.25, 1.75))
    delta = timedelta(days=hold)
    # One line may still ship after other lines in its block were cancelled.
    if shock.shutdown or _lost_to(shock, seed, supplier_id, order):
        return (Fulfillment(order.order_id + "/final", order.promised + delta, 0, order.units),)
    held = tuple(replace(e, due=e.due + delta) for e in events)
    return held if habits is None else _within_the_limit(seed, supplier_id, order, held)


def _lost_to(shock: Disruption, seed: int, supplier_id: str, order: Order) -> bool:
    """Whether a bad fortnight costs this line, by a throw of its own."""
    luck = Random(f"network-line-v2/{seed}/{supplier_id}/{order.order_id}")
    return bool(shock.cancellation_risk) and luck.random() < shock.cancellation_risk


def _within_the_limit(
    seed: int, supplier_id: str, order: Order, events: tuple[Fulfillment, ...]
) -> tuple[Fulfillment, ...]:
    """No box comes more than LONGEST_DELAY_DAYS after its promise, all causes together.

    A late box, a late rest and a bad fortnight each have a limit of their own, and could add up
    to far more. Such an order is squeezed as a whole to end within the last 30 days before the
    limit, on a day of its own, so that no single day stands out and its boxes keep their order.
    """
    late = [(event.due - order.promised).days for event in events]
    if late[-1] <= LONGEST_DELAY_DAYS:
        return events
    rng = Random(f"network-habits-limit-v1/{seed}/{supplier_id}/{order.order_id}")
    last = rng.randint(LONGEST_DELAY_DAYS - 29, LONGEST_DELAY_DAYS)
    days = [min(day, day * last // late[-1]) for day in late[:-1]]
    return tuple(
        replace(event, due=order.promised + timedelta(days=day))
        for event, day in zip(events, [min(day, last - 1) for day in days] + [last], strict=True)
    )
