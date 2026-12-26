"""The observed layer: what the store's own systems would show.

This is all a forecast is allowed to read. Every row says when it happened (at) and when the
store's systems first showed it (available_at). The two are equal for now. They will differ
once sales can reach the records late.

event_id and sequence count observed rows only. Numbering them together with the hidden
events would leave gaps, and a gap would show that a shopper left with nothing.
"""

from dataclasses import dataclass
from datetime import date, datetime


@dataclass(frozen=True)
class ObservedSale:
    """One line on the till: what was sold, never what was first asked for."""

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # UTC
    available_at: datetime  # UTC
    day: date  # on the store's own calendar
    variant_id: str
    units: int
    paid_cents: int
    currency: str


@dataclass(frozen=True)
class StockSnapshot:
    """What the stock system said at closing time. It can differ from the shelf."""

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    available_at: datetime
    day: date
    variant_id: str
    recorded_units: int


@dataclass(frozen=True)
class ObservedAdjustment:
    """A change someone made to the recorded units. The true reason is in the hidden layer."""

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    available_at: datetime
    day: date
    variant_id: str
    delta_units: int


@dataclass(frozen=True)
class CatalogRow:
    """One product the store carries. Written once, when the store first opens in the run.

    Planned launches are listed from the start: a store knows what it has on order for the
    coming weeks. launch_day says when each one can first be sold.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    available_at: datetime
    variant_id: str
    style_id: str
    color: str
    size: str
    size_index: int
    supplier_id: str
    launch_day: date
    cost_cents: int
    list_price_cents: int


@dataclass(frozen=True)
class ObservedLog:
    """Every observed row of a run. Rows are only ever added: a correction is a new row."""

    sales: tuple[ObservedSale, ...] = ()
    snapshots: tuple[StockSnapshot, ...] = ()
    adjustments: tuple[ObservedAdjustment, ...] = ()
    catalog: tuple[CatalogRow, ...] = ()

    def for_store(self, store_id: str) -> "ObservedLog":
        return ObservedLog(
            sales=tuple(row for row in self.sales if row.store_id == store_id),
            snapshots=tuple(row for row in self.snapshots if row.store_id == store_id),
            adjustments=tuple(row for row in self.adjustments if row.store_id == store_id),
            catalog=tuple(row for row in self.catalog if row.store_id == store_id),
        )

    def visible_before(self, cutoff: datetime) -> "ObservedLog":
        """The rows the store's systems showed before the cutoff.

        A row that became available exactly at the cutoff is left out: a forecast made at
        10:00 does not know what was recorded at 10:00.
        """
        return ObservedLog(
            sales=tuple(row for row in self.sales if row.available_at < cutoff),
            snapshots=tuple(row for row in self.snapshots if row.available_at < cutoff),
            adjustments=tuple(row for row in self.adjustments if row.available_at < cutoff),
            catalog=tuple(row for row in self.catalog if row.available_at < cutoff),
        )
