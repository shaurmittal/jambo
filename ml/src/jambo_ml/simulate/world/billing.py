"""Match a supplier's bill against one purchase line and one physical receipt."""

from dataclasses import dataclass
from datetime import timedelta
from random import Random
from typing import Literal

from .finance import Posting
from .supplier_habits import SupplierHabits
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


@dataclass(frozen=True, slots=True)
class BillingRules:
    """Hidden supplier behavior. Use zero probability for exact bills."""

    error: Literal["none", "price", "quantity", "mixed"]
    error_probability: float
    credit_probability: float
    credit_days: int

    def __post_init__(self) -> None:
        if (
            self.error not in ("none", "price", "quantity", "mixed")
            or any(
                type(p) not in (float, int) or not 0 <= p <= 1
                for p in (self.error_probability, self.credit_probability)
            )
            or type(self.credit_days) is not int
            or self.credit_days < 0
        ):
            raise ValueError("invalid supplier billing rules")


def billing_rules(
    seed: int, supplier_id: str, *, habits: SupplierHabits | None = None
) -> BillingRules:
    """One supplier's billing behavior is shared across stores.

    The rules say how often a bill is wrong, how often that is put right and after how long. With
    habits these are the supplier's own. How a bill is wrong, by how much, and what is credited
    is only in the habits, so give them to bill_for_receipt and scheduled_credit too.
    """
    if not isinstance(supplier_id, str) or not supplier_id.strip():
        raise ValueError("missing supplier identity")
    if habits is not None:
        return BillingRules(
            "mixed",
            habits.bill_error_probability,
            habits.credit_probability,
            round(habits.credit_days),
        )

    def draw(name: str) -> Random:
        return Random(f"billing-v1/{seed}/{supplier_id}/{name}")

    return BillingRules(
        draw("kind").choice(("none", "price", "quantity", "mixed")),
        draw("risk").choice((0.01, 0.05, 0.10)),
        draw("credit").choice((0.5, 0.9, 1.0)),
        draw("wait").choice((0, 7, 14, 30)),
    )


def bill_for_receipt(
    seed: int,
    supplier_id: str,
    order: Order,
    event: Fulfillment,
    *,
    rules: BillingRules,
    habits: SupplierHabits | None = None,
) -> BillLine | None:
    """Generate a bill only at receipt. Supplier errors never change received units."""
    if (
        not supplier_id
        or event.event_id not in (order.order_id + "/partial", order.order_id + "/final")
        or type(event.received) is not int
        or not 0 <= event.received <= order.units
    ):
        raise ValueError("invalid receipt")
    if not event.received:
        return None
    if habits is not None:
        return _bill_by_habit(seed, supplier_id, order, event, rules, habits)
    key = f"bill-line-v1/{seed}/{supplier_id}/{event.event_id}"
    qty = event.received
    price = order.terms.unit_cents
    if rules.error != "none" and Random(key + "/error").random() < rules.error_probability:
        kind = rules.error
        if kind == "mixed":
            kind = Random(key + "/kind").choice(("price", "quantity"))
        if kind == "quantity":
            qty += 1
        else:
            price += max(1, (price + 10) // 20)
    return BillLine(supplier_id, "bill/" + event.event_id, event.event_id, qty, price)


def _bill_by_habit(
    seed: int,
    supplier_id: str,
    order: Order,
    event: Fulfillment,
    rules: BillingRules,
    habits: SupplierHabits,
) -> BillLine:
    """A bill that can be too high or too low, by an amount of its own."""

    def draw(name: str) -> Random:
        return Random(f"bill-line-habits-v1/{seed}/{supplier_id}/{event.event_id}/{name}")

    qty = event.received
    price = order.terms.unit_cents
    if rules.error != "none" and draw("error").random() < rules.error_probability:
        too_low = draw("direction").random() < habits.undercharge_share
        kind = rules.error
        if kind == "mixed":
            kind = "quantity" if draw("kind").random() < habits.unit_error_share else "price"
        if kind == "quantity" and too_low and qty == 1:
            kind = "price"  # a bill has at least one unit on it
        if kind == "quantity":
            most = qty - 1 if too_low else qty
            units = draw("units").randint(1, min(habits.wrong_units_most, most))
            qty += -units if too_low else units
        else:
            most_bps = habits.wrong_price_most_bps
            bps = draw("price").uniform(min(50, most_bps), most_bps)
            cents = max(1, round(price * bps / 10_000))
            # A price of one cent cannot be too low, so that bill is right.
            price += -min(cents, price - 1) if too_low else cents
    return BillLine(supplier_id, "bill/" + event.event_id, event.event_id, qty, price)


def scheduled_credit(
    seed: int,
    invoice: Posting,
    match: InvoiceMatch,
    *,
    rules: BillingRules,
    habits: SupplierHabits | None = None,
) -> Posting | None:
    """Private supplier event. Publish once on its effective date."""
    bill = match.bill
    if (
        invoice.kind != "invoice"
        or invoice.reference != f"{bill.supplier_id}/receipt/{bill.receipt_id}"
        or invoice.cents != match.billed_cents
    ):
        raise ValueError("invoice and match disagree")
    key = f"bill-credit-v1/{seed}/{bill.supplier_id}/{bill.receipt_id}"
    days, cents = rules.credit_days, match.difference_cents
    if habits is not None:
        key = f"bill-credit-habits-v1/{seed}/{bill.supplier_id}/{bill.receipt_id}"
        # Around the usual wait. What falls before the bill is folded back to after it.
        days = round(abs(Random(key + "/wait").gauss(days, habits.credit_spread_days)))
        part = Random(key + "/part")
        if cents > 0 and part.random() < habits.part_credit_probability:
            cents = max(1, round(cents * part.uniform(0.1, 0.95)))
    if match.difference_cents <= 0 or Random(key).random() >= rules.credit_probability:
        return None
    return Posting(
        "credit/" + bill.receipt_id,
        invoice.store_id,
        invoice.currency,
        invoice.day + timedelta(days=days),
        "credit",
        invoice.reference,
        cents,
    )
