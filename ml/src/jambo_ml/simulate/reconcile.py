"""Does the stock add up?

Units do not appear or vanish. So for every variant, on every day, the closing stock has to
follow from the closing stock before it and what happened in between:

    shelf  = shelf before  + units that came   + units put back - units sold - units lost
             - units cleared out      + units in the box of another size
    record = record before + units typed in    + units put back - sales entered
             + changes made to the record

"Units that came" are the units on the receipt, corrected by the hidden row of a delivery that
was typed in wrong. "Units put back" are returns that could be sold again. A return that could
not was written off on the spot, so it moves nothing. "Units sold" goes by when a sale was made
and "sales entered" by when it reached the records, which can be a day or more later.

Both of them, and the units put back, are of the variant on the row. When the till was told
another size or colour than the one that was sold, the record really did move for that one, so
the second line has no more to say. The shelf did not. There the hidden row of that sale, and
only that, puts the unit on the variant that was bought.

A pair that was put back into the box of another size is a term of the first line only: one unit
less of the one and one more of the other. Nobody wrote that down, so only its hidden row says it.

A box that was booked in at the door is on its receipt from then on, and on the shelf once somebody
has unpacked it. In between its hidden row takes the units off the first line. A box that is only
booked in when it is unpacked moves both at that moment, like any delivery.

The two lines start apart, each from its own opening table. So a store whose record was wrong
before the first day adds up like any other. That it was meant to start wrong, and by how much, is
not for this check.

The shelf and the record are checked apart. Counting the shelf corrects the record and never
creates a unit, so a count is a term of the second line only. A loss is one of the first line
only: nobody wrote it down. Leftovers that are cleared out are a term of the first line, and in
the second they are one of the changes made to the record, which sets it to 0.

The check uses nothing but the rows a run wrote. It is a second opinion on the simulator: it
works the stock out again from the events, without looking at how the run did it.
"""

from bisect import bisect_left
from collections import Counter
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, fields
from datetime import date, datetime
from typing import Literal, Protocol

from jambo_ml.simulate.observations.hidden import HiddenLog
from jambo_ml.simulate.observations.observed import ObservedLog

type LedgerName = Literal["physical", "recorded", "orders"]


@dataclass(frozen=True)
class Mismatch:
    """One thing that does not add up. ledger says where: the shelf, the record or the orders."""

    store_id: str
    variant_id: str
    day: date
    ledger: LedgerName
    problem: str
    expected: int
    found: int | None  # None: the row that should say it is not there


class _Movement(Protocol):
    @property
    def at(self) -> datetime: ...
    @property
    def variant_id(self) -> str: ...


@dataclass(frozen=True)
class _Entry:
    """A movement that has no row of its own, such as a sale reaching the records."""

    at: datetime
    variant_id: str


# The net change of each variant between two closes: by variant, then by the number of the close.
type _Changes = dict[str, Counter[int]]


