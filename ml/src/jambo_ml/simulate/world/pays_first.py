"""Whom an owner pays first when the money does not cover everybody, and who holds boxes for it.

Off by default. Without it a shop pays what comes first (rent, wages, the bank) and then the oldest
bill of a supplier, whoever that is, down to the last cent. So the money for Friday's wages goes to
whoever happened to send a bill, and every brand waits the same way for its money.

With it most owners look some days ahead. When what is there and what will come in do not cover what
has to be paid by then, the small suppliers wait for some weeks, and the one or two brands that the
shop lives on are paid on their day. The others, one in five, pay the pile as it lies.

And a large brand waits for its money for a shorter time than a small supplier does. Whoever has
waited too long keeps the boxes that are ready to go, until that bill is paid.

The order is the answer of a shop owner's side (Ishnoor, 1 January 2027), as the middle of a range.
The widths and all the rest are OUR ASSUMPTION. Nothing was measured in a store or taken from a
dataset. docs/world/PAYS-FIRST.md says why each is what it is.
"""

from collections.abc import Collection, Iterable, Mapping
from dataclasses import dataclass, replace
from datetime import date, timedelta
from math import exp, isfinite, log
from operator import sub
from random import Random
from types import MappingProxyType
from typing import Final

from .supplier_credit import SupplierCredit
from .supplier_kinds import Kind

AS_IT_LIES: Final = 0.2  # of owners pay the oldest bill first, and look at nothing else
MAIN_BRANDS: Final = (1, 2)  # that are paid on their day
LOOKS_AHEAD_DAYS: Final = (7, 21)
LETS_WAIT_DAYS: Final = (10, 30)  # a small supplier, before its bill is paid like any other
# Days late until a brand wants cash and keeps what is ready to go, and how many on top of that
# until it takes no order any more. Half as many is as likely as twice as many. A badly run brand
# is as before (supplier_credit.py).
CASH_AFTER: Final[Mapping[Kind, tuple[int, int]]] = MappingProxyType(
    {"established": (3, 20), "small": (10, 45)}
)
STOP_AFTER_MORE: Final[Mapping[Kind, tuple[int, int]]] = MappingProxyType(
    {"established": (5, 30), "small": (10, 60)}
)


@dataclass(frozen=True, slots=True)
class PaysFirst:
    """How one owner goes through the bills. Hidden. What was paid on which day is not."""

    main_brands: int
    looks_ahead_days: int
    lets_wait_days: int

    def __post_init__(self) -> None:
        whole = (self.main_brands, self.looks_ahead_days, self.lets_wait_days)
        if any(type(n) is not int or n < 0 for n in whole):
            raise ValueError(f"impossible way to pay: {self!r}")


@dataclass(frozen=True, slots=True)
class Owed:
    """One bill of a supplier that is not paid, and the day on which it has to be."""

    reference: str
    who: str
    cents: int
    due: date


def pays_first(seed: int, store_id: str) -> PaysFirst | None:
    """One owner's draw, the same for the whole run. None: they pay the pile as it lies."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"pays-first-v1/{seed}/{store_id}/{name}")

    if draw("as-it-lies").random() < AS_IT_LIES:
        return None
    return PaysFirst(
        main_brands=draw("brands").randint(*MAIN_BRANDS),
        looks_ahead_days=draw("ahead").randint(*LOOKS_AHEAD_DAYS),
        lets_wait_days=draw("wait").randint(*LETS_WAIT_DAYS),
    )


def lives_on(rule: PaysFirst, expected_buying: Mapping[str, int]) -> frozenset[str]:
    """The brands that are paid on their day: those the shop plans to buy most from.

    The owner knows that from their own plan, and not what kind of a brand it is.
    """
    by_size = sorted(expected_buying, key=lambda name: (-expected_buying[name], name))
    return frozenset(name for name in by_size[: rule.main_brands] if expected_buying[name] > 0)


def waits_tonight(
    rule: PaysFirst,
    today: date,
    bills: Iterable[Owed],
    *,
    on_time: Collection[str],
    has_cents: int,
    a_day_cents: float,
    comes_first: Mapping[date, int],
) -> frozenset[str]:
    """The bills that the owner could pay tonight and keeps for later, by their reference.

    bills are all that suppliers wait for, also those whose day has not come. has_cents is what the
    shop can pay with tonight and a_day_cents what it takes on a day, by its sales of late.
    comes_first is what rent, wages and the like cost, by the day it is due. What is late of it is
    of today.

    The owner goes day by day to the last one they look at. Nobody gets money that is missing then
    for the rent or the wages. A small supplier gets none either that is missing for a brand in
    on_time, until it has waited lets_wait_days.
    """
    if not isfinite(a_day_cents) or any(cents < 0 for cents in comes_first.values()):
        raise ValueError("impossible plan for the next days")
    days = [today + timedelta(days=n) for n in range(rule.looks_ahead_days + 1)]
    waiting = sorted(bills, key=lambda one: (one.due, one.reference))
    main = [bill for bill in waiting if bill.who in on_time]
    others = [bill for bill in waiting if bill.who not in on_time and bill.due <= today]
    at_last = [b for b in others if (today - b.due).days >= rule.lets_wait_days]
    first = [_by_then(comes_first.items(), day) for day in days]
    of_main = [_by_then(((b.due, b.cents) for b in main), day) for day in days]
    there = [has_cents + n * a_day_cents for n in range(len(days))]
    later: set[str] = set()
    paid = paid_main = 0
    for bill in [b for b in main if b.due <= today] + at_last:
        if bill.cents > min(map(sub, there, first)) - paid:
            later.add(bill.reference)
            continue
        paid += bill.cents
        paid_main += bill.cents if bill.who in on_time else 0
    for bill in others:
        if bill in at_last:
            continue
        # What a main brand still gets is its bills less those that are paid a line above.
        left = min(map(sub, map(sub, there, first), of_main)) - (paid - paid_main)
        if bill.cents > left:
            later.add(bill.reference)
        else:
            paid += bill.cents
    return frozenset(later)


def _by_then(due: Iterable[tuple[date, int]], day: date) -> int:
    return sum(cents for when, cents in due if when <= day)


def trust_of_its_kind(
    seed: int, supplier_id: str, rule: SupplierCredit, kind: Kind
) -> SupplierCredit:
    """A supplier's rule (supplier_credit), with the patience that goes with its kind."""
    if kind not in CASH_AFTER:
        return rule

    def by_ratio(name: str, limits: tuple[int, int]) -> int:
        low, high = limits
        rng = Random(f"pays-first-v1/{seed}/{supplier_id}/{name}")
        return round(exp(rng.uniform(log(low), log(high))))

    cash_after = by_ratio("cash-after", CASH_AFTER[kind])
    stop_after = cash_after + by_ratio("stop-after", STOP_AFTER_MORE[kind])
    return replace(rule, cash_after=cash_after, stop_after=stop_after)
