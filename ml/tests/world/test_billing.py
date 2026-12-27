from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.world.billing import (
    BillingRules,
    BillLine,
    bill_for_receipt,
    billing_rules,
    scheduled_credit,
)
from jambo_ml.simulate.world.commitments import PurchaseLedger
from jambo_ml.simulate.world.finance import Posting
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.supply import Fulfillment, Order

PO = Order("po", "s/boot", date(2026, 1, 1), 10, Terms(500))
RECEIPT = Fulfillment("po/partial", PO.promised, 4, 0)
BILL = BillLine("maker", "bill-1/line-1", RECEIPT.event_id, 5, 520)


def book() -> PurchaseLedger:
    ledger = PurchaseLedger("s", "USD", 10000)
    ledger.accept(PO, "maker", net_days=14)
    return ledger


def test_partial_overcharge_does_not_change_inventory_or_agreed_commitment() -> None:
    ledger = book()
    invoice = ledger.settle("po", RECEIPT, day=PO.promised, bill=BILL)
    assert invoice and invoice.due
    key = invoice.reference
    assert ledger.on_order("s/boot") == 6
    assert ledger.reserved_cents == 3000
    assert ledger.due_through(invoice.due) == 2600
    m = ledger.invoice_match(key)
    assert m.needs_review and m.quantity_difference == 1 and m.price_difference_cents == 20
    assert m.expected_cents == 2000 and m.difference_cents == 600
    assert ledger.payable_cents(key) == 2000 and ledger.held_cents(key) == 600
    pay = Posting("pay", "s", "USD", invoice.due, "payment", key, 2600)
    with pytest.raises(ValueError, match="disputed"):
        ledger.post(pay)
    assert ledger.cash_cents == 10000
    ledger.post(replace(pay, cents=2000))
    assert ledger.payable_cents(key) == 0 and ledger.held_cents(key) == ledger.balance(key) == 600
    credit = replace(pay, event_id="credit", kind="credit", cents=250)
    ledger.post(credit)
    with pytest.raises(ValueError):
        ledger.post(credit)
    assert ledger.held_cents(key) == 350 and ledger.payable_cents(key) == 0
    ledger.post(replace(credit, event_id="credit2", cents=350))
    assert ledger.held_cents(key) == ledger.balance(key) == 0
    assert ledger.cash_cents == 8000


@pytest.mark.parametrize(
    ("qty", "price", "review", "difference"),
    [
        (4, 500, False, 0),
        (5, 400, True, 0),
        (4, 475, True, -100),
        (4, 525, True, 100),
        (3, 500, True, -500),
    ],
)
def test_distinguish_price_and_quantity_even_when_total_matches(
    qty: int, price: int, review: bool, difference: int
) -> None:
    ledger = book()
    invoice = ledger.settle(
        "po", RECEIPT, day=PO.promised, bill=replace(BILL, units=qty, unit_cents=price)
    )
    assert invoice
    m = ledger.invoice_match(invoice.reference)
    assert m.needs_review == review and m.difference_cents == difference
    assert ledger.payable_cents(invoice.reference) == min(2000, qty * price)


def test_wrong_supplier_duplicate_or_cancelled_bill_does_not_release_reservations() -> None:
    ledger = book()
    for bad in (replace(BILL, supplier_id="other"), replace(BILL, receipt_id="other")):
        with pytest.raises(ValueError):
            ledger.settle("po", RECEIPT, day=PO.promised, bill=bad)
        assert ledger.reserved_cents == 5000 and ledger.due_through(date.max) == 0
    ledger.settle("po", RECEIPT, day=PO.promised, bill=BILL)
    final = Fulfillment("po/final", PO.promised, 6, 0)
    duplicate = replace(BILL, receipt_id=final.event_id)
    with pytest.raises(ValueError, match="duplicate"):
        ledger.settle("po", final, day=PO.promised, bill=duplicate)
    cancelled = replace(final, received=0, cancelled=6)
    with pytest.raises(ValueError):
        ledger.settle("po", cancelled, day=PO.promised, bill=replace(duplicate, reference="other"))
    assert ledger.reserved_cents == 3000 and ledger.on_order("s/boot") == 6
    assert ledger.settle("po", cancelled, day=PO.promised) is None
    assert ledger.reserved_cents == 0


