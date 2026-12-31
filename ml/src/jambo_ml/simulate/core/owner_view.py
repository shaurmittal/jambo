"""What the owner can look up: the stock record, and the sales and returns so far.

The evening review asks about every variant every day. So the sales are kept as running counts
per variant and day, and no question goes through all the sales again.

A sale that was keyed in late counts from that moment on, for the day it was made.
"""

from bisect import bisect_left
from collections.abc import Mapping, Sequence
from datetime import date, datetime

from jambo_ml.simulate.core.interfaces import Cleared
from jambo_ml.simulate.observations.observed import (
    ObservedAnswer,
    ObservedReceipt,
    ObservedReturn,
    ObservedSale,
)

# What reaches the records row by row, each at the moment it becomes available.
type Entry = ObservedSale | ObservedReturn | ObservedReceipt | ObservedAnswer


class OwnerView:
    """The read-only side, handed to the back office. It fits the Visible interface.

    It is built from the stock record and the observed sales and returns. It holds nothing that
    leads to the shelf, the requests or any other hidden row, so it cannot give those away by
    mistake. Of what is on the shelf it knows two things, because somebody of the shop stood there:
    what the owner cleared out, and which variants were gone when somebody asked for them.
    """

    def __init__(
        self,
        record: Mapping[str, int],
        units: Mapping[str, Mapping[int, int]],
        last_day: Mapping[str, date],
        by_day: Mapping[date, list[ObservedSale]],
        returned: Mapping[date, list[ObservedReturn]],
        entered: Sequence[ObservedSale],
        booked_in: Mapping[date, list[ObservedReceipt]],
        cleared: Mapping[date, list[Cleared]],
        answered: Mapping[date, list[ObservedAnswer]],
        found_empty: Mapping[date, set[str]],
        heard: Mapping[bool, Mapping[str, Mapping[int, int]]],
        wanted: Mapping[str, Mapping[int, int]] | None,
    ) -> None:
        self._record = record
        self._units = units
        self._last_day = last_day
        self._by_day = by_day
        self._returned = returned
        self._entered = entered  # in the order they reached the records
        self._booked_in = booked_in
        self._cleared = cleared
        self._answered = answered
        self._found_empty = found_empty
        self._heard = heard  # by whether it was written, by variant, then by the day's number
        self._wanted = wanted  # None: nobody knows, as in every shop

    def recorded_units(self, variant_id: str) -> int:
        return self._record[self._known(variant_id)]

    def units_sold(self, variant_id: str, first_day: date, last_day: date) -> int:
        """Units sold on these days, both ends included. Returns are not taken off.

        This number is the pace of demand, and the owner's reorder rule sets it against the
        stock record (decide in world/merchant.py):

            to order = sales pace x days to cover - recorded units - units on order

        An item that goes back on the shelf is in the recorded units again. Taking it off the
        sales too would count it twice. An item that comes back does not show that fewer
        people want it either. And a count without returns can never fall below zero, which
        the rule refuses: an item sold a month ago can come back in a week with no sales.
        """
        sold = self._units.get(self._known(variant_id))
        if not sold:
            return 0
        days = range(first_day.toordinal(), last_day.toordinal() + 1)
        return sum(sold.get(day, 0) for day in days)

    def last_sale_day(self, variant_id: str) -> date | None:
        return self._last_day.get(self._known(variant_id))

    def sales_on(self, day: date) -> tuple[ObservedSale, ...]:
        return tuple(self._by_day.get(day, ()))

    def sales_entered_since(self, moment: datetime) -> tuple[ObservedSale, ...]:
        first = bisect_left(self._entered, moment, key=lambda sale: sale.available_at)
        return tuple(self._entered[first:])

    def returns_on(self, day: date) -> tuple[ObservedReturn, ...]:
        return tuple(self._returned.get(day, ()))

    def receipts_on(self, day: date) -> tuple[ObservedReceipt, ...]:
        return tuple(self._booked_in.get(day, ()))

    def answers_on(self, day: date) -> tuple[ObservedAnswer, ...]:
        return tuple(self._answered.get(day, ()))

    def cleared_on(self, day: date) -> tuple[Cleared, ...]:
        return tuple(self._cleared.get(day, ()))

    def found_empty_on(self, day: date) -> frozenset[str]:
        return frozenset(self._found_empty.get(day, ()))

    def heard_units(
        self, variant_id: str, first_day: date, last_day: date, *, written_only: bool = False
    ) -> int:
        name = self._known(variant_id)
        days = range(first_day.toordinal(), last_day.toordinal() + 1)
        ways = (True,) if written_only else (True, False)
        return sum(
            self._heard[written].get(name, {}).get(day, 0) for written in ways for day in days
        )

    def wanted_units(self, variant_id: str, first_day: date, last_day: date) -> int:
        if self._wanted is None:
            raise LookupError("Nobody in a shop knows what everybody came for")
        wanted = self._wanted.get(self._known(variant_id), {})
        days = range(first_day.toordinal(), last_day.toordinal() + 1)
        return sum(wanted.get(day, 0) for day in days)

    def _known(self, variant_id: str) -> str:
        if variant_id not in self._record:
            raise KeyError(f"The store does not carry {variant_id}")
        return variant_id


