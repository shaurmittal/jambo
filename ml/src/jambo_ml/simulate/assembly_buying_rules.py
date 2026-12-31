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
    agreed_units,
    follows,
    looks_tonight,
    taken,
)
from jambo_ml.simulate.world.buying import Line, Plan
from jambo_ml.simulate.world.cartons import CartonOffer, CartonQuote, compare_tiers
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.supply import Order

# The sales an owner looks back on are those of four weeks (Snapshot.sold_28d).
_WEEKS_SEEN: Final = 4
# An assumption, chosen by us and not measured in any store: enough stock for six weeks. It is
# what every rule here aims for unless a run says otherwise (rule_weeks), so that a rule can be
# asked what it is worth at the depth that suits it and not only at ours.
WEEKS_OF_STOCK: Final = 6
# The fewest and the most weeks a run may ask for: a week is the shortest a supplier's box takes,
# and nobody refills for more than half a year.
RULE_WEEKS: Final = (1, 26)


@dataclass(frozen=True)
class Refills:
    """What a rule orders tonight, and the variants it wanted and could not pay for."""

    orders: tuple[Order, ...]
    deferred: tuple[str, ...]

    @property
    def cost_cents(self) -> int:
        return sum(order.units * order.terms.unit_cents for order in self.orders)


def _last_month(line: Line, evening: int, weeks: int) -> int:
    """Reorder what sold last month: every 28 evenings, the units sold in the last 28 days.

    For what sold it does not look at the shelf or at what is on its way. What did not sell gets
    one unit when there is none and none is coming. It aims for no depth, so weeks means nothing.
    """
    if evening % (7 * _WEEKS_SEEN) != 0:
        return 0
    return line.visible.sold_28d or _missing(line, 1)


