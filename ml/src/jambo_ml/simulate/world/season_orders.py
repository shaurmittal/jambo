"""Most brands take orders for a season only until their book closes, months ahead of it.

Off by default. Without it a first buy or a season's buy goes out when the supplier's box needs it,
a few weeks before the season. So an owner always knows nearly all of the last season when they
buy for the next, and no order is out for longer than some weeks.

The founders' answer of 29 December 2026: orders for a season go out about twice a year, 4 to 8
months ahead, and some lines every quarter. Everyday shoes are ordered again all year (order_days).

The 4 to 8 months are theirs. Every other number is OUR ASSUMPTION. None was measured in a store or
taken from a dataset. docs/world/SEASON-ORDERS.md says why each is what it is.

When a brand's book closes is known to its shops. When an owner sends their order is a habit.
"""

from collections.abc import Iterable, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from functools import lru_cache
from random import Random
from typing import Final

from .merchant import Terms
from .supply import Order

FROM_STOCK: Final = 0.2  # of brands take orders for a season at any time
CLOSES_DAYS: Final = (120, 240)  # before the season
# A brand shows its new styles so long before its book closes.
SHOWS_DAYS: Final = (14, 45)
# How long before the book closes an owner has sent in the order. Most do on the last days.
SENT_DAYS: Final = (0, 14)
# From so many days before its box is promised an owner counts an order against what they may spend.
COUNTS_DAYS: Final = (14, 60)
# An owner has no more on order ahead than the shop sells in so many weeks, at what it costs.
AT_MOST_WEEKS: Final = (4, 26)


@dataclass(frozen=True, slots=True)
class Book:
    """Until when one brand takes orders for a season. The same for all its shops."""

    closes_days: int | None  # before the season. None: it sends from stock at any time
    shows_days: int  # its new styles, before the book closes

    def __post_init__(self) -> None:
        if (
            (self.closes_days is not None and type(self.closes_days) is not int)
            or type(self.shows_days) is not int
            or self.shows_days < 0
            or (self.closes_days is not None and self.closes_days < 1)
        ):
            raise ValueError(f"impossible book: {self!r}")


@dataclass(frozen=True, slots=True)
class OrdersAhead:
    """How one owner goes about it."""

    sent_days: int  # before the book closes
    counts_days: int  # before the box is promised
    at_most_weeks: int  # of what the shop sells

    def __post_init__(self) -> None:
        numbers = self.sent_days, self.counts_days, self.at_most_weeks
        if any(type(number) is not int or number < 0 for number in numbers):
            raise ValueError(f"impossible orders ahead: {self!r}")


@lru_cache(maxsize=4096)
def book_of(seed: int, supplier_id: str) -> Book:
    """One brand's draw, for good. Each part has a stream of its own."""
    if not isinstance(supplier_id, str) or not supplier_id.strip():
        raise ValueError("missing supplier identity")

    def draw(name: str) -> Random:
        return Random(f"season-book-v1/{seed}/{supplier_id}/{name}")

    stock = draw("from-stock").random() < FROM_STOCK
    return Book(
        closes_days=None if stock else draw("closes").randint(*CLOSES_DAYS),
        shows_days=draw("shows").randint(*SHOWS_DAYS),
    )


def orders_ahead(seed: int, store_id: str) -> OrdersAhead:
    """One owner's draw, the same for the whole run."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"orders-ahead-v1/{seed}/{store_id}/{name}")

    return OrdersAhead(
        sent_days=draw("sent").randint(*SENT_DAYS),
        counts_days=draw("counts").randint(*COUNTS_DAYS),
        at_most_weeks=draw("at-most").randint(*AT_MOST_WEEKS),
    )


def shown_on(book: Book, starts: date, announced: date | None) -> date | None:
    """When the shop hears of a new style that goes on sale on this day.

    announced is when it would have heard of it anyway, and None is before the run.
    """
    if book.closes_days is None or announced is None:
        return announced
    return min(announced, starts - timedelta(days=book.closes_days + book.shows_days))


def ahead_terms(
    book: Book,
    rule: OrdersAhead,
    terms: Terms,
    starts: date,
    today: date,
    *,
    early_days: int,
    first_evening: bool = False,
) -> Terms | None:
    """The terms of an order for the season that begins on this day, if it goes out ahead tonight.

    The box is promised for early_days before the season. None: it is too soon for it, or the book
    has closed, or this brand has none, or the usual wait is as long. Then the owner buys as they
    would without a book.

    A run begins in the middle of a shop's life. So on its first evening the owner writes down every
    order that would have gone out before, also one whose box is only days away.
    """
    if type(early_days) is not int or early_days < 0:
        raise ValueError("impossible days before a season")
    if book.closes_days is None:
        return None
    away = (starts - today).days
    least = 1 if first_evening else book.closes_days
    if not least <= away <= book.closes_days + rule.sent_days:
        return None
    wait = max(1, away - early_days)
    if first_evening:
        return replace(terms, lead_days=wait)
    return replace(terms, lead_days=wait) if wait > terms.lead_days else None


def not_counted_yet(rule: OrdersAhead, coming: Iterable[tuple[Order, int]], today: date) -> int:
    """How many cents of the orders that are out this owner does not count yet, for a box far away.

    coming has every order ahead that is out, and how many units of it are still to come. An
    everyday order is not one of them, however long it takes. Take the cents off what is on order
    when working out what may be spent tonight.
    """
    far = today + timedelta(days=rule.counts_days)
    cents = 0
    for order, units in coming:
        if not 0 <= units <= order.units:
            raise ValueError("impossible units to come")
        if order.promised > far:
            cents += units * order.terms.unit_cents
    return cents


def as_many_as_they_dare(
    rule: OrdersAhead, wanted: Sequence[Order], out_cents: int, a_week_cents: float
) -> tuple[Order, ...]:
    """Tonight's orders for a season that this owner sends in, of those they would like to.

    wanted has them in the order in which they matter to the owner. out_cents is what the orders
    ahead that are still to come cost, and a_week_cents what the goods cost that the shop sold in a
    week lately. An order that is too much is left out, and a smaller one after it may still fit.
    What is left out is bought near the season if there is money then.
    """
    if out_cents < 0 or not a_week_cents >= 0:
        raise ValueError("impossible orders or sales")
    left = rule.at_most_weeks * a_week_cents - out_cents
    sent = []
    for order in wanted:
        cents = order.units * order.terms.unit_cents
        if cents <= left:
            sent.append(order)
            left -= cents
    return tuple(sent)
