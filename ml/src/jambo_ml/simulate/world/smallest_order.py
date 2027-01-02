"""A brand that sends nothing below a certain sum, and no new style below so many pairs.

Off by default. Without it a supplier sends a single pack of a single size whenever somebody asks,
so an order can be of 40 dollars.

Most brands have a smallest order. An owner who needs less than that fills the order up with what
sells of the brand and will be needed next, if that is not too much, and otherwise leaves all of it
for another evening. For a new style some brands also want so many pairs of it.

The founders said: 100 to 150 dollars at small brands and about 500 at others, 6 to 12 pairs a style
at established ones and 24 to 36 at larger ones, and 5 to 24 pieces a style of clothes. Every other
number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/SMALLEST-ORDER.md says why each is what it is.
"""

from collections import defaultdict
from collections.abc import Collection, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date
from functools import lru_cache
from math import exp, isfinite, log
from random import Random
from typing import Final

from .merchant import Terms
from .supply import Order

NO_SUM: Final = 0.2  # of brands send any order
SUM_DOLLARS: Final = (100, 1_000)  # of the others. Half as much is as likely as twice as much
NO_PAIRS: Final = 0.5  # of brands want no number of a new style
LARGER_BRAND: Final = 0.2  # of the others
PAIRS: Final = (6, 12)
PAIRS_LARGER: Final = (24, 36)
PIECES: Final = (5, 24)  # of clothes
# How much more than they need an owner takes to get an order through: what the store sells of the
# brand in so many weeks, or this share of what they need, whichever is more. And no size that it is
# filled up with may then last for more than those weeks, with what is there already.
WEEKS: Final = (4, 26)
SHARE: Final = (0.0, 1.0)


@dataclass(frozen=True, slots=True)
class SmallestOrder:
    """What one brand wants at least. Every owner knows it. 0: it wants nothing."""

    cents: int
    of_a_new_style: int

    def __post_init__(self) -> None:
        if any(type(n) is not int or n < 0 for n in (self.cents, self.of_a_new_style)):
            raise ValueError(f"impossible smallest order: {self!r}")


@dataclass(frozen=True, slots=True)
class TakesMore:
    """How much more than they need one owner takes to get an order through. For good."""

    weeks: float
    share: float

    def __post_init__(self) -> None:
        if not all(isfinite(n) and n >= 0 for n in (self.weeks, self.share)):
            raise ValueError(f"impossible owner: {self!r}")


@dataclass(frozen=True, slots=True)
class Sells:
    """One variant that an order can be filled up with, by the store's own records tonight."""

    variant_id: str
    a_week: float  # units sold
    there: int  # in the store and on order, without what is ordered tonight
    terms: Terms


@lru_cache(maxsize=4096)
def smallest_order(seed: int, supplier_id: str, *, shoes: bool) -> SmallestOrder:
    """One brand's draw, the same for all its stores and for the whole run."""
    if not isinstance(supplier_id, str) or not supplier_id.strip():
        raise ValueError("missing supplier identity")

    def draw(name: str) -> Random:
        return Random(f"smallest-order-v1/{seed}/{supplier_id}/{name}")

    least, most = SUM_DOLLARS
    dollars = exp(draw("sum").uniform(log(least), log(most)))
    size = draw("larger").random() < LARGER_BRAND
    pairs = draw("pairs").randint(*(PIECES if not shoes else PAIRS_LARGER if size else PAIRS))
    return SmallestOrder(
        # In whole tens, as a price list says it.
        cents=0 if draw("no-sum").random() < NO_SUM else round(dollars / 10) * 1000,
        of_a_new_style=0 if draw("no-pairs").random() < NO_PAIRS else pairs,
    )


