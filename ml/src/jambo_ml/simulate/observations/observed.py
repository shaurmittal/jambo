"""The observed layer: what the store's own systems would show.

This is all a forecast is allowed to read. Every row says when it happened (at) and when the
store's systems first showed it (available_at). The two are equal, except for a sale that was
keyed in late.

event_id and sequence count observed rows only. Numbering them together with the hidden
events would leave gaps, and a gap would show that a shopper left with nothing. For the same
reason a late sale gets its number at the moment it is keyed in, its available_at, and not when
it was made. So the numbers follow available_at: whatever the cutoff, the rows before it are
numbered 1, 2, 3 and so on with none left out, and no gap tells how many sales still wait. The
sales are in the order they reached the records, which is not always the order they were made in.

The two tables about the store itself, stores and store_days, are not entries in its records.
They have names and numbers of their own, and take none of the others.
"""

from collections.abc import Callable
from dataclasses import dataclass, field, fields
from datetime import date, datetime
from typing import Final, Protocol

# A table marked with this has a file only in a run that has a row for it. A table that came with a
# setting is marked, so that a run without the setting keeps the files and the fingerprint it had.
# The hidden layer goes by the same mark.
ONLY_WITH_ROWS: Final = {"only_with_rows": True}


@dataclass(frozen=True)
class ObservedSale:
    """One line on the till: what was sold, never what was first asked for.

    Two lines of a store with the same at are on one receipt (baskets, in WorldOptions).

    A sale keyed in late has the time it was made in at and the day it was made in day. Only
    available_at is later. Nothing in the row says why.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # UTC
    available_at: datetime  # UTC
    day: date  # on the store's own calendar
    variant_id: str
    units: int
    paid_cents: int  # what the shopper paid, with any discount already taken off
    currency: str
    # The published discount on that day, in hundredths of a percent (2500 is 25% off).
    discount_bps: int = 0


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
    """One product the store carries. Written once, when the store first knows of it.

    For most that is the first opening of the run, planned launches included: a store knows what
    is planned for the coming weeks. One the store hears of later, in a new collection, gets its
    row at the opening of that day, or at the next opening when the store is closed on it.
    launch_day says when each one can first be sold.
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
class OpeningStock:
    """What the stock system said for one variant when the store first opened in the run.

    It is one line of the same first stock list as the variant's CatalogRow, so the two share
    an event_id and a sequence. Only a store with a catalog has these rows, and only for the
    variants it knew of at that opening. One it hears of later was not there, and starts at 0.
    """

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
class ObservedOrder:
    """One line the owner ordered from a supplier, on the evening it was ordered."""

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    available_at: datetime
    day: date
    order_id: str
    variant_id: str
    supplier_id: str
    units: int
    unit_cost_cents: int
    promised_day: date  # the supplier's word, not a fact


@dataclass(frozen=True)
class ObservedReceipt:
    """One delivery, as it was booked in on the morning it came.

    An order that comes in parts has one row for each part. received_units can be 0: the
    supplier only sent word that the rest is cancelled. It is the number someone typed in, so
    now and then it is not what came. Nothing in the row says so.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    available_at: datetime
    day: date
    delivery_id: str
    order_id: str
    variant_id: str
    received_units: int
    cancelled_units: int


@dataclass(frozen=True)
class ObservedAnswer:
    """What a supplier said when it called off an order because it had none left.

    It is the same message as the cancellation, so it shares the event_id and the sequence of that
    row in the receipts. Nothing else in the records tells such an order from any other that was
    cancelled. Only a run with supplier_stock on (WorldOptions) can have these.

    It is usually an email and in no till system, so an export leaves the table out (export.py).
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    available_at: datetime
    day: date
    order_id: str
    variant_id: str
    # The first day on which there is more. None: it is not made any more, in no size. For a size
    # that only did not come because another one in its carton was gone, it is the day of the order.
    more_from_day: date | None