def _weeks_of_stock(line: Line, evening: int, weeks: int) -> int:
    """Keep weeks of stock: every evening, what is missing up to that many weeks of sales."""
    target = -(-line.visible.sold_28d * weeks // _WEEKS_SEEN)  # rounded up
    return _missing(line, max(1, target))


def _cover(pace: Fraction | float, weeks: int) -> int:
    """The units that last this many weeks at this many a day, rounded up, and one at least."""
    # Rounded first, so that a pace worked out with fractions of a day is not pushed over a whole
    # unit by its last binary digit.
    return max(1, ceil(round(pace * 7 * weeks, 9)))


# How many in-stock days of its style's pace a size is believed to sell at before it has sold
# anything, and a style of the shop's. Our choice, and not fitted to any result: a week.
PRIOR_DAYS: Final = 7
# The least share of missed requests a book is taken to hold. Below it one line would stand for
# more than fifty people.
LEAST_WRITTEN: Final = 0.02


def _style(variant_id: str) -> str:
    """A style in one colour: every size of it."""
    return variant_id.rsplit("/", 1)[0]


def _days_in_stock(line: Line) -> int:
    seen = line.visible
    return seen.look_back_days if seen.in_stock_days_28d is None else seen.in_stock_days_28d


def paces(lines: Sequence[Line], *, book: bool) -> dict[str, float]:
    """Of every size, the units a day an assistant believes it would sell if it were always there.

    What an assistant can work out from a shop's till and stock records, and with book from its
    book of missed requests too. Nothing in it comes from the hidden world.

    **The till.** A size sold `sold` units on the `days in` that the record said there was stock.
    Few sizes sell more than a pair or two a month, so sold over days in is mostly luck: one pair
    in the one week a size was there is not a size that sells four a month. So each size starts
    from the pace of its style in that colour, as if it had been watched at that pace for a week,
    and each style starts the same way from the pace of the whole shop:

        pace = (sold + 7 x its style's pace) / (days in + 7)

    The first version divided sold by days in, at least seven. A rule that read no stock record at
    all beat it (independent audit, Dec 31, 2026).

    **The book.** A day without stock is a day on which a share c of those who came for the size
    is written down. So such a day is worth c of a day, and a line of the book is worth a sale:

        pace = (sold + lines + 7 x its style's pace) / (days in + c x days out + 7)

    c is not known to anybody. It is worked out from the shop's own records: all the lines the
    book has, over all the people the till's paces say came on days without stock. The first
    version took the higher of the till's pace and (sold + lines) over all days, which is c = 1
    or no book at all, so a book that held every tenth miss added nothing.

    What it gets wrong on purpose, like any reader of a real book: it cannot tell a shopper who
    asked and then bought another shoe from one who left, and it takes a day before a new shoe
    came out for a day without stock.
    """
    seen = {line.visible.variant_id: line.visible for line in lines}
    days_in = {line.visible.variant_id: _days_in_stock(line) for line in lines}
    shop_days = sum(days_in.values())
    shop = sum(one.sold_28d for one in seen.values()) / shop_days if shop_days else 0.0
    sold_of: dict[str, int] = {}
    days_of: dict[str, int] = {}
    for name, one in seen.items():
        style = _style(name)
        sold_of[style] = sold_of.get(style, 0) + one.sold_28d
        days_of[style] = days_of.get(style, 0) + days_in[name]
    sizes_of: dict[str, int] = {}
    for name in seen:
        sizes_of[_style(name)] = sizes_of.get(_style(name), 0) + 1

    def of_its_style(name: str) -> float:
        # A size's pace: the style's sales over the days its sizes were there, begun at the shop's.
        style = _style(name)
        return (sold_of[style] + PRIOR_DAYS * sizes_of[style] * shop) / (
            days_of[style] + PRIOR_DAYS * sizes_of[style]
        )

    till = {
        name: (one.sold_28d + PRIOR_DAYS * of_its_style(name)) / (days_in[name] + PRIOR_DAYS)
        for name, one in seen.items()
    }
    if not book:
        return till
    days_out = {name: one.look_back_days - days_in[name] for name, one in seen.items()}
    came = sum(till[name] * days_out[name] for name in seen)
    lines_kept = sum(one.noted_28d for one in seen.values())
    # One line more than was kept over two people more than came: a shop with nothing to go on is
    # taken to write down half, and a shop with a lot to go on is taken at its word.
    written = min(1.0, max(LEAST_WRITTEN, (lines_kept + 1) / (came + 2)))
    return {
        name: (one.sold_28d + one.noted_28d + PRIOR_DAYS * of_its_style(name))
        / (days_in[name] + written * days_out[name] + PRIOR_DAYS)
        for name, one in seen.items()
    }


def _assist_truth(line: Line, evening: int, weeks: int) -> int:
    """A DIAGNOSTIC: weeks of stock at the pace of what everybody truly came for.

    No shop, owner or product can know that number. It is here to say how much a perfect request
    log would be worth at most, and a result under this rule is never a result of anything real.
    """
    seen = line.visible
    if seen.wanted_28d is None:
        raise ValueError("assist_truth needs a run that knows every wish")
    return _missing(line, _cover(Fraction(seen.wanted_28d, seen.look_back_days), weeks))


def _missing(line: Line, target: int) -> int:
    """What is missing up to this many units. A record below zero is an empty shelf.

    Both rules keep at least one unit of everything on offer, much as the world's owner does on
    its review days for what has sold before. No sales in four weeks may only mean that there
    was nothing to sell, and a rule that ordered nothing then would never order that item again.
    """
    seen = line.visible
    return max(0, target - max(0, seen.recorded) - seen.on_order)


# How many units each rule wants of one line, before packs: of a line, on an evening numbered from
# 1, aiming for so many weeks of stock.
_SIMPLE_RULES: Final[Mapping[str, Callable[[Line, int, int], int]]] = {
    "last_month": _last_month,
    "weeks_of_stock": _weeks_of_stock,
    "assist_truth": _assist_truth,
}
# The rules that look at the whole shop before they say anything of one size (paces): whether
# each reads the book of missed requests.
_ASSISTANTS: Final[Mapping[str, bool]] = {"assist_sales": False, "assist_requests": True}
# The one rule that is told what nobody can know. A run under it is a diagnostic.
DIAGNOSTIC_RULE: Final = "assist_truth"
# "owner" is the world's own buying policy, which decides about refills itself.
BUYING_RULES: Final = ("owner", *_SIMPLE_RULES, *_ASSISTANTS)


def refills(
    rule: str,
    lines: Sequence[Line],
    *,
    day: date,
    first_day: date,
    free_cents: int,
    weeks: int = WEEKS_OF_STOCK,
) -> Refills:
    """What a simple rule orders on this evening of the items on offer and not dropped.

    The best sellers come first, and what did not sell last. A line that costs more than what is
    left is put off, and one after it that does fit is still bought. first_day is the first day
    of the run, and weeks the weeks of stock the rule aims for.
    """
    if type(weeks) is not int or not RULE_WEEKS[0] <= weeks <= RULE_WEEKS[1]:
        least, most = RULE_WEEKS
        raise ValueError(f"A rule keeps from {least} to {most} whole weeks of stock, not {weeks}")
    if rule not in _SIMPLE_RULES and rule not in _ASSISTANTS:
        known = ", ".join((*_SIMPLE_RULES, *_ASSISTANTS))
        raise ValueError(f"{rule!r} is not one of the simple rules: {known}")
    evening = (day - first_day).days + 1
    on_offer = [line for line in lines if _on_offer(line, day)]
    if rule in _ASSISTANTS:
        believed = paces(on_offer, book=_ASSISTANTS[rule])

        def wanted(line: Line, evening: int, weeks: int) -> int:
            return _missing(line, _cover(believed[line.visible.variant_id], weeks))
    else:
        wanted = _SIMPLE_RULES[rule]
    orders, deferred = [], []
    for line in sorted(
        on_offer, key=lambda item: (-item.visible.sold_28d, item.visible.variant_id)
    ):
        variant_id, terms = line.visible.variant_id, line.terms
        units = wanted(line, evening, weeks)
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

    settled is the owner's memory of the stock each side last wanted of a size, where they
    changed the advice. It is written to. Without it an owner who meets the advice half way gets
    all the way in days.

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
                if name not in position:
                    continue
                if follows(how, seed, store_id, day, name):
                    # Taken as it stands. What was remembered from an older spell is out of date.
                    settled.pop(name, None)
                else:
                    wanted[name] = agreed_units(
                        settled,
                        how,
                        name,
                        advised=advised.get(name, 0),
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
