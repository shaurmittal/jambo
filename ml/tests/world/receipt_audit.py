"""Check a reference run's visible receiving conflicts before comparing to hidden errors."""

import argparse
from datetime import UTC, datetime
from pathlib import Path
from random import Random
from types import SimpleNamespace

import polars as pl

from jambo_ml.simulate.world.receiving import review_receipts


def observed(run: Path, table: str) -> list[SimpleNamespace]:
    rows = pl.scan_parquet(run / "observed" / f"synthetic_observed_{table}.parquet")
    if table == "postings":
        rows = rows.filter(pl.col("kind") == "invoice")
    return [SimpleNamespace(**row) for row in rows.collect().iter_rows(named=True)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    args = parser.parse_args()
    orders = observed(args.run, "purchase_orders")
    receipts = observed(args.run, "receipts")
    bills = observed(args.run, "postings")
    end = datetime.max.replace(tzinfo=UTC)
    flags = review_receipts(orders, receipts, bills, as_of=end)
    keys = {(f.run_id, f.store_id, f.delivery_id) for f in flags}
    print(f"{len(orders)} orders, {len(receipts)} receipts, {len(bills)} invoices")
    print(f"{len(keys)} conflicts, {sum(f.recorded_units == 0 for f in flags)} entered as zero")

    # An isolated stress test. Change only the in-memory gross invoice, never the input files.
    order_by_id = {(r.run_id, r.store_id, r.order_id): r for r in orders}
    lookup = {}
    for receipt in receipts:
        order = order_by_id[receipt.run_id, receipt.store_id, receipt.order_id]
        ref = f"{order.supplier_id}/receipt/{receipt.delivery_id}"
        lookup[receipt.run_id, receipt.store_id, ref] = (receipt.delivery_id, order.unit_cost_cents)
    altered = set()
    for bill in bills:
        if Random("extra-unit-v1/" + bill.reference).random() < 0.10:
            delivery, cost = lookup[bill.run_id, bill.store_id, bill.reference]
            bill.cents += cost
            altered.add((bill.run_id, bill.store_id, delivery))
    stress = review_receipts(orders, receipts, bills, as_of=end)
    stressed = {(f.run_id, f.store_id, f.delivery_id) for f in stress}

    # Only after both sets of flags are final, compare to the simulator's truth.
    errors = pl.read_parquet(args.run / "hidden" / "synthetic_hidden_receipt_errors.parquet")
    truth = set(errors.select("run_id", "store_id", "event_id").iter_rows())
    print(f"Exact {len(keys & truth)} hits, {len(keys - truth)} extra, {len(truth - keys)} missed")
    print(f"Stress: {len(altered)} bills changed, {len(truth & altered)} overlap with entry errors")
    print(
        f"{len(stressed)} flagged, {len((truth | altered) - stressed)} masked by offsetting errors"
    )
    print(f"{len(stressed - truth)} flags without an entry error")
    if keys != truth or stressed - (truth | altered):
        raise SystemExit("unexpected results: use the exact-bill reference scenario")


if __name__ == "__main__":
    main()
