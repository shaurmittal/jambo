"""Rebuild visible balances, then score year-end exceptions against simulated receipt errors."""

import argparse
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import date


def check(seed_index: tuple[int, int]) -> tuple[str, Counter[str]]:
    from launch_carton_trial import SWITCHES

    from jambo_ml.simulate import assembly
    from jambo_ml.simulate.core.run import run_batch
    from jambo_ml.simulate.world.receiving import open_bills

    seed, index = seed_index
    options = assembly.WorldOptions(**dict.fromkeys(SWITCHES, True))
    scene = assembly.world_store(seed, index, date(2026, 1, 5), 365, options)
    result = run_batch(run_id="balances", seed=seed, scenarios=[scene], code_revision="balances")
    rows = result.observed
    counts: Counter[str] = Counter()
    for day in (90, 180, 365):
        close = rows.cash[day - 1]
        bills = open_bills(
            rows.purchase_orders, rows.receipts, rows.postings, as_of=close.available_at
        )
        if sum(b.balance_cents for b in bills) != close.payable_cents:
            raise ValueError(f"balance mismatch {seed_index} {day}")
        counts["matched_closes"] += 1
        if day != 365:
            continue
        counts["open"] += len(bills)
        late = [b for b in bills if b.days_late(close.day)]
        counts["late"] += len(late)
        counts["stores_with_late"] += bool(late)
        total = sum(b.balance_cents for b in late)
        counts["late_cents"] += total
        counts["cash_covers_late"] += bool(late) and close.cash_cents >= total
        for b in late:
            diff = b.difference_cents
            if diff is None:
                counts["missing"] += 1
            elif diff == 0:
                counts["agrees"] += 1
            elif diff == b.balance_cents:
                counts["gap_equals_balance"] += 1
                counts["gap_equals_balance_cents"] += diff
            else:
                counts["other_difference"] += 1
        # Only after fixing every visible result, score against the simulated
        # receipt errors. Never pass truth to the balance reconstruction.
        wrong = {e.event_id: e for e in result.hidden.receipt_errors}
        orders = {o.order_id: o for o in rows.purchase_orders}
        deliveries = {
            f"{orders[r.order_id].supplier_id}/receipt/{r.delivery_id}": r for r in rows.receipts
        }
        for bill in late:
            if bill.difference_cents == bill.balance_cents:
                continue
            receipt = deliveries.get(bill.reference)
            if receipt is None or receipt.delivery_id not in wrong:
                continue
            error = wrong[receipt.delivery_id]
            counts["exceptions_with_entry_error"] += 1
            cost = orders[receipt.order_id].unit_cost_cents
            if error.true_units * cost == bill.paid_cents:
                counts["exceptions_paid_actual_units"] += 1
    return scene.store.currency, counts


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--stores", type=int, default=32)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if min(args.stores, args.workers) < 1:
        parser.error("positive stores and workers required")
    totals: dict[str, Counter[str]] = {}
    with ProcessPoolExecutor(args.workers) as pool:
        for currency, values in pool.map(check, [(args.seed, i) for i in range(args.stores)]):
            totals.setdefault(currency, Counter()).update(values)
    for currency, values in sorted(totals.items()):
        print(currency, dict(values))