class OwnerRecords:
    """The runtime's side: it adds sales, returns and receipts, and says what time it is.

    A row is shown once it is available, under the same rule a forecast has: a row that
    becomes available exactly now is not known yet.
    """

    def __init__(self, record: Mapping[str, int], *, knows_every_wish: bool = False) -> None:
        self._waiting: list[Entry] = []
        self._units: dict[str, dict[int, int]] = {}  # by variant, then by the day's number
        self._last_day: dict[str, date] = {}
        self._by_day: dict[date, list[ObservedSale]] = {}
        self._returned: dict[date, list[ObservedReturn]] = {}
        self._entered: list[ObservedSale] = []
        self._booked_in: dict[date, list[ObservedReceipt]] = {}
        self._cleared: dict[date, list[Cleared]] = {}
        self._answered: dict[date, list[ObservedAnswer]] = {}
        self._found_empty: dict[date, set[str]] = {}
        self._heard: dict[bool, dict[str, dict[int, int]]] = {True: {}, False: {}}
        self._wanted: dict[str, dict[int, int]] | None = {} if knows_every_wish else None
        self._view = OwnerView(
            record,
            self._units,
            self._last_day,
            self._by_day,
            self._returned,
            self._entered,
            self._booked_in,
            self._cleared,
            self._answered,
            self._found_empty,
            self._heard,
            self._wanted,
        )

    def add(self, row: Entry) -> None:
        """Add a row at the moment it becomes available, so that _entered stays in that order."""
        self._waiting.append(row)

    def add_cleared(self, day: date, cleared: Cleared) -> None:
        """Add what left the store this morning. The owner was there, so it is known at once."""
        self._cleared.setdefault(day, []).append(cleared)

    def add_found_empty(self, day: date, variant_id: str) -> None:
        """Add what somebody asked for that was gone, though the record had some.

        They asked in the shop, and whoever served them looked at the record and at the shelf. It is
        only the variant and the day: not who asked, how many did or what they did then.
        """
        self._found_empty.setdefault(day, set()).add(variant_id)

    def add_heard(self, day: date, variant_id: str, *, written: bool) -> None:
        """Add that somebody asked for this today and did not get it, as far as the shop kept it.

        written: it is in the shop's book. Otherwise the owner was told, or stood there.
        """
        days = self._heard[written].setdefault(variant_id, {})
        days[day.toordinal()] = days.get(day.toordinal(), 0) + 1

    def add_wanted(self, day: date, variant_id: str) -> None:
        """Add what somebody truly came for. Only a diagnostic run keeps it (knows_every_wish)."""
        if self._wanted is not None:
            days = self._wanted.setdefault(variant_id, {})
            days[day.toordinal()] = days.get(day.toordinal(), 0) + 1

    def view_at(self, now: datetime) -> OwnerView:
        """What the owner can see at this instant."""
        waiting, self._waiting = self._waiting, []
        for row in waiting:
            if row.available_at >= now:
                self._waiting.append(row)
            elif isinstance(row, ObservedReturn):
                self._returned.setdefault(row.day, []).append(row)
            elif isinstance(row, ObservedReceipt):
                self._booked_in.setdefault(row.day, []).append(row)
            elif isinstance(row, ObservedAnswer):
                self._answered.setdefault(row.day, []).append(row)
            else:
                self._show_sale(row)
        return self._view

    def _show_sale(self, sale: ObservedSale) -> None:
        variant_id, number = sale.variant_id, sale.day.toordinal()
        sold = self._units.setdefault(variant_id, {})
        sold[number] = sold.get(number, 0) + sale.units
        self._last_day[variant_id] = max(sale.day, self._last_day.get(variant_id, sale.day))
        self._by_day.setdefault(sale.day, []).append(sale)
        self._entered.append(sale)
