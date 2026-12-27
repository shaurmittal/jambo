"""Match a supplier's bill against one purchase line and one physical receipt."""

from dataclasses import dataclass

from .supply import Fulfillment, Order


@dataclass(frozen=True, slots=True)
class BillLine:
    supplier_id: str
    reference: str
    receipt_id: str
    units: int
    unit_cents: int

    def __post_init__(self) -> None:
        if any(
            not isinstance(x, str) or not x.strip()
            for x in (self.supplier_id, self.reference, self.receipt_id)
        ) or any(type(n) is not int or n < 1 for n in (self.units, self.unit_cents)):
            raise ValueError("invalid supplier bill line")


@dataclass(frozen=True, slots=True)
class InvoiceMatch:
    bill: BillLine
    received: int
    agreed_unit_cents: int

    @property
    def expected_cents(self) -> int:
        return self.received * self.agreed_unit_cents

    @property
    def billed_cents(self) -> int:
        return self.bill.units * self.bill.unit_cents

    @property
    def difference_cents(self) -> int:
        return self.billed_cents - self.expected_cents

    @property
    def quantity_difference(self) -> int:
        return self.bill.units - self.received

    @property
    def price_difference_cents(self) -> int:
        return self.bill.unit_cents - self.agreed_unit_cents

    @property
    def needs_review(self) -> bool:
        # A unit error can offset a price error exactly.
        return bool(self.quantity_difference or self.price_difference_cents)


def match_invoice(
    order: Order, supplier_id: str, event: Fulfillment, bill: BillLine
) -> InvoiceMatch:
    if (
        bill.supplier_id != supplier_id
        or bill.receipt_id != event.event_id
        or event.event_id not in (order.order_id + "/partial", order.order_id + "/final")
        or type(event.received) is not int
        or not 0 < event.received <= order.units
    ):
        raise ValueError("bill does not match order and receipt")
    return InvoiceMatch(bill, event.received, order.terms.unit_cents)
