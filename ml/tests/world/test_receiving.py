from dataclasses import dataclass, replace
from datetime import UTC, datetime, timedelta

import pytest

from jambo_ml.simulate.world.receiving import review_receipts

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
