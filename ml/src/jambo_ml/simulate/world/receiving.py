"""Flag receipt and bill disagreements using only records available by the cutoff."""

from collections.abc import Iterable, Iterator
from dataclasses import dataclass
from datetime import date, datetime
from typing import Protocol


class _Record(Protocol):
    @property
    def run_id(self) -> str: ...
    @property
    def store_id(self) -> str: ...
    @property
    def available_at(self) -> datetime: ...


class _Order(_Record, Protocol):
    @property
    def order_id(self) -> str: ...
    @property
    def variant_id(self) -> str: ...
    @property
    def supplier_id(self) -> str: ...
    @property
    def unit_cost_cents(self) -> int: ...


class _Receipt(_Record, Protocol):
    @property
    def order_id(self) -> str: ...
    @property
    def delivery_id(self) -> str: ...
    @property
    def variant_id(self) -> str: ...
    @property
    def received_units(self) -> int: ...


class _Posting(_Record, Protocol):
    @property
    def kind(self) -> str: ...
    @property
    def reference(self) -> str: ...
    @property
    def cents(self) -> int: ...


@dataclass(frozen=True, slots=True)
class ReceiptFlag:
    run_id: str
    store_id: str
    variant_id: str
    order_id: str
    delivery_id: str
    reference: str
    available_at: datetime
    recorded_units: int
    unit_cost_cents: int
    billed_cents: int

    @property
    def difference_cents(self) -> int:
        """Bill minus recorded receipt at the agreed unit cost. No assumption about blame."""
        return self.billed_cents - self.recorded_units * self.unit_cost_cents


def review_receipts(
    orders: Iterable[_Order],
    receipts: Iterable[_Receipt],
    postings: Iterable[_Posting],
    *,
    as_of: datetime,
) -> tuple[ReceiptFlag, ...]:
    """Match per delivery. Missing evidence stays pending. Never auto-adjust or pay."""
    matches = _match_receipts(orders, receipts, postings, as_of=as_of)
    flags = (m for m in matches if m.difference_cents)
    return tuple(sorted(flags, key=lambda f: (f.available_at, f.run_id, f.store_id, f.delivery_id)))


def _match_receipts(
    orders: Iterable[_Order],
    receipts: Iterable[_Receipt],
    postings: Iterable[_Posting],
    *,
    as_of: datetime,
) -> Iterator[ReceiptFlag]:
    if as_of.utcoffset() is None:
        raise ValueError("cutoff must include a timezone")
    agreed = {}
    for order in orders:
        if order.available_at > as_of:
            continue
        key = order.run_id, order.store_id, order.order_id
        if key in agreed or type(order.unit_cost_cents) is not int or order.unit_cost_cents <= 0:
            raise ValueError("duplicate order or invalid unit cost")
        agreed[key] = order
    billed = {}
    for p in postings:
        if p.available_at > as_of or p.kind != "invoice":
            continue
        key = p.run_id, p.store_id, p.reference
        if key in billed or type(p.cents) is not int or p.cents <= 0:
            raise ValueError("duplicate invoice or invalid bill")
        billed[key] = p
    seen = set()
    for r in receipts:
        if r.available_at > as_of:
            continue
        key = r.run_id, r.store_id, r.delivery_id
        if key in seen or type(r.received_units) is not int or r.received_units < 0:
            raise ValueError("duplicate delivery or invalid quantity")
        seen.add(key)
        line = agreed.get((r.run_id, r.store_id, r.order_id))
        if line is None:
            continue
        if line.variant_id != r.variant_id:
            raise ValueError("receipt variant differs from order")
        ref = f"{line.supplier_id}/receipt/{r.delivery_id}"
        invoice = billed.get((r.run_id, r.store_id, ref))
        if invoice is None:
            continue
        yield ReceiptFlag(
            r.run_id,
            r.store_id,
            r.variant_id,
            r.order_id,
            r.delivery_id,
            ref,
            max(line.available_at, r.available_at, invoice.available_at),
            r.received_units,
            line.unit_cost_cents,
            invoice.cents,
        )


class _BookLine(_Posting, Protocol):
    @property
    def due_day(self) -> date | None: ...

    @property
    def event_id(self) -> str: ...


@dataclass(frozen=True, slots=True)
class OpenBill:
    run_id: str
    store_id: str
    reference: str
    due_day: date
    billed_cents: int
    paid_cents: int
    credited_cents: int
    receipt_cents: int | None

    @property
    def balance_cents(self) -> int:
        return self.billed_cents - self.paid_cents - self.credited_cents

    @property
    def difference_cents(self) -> int | None:
        """Net bill less receipt value. Payments reduce debt, never the price."""
        if self.receipt_cents is None:
            return None
        return self.billed_cents - self.credited_cents - self.receipt_cents

    def days_late(self, local_day: date) -> int:
        return max(0, (local_day - self.due_day).days)


def open_bills(
    orders: Iterable[_Order],
    receipts: Iterable[_Receipt],
    postings: Iterable[_BookLine],
    *,
    as_of: datetime,
) -> tuple[OpenBill, ...]:
    """Rebuild visible supplier balances from a complete ledger through the cutoff.

    A discrepancy may reflect a receiving error. Never infer the cause of a
    late payment, lower the amount owed, or anticipate an unposted credit.
    """
    if as_of.tzinfo is None or as_of.utcoffset() is None:
        raise ValueError("cutoff must include a timezone")
    invoices = {}
    offsets: dict[tuple[str, str, str], int] = {}
    payments: dict[tuple[str, str, str], int] = {}
    seen = set()
    for line in postings:
        if line.available_at > as_of or line.kind not in ("invoice", "credit", "payment"):
            continue
        event = line.run_id, line.store_id, line.event_id
        if event in seen or type(line.cents) is not int or line.cents <= 0:
            raise ValueError("duplicate posting or invalid amount")
        seen.add(event)
        key = line.run_id, line.store_id, line.reference
        if line.kind == "invoice":
            if key in invoices or line.due_day is None:
                raise ValueError("duplicate invoice or missing due date")
            invoices[key] = line
        else:
            totals = offsets if line.kind == "credit" else payments
            totals[key] = totals.get(key, 0) + line.cents
    if (offsets.keys() | payments.keys()) - invoices.keys():
        raise ValueError("payment or credit without a visible invoice")
    outstanding = (
        bill
        for key, bill in invoices.items()
        if bill.cents > offsets.get(key, 0) + payments.get(key, 0)
    )
    matches = _match_receipts(orders, receipts, outstanding, as_of=as_of)
    values = {
        (m.run_id, m.store_id, m.reference): m.recorded_units * m.unit_cost_cents for m in matches
    }
    result = []
    for key, bill in invoices.items():
        assert bill.due_day is not None
        row = OpenBill(
            *key,
            bill.due_day,
            bill.cents,
            payments.get(key, 0),
            offsets.get(key, 0),
            values.get(key),
        )
        if row.balance_cents < 0:
            raise ValueError("credits and payments exceed invoice")
        if row.balance_cents:
            result.append(row)
    return tuple(sorted(result, key=lambda b: (b.run_id, b.store_id, b.due_day, b.reference)))