def reconcile(
    observed: ObservedLog,
    hidden: HiddenLog,
    *,
    opening_units: Mapping[str, int] | None = None,
) -> tuple[Mismatch, ...]:
    """Everything that does not add up in one store's rows. Empty when it all does.

    A store with a catalog wrote its opening stock down. For a store written by hand, give the
    units it opened with in opening_units.

    After a mismatch the check goes on from the units that were found, so one mistake is
    reported once and not again on every day after it.
    """
    store_id = _only_store(observed, hidden)
    shelf_before, record_before = _opening(observed, hidden, opening_units)
    launch = {row.variant_id: row.launch_day for row in observed.catalog}

    shelf_found = {(b.day, b.variant_id): b.physical_units for b in hidden.balances}
    record_found = {(s.day, s.variant_id): s.recorded_units for s in observed.snapshots}
    closes = {row.day: row.at for row in (*hidden.balances, *observed.snapshots)}
    days = sorted(closes)
    instants = [closes[day] for day in days]

    # The terms of the two lines at the top of this file. A new kind of movement is one more
    # line here.
    typed_in = [(row, row.received_units) for row in observed.receipts]
    not_typed_in = [(row, row.true_units - row.typed_units) for row in hidden.receipt_errors]
    put_back = [(row, 1) for row in observed.returns if row.restocked]
    lost = [(row, -row.units) for row in hidden.losses]
    cleared = [(row, -row.units) for row in hidden.clearances]
    sold = [(row, -row.units) for row in observed.sales]
    entered = [(_Entry(row.available_at, row.variant_id), -row.units) for row in observed.sales]
    corrected = [(row, row.delta_units) for row in observed.adjustments]
    mixed_up = [
        (_Entry(row.at, variant_id), units)
        for row in hidden.wrong_boxes
        for variant_id, units in ((row.pair, -1), (row.box, 1))
    ]
    # What was booked in at the door was in the building, and only later on the shelf.
    waited = [
        (_Entry(at, row.variant_id), units)
        for row in hidden.waiting_boxes
        if row.booked_at_the_door
        for at, units in ((row.at, -row.units), (row.on_shelf_at, row.units))
        if at is not None
    ]
    really_bought = _really_bought(observed, hidden)
    shelf_changes = _by_close(
        instants,
        typed_in,
        not_typed_in,
        put_back,
        sold,
        really_bought,
        mixed_up,
        lost,
        cleared,
        waited,
    )
    record_changes = _by_close(instants, typed_in, put_back, entered, corrected)

    problems = [
        *_check_ledger(
            store_id, "physical", days, launch, shelf_before, shelf_changes, shelf_found
        ),
        *_check_ledger(
            store_id, "recorded", days, launch, record_before, record_changes, record_found
        ),
        *(
            Mismatch(store_id, variant_id, day, "physical", "below zero", 0, units)
            for (day, variant_id), units in shelf_found.items()
            if units < 0
        ),
        *_check_wrong_rings(store_id, days, instants, observed, hidden),
        *_check_orders(store_id, observed, hidden),
    ]
    return tuple(sorted(problems, key=lambda p: (p.day, p.variant_id, p.ledger, p.problem)))


def _only_store(observed: ObservedLog, hidden: HiddenLog) -> str:
    stores = {
        row.store_id
        for log in (observed, hidden)
        for t in fields(log)
        for row in getattr(log, t.name)
    }
    if len(stores) != 1:
        raise ValueError(
            f"The check takes one store at a time, not {sorted(stores)}. Split a run with for_store"
        )
    return stores.pop()


def _opening(
    observed: ObservedLog, hidden: HiddenLog, given: Mapping[str, int] | None
) -> tuple[Mapping[str, int], Mapping[str, int]]:
    """The units on the shelf and on the record before the first event."""
    shelf = {row.variant_id: row.physical_units for row in hidden.opening_balances}
    record = {row.variant_id: row.recorded_units for row in observed.opening_stock}
    if given is None:
        if not shelf or not record:
            raise ValueError("This store wrote down no opening stock. Give its opening_units")
        return shelf, record
    if shelf or record:
        raise ValueError("This store wrote down its own opening stock. Leave out opening_units")
    return given, given


def _really_bought(observed: ObservedLog, hidden: HiddenLog) -> list[tuple[_Entry, int]]:
    """What the shelf did when a sale was rung up as something else, on top of what its rows say.

    The unit comes off what was bought and not off what was rung up. If it is put back, the other
    way round. A hidden row of no sale explains nothing: see _check_wrong_rings.
    """
    if not hidden.wrong_rings:
        return []
    moves = [(row.event_id, row.at, -row.units) for row in observed.sales]
    moves += [(row.sale_id, row.at, 1) for row in observed.returns if row.restocked]
    of_sale: dict[str, list[tuple[datetime, int]]] = {}
    for sale_id, at, units in moves:
        of_sale.setdefault(sale_id, []).append((at, units))
    return [
        (_Entry(at, variant_id), change)
        for ring in hidden.wrong_rings
        for at, units in of_sale.get(ring.observed_event_id, ())
        for variant_id, change in ((ring.bought, units), (ring.rung_up, -units))
    ]


