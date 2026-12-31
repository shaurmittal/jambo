"""Buying rules of the runtime: simple ways to reorder, and when to buy in cartons.

The simple ways to reorder what already sells are there to set beside the world's owner. Two are
rules of thumb (last_month, weeks_of_stock). Three stand for an assistant that reads more and more
of the shop: its till (assist_sales), its book of missed requests as well (assist_requests), and
what nobody can read (assist_truth, a diagnostic).

A comparison of owners is about one question here: how much of an item that sells to order
again. Everything else an owner decides (the first buy of a launch, what to count, what to mark
down) stays with the world's buying policy (simulate/world/buying.py), whichever rule is used.
assembly_back_office.py puts the two together.

The rules see what the owner sees and nothing else: the lines of tonight's review and the money
that is free. They are pure functions, so the same evening always gets the same answer.

Whether to take a supplier's mixed-size carton (cartons_instead) is asked after that, whichever rule
decided on the orders.
"""

from collections.abc import Callable, Mapping, Sequence, Set
from dataclasses import dataclass
from datetime import date
from fractions import Fraction
from math import ceil
from typing import Final

from jambo_ml.simulate.world.adoption import (
    Adoption,
    follows,
    looks_tonight,
    settled_units,
    spell,
    taken,
)
from jambo_ml.simulate.world.buying import Line, Plan
from jambo_ml.simulate.world.cartons import CartonOffer, CartonQuote, compare_tiers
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

    For what sold it does not look at the shelf or at what is on its way. What did not sell gets
    one unit when there is none and none is coming.
    """
    if evening % (7 * _WEEKS_SEEN) != 0:
        return 0
    return line.visible.sold_28d or _missing(line, 1)


def _weeks_of_stock(line: Line, evening: int) -> int:
    """Keep six weeks of stock: every evening, what is missing up to six weeks of sales."""
    target = -(-line.visible.sold_28d * WEEKS_OF_STOCK // _WEEKS_SEEN)  # rounded up
    return _missing(line, max(1, target))


def _cover(pace: Fraction) -> int:
    """The units that last WEEKS_OF_STOCK weeks at this many a day, rounded up, and one at least."""
    return max(1, ceil(pace * 7 * WEEKS_OF_STOCK))


def _assist_sales(line: Line, evening: int) -> int:
    """Six weeks of stock at the pace of the days it was in stock: what the till alone can say.

    It stands for an assistant that reads the shop's sales and stock records and nothing else. It
    differs from weeks_of_stock in one thing: an item that was sold out for half the month is not
    taken for one that sells half as fast.
    """
    seen = line.visible
    return _missing(line, _cover(Fraction(seen.sold_28d, seen.exposure_days)))


def _assist_requests(line: Line, evening: int) -> int:
    """The same, and it also reads the shop's book of what people asked for and did not get.

    A line of the book counts as a sale that was lost. The book never has all of them, and this
    rule does not guess how many are missing. As the owner does (Snapshot.with_what_was_heard), it
    takes the higher of two paces, so nobody is counted twice.
    """
    seen = line.visible
    by_sales = Fraction(seen.sold_28d, seen.exposure_days)
    by_asks = Fraction(seen.sold_28d + seen.noted_28d, seen.look_back_days)
    return _missing(line, _cover(max(by_sales, by_asks)))


def _assist_truth(line: Line, evening: int) -> int:
    """A DIAGNOSTIC: six weeks of stock at the pace of what everybody truly came for.

    No shop, owner or product can know that number. It is here to say how much a perfect request
    log would be worth at most, and a result under this rule is never a result of anything real.
    """
    seen = line.visible
    if seen.wanted_28d is None:
        raise ValueError("assist_truth needs a run that knows every wish")
    return _missing(line, _cover(Fraction(seen.wanted_28d, seen.look_back_days)))


def _missing(line: Line, target: int) -> int:
    """What is missing up to this many units. A record below zero is an empty shelf.

    Both rules keep at least one unit of everything on offer, much as the world's owner does on
    its review days for what has sold before. No sales in four weeks may only mean that there
    was nothing to sell, and a rule that ordered nothing then would never order that item again.
    """
    seen = line.visible
    return max(0, target - max(0, seen.recorded) - seen.on_order)


# How many units each rule wants of one line, before packs. An evening is numbered from 1.
_SIMPLE_RULES: Final[Mapping[str, Callable[[Line, int], int]]] = {
    "last_month": _last_month,
    "weeks_of_stock": _weeks_of_stock,
    "assist_sales": _assist_sales,
    "assist_requests": _assist_requests,
    "assist_truth": _assist_truth,
}
# The one rule that is told what nobody can know. A run under it is a diagnostic.
DIAGNOSTIC_RULE: Final = "assist_truth"
# "owner" is the world's own buying policy, which decides about refills itself.
BUYING_RULES: Final = ("owner", *_SIMPLE_RULES)


def refills(
    rule: str, lines: Sequence[Line], *, day: date, first_day: date, free_cents: int
) -> Refills:
    """What a simple rule orders on this evening of the items on offer and not dropped.

    The best sellers come first, and what did not sell last. A line that costs more than what is
    left is put off, and one after it that does fit is still bought. first_day is the first day
    of the run.
    """
    if rule not in _SIMPLE_RULES:
        raise ValueError(f"{rule!r} is not one of the simple rules: {', '.join(_SIMPLE_RULES)}")
    wanted = _SIMPLE_RULES[rule]
    evening = (day - first_day).days + 1
    on_offer = [line for line in lines if _on_offer(line, day)]
    orders, deferred = [], []
    for line in sorted(
        on_offer, key=lambda item: (-item.visible.sold_28d, item.visible.variant_id)
    ):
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


def adopted(
    advice: Refills,
    own: Sequence[Order],
    lines: Sequence[Line],
    how: Adoption,
    seed: int,
    store_id: str,
    *,
    day: date,
    free_cents: int,
    settled: dict[str, tuple[int, int]] | None = None,
) -> Refills:
    """What an owner orders who was given a rule's refills as advice (world/adoption.py).

    settled is the owner's memory of the stock they agreed to where they changed the advice. It
    is written to. Without it an owner who meets the advice half way gets all the way in days.

    own is what the same owner would have ordered tonight of the same lines without any advice.
    On an evening they do not look, that is what they order. Otherwise each line is the advice as
    it stands or a number between the advice and their own. The money is the same as for the
    rule: the best sellers come first, and a line that does not fit is put off.
    """
    advised = {order.variant_id: order.units for order in advice.orders}
    mine = {order.variant_id: order.units for order in own}
    if looks_tonight(how, seed, store_id, day):
        wanted = {
            name: taken(how, seed, store_id, day, name, advised.get(name, 0), mine.get(name, 0))
            for name in advised.keys() | mine.keys()
        }
        if settled is not None:
            position = {
                line.visible.variant_id: line.visible.recorded + line.visible.on_order
                for line in lines
            }
            for name in sorted(wanted):
                if name in position and not follows(how, seed, store_id, day, name):
                    wanted[name] = settled_units(
                        settled,
                        spell(seed, store_id, day, name),
                        name,
                        units=wanted[name],
                        own=mine.get(name, 0),
                        position=position[name],
                    )
    else:
        wanted = mine
    orders, deferred = [], [name for name in advice.deferred if name not in wanted]
    for line in sorted(lines, key=lambda item: (-item.visible.sold_28d, item.visible.variant_id)):
        variant_id, terms = line.visible.variant_id, line.terms
        units = wanted.get(variant_id, 0)
        if units <= 0:
            continue
        units = _whole_packs(units, terms)
        if units * terms.unit_cents > free_cents:
            deferred.append(variant_id)
            continue
        free_cents -= units * terms.unit_cents
        orders.append(Order(f"{day}/{variant_id}", variant_id, day, units, terms))
    return Refills(tuple(orders), tuple(deferred))


def _on_offer(line: Line, day: date) -> bool:
    launched = line.announced_launch is None or line.announced_launch <= day
    return launched and not line.dropped


def _whole_packs(units: int, terms: Terms) -> int:
    """The least a supplier will sell that is not less than this."""
    packs = -(-max(units, terms.minimum) // terms.pack)
    return packs * terms.pack


# --- Cartons ---

CARTON_RULE: Final = (
    "the cheapest affordable quote, when it costs no more than the ordinary orders for two or "
    "more sizes of one style and colour that it replaces"
)


@dataclass(frozen=True)
class CartonChoice:
    """An evening's buying once the supplier's cartons have been looked at."""

    quotes: tuple[CartonQuote, ...]  # the ones the owner takes
    orders: tuple[Order, ...]  # the ordinary orders that stay
    # What is still put off, then what is ordered for less than was wanted. A variant that comes in
    # a carton after all is in neither.
    deferred: tuple[str, ...]
    free_cents: int  # the money there is for the quotes, after the orders that stay


def cartons_instead(
    decided: Plan, offers: Mapping[str, CartonOffer], none_left: Set[str] = frozenset()
) -> CartonChoice:
    """Swap ordinary orders for cartons where that costs the owner nothing extra.

    An owner who is about to order two or more sizes of one style and colour takes the cheapest
    affordable carton quote that covers those units, and only when it costs no more than the
    ordinary orders it replaces.

    So a carton never brings fewer units of a size than the owner asked for, and an evening with
    cartons never costs more than the same evening without them. The price is all it compares.
    That a carton can have to be paid sooner, or brings sizes nobody asked for, does not count.
    offers has the supplier's carton for each variant, by the variant's id. none_left are those that
    a supplier has said it has none of tonight, and nobody orders a carton with one of them in it.
    """
    runs: dict[CartonOffer, list[Order]] = {}
    for order in decided.orders:
        runs.setdefault(offers[order.variant_id], []).append(order)
    free_cents, quotes = decided.remaining_cents, []
    in_cartons: set[str] = set()
    for offer, lines in runs.items():
        if len(lines) < 2 or any(variant in none_left for variant, _ in offer.contents):
            continue
        usual_cents = sum(line.units * line.terms.unit_cents for line in lines)
        needs = {line.variant_id: line.units for line in lines}
        tiers = compare_tiers(offer, needs, free_cents=free_cents + usual_cents)
        affordable = [tier.quote for tier in tiers if tier.affordable]
        quote = min(affordable, key=lambda quote: quote.total_cents, default=None)
        if quote is None or quote.total_cents > usual_cents:
            continue
        quotes.append(quote)
        in_cartons |= quote.quantities.keys()
        free_cents += usual_cents
    return CartonChoice(
        quotes=tuple(quotes),
        orders=tuple(order for order in decided.orders if order.variant_id not in in_cartons),
        deferred=tuple(
            variant for variant in decided.deferred + decided.trimmed if variant not in in_cartons
        ),
        free_cents=free_cents,
    )
