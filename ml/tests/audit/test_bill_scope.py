"""Non-stock expenses must not enter the delivery and carton probes."""

from datetime import date
from pathlib import Path

from audit_fixture import a_quiet_week, at, row, write_export

from jambo_ml.simulate.audit import attacks
from jambo_ml.simulate.audit.tables import Export


def test_only_matching_supplier_payments_count(tmp_path: Path) -> None:
    week = a_quiet_week()
    for i, ref in enumerate(("landlord/rent", "staff/wages", "supplier-2/receipt/o1/final")):
        week["postings"].append(row(20 + i, at(31, 8), kind="payment", reference=ref, cents=9000))
    week["postings"].append(
        row(24, at(31, 8), kind="payment", reference="supplier-1/receipt/o1/final", cents=4000)
    )
    visible = Export(write_export(tmp_path / "paid", week))
    assert attacks.true_units_from_the_books(visible)["from_payment"].to_list() == [4]


def test_expenses_and_a_different_supplier_do_not_signal_cartons(tmp_path: Path) -> None:
    week = a_quiet_week()
    for i, ref in enumerate(("landlord/rent", "staff/wages", "supplier-2/receipt/o1/final")):
        week["postings"].append(
            row(
                20 + i,
                at(1, 8),
                kind="invoice",
                reference=ref,
                cents=9000,
                due_day=date(2026, 1, 16),
            )
        )
    visible = Export(write_export(tmp_path / "bills", week))
    assert attacks.orders_in_cartons(visible).is_empty()


def test_invoice_comparison_uses_only_one_visible_bill(tmp_path: Path) -> None:
    from jambo_ml.simulate.audit.invoice_probe import estimates

    for mode, expected in [("normal", 4), ("late", None), ("duplicate", None), ("missing", None)]:
        week = a_quiet_week()
        bill = week["postings"][-1]
        if mode == "late":
            bill["available_at"] = at(32)
        if mode == "duplicate":
            week["postings"].append(
                row(
                    22,
                    at(2),
                    kind="invoice",
                    reference=bill["reference"],
                    cents=3000,
                    due_day=date(2026, 2, 5),
                )
            )
        if mode == "missing":
            week["postings"].pop()
        week["postings"].append(
            row(23, at(31), kind="payment", reference=bill["reference"], cents=3000)
        )
        result = estimates(Export(write_export(tmp_path / mode, week)))
        assert result["from_invoice"].to_list() == [expected]
        assert result["from_payment"].to_list() == [3]