@pytest.mark.parametrize(
    "bad",
    [
        {"supplier_id": " "},
        {"reference": ""},
        {"receipt_id": ""},
        {"units": 0},
        {"units": True},
        {"unit_cents": -1},
    ],
)
def test_bad_bill(bad: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        replace(BILL, **bad)


def test_credits_before_and_after_partial_payment_conserve_cash() -> None:
    for initial_payment in (0, 1, 1500, 2000):
        for credit in (1, 599, 600, 601, 2100):
            ledger = book()
            invoice = ledger.settle("po", RECEIPT, day=PO.promised, bill=BILL)
            assert invoice and invoice.due
            key = invoice.reference
            first = Posting("part", "s", "USD", invoice.due, "payment", key, initial_payment)
            if initial_payment:
                ledger.post(first)
            note = replace(first, event_id="note", kind="credit", cents=credit)
            if credit > 2600 - initial_payment:
                with pytest.raises(ValueError):
                    ledger.post(note)
                assert ledger.held_cents(key) == 600
                assert ledger.balance(key) == 2600 - initial_payment
                continue
            ledger.post(note)
            assert ledger.held_cents(key) == max(0, 600 - credit)
            available = ledger.payable_cents(key)
            if available:
                ledger.post(replace(first, event_id="final", cents=available))
            paid = 10000 - ledger.cash_cents
            assert paid == min(2000, 2600 - credit)
            assert paid + credit + ledger.held_cents(key) == 2600
            assert ledger.balance(key) == ledger.held_cents(key)


@pytest.mark.parametrize(
    ("error", "units", "price"), [("none", 4, 500), ("price", 4, 525), ("quantity", 5, 500)]
)
def test_supplier_mistakes_and_credit_schedule(error: str, units: int, price: int) -> None:
    rules = BillingRules(error, 1, 1, 30)
    bill = bill_for_receipt(42, "maker", PO, RECEIPT, rules=rules)
    assert bill and bill.units == units and bill.unit_cents == price
    assert bill == bill_for_receipt(42, "maker", PO, RECEIPT, rules=replace(rules, credit_days=0))
    ledger = book()
    invoice = ledger.settle("po", RECEIPT, day=PO.promised, bill=bill)
    assert invoice and invoice.due
    key = invoice.reference
    match = ledger.invoice_match(key)
    credit = scheduled_credit(42, invoice, match, rules=rules)
    assert scheduled_credit(42, invoice, match, rules=replace(rules, credit_probability=0)) is None
    assert ledger.on_order("s/boot") == 6
    assert ledger.payable_cents(key) == 2000
    ledger.post(Posting("pay", "s", "USD", invoice.due, "payment", key, 2000))
    if error == "none":
        assert credit is None
    else:
        assert credit and credit.cents == ledger.held_cents(key) == price * units - 2000
        assert credit.day.toordinal() - invoice.day.toordinal() == 30
        assert ledger.due_through(invoice.due) == credit.cents
        ledger.post(credit)
        with pytest.raises(ValueError):
            ledger.post(credit)
    assert ledger.balance(key) == ledger.held_cents(key) == 0
    assert ledger.cash_cents == 8000


def test_cancelled_shipment_and_wrong_reference() -> None:
    rules = billing_rules(42, "maker")
    assert (
        bill_for_receipt(42, "maker", PO, Fulfillment("po/final", PO.promised, 0, 10), rules=rules)
        is None
    )
    with pytest.raises(ValueError):
        bill_for_receipt(42, "maker", PO, replace(RECEIPT, event_id="other"), rules=rules)
    ledger = book()
    invoice = ledger.settle("po", RECEIPT, day=PO.promised, bill=BILL)
    assert invoice
    with pytest.raises(ValueError):
        scheduled_credit(
            42,
            replace(invoice, reference="other"),
            ledger.invoice_match(invoice.reference),
            rules=rules,
        )


def test_reordering_draws_and_disabling_errors_leave_receipts_unchanged() -> None:
    rules = BillingRules("mixed", 1, 1, 0)

    def draw(i: int) -> BillLine:
        bill = bill_for_receipt(i, "maker", PO, RECEIPT, rules=rules)
        assert bill
        return bill

    assert [draw(i) for i in range(100)] == list(reversed([draw(i) for i in reversed(range(100))]))
    assert {(draw(i).units, draw(i).unit_cents) for i in range(100)} == {(4, 525), (5, 500)}
    exact = bill_for_receipt(42, "maker", PO, RECEIPT, rules=replace(rules, error_probability=0))
    assert exact and exact.units == RECEIPT.received and exact.unit_cents == PO.terms.unit_cents
    assert {billing_rules(i, "maker").error for i in range(100)} == {
        "none",
        "quantity",
        "price",
        "mixed",
    }


@pytest.mark.parametrize(
    "bad",
    [
        {"error": "other"},
        {"error_probability": True},
        {"credit_probability": 1.1},
        {"credit_days": -1},
    ],
)
def test_invalid_billing_rules(bad: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        replace(billing_rules(42, "maker"), **bad)
