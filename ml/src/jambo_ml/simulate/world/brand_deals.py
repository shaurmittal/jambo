"""What a shop sends back to its brands, and what comes off its later bills.

Off by default. supplier_offers.py says what a brand agrees to. This keeps the account: who was
asked and when, what went back, and how much of a credit is left. A shop has one BrandAccounts for
the whole run.

- A swap is for a shoe that nobody bought for as many weeks as this owner waits. The owner asks a
  brand once in half a year. What goes back is whole shoes, in all their sizes.
- A return is for a new shoe of which nothing sells, with the few brands that take one. The owner
  sends it in the last days on which they can.
- Neither gives money. It comes off later bills of that brand. For a swap only off what is ordered
  after it, and only in part, so the shop has to order more than it gave back.
- The discount for booking early comes off the bill as well, and that bill may be paid later.

Nothing here knows the future, and nothing knows more than the shop's own records. Every number is
OUR ASSUMPTION. docs/world/SUPPLIER-OFFERS.md has those that rest on something.
"""

from collections import defaultdict
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from typing import Final, Literal

from .supplier_credit import Standing
from .supplier_offers import (
    DealHabits,
    OfferHabits,
    Step,
    fill_up_to,
    return_credit,
    swap_answer,
)
from .supply import Order

DealKind = Literal["swap", "return"]

SWAP_FROM_PAIRS: Final = 6  # nobody writes to a brand about fewer
CREDIT_DAYS: Final = 180  # so long after the goods went back a new order can use a swap
QUIET_DAYS: Final = 28  # a new shoe of which nothing sold for so long ...
LAST_DAYS: Final = 14  # ... goes back in the last days on which the brand takes it


@dataclass(frozen=True, slots=True)
class UnsoldShoe:
    """A style in a colour as the shop's own records have it tonight."""

    item: str
    supplier_id: str
    sizes: tuple[tuple[str, int, int], ...]  # variant, units on record, what one cost in cents
    quiet_days: int  # since one of it was sold, or since the shop has it
    boxes: tuple[tuple[date, int], ...]  # what came in and when, the oldest first

    def __post_init__(self) -> None:
        if (
            not self.sizes
            or any(units < 1 or cents < 1 for _, units, cents in self.sizes)
            or self.quiet_days < 0
        ):
            raise ValueError(f"impossible shoe: {self!r}")

    @property
    def units(self) -> int:
        return sum(units for _, units, _ in self.sizes)

    @property
    def cents(self) -> int:
        return sum(units * cents for _, units, cents in self.sizes)

    def came(self) -> date | None:
        """When the oldest pair came that is still there, if the oldest sell first.

        None: some are from before the run, and nobody knows.
        """
        left = self.units
        for day, units in reversed(self.boxes):
            left -= units
            if left <= 0:
                return day
        return None


@dataclass(frozen=True, slots=True)
class Asked:
    """One size that the owner wanted to send back tonight, and what the brand said."""

    supplier_id: str
    kind: DealKind
    variant_id: str
    units: int  # on record
    credit_cents: int  # for each pair that really arrives
    agreed: bool


@dataclass(slots=True)
class _Swap:
    """What is left of the credit of one evening's swap."""

    cents: int
    percent: int
    since: date  # what was ordered after this day can use it


@dataclass(slots=True)
class _Bill:
    supplier_id: str
    ordered: date
    off_cents: int  # for booking early
    done: bool = False


