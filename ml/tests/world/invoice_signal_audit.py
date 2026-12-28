"""Score visible invoice discrepancies against simulation truth after locking the flags."""

import argparse
import json
from collections import Counter
from collections.abc import Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass
from datetime import date, datetime
from typing import TYPE_CHECKING

from jambo_ml.simulate.world.receiving import review_receipts

if TYPE_CHECKING:
    from jambo_ml.simulate.core.run import RunResult
    from jambo_ml.simulate.observations.observed import (
        ObservedOrder,
        ObservedPosting,
        ObservedReceipt,
    )


@dataclass(frozen=True)
class Evidence:
    delivery: str
    reference: str
    units: int
    cost: int
    billed: int
    available_at: datetime
    difference: int


def visible(
    orders: Sequence["ObservedOrder"],
    receipts: Sequence["ObservedReceipt"],
    invoices: Sequence["ObservedPosting"],
    cutoff: datetime,
) -> tuple[Evidence, ...]:
    """One store-year. Require evidence by invoice time, even when scanning a completed year."""
    flags = {f.reference: f for f in review_receipts(orders, receipts, invoices, as_of=cutoff)}
    lines = {o.order_id: o for o in orders if o.available_at <= cutoff}
    received = {}
    for r in receipts:
        if r.available_at > cutoff or r.order_id not in lines:
            continue
        order = lines[r.order_id]
        received[f"{order.supplier_id}/receipt/{r.delivery_id}"] = (order, r)
    locked = []
    for bill in invoices:
        if bill.available_at > cutoff or bill.kind != "invoice":
            continue
        if bill.reference not in received:
            raise ValueError("missing receipt")
        o, r = received[bill.reference]
        if any((v.run_id, v.store_id) != (bill.run_id, bill.store_id) for v in (o, r)):
            raise ValueError("cross-store evidence")
        if max(o.available_at, r.available_at) > bill.available_at:
            raise ValueError("future evidence")
        flag = flags.get(bill.reference)
        difference = flag.difference_cents if flag else 0
        if difference != bill.cents - r.received_units * o.unit_cost_cents:
            raise ValueError("visible comparison mismatch")
        locked.append(
            Evidence(
                r.delivery_id,
                bill.reference,
                r.received_units,
                o.unit_cost_cents,
                bill.cents,
                bill.available_at,
                difference,
            )
        )
    return tuple(locked)


def score(
    locked: tuple[Evidence, ...], actual: dict[str, int], paid: dict[str, int]
) -> Counter[str]:
    """Only aggregate diagnostics leave this stage. No future data can change a flag."""
    out: Counter[str] = Counter()
    for item in locked:
        true_units = actual.get(item.delivery, item.units)
        excess = item.billed - true_units * item.cost
        if true_units <= 0 or excess < 0:
            raise ValueError("unexpected invoice truth")
        out["invoices"] += 1
        out["entry_errors"] += true_units != item.units
        out["overcharged"] += excess > 0
        out["excess_cents"] += excess
        out["overlap"] += excess > 0 and true_units != item.units
        if item.difference > 0:
            out["alerts"] += 1
            out["true_alerts" if excess else "false_alerts"] += 1
            out["alerted_excess_cents"] += excess
            if item.billed % item.cost:
                out["fractional_alerts"] += 1
                out["fractional_false"] += not excess
        elif excess:
            out["missed_equal" if item.difference == 0 else "missed_negative"] += 1
        if item.reference in paid:
            out["paid"] += 1
            out["payment_equals_actual_cost"] += paid[item.reference] == true_units * item.cost
            out["paid_entry_errors"] += true_units != item.units
            out["revealed_errors"] += (
                true_units != item.units and paid[item.reference] == true_units * item.cost
            )
    return out


def audit(result: "RunResult") -> Counter[str]:
    rows = result.observed
    cutoff = rows.cash[-1].available_at
    invoices = [p for p in rows.postings if p.kind == "invoice"]
    locked = visible(rows.purchase_orders, rows.receipts, invoices, cutoff)
    if len(locked) != len(invoices):
        raise ValueError("incomplete invoice population")
    actual = {e.event_id: e.true_units for e in result.hidden.receipt_errors}
    paid: Counter[str] = Counter()
    settled_at: dict[str, datetime] = {}
    for p in rows.postings:
        if p.kind == "payment" and p.available_at <= cutoff:
            paid[p.reference] += p.cents
            settled_at[p.reference] = max(
                p.available_at, settled_at.get(p.reference, p.available_at)
            )
    counts = score(locked, actual, paid)
    times = {item.reference: item.available_at for item in locked}
    for ref, when in settled_at.items():
        if ref not in times or when < times[ref]:
            raise ValueError("unmatched or premature settlement")
        counts["same_close" if when == times[ref] else "later_close"] += 1
    return counts


def run(case: tuple[int, int, bool]) -> tuple[int, str, Counter[str]]:
    from launch_carton_trial import SWITCHES

    from jambo_ml.simulate import assembly
    from jambo_ml.simulate.core.run import run_batch

    seed, index, weekends = case
    switches = dict.fromkeys(SWITCHES, True)
    if weekends:
        switches["flat_weekends_27"] = True
    scene = assembly.world_store(
        seed, index, date(2026, 1, 5), 365, assembly.WorldOptions(**switches)
    )
    result = run_batch(
        run_id="invoiceaudit", seed=seed, scenarios=[scene], code_revision="invoiceaudit"
    )
    return seed, scene.store.currency, audit(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", type=int, nargs="+", default=[42, 7, 11, 23])
    parser.add_argument("--stores", type=int, default=32)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--flat-weekends-27", action="store_true")
    args = parser.parse_args()
    if min(args.stores, args.workers) < 1 or len(set(args.seeds)) != len(args.seeds):
        parser.error("positive stores and workers and distinct seeds required")
    totals: dict[tuple[int, str], Counter[str]] = {}
    cases = ((s, i, args.flat_weekends_27) for s in args.seeds for i in range(args.stores))
    with ProcessPoolExecutor(args.workers) as pool:
        for seed, currency, values in pool.map(run, cases):
            totals.setdefault((seed, currency), Counter()).update(values)
    for (seed, currency), counts in sorted(totals.items()):
        print(
            json.dumps(
                dict(seed=seed, currency=currency, flat_weekends_27=args.flat_weekends_27, **counts)
            )
        )
