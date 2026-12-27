"""Flag receipt and bill disagreements using only records available by the cutoff."""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import datetime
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
    flags = []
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
        if invoice is None or invoice.cents == line.unit_cost_cents * r.received_units:
            continue
        flags.append(
            ReceiptFlag(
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
        )
    return tuple(sorted(flags, key=lambda f: (f.available_at, f.run_id, f.store_id, f.delivery_id)))