def _check_wrong_rings(
    store_id: str,
    days: Sequence[date],
    instants: Sequence[datetime],
    observed: ObservedLog,
    hidden: HiddenLog,
) -> Iterable[Mismatch]:
    """Every hidden row of a sale that was rung up wrong is of a sale that is there."""
    if not hidden.wrong_rings:
        return
    sales = {row.event_id for row in observed.sales}
    for ring in hidden.wrong_rings:
        if ring.observed_event_id not in sales:
            yield Mismatch(
                store_id,
                ring.rung_up,
                days[min(bisect_left(instants, ring.at), len(days) - 1)],
                "physical",
                f"no sale {ring.observed_event_id} was rung up wrong",
                1,
                0,
            )


def _by_close(instants: Sequence[datetime], *terms: Iterable[tuple[_Movement, int]]) -> _Changes:
    """Add up the units of each variant between one close and the next.

    This goes by the instant and not by the date. A change made at 11 at night has today's
    date, but the first closing stock that can show it is tomorrow's. What happened after the
    last close is left out: no closing stock shows it.
    """
    changes: _Changes = {}
    for term in terms:
        for row, units in term:
            changes.setdefault(row.variant_id, Counter())[bisect_left(instants, row.at)] += units
    return changes


def _check_ledger(
    store_id: str,
    ledger: LedgerName,
    days: Sequence[date],
    launch: Mapping[str, date],
    before: Mapping[str, int],
    changes: _Changes,
    found: Mapping[tuple[date, str], int],
) -> Iterable[Mismatch]:
    """Follow every variant from its opening units through every close.

    A variant has no closing rows before its launch day, but a delivery can come in earlier.
    Those units are carried along until the first closing row, which has to include them.
    """
    for variant_id in sorted(before.keys() | changes.keys() | {v for _, v in found}):
        expected = before.get(variant_id, 0)
        change = changes.get(variant_id, Counter())
        # Without a catalog nothing says when a variant launched. Then its first row does.
        launched = False
        for number, day in enumerate(days):
            expected += change[number]
            units = found.get((day, variant_id))
            launched = launched or units is not None or launch.get(variant_id, date.max) <= day
            if units is None:
                if launched:
                    yield Mismatch(
                        store_id, variant_id, day, ledger, "no closing row", expected, None
                    )
                continue
            if units != expected:
                yield Mismatch(
                    store_id, variant_id, day, ledger, "does not add up", expected, units
                )
            expected = units


def _check_orders(store_id: str, observed: ObservedLog, hidden: HiddenLog) -> Iterable[Mismatch]:
    """Each delivery counts once, and an order never brings more than was ordered.

    This goes by what really came. A supplier who sent the 6 units that were ordered did
    nothing wrong when someone typed in 7.
    """
    not_typed_in = {
        row.observed_event_id: row.true_units - row.typed_units for row in hidden.receipt_errors
    }
    ordered = {order.order_id: order.units for order in observed.purchase_orders}
    times: Counter[str] = Counter()
    settled: Counter[str] = Counter()  # units received or cancelled so far, by order
    for row in sorted(observed.receipts, key=lambda row: row.at):
        times[row.delivery_id] += 1
        if times[row.delivery_id] > 1:
            yield Mismatch(
                store_id,
                row.variant_id,
                row.day,
                "orders",
                f"delivery {row.delivery_id} applied twice",
                1,
                times[row.delivery_id],
            )
        came = row.received_units + not_typed_in.get(row.event_id, 0)
        settled[row.order_id] += came + row.cancelled_units
        limit = ordered.get(row.order_id, 0)
        if settled[row.order_id] > limit:
            yield Mismatch(
                store_id,
                row.variant_id,
                row.day,
                "orders",
                f"more of {row.order_id} came than was ordered",
                limit,
                settled[row.order_id],
            )
