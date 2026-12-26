"""What the owner can look up: the stock record and the sales so far.

The evening review asks about every variant every day. So the sales are kept as running counts
per variant and day, and no question goes through all the sales again.
"""

from collections.abc import Mapping
from datetime import date, datetime

from jambo_ml.simulate.observations.observed import ObservedSale


class OwnerView:
    """The read-only side, handed to the back office. It fits the Visible interface.

    It is built from the stock record and the observed sales. It holds nothing that leads to
    the shelf, the requests or any other hidden row, so it cannot give those away by mistake.
    """

    def __init__(
        self,
        record: Mapping[str, int],
        units: Mapping[str, Mapping[int, int]],
        last_day: Mapping[str, date],
        by_day: Mapping[date, list[ObservedSale]],
    ) -> None:
        self._record = record
        self._units = units
        self._last_day = last_day
        self._by_day = by_day

    def recorded_units(self, variant_id: str) -> int:
        return self._record[self._known(variant_id)]

    def units_sold(self, variant_id: str, first_day: date, last_day: date) -> int:
        """Units sold on these days, both ends included."""
        sold = self._units.get(self._known(variant_id))
        if not sold:
            return 0
        days = range(first_day.toordinal(), last_day.toordinal() + 1)
        return sum(sold.get(day, 0) for day in days)

    def last_sale_day(self, variant_id: str) -> date | None:
        return self._last_day.get(self._known(variant_id))

    def sales_on(self, day: date) -> tuple[ObservedSale, ...]:
        return tuple(self._by_day.get(day, ()))

    def _known(self, variant_id: str) -> str:
        if variant_id not in self._record:
            raise KeyError(f"The store does not carry {variant_id}")
        return variant_id


class OwnerRecords:
    """The runtime's side: it adds the sales as they happen, and says what time it is.

    A sale is shown once it is available, under the same rule a forecast has: a row that
    becomes available exactly now is not known yet.
    """

    def __init__(self, record: Mapping[str, int]) -> None:
        self._waiting: list[ObservedSale] = []
        self._units: dict[str, dict[int, int]] = {}  # by variant, then by the day's number
        self._last_day: dict[str, date] = {}
        self._by_day: dict[date, list[ObservedSale]] = {}
        self._view = OwnerView(record, self._units, self._last_day, self._by_day)

    def add(self, sale: ObservedSale) -> None:
        self._waiting.append(sale)

    def view_at(self, now: datetime) -> OwnerView:
        """What the owner can see at this instant."""
        waiting, self._waiting = self._waiting, []
        for sale in waiting:
            if sale.available_at >= now:
                self._waiting.append(sale)
                continue
            variant_id, number = sale.variant_id, sale.day.toordinal()
            sold = self._units.setdefault(variant_id, {})
            sold[number] = sold.get(number, 0) + sale.units
            self._last_day[variant_id] = max(sale.day, self._last_day.get(variant_id, sale.day))
            self._by_day.setdefault(sale.day, []).append(sale)
        return self._view
