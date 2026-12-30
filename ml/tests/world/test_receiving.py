from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta

import pytest

from jambo_ml.simulate.world.receiving import open_bills, review_receipts

T = datetime(2026, 3, 31, 17, tzinfo=UTC)
CLOSE = T + timedelta(hours=9)


@dataclass(frozen=True)
class Row:
    run_id: str = "a"
    store_id: str = "s"
    available_at: datetime = T
    order_id: str = "po"
    variant_id: str = "s/boot"
    supplier_id: str = "maker"
    unit_cost_cents: int = 10485
    delivery_id: str = "po/final"
    received_units: int = 0
    kind: str = "invoice"
    reference: str = "maker/receipt/po/final"
    cents: int = 10485
    event_id: str = "invoice-1"
    due_day: date | None = date(2026, 4, 30)


PO = Row(available_at=T - timedelta(days=21))
RECEIPT = Row()
BILL = Row(available_at=CLOSE)


def test_evidence_not_visible_before_last_record() -> None:
    cutoff = CLOSE - timedelta(microseconds=1)
    assert not review_receipts([PO], [RECEIPT], [BILL], as_of=cutoff)
    (flag,) = review_receipts([PO], [RECEIPT], [BILL], as_of=CLOSE)
    assert flag.available_at == CLOSE
    assert flag.recorded_units == 0 and flag.difference_cents == 10485
    for future in range(3):
        rows = [PO, RECEIPT, BILL]
        rows[future] = replace(rows[future], available_at=CLOSE + timedelta(days=1))
        assert not review_receipts([rows[0]], [rows[1]], [rows[2]], as_of=CLOSE)


def test_do_not_mix_stores_runs_or_suppliers() -> None:
    for bill in (
        replace(BILL, store_id="another"),
        replace(BILL, run_id="another"),
        replace(BILL, reference="other/receipt/po/final"),
    ):
        assert not review_receipts([PO], [RECEIPT], [bill], as_of=CLOSE)
    with pytest.raises(ValueError, match="variant"):
        review_receipts([PO], [replace(RECEIPT, variant_id="s/another")], [BILL], as_of=CLOSE)


def test_partial_deliveries_checked_separately_even_when_errors_cancel() -> None:
    first = replace(RECEIPT, delivery_id="po/partial", received_units=2)
    paid = replace(BILL, kind="payment")
    credit = replace(BILL, kind="credit")
    partial = replace(BILL, reference="maker/receipt/po/partial")
    flags = review_receipts([PO], [RECEIPT, first], [partial, paid, credit, BILL], as_of=CLOSE)
    assert [f.difference_cents for f in flags] == [10485, -10485]
    assert flags == review_receipts([PO], [first, RECEIPT], [BILL, partial], as_of=CLOSE)
    assert not review_receipts([PO], [replace(RECEIPT, received_units=1)], [BILL], as_of=CLOSE)
    assert not review_receipts([PO], [RECEIPT], [paid, credit], as_of=CLOSE)


def test_bad_evidence_is_rejected_only_after_arrival() -> None:
    for index in range(3):
        rows = [[PO], [RECEIPT], [BILL]]
        rows[index].append(replace(rows[index][0], available_at=CLOSE + timedelta(days=1)))
        assert len(review_receipts(*rows, as_of=CLOSE)) == 1
        with pytest.raises(ValueError, match="duplicate"):
            review_receipts(*rows, as_of=CLOSE + timedelta(days=1))
    with pytest.raises(ValueError, match="timezone"):
        review_receipts([], [], [], as_of=CLOSE.replace(tzinfo=None))
    with pytest.raises(ValueError, match="quantity"):
        review_receipts([PO], [replace(RECEIPT, received_units=-1)], [BILL], as_of=CLOSE)


def test_review_does_not_infer_which_record_is_wrong() -> None:
    (flag,) = review_receipts(
        [PO], [replace(RECEIPT, received_units=1)], [replace(BILL, cents=10500)], as_of=CLOSE
    )
    assert flag.difference_cents == 15
    assert flag.billed_cents == 10500 and flag.unit_cost_cents == 10485


PAYMENT = replace(BILL, event_id="payment-1", kind="payment", due_day=None, cents=8000)
CREDIT = replace(
    BILL,
    event_id="credit-1",
    kind="credit",
    due_day=None,
    cents=2485,
    available_at=CLOSE + timedelta(days=40),
)


