"""Store-level reservations and receipt invoices for the synthetic runtime."""

from collections import Counter
from dataclasses import dataclass
from datetime import date, timedelta

from .billing import BillLine, InvoiceMatch, match_invoice
from .cartons import CartonQuote
from .finance import Ledger, Posting
from .supply import Fulfillment, Order


@dataclass(frozen=True, slots=True)
class _OpenLine:
    order: Order
    supplier_id: str
    net_days: int
    remaining: int


class PurchaseLedger(Ledger):
    """A Ledger that also tracks accepted orders. Only the runtime moves stock."""

    def __init__(self, store_id: str, currency: str, opening_cents: int = 0) -> None:
        super().__init__(store_id, currency, opening_cents)
        self._lines: dict[str, _OpenLine] = {}
        self._accepted: set[str] = set()
        self._processed: set[str] = set()
        self._outstanding: Counter[str] = Counter()
        self._reserved = 0
        self._bill_ids: set[tuple[str, str]] = set()
        self._matches: dict[str, InvoiceMatch] = {}
        self._held: dict[str, int] = {}

    def invoice_match(self, reference: str) -> InvoiceMatch:
        """Original three-way match for a receipt with an explicit supplier bill."""
        return self._matches[reference]

    def held_cents(self, reference: str) -> int:
        """Overcharge still awaiting supplier credit, included in gross payables."""
        return self._held.get(reference, 0)

    def payable_cents(self, reference: str) -> int:
        return self.balance(reference) - self.held_cents(reference)

    def post(self, p: Posting) -> None:
        held = self.held_cents(p.reference)
        if (
            p.kind == "payment"
            and held
            and type(p.cents) is int
            and p.cents > self.payable_cents(p.reference)
        ):
            raise ValueError("payment includes disputed amount")
        super().post(p)
        if p.kind == "credit" and held:
            self._held[p.reference] = max(0, held - p.cents)

    @property
    def reserved_cents(self) -> int:
        return self._reserved

    def on_order(self, variant_id: str) -> int:
        return self._outstanding[variant_id]

    def accept(self, order: Order, supplier_id: str, *, net_days: int) -> None:
        """Record one approved line. Budget selection belongs to buying.plan."""
        if not supplier_id or type(net_days) is not int or net_days < 0:
            raise ValueError("invalid supplier or payment terms")
        if not order.variant_id.startswith(self.store_id + "/") or order.placed < self._last:
            raise ValueError("wrong store or backdated order")
        if order.order_id in self._accepted:
            raise ValueError("duplicate order")
        self._lines[order.order_id] = _OpenLine(order, supplier_id, net_days, order.units)
        self._accepted.add(order.order_id)
        self._reserved += order.units * order.terms.unit_cents
        self._outstanding[order.variant_id] += order.units
        self._last = order.placed

    def accept_cartons(
        self, quote: CartonQuote, placed: date, *, free_cents: int
    ) -> tuple[Order, ...]:
        """Validate the entire quote before reserving any line. Supply the buyer's free budget."""
        if type(free_cents) is not int or free_cents < quote.total_cents:
            raise ValueError("insufficient free budget")
        if quote.offer.store_id != self.store_id or placed < self._last:
            raise ValueError("wrong store or backdated quote")
        lines = quote.orders(placed)
        if any(line.order_id in self._accepted for line in lines):
            raise ValueError("duplicate order")
        for line in lines:
            self.accept(line, quote.offer.supplier_id, net_days=quote.offer.net_days)
        return lines

    def settle(
        self, order_id: str, event: Fulfillment, *, day: date, bill: BillLine | None = None
    ) -> Posting | None:
        """Apply one due supplier event and return the already posted invoice if any."""
        if day != event.due or day < self._last:
            raise ValueError("event outside current day or posted out of order")
        if event.event_id in self._processed or order_id not in self._lines:
            raise ValueError("duplicate event or unknown open order")
        line = self._lines[order_id]
        order = line.order
        if day < order.placed or any(
            type(x) is not int or x < 0 for x in (event.received, event.cancelled)
        ):
            raise ValueError("invalid fulfillment")
        units = event.received + event.cancelled
        if units == 0 or units > line.remaining:
            raise ValueError("invalid quantity")
        if event.event_id == order_id + "/partial":
            if units == line.remaining or event.cancelled:
                raise ValueError("partial receipt must leave units outstanding")
        elif event.event_id != order_id + "/final" or units != line.remaining:
            raise ValueError("wrong order or incomplete final event")

        matched = None
        if bill is not None:
            matched = match_invoice(order, line.supplier_id, event, bill)
            if (bill.supplier_id, bill.reference) in self._bill_ids:
                raise ValueError("duplicate supplier bill line")
        invoice = None
        if event.received:
            key = f"receipt/{event.event_id}"
            invoice = Posting(
                key,
                self.store_id,
                self.currency,
                day,
                "invoice",
                f"{line.supplier_id}/{key}",
                matched.billed_cents if matched else event.received * order.terms.unit_cents,
                day + timedelta(days=line.net_days),
            )
            # Ledger may reject an existing invoice. Release funds only after success.
            self.post(invoice)
            if matched is not None:
                self._bill_ids.add((matched.bill.supplier_id, matched.bill.reference))
                self._matches[invoice.reference] = matched
                if matched.difference_cents > 0:
                    self._held[invoice.reference] = matched.difference_cents
        self._processed.add(event.event_id)
        self._reserved -= units * order.terms.unit_cents
        self._outstanding[order.variant_id] -= units
        self._last = day
        if units == line.remaining:
            del self._lines[order_id]
        else:
            self._lines[order_id] = _OpenLine(
                order, line.supplier_id, line.net_days, line.remaining - units
            )
        return invoice
