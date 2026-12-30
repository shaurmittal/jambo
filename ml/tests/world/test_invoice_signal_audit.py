"""Synthetic evidence can have multiple explanations, even when invoice and receipt agree."""

from dataclasses import replace
from datetime import UTC, datetime, timedelta
from types import SimpleNamespace

import pytest
from invoice_signal_audit import Evidence, score, visible

NOW = datetime(2026, 1, 9, tzinfo=UTC)
ITEM = Evidence("d", "s/receipt/d", 2, 100, 300, NOW, 100)


def test_same_visible_rows_can_mean_overcharge_or_short_entry() -> None:
    locked = (ITEM,)
    excess = score(locked, {}, {"s/receipt/d": 200})
    typo = score(locked, {"d": 3}, {"s/receipt/d": 300})
    assert excess["alerts"] == typo["alerts"] == 1
    assert excess["true_alerts"] == typo["false_alerts"] == 1
    assert typo["revealed_errors"] == 1
    assert not score(locked, {"d": 3}, {})["revealed_errors"]


@pytest.mark.parametrize(("typed", "field"), [(3, "missed_equal"), (4, "missed_negative")])
def test_over_entry_can_hide_a_supplier_error(typed: int, field: str) -> None:
    item = replace(ITEM, units=typed, difference=300 - 100 * typed)
    summary = score((item,), {"d": 2}, {})
    assert summary[field] == summary["overlap"] == 1
    assert summary["alerts"] == 0 and summary["excess_cents"] == 100


def test_same_day_is_not_enough_to_admit_later_evidence() -> None:
    later = NOW + timedelta(minutes=1)
    common = dict(available_at=NOW, run_id="r", store_id="store")
    order = SimpleNamespace(
        **common, order_id="o", variant_id="v", supplier_id="s", unit_cost_cents=100
    )
    receipt = SimpleNamespace(
        **common, order_id="o", variant_id="v", delivery_id="d", received_units=2
    )
    bill = SimpleNamespace(**common, reference=ITEM.reference, kind="invoice", cents=300)
    assert visible([order], [receipt], [bill], NOW) == (ITEM,)
    assert not visible([order], [receipt], [bill], NOW - timedelta(seconds=1))
    receipt.available_at = later
    with pytest.raises(ValueError, match="future"):
        visible([order], [receipt], [bill], later)
    receipt.available_at = NOW
    bill.store_id = "other"
    with pytest.raises(ValueError, match="cross-store"):
        visible([order], [receipt], [bill], later)


def test_partial_payment_is_not_mistaken_for_physical_quantity() -> None:
    summary = score((ITEM,), {"d": 3}, {ITEM.reference: 100})
    assert summary["paid_entry_errors"] == 1 and summary["revealed_errors"] == 0


@pytest.mark.parametrize("minutes,field", [(0, "same_close"), (1, "later_close"), (-1, None)])
def test_settlements_are_scored_only_after_locking_invoice_evidence(
    minutes: int, field: str | None
) -> None:
    from invoice_signal_audit import audit

    common = dict(available_at=NOW, run_id="r", store_id="store")
    order = SimpleNamespace(
        **common, order_id="o", variant_id="v", supplier_id="s", unit_cost_cents=100
    )
    receipt = SimpleNamespace(
        **common, order_id="o", variant_id="v", delivery_id="d", received_units=2
    )
    invoice = SimpleNamespace(**common, reference=ITEM.reference, kind="invoice", cents=300)
    payment = SimpleNamespace(
        available_at=NOW + timedelta(minutes=minutes),
        reference=ITEM.reference,
        kind="payment",
        cents=200,
    )
    rows = SimpleNamespace(
        cash=[SimpleNamespace(available_at=NOW + timedelta(days=1))],
        purchase_orders=[order],
        receipts=[receipt],
        postings=[invoice, payment],
    )
    result = SimpleNamespace(observed=rows, hidden=SimpleNamespace(receipt_errors=[]))
    if field is None:
        with pytest.raises(ValueError, match="premature"):
            audit(result)
    else:
        counts = audit(result)
        assert counts[field] == counts["true_alerts"] == counts["paid"] == 1