class BrandAccounts:
    """One shop's dealings with its brands. offers has every brand of the shop by its id."""

    def __init__(
        self,
        seed: int,
        store_id: str,
        owner: DealHabits,
        offers: Mapping[str, OfferHabits],
        *,
        sends_back: bool = True,
        books_early: bool = True,
    ) -> None:
        self.owner = owner
        self._seed, self._store_id, self._offers = seed, store_id, offers
        self._sends_back, self._books_early = sends_back, books_early
        self._asked: set[tuple[str, str]] = set()
        self._leaving: dict[str, Asked] = {}
        self._returned: defaultdict[str, int] = defaultdict(int)
        self._swaps: defaultdict[str, list[_Swap]] = defaultdict(list)
        self._booked: defaultdict[tuple[str, str], int] = defaultdict(int)
        self._booking_of: dict[str, tuple[str, str]] = {}
        self._bills: dict[str, _Bill] = {}

    # --- Sending back ---

    def ask(
        self,
        today: date,
        shoes: Sequence[UnsoldShoe],
        *,
        bought_a_year: Mapping[str, int],
        standing: Mapping[str, Standing],
    ) -> tuple[Asked, ...]:
        """What the owner wants to send back tonight, and whether the brand takes it.

        shoes are those that may leave: nothing of them is on its way. What a brand agreed to
        leaves the shop in the morning. Then tell left() how many pairs it was.
        """
        if not self._sends_back:
            return ()
        by_brand: defaultdict[str, list[UnsoldShoe]] = defaultdict(list)
        for shoe in shoes:
            by_brand[shoe.supplier_id].append(shoe)
        asked: list[Asked] = []
        for name, own in sorted(by_brand.items()):
            good = standing.get(name, "credit")
            if good != "credit":
                continue
            back = self._returns(today, name, own)
            gone = {one.variant_id for one in back}
            rest = [shoe for shoe in own if shoe.sizes[0][0] not in gone]
            asked += back + self._swap(today, name, rest, bought_a_year.get(name, 0))
        self._leaving = {one.variant_id: one for one in asked if one.agreed}
        return tuple(asked)

    def _returns(self, today: date, name: str, shoes: Sequence[UnsoldShoe]) -> list[Asked]:
        offers = self._offers[name]
        if offers.return_days is None:
            return []
        found = []
        for shoe in shoes:
            came = shoe.came()
            if (
                came is None
                or shoe.quiet_days < QUIET_DAYS
                or (today - came).days < offers.return_days - LAST_DAYS
            ):
                continue
            credits = [return_credit(offers, cents, came, today) for _, _, cents in shoe.sizes]
            if None in credits:
                continue
            found += [
                Asked(name, "return", variant, units, credit, agreed=True)
                for (variant, units, _), credit in zip(shoe.sizes, credits, strict=True)
            ]
        return found

    def _swap(
        self, today: date, name: str, shoes: Sequence[UnsoldShoe], bought: int
    ) -> list[Asked]:
        offers = self._offers[name]
        wanted = [shoe for shoe in shoes if shoe.quiet_days >= 7 * self.owner.swap_after]
        if (name, half_of(today)) in self._asked or sum(s.units for s in wanted) < SWAP_FROM_PAIRS:
            return []
        self._asked.add((name, half_of(today)))
        yes = swap_answer(self._seed, name, self._store_id, offers, today)
        room = bought * offers.swap_most_percent // 100 if yes else 0
        found = []
        for shoe in sorted(wanted, key=lambda shoe: (-shoe.cents, shoe.item)):
            agreed = shoe.cents <= room
            room -= shoe.cents if agreed else 0
            found += [Asked(name, "swap", v, n, cents, agreed) for v, n, cents in shoe.sizes]
        return found

    def left(self, today: date, variant_id: str, units: int) -> bool:
        """These pairs went back this morning. False: they went somewhere else."""
        asked = self._leaving.pop(variant_id, None)
        if asked is None:
            return False
        cents = units * asked.credit_cents
        if asked.kind == "return":
            self._returned[asked.supplier_id] += cents
        else:
            percent = self._offers[asked.supplier_id].swap_percent
            self._swaps[asked.supplier_id].append(_Swap(cents, percent, today))
        return True

    # --- Booking early ---

    def book(self, order_id: str, supplier_id: str, starts: date, cents: int) -> None:
        """An order for the season that begins on this day went out before the brand's deadline."""
        booking = supplier_id, half_of(starts)
        self._booking_of[order_id] = booking
        self._booked[booking] += cents

    def fill_up(
        self, supplier_id: str, starts: date, orders: Sequence[Order], *, standing: Standing
    ) -> tuple[Order, ...]:
        """Tonight's orders with this brand for a season, as the owner sends them in."""
        if not self._books_early or standing != "credit":
            return tuple(orders)
        booked = self._booked[supplier_id, half_of(starts)]
        return reach_the_step(self.owner, self._offers[supplier_id].ladder, booked, orders)

    def _step(self, order_id: str) -> Step | None:
        """What all that was booked with this order has earned so far."""
        booking = self._booking_of.get(order_id)
        if booking is None or not self._books_early:
            return None
        booked = self._booked[booking]
        earned = [s for s in self._offers[booking[0]].ladder if s.from_cents <= booked]
        return earned[-1] if earned else None

    # --- Bills ---

    def bill(
        self,
        reference: str,
        supplier_id: str,
        order_id: str,
        ordered: date,
        cents: int,
        *,
        standing: Standing = "credit",
    ) -> int | None:
        """A bill came. cents is what the goods in the box cost by the order.

        Answers with the days that the shop has to pay it, or None when they are as always.
        """
        step = self._step(order_id) if standing == "credit" else None
        off = 0 if step is None else cents * step.percent_off // 100
        self._bills[reference] = _Bill(supplier_id, ordered, off)
        return None if step is None else step.net_days

    def credit(self, reference: str, payable_cents: int, today: date) -> int:
        """What the brand takes off this bill, once, when the shop is done looking at it."""
        bill = self._bills.get(reference)
        if bill is None or bill.done or payable_cents < 1:
            return 0
        bill.done = True
        name = bill.supplier_id
        left = payable_cents - min(bill.off_cents, payable_cents)
        back = min(self._returned[name], left)
        self._returned[name] -= back
        left -= back
        for swap in self._swaps[name]:
            if swap.since < bill.ordered <= swap.since + timedelta(days=CREDIT_DAYS):
                # So much of the bill is the new order that this much of the credit asks for.
                off = min(swap.cents, left * 100 // swap.percent)
                swap.cents -= off
                left -= off * swap.percent // 100
                back += off
        return min(bill.off_cents, payable_cents) + back


def half_of(day: date) -> str:
    """The half of a year: a season's booking and a brand's answer to a swap are for one."""
    return f"{day.year}-{1 if day.month <= 6 else 2}"


def reach_the_step(
    owner: DealHabits, ladder: Sequence[Step], booked_cents: int, orders: Sequence[Order]
) -> tuple[Order, ...]:
    """Tonight's orders for one booking, with some more pairs if that earns the next discount.

    booked_cents is what the shop booked before tonight. One pack goes on every order in turn, on
    the largest first.
    """
    if not orders:
        return ()
    tonight = sum(order.units * order.terms.unit_cents for order in orders)
    goal = fill_up_to(owner, ladder, booked_cents + tonight) - booked_cents
    units = {order.order_id: order.units for order in orders}
    largest = sorted(orders, key=lambda order: (-order.units, order.order_id))
    while tonight < goal:
        for order in largest:
            if tonight >= goal:
                break
            units[order.order_id] += order.terms.pack
            tonight += order.terms.pack * order.terms.unit_cents
    return tuple(replace(order, units=units[order.order_id]) for order in orders)