def takes_more(seed: int, store_id: str) -> TakesMore:
    """One owner's draw, the same for the whole run."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str, between: tuple[float, float]) -> float:
        return Random(f"takes-more-v1/{seed}/{store_id}/{name}").uniform(*between)

    return TakesMore(weeks=draw("weeks", WEEKS), share=draw("share", SHARE))


def large_enough(
    day: date,
    orders: Sequence[Order],
    brand_of: Mapping[str, str],
    rules: Mapping[str, SmallestOrder],
    *,
    new: Collection[str],
    sells: Sequence[Sells],
    more: TakesMore,
    free_cents: int,
) -> tuple[tuple[Order, ...], tuple[str, ...]]:
    """What the owner sends off tonight, and the variants they leave for another evening.

    orders is what they would send if any order were large enough, and new the variants among them
    of a style of which nothing was ever ordered. sells is what is on sale and what this owner buys
    again, and free_cents what is left to spend after orders. A brand that is not in rules wants
    nothing.
    """
    if type(free_cents) is not int or free_cents < 0:
        raise ValueError("impossible money")
    by_brand: defaultdict[str, list[Order]] = defaultdict(list)
    for order in orders:
        by_brand[brand_of[order.variant_id]].append(order)
    others: defaultdict[str, list[Sells]] = defaultdict(list)
    for item in sells:
        if item.a_week > 0:
            others[brand_of[item.variant_id]].append(item)
    sent: dict[str, Order] = {}
    for brand, wanted in by_brand.items():
        rule = rules.get(brand, SmallestOrder(0, 0))
        styles: defaultdict[str, list[Order]] = defaultdict(list)
        for order in wanted:
            # A refill of a style the shop has is no new style, whatever else is on the order.
            styles[order.variant_id.split("/")[1] if order.variant_id in new else ""].append(order)
        # What this owner adds to this brand's order at most, for whatever reason.
        a_week = sum(item.a_week * item.terms.unit_cents for item in others[brand])
        room = min(free_cents, int(max(more.share * _cents(wanted), more.weeks * a_week)))
        here: dict[str, Order] = {}
        added = 0
        for style, lines in styles.items():
            short = rule.of_a_new_style - sum(line.units for line in lines) if style else 0
            enough = _in_turn(lines, room - added, units=short)
            if enough is not None:
                here |= {line.variant_id: line for line in enough}
                added += _cents(enough) - _cents(lines)
        if not here:
            continue
        short = rule.cents - _cents(here.values())
        filled = _filled_up(day, here, others[brand], short, room - added, more.weeks)
        if filled is not None:
            free_cents -= added + _cents(filled.values()) - _cents(here.values())
            sent |= filled
    first = {
        order.variant_id: sent[order.variant_id] for order in orders if order.variant_id in sent
    }
    return (
        tuple((first | sent).values()),
        tuple(order.variant_id for order in orders if order.variant_id not in sent),
    )


def _cents(lines: Iterable[Order]) -> int:
    return sum(line.units * line.terms.unit_cents for line in lines)


def _in_turn(
    lines: Iterable[Order], room_cents: int, *, units: int = 0, cents: int = 0
) -> list[Order] | None:
    """The same lines with packs added in turn until nothing is short. None: too much more.

    The size of which they want most gets the first one.
    """
    now = sorted(lines, key=lambda line: (-line.units, line.variant_id))
    turn = 0
    while units > 0 or cents > 0:
        line = now[turn % len(now)]
        pack = line.terms.pack
        room_cents -= pack * line.terms.unit_cents
        if room_cents < 0:
            return None
        now[turn % len(now)] = replace(line, units=line.units + pack)
        units -= pack
        cents -= pack * line.terms.unit_cents
        turn += 1
    return now


def _filled_up(
    day: date,
    here: Mapping[str, Order],
    others: Sequence[Sells],
    short_cents: int,
    room_cents: int,
    weeks: float,
) -> dict[str, Order] | None:
    """The order with packs added until the brand takes it. None: the owner will not.

    Each pack is of what will run out first: the fewest weeks of sales there and on this order. A
    size that would then last for more than these weeks gets none. Without that an owner who lacks
    one pair of a brand every few days filled up every time, whatever was there from the last time.
    """
    if not others:
        # Nothing of the brand has sold yet, so it can only be more of the same.
        same = _in_turn(here.values(), room_cents, cents=short_cents)
        return None if same is None else {line.variant_id: line for line in same}
    now = dict(here)
    units = {item.variant_id: item.there for item in others}
    for variant_id, line in here.items():
        if variant_id in units:
            units[variant_id] += line.units

    def more_of(item: Sells) -> int:
        """The least that can be added of it."""
        if item.variant_id in now:
            return item.terms.pack
        return -(-item.terms.minimum // item.terms.pack) * item.terms.pack

    while short_cents > 0:
        fits = [x for x in others if max(0, units[x.variant_id]) + more_of(x) <= weeks * x.a_week]
        if not fits:
            return None
        item = min(fits, key=lambda x: (max(0, units[x.variant_id]) / x.a_week, x.variant_id))
        line, more = now.get(item.variant_id), more_of(item)
        room_cents -= more * item.terms.unit_cents
        if room_cents < 0:
            return None
        now[item.variant_id] = (
            Order(f"{day}/{item.variant_id}", item.variant_id, day, more, item.terms)
            if line is None
            else replace(line, units=line.units + more)
        )
        units[item.variant_id] += more
        short_cents -= more * item.terms.unit_cents
    return now
