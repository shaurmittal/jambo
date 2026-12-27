"""Two simple ways to reorder what already sells, to set beside the world's owner.

A comparison of owners is about one question here: how much of an item that sells to order
again. Everything else an owner decides (the first buy of a launch, what to count, what to mark
down) stays with the world's buying policy (simulate/world/buying.py), whichever rule is used.
assembly_back_office.py puts the two together.

The rules see what the owner sees and nothing else: the lines of tonight's review and the money
that is free. They are pure functions, so the same evening always gets the same answer.
"""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from typing import Final

from jambo_ml.simulate.world.buying import Line
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.supply import Order

# The sales an owner looks back on are those of four weeks (Snapshot.sold_28d).
_WEEKS_SEEN: Final = 4
# An assumption, chosen by us and not measured in any store: enough stock for six weeks.
WEEKS_OF_STOCK: Final = 6


@dataclass(frozen=True)
class Refills:
    """What a rule orders tonight, and the variants it wanted and could not pay for."""

    orders: tuple[Order, ...]
    deferred: tuple[str, ...]

    @property
    def cost_cents(self) -> int:
        return sum(order.units * order.terms.unit_cents for order in self.orders)


def _last_month(line: Line, evening: int) -> int:
    """Reorder what sold last month: every 28 evenings, the units sold in the last 28 days.

    It does not look at the shelf or at what is on its way.
    """
    return line.visible.sold_28d if evening % (7 * _WEEKS_SEEN) == 0 else 0


def _weeks_of_stock(line: Line, evening: int) -> int:
    """Keep six weeks of stock: every evening, what is missing up to six weeks of sales."""
    seen = line.visible
    target = -(-seen.sold_28d * WEEKS_OF_STOCK // _WEEKS_SEEN)  # rounded up
    return max(0, target - max(0, seen.recorded) - seen.on_order)


# How many units each rule wants of one line, before packs. An evening is numbered from 1.
_SIMPLE_RULES: Final[Mapping[str, Callable[[Line, int], int]]] = {
    "last_month": _last_month,
    "weeks_of_stock": _weeks_of_stock,
}
# "owner" is the world's own buying policy, which decides about refills itself.
BUYING_RULES: Final = ("owner", *_SIMPLE_RULES)


def refills(
    rule: str, lines: Sequence[Line], *, day: date, first_day: date, free_cents: int
) -> Refills:
    """What a simple rule orders on this evening of items that sold in the last 28 days.

    The best sellers come first. A line that costs more than what is left is put off, and one
    after it that does fit is still bought. first_day is the first day of the run.
    """
    if rule not in _SIMPLE_RULES:
        raise ValueError(f"{rule!r} is not one of the simple rules: {', '.join(_SIMPLE_RULES)}")
    wanted = _SIMPLE_RULES[rule]
    evening = (day - first_day).days + 1
    selling = [line for line in lines if line.visible.sold_28d > 0 and _on_offer(line, day)]
    orders, deferred = [], []
    for line in sorted(selling, key=lambda item: (-item.visible.sold_28d, item.visible.variant_id)):
        variant_id, terms = line.visible.variant_id, line.terms
        units = wanted(line, evening)
        if units == 0:
            continue
        units = _whole_packs(units, terms)
        if units * terms.unit_cents > free_cents:
            deferred.append(variant_id)
            continue
        free_cents -= units * terms.unit_cents
        # The same id as in the world's own policy. What a supplier does with an order follows
        # from its id, so the same order meets the same luck whichever rule placed it.
        orders.append(Order(f"{day}/{variant_id}", variant_id, day, units, terms))
    return Refills(tuple(orders), tuple(deferred))


def _on_offer(line: Line, day: date) -> bool:
    return line.announced_launch is None or line.announced_launch <= day


def _whole_packs(units: int, terms: Terms) -> int:
    """The least a supplier will sell that is not less than this."""
    packs = -(-max(units, terms.minimum) // terms.pack)
    return packs * terms.pack
