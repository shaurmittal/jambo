"""Suppliers who have none of a size for a while, or stop making a shoe.

Off by default. Without it a cancelled order is a throw of its own: a supplier that cannot send a 9
today fills the same order tomorrow with the usual odds, and every shoe can be ordered for ever.

What a supplier has goes by the supplier, the item and the day alone, and never by what a store
sells or orders. So two buying rules meet the same gaps. All of it is hidden until the supplier
says it, which it does when it refuses an order.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/SUPPLIER-STOCK.md says why each is what it is.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from math import exp, isfinite, log
from random import Random
from typing import Final

from .catalog import Variant
from .spells import spell
from .supply import Fulfillment, Order

# A supplier makes each size of a shoe in runs. This many days lie between two of them.
RUN_DAYS: Final = (42, 182)
RUNS_OUT: Final = (0.0, 0.6)  # of the runs are sold out before the next one
WITHOUT: Final = (0.05, 0.5)  # and for this part of the time between the two there is none
STOPS_A_YEAR: Final = (0.0, 0.4)  # of the shoes a supplier makes, a style in a colour each
# After so many days half as many still want a shoe that was stopped. Drawn evenly by ratio.
FORGOTTEN_DAYS: Final = (60, 365)
ANSWERS_IN_DAYS: Final = (1, 5)


@dataclass(frozen=True, slots=True)
class SupplierStock:
    """How often one supplier cannot send what a store wants again."""

    runs_out: float  # of the runs of one size
    stops_a_year: float  # of its shoes
    half_life_days: float  # of how wanted a shoe is once it is stopped

    def __post_init__(self) -> None:
        numbers = (self.runs_out, self.stops_a_year, self.half_life_days)
        if not (
            all(type(n) in (int, float) and isfinite(n) for n in numbers)
            and 0 <= self.runs_out <= 1
            and 0 <= self.stops_a_year < 1
            and self.half_life_days > 0
        ):
            raise ValueError(f"impossible supplier stock: {self!r}")


@dataclass(frozen=True, slots=True)
class NoneLeft:
    """What a supplier says when it has none."""

    # The first day it can be ordered again, if it is still made then. None: it is not made now.
    back: date | None


def supplier_stock(seed: int, supplier_id: str) -> SupplierStock:
    """One supplier's draw, the same in every store. Each part has a stream of its own."""
    if not isinstance(supplier_id, str) or not supplier_id.strip():
        raise ValueError("missing supplier identity")

    def draw(name: str) -> Random:
        return Random(f"supplier-stock-v1/{seed}/{supplier_id}/{name}")

    low, high = FORGOTTEN_DAYS
    return SupplierStock(
        runs_out=draw("runs-out").uniform(*RUNS_OUT),
        stops_a_year=draw("stops").uniform(*STOPS_A_YEAR),
        half_life_days=exp(draw("forgotten").uniform(log(low), log(high))),
    )


def stops_on(seed: int, rule: SupplierStock, row: Variant) -> date | None:
    """The day from which this shoe is not made any more, in no size. None: not in our lifetime.

    It is as likely in any year after the launch. For what the store opens with that is the first
    day of the run: whatever was stopped before is not in a store's range any more.
    """
    if not rule.stops_a_year:
        return None
    shoe = f"{row.supplier_id}/{row.store_id}/{row.style_id}/{row.color}"
    luck = Random(f"supplier-stock-stops-v1/{seed}/{shoe}").random()
    years = log(1 - luck) / log(1 - rule.stops_a_year)
    return row.launch + timedelta(days=1 + int(365 * years)) if years < 100 else None


def still_wanted(seed: int, rule: SupplierStock, row: Variant, day: date) -> float:
    """How wanted this shoe is on this day, against one that is still made: 1 until it is stopped.

    Nobody advertises it any more, and there is a newer one. It goes by the day and not by the
    shelf, so what is left of it sells more slowly too. No store is told.
    """
    stops = stops_on(seed, rule, row)
    if stops is None or day <= stops:
        return 1.0
    return 0.5 ** ((day - stops).days / rule.half_life_days)


def none_left(seed: int, rule: SupplierStock, row: Variant, day: date) -> NoneLeft | None:
    """What the supplier says to an order for this item placed on this day. None: it has some."""
    stops = stops_on(seed, rule, row)
    if stops is not None and stops <= day:
        return NoneLeft(None)
    who = f"{row.supplier_id}/{row.variant_id}"
    start, end = spell("supplier-stock", seed, who, RUN_DAYS, day.toordinal())
    luck = Random(f"supplier-stock-run-v1/{seed}/{who}/{start}")
    if luck.random() >= rule.runs_out:
        return None
    if day.toordinal() < end - round((end - start) * luck.uniform(*WITHOUT)):
        return None
    # The supplier names the next run also when the shoe is stopped before it. It is still made
    # today, and nobody says yet that it will not be: that would tell the store of all its sizes.
    return NoneLeft(date.fromordinal(end))


def refused(seed: int, order: Order) -> tuple[Fulfillment, ...]:
    """The supplier's plan for an order that it cannot fill: the whole of it is called off."""
    days = Random(f"supplier-stock-answer-v1/{seed}/{order.order_id}").randint(*ANSWERS_IN_DAYS)
    due = order.placed + timedelta(days=days)
    return (Fulfillment(f"{order.order_id}/final", due, 0, order.units),)