@dataclass(frozen=True)
class AdviceGiven:
    """One suggestion of the adviser, and what the owner did with it that evening.

    This is the adviser's own log and in no till system. What the owner orders without it is in
    purchase_orders. Only a run with an adviser (WorldOptions) has these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    available_at: datetime
    day: date
    variant_id: str
    units: int  # suggested. 0: do not buy
    why: str
    answer: str  # approve, edit, put off or skip
    ordered: int  # the owner's own order after it. A brand or the bank can still stop it


@dataclass(frozen=True)
class ObservedOffer:
    """One size of a shoe that a brand wants to be rid of, as it was offered to this shop.

    The refused ones are here as well: ordered is 0. What was taken is in purchase_orders too. It is
    an email and in no till system, so an export leaves the table out (export.py). Only a run with
    closeouts (WorldOptions) has these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    available_at: datetime
    day: date
    offer_id: str
    supplier_id: str
    variant_id: str
    units_left: int
    unit_cost_cents: int
    until_day: date
    ordered: int


@dataclass(frozen=True)
class BrandDeal:
    """One size of a shoe that the owner asked a brand to take back, and what the brand said.

    The refused ones are here as well. What went back is in adjustments the next morning, and what
    came off a later bill is a credit in postings. It is an email and in no till system, so an
    export leaves the table out (export.py). Only a run with brand_swaps (WorldOptions) has these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    available_at: datetime
    day: date
    supplier_id: str
    kind: str  # swap or return
    variant_id: str
    units: int  # on the record that evening
    credit_cents: int  # for each pair that arrives
    agreed: bool


@dataclass(frozen=True)
class PassedOver:
    """A shoe that a brand showed this shop for a later season and that the owner did not take.

    It is never in the shop. What was taken of the same sheet is in the catalog. It is a paper from
    a rep and in no till system, so an export leaves the table out (export.py). Only a run with
    line_sheets (WorldOptions) has these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # opening time
    available_at: datetime
    day: date
    instead_of: str  # the style that was taken for the same place in the range
    style_id: str
    color: str
    supplier_id: str
    sizes: int  # how many it comes in
    launch_day: date
    cost_cents: int
    list_price_cents: int


@dataclass(frozen=True)
class WriteOff:
    """Units that somebody took off the stock record when they broke, with the reason typed in.

    The change itself is in adjustments, like every other. Only some shops do this, and none does
    it every time (writes_off in WorldOptions). No row says nothing: the pair may have been stolen,
    or broken and not written down.
    """

    run_id: str
    store_id: str
    event_id: str  # counts the write-offs
    sequence: int
    at: datetime
    available_at: datetime
    day: date
    adjustment_id: str  # event_id in adjustments
    variant_id: str
    units: int
    reason: str


@dataclass(frozen=True)
class RequestNote:
    """A line in the shop's notebook: somebody asked for this and did not get it.

    Only some shops keep one (owner_hears in WorldOptions). It has a part of those who asked, a
    smaller part on busy days, and now and then the wrong size. No note says nothing.
    """

    run_id: str
    store_id: str
    event_id: str  # counts the notes. It leads to no shopper and no sale
    sequence: int
    at: datetime
    available_at: datetime
    day: date
    variant_id: str


@dataclass(frozen=True)
class PriceChange:
    """A new price at the till, from the opening of this day until the next change.

    A variant with no row sells at the list price of its first day on sale. The tag of a shoe that
    is sold at less is only here: a discount can be a share of an older full price than the one on
    the brand's list (PriceListChange).
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    available_at: datetime
    day: date
    variant_id: str
    price_cents: int
    discount_bps: int


@dataclass(frozen=True)
class PriceListChange:
    """A line of a brand's new list: what a variant costs from this day on, and its new full price.

    It is not the tag. A shoe that is sold at less can get its new price later, and PriceChange
    says when. Both amounts are always there, also when only one of them is new. Without a row the
    two of the catalog are good. A variant listed on this day or later has the new ones in its
    catalog row and no row here. Only a run with price_rises on (WorldOptions) can have these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    available_at: datetime
    day: date
    variant_id: str
    cost_cents: int
    list_price_cents: int


@dataclass(frozen=True)
class ObservedPosting:
    """One line in the store's books: a sale, invoice, payment, credit or refund."""

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    available_at: datetime
    day: date
    kind: str
    reference: str  # the sale or the invoice it is about
    cents: int
    due_day: date | None  # only an invoice has one