def test_credit_closes_only_when_posted_and_payment_does_not_change_price() -> None:
    receipt = replace(RECEIPT, received_units=1)
    order = replace(PO, unit_cost_cents=8000)
    ledger = [CREDIT, PAYMENT, BILL]
    (bill,) = open_bills([order], [receipt], iter(ledger), as_of=CLOSE)
    assert bill.balance_cents == bill.difference_cents == 2485
    assert bill.days_late(date(2026, 4, 30)) == 0
    assert bill.days_late(date(2026, 5, 1)) == 1
    assert not open_bills([order], [receipt], ledger, as_of=CREDIT.available_at)
    (credited,) = open_bills([order], [receipt], [CREDIT, BILL], as_of=CREDIT.available_at)
    assert credited.balance_cents == 8000 and credited.difference_cents == 0


def test_open_bill_distinguishes_missing_evidence_zero_quantity_and_match() -> None:
    ledger = [BILL, replace(BILL, store_id="other"), replace(BILL, run_id="other")]
    bills = open_bills([PO], [RECEIPT], ledger, as_of=CLOSE)
    assert [b.difference_cents for b in bills] == [None, 10485, None]
    (matched,) = open_bills([PO], [replace(RECEIPT, received_units=1)], [BILL], as_of=CLOSE)
    assert matched.difference_cents == 0 and matched.balance_cents == 10485
    (pending,) = open_bills(
        [PO], [replace(RECEIPT, available_at=CREDIT.available_at)], [BILL], as_of=CLOSE
    )
    assert pending.receipt_cents is None


@pytest.mark.parametrize(
    "ledger",
    [
        [BILL, PAYMENT, PAYMENT],
        [PAYMENT],
        [BILL, replace(PAYMENT, cents=10486)],
        [BILL, replace(BILL, event_id="second")],
        [replace(BILL, due_day=None)],
        [BILL, replace(PAYMENT, cents=-1)],
        [BILL, replace(PAYMENT, store_id="other")],
    ],
)
def test_open_bill_rejects_inconsistent_ledger(ledger: list[Row]) -> None:
    with pytest.raises(ValueError):
        open_bills([], [], ledger, as_of=CLOSE)


def test_unrelated_and_future_rows_are_ignored() -> None:
    ledger = [
        BILL,
        replace(BILL, kind="sale"),
        replace(PAYMENT, available_at=CREDIT.available_at, cents=-1),
    ]
    assert open_bills([], [], ledger, as_of=CLOSE) == open_bills([], [], [BILL], as_of=CLOSE)
    with pytest.raises(ValueError, match="timezone"):
        open_bills([], [], [], as_of=CLOSE.replace(tzinfo=None))


def test_partial_payments_and_credits_only_reduce_their_own_bill() -> None:
    other = replace(BILL, event_id="invoice-2", reference="maker/receipt/po/partial")
    receipt = replace(RECEIPT, delivery_id="po/partial", received_units=1)
    ledger = [
        BILL,
        other,
        PAYMENT,
        replace(PAYMENT, event_id="p2", cents=1000),
        replace(CREDIT, cents=500),
        replace(CREDIT, event_id="c2", cents=485),
    ]
    final, partial = open_bills(
        [PO], [RECEIPT, receipt], reversed(ledger), as_of=CREDIT.available_at
    )
    assert (final.balance_cents, final.difference_cents) == (500, 9500)
    assert (partial.balance_cents, partial.difference_cents) == (10485, 0)


def test_payment_cannot_erase_a_receipt_discrepancy_on_an_open_invoice() -> None:
    receipt = replace(RECEIPT, received_units=2)
    (row,) = open_bills([PO], [receipt], [BILL, PAYMENT], as_of=CLOSE)
    assert row.difference_cents == -10485
    assert row.balance_cents == 2485


def test_quantity_error_can_hide_a_disputed_unit() -> None:
    # Three units were typed in and billed. Two units were paid for.
    # The visible records alone cannot establish how many really arrived.
    invoice = replace(BILL, cents=3 * PO.unit_cost_cents)
    payment = replace(PAYMENT, cents=2 * PO.unit_cost_cents)
    receipt = replace(RECEIPT, received_units=3)
    (bill,) = open_bills([PO], [receipt], [invoice, payment], as_of=CLOSE)
    assert bill.difference_cents == 0
    assert bill.balance_cents == PO.unit_cost_cents