@dataclass(frozen=True)
class CashBalance:
    """The store's money at the end of the day."""

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    available_at: datetime
    day: date
    cash_cents: int
    payable_cents: int  # all unpaid bills together, due or not


@dataclass(frozen=True)
class ObservedReturn:
    """One item a shopper brought back. The shopper got back exactly what they had paid.

    A store knows which of its sales a return belongs to. It does not know who asked for what
    before that sale, so there is no link to a request here.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    available_at: datetime
    day: date
    sale_id: str  # the event_id of the sale
    variant_id: str
    refund_cents: int
    # Whether it went back on the shelf. If not, the store wrote it off on the spot.
    restocked: bool


@dataclass(frozen=True)
class StoreProfile:
    """What the store says about itself. One row, written when it first opens in the run."""

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime
    available_at: datetime
    timezone: str
    currency: str
    open_hour: int  # on the store's own clock, the same every day
    close_hour: int


@dataclass(frozen=True)
class StoreDay:
    """One day of the store's calendar, written at its opening time.

    A store knows its own opening days. On a day it stays shut, the row has the usual hours and
    is_open is False. It does not say why: that is not something the simulator knows either.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int  # the day's place in the run, from 1
    at: datetime
    available_at: datetime
    day: date
    opens_at: datetime  # UTC
    closes_at: datetime  # UTC
    is_open: bool


@dataclass(frozen=True)
class WorkedShift:
    """Some hours that somebody was on the floor, from the shop's own schedule after the close.

    It says who was there, and not who was planned: somebody who was ill has no row. Only a run
    with staff_roster on (WorldOptions) has these.
    """

    run_id: str
    store_id: str
    event_id: str
    sequence: int
    at: datetime  # closing time
    available_at: datetime
    day: date
    person_id: str  # "owner" for the owner. The others have a number and no name
    starts_at: datetime  # UTC
    ends_at: datetime  # UTC


class _Row(Protocol):
    """What every observed row has, whichever table it is in."""

    @property
    def store_id(self) -> str: ...
    @property
    def available_at(self) -> datetime: ...


@dataclass(frozen=True)
class ObservedLog:
    """Every observed row of a run. Rows are only ever added: a correction is a new row."""

    sales: tuple[ObservedSale, ...] = ()
    snapshots: tuple[StockSnapshot, ...] = ()
    adjustments: tuple[ObservedAdjustment, ...] = ()
    catalog: tuple[CatalogRow, ...] = ()
    opening_stock: tuple[OpeningStock, ...] = ()
    purchase_orders: tuple[ObservedOrder, ...] = ()
    receipts: tuple[ObservedReceipt, ...] = ()
    price_changes: tuple[PriceChange, ...] = ()
    postings: tuple[ObservedPosting, ...] = ()
    cash: tuple[CashBalance, ...] = ()
    returns: tuple[ObservedReturn, ...] = ()
    stores: tuple[StoreProfile, ...] = ()
    store_days: tuple[StoreDay, ...] = ()
    supplier_answers: tuple[ObservedAnswer, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    price_list_changes: tuple[PriceListChange, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    write_offs: tuple[WriteOff, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    request_notes: tuple[RequestNote, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    advice_given: tuple[AdviceGiven, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    shifts: tuple[WorkedShift, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    supplier_offers: tuple[ObservedOffer, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    brand_deals: tuple[BrandDeal, ...] = field(default=(), metadata=ONLY_WITH_ROWS)
    passed_over: tuple[PassedOver, ...] = field(default=(), metadata=ONLY_WITH_ROWS)

    def for_store(self, store_id: str) -> "ObservedLog":
        return self._where(lambda row: row.store_id == store_id)

    def visible_before(self, cutoff: datetime) -> "ObservedLog":
        """The rows the store's systems showed before the cutoff.

        A row that became available exactly at the cutoff is left out: a forecast made at
        10:00 does not know what was recorded at 10:00.
        """
        return self._where(lambda row: row.available_at < cutoff)

    def _where(self, keep: Callable[[_Row], bool]) -> "ObservedLog":
        """The same log with only some rows. It goes over every table, so none is forgotten."""
        return ObservedLog(
            **{
                table.name: tuple(row for row in getattr(self, table.name) if keep(row))
                for table in fields(self)
            }
        )
