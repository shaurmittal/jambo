"""Measure how putting returns back changes empty shelves in three matched runs."""

import argparse
import csv
import sys
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from unittest.mock import patch

from jambo_ml.simulate.world.business import business

FIRST = date(2026, 1, 5)
# First Monday after a 90-day warmup through the last complete Sunday.
START = FIRST + timedelta(days=91)
STOP = START + timedelta(weeks=39)


@dataclass(frozen=True)
class Summary:
    index: int
    mode: str
    currency: str
    variant_days: int
    recorded_empty: int
    physical_empty: int
    requests: int
    misses: int
    returns: int
    restocked: int
    received: int
    deferred_days: int
    min_cash_cents: int


def measure(seed: int, index: int, mode: str) -> tuple[Summary, tuple[int, ...]]:
    from jambo_ml.simulate import assembly, troubles

    # isort: split
    from jambo_ml.simulate.core.clock import local_day
    from jambo_ml.simulate.core.run import run_batch
    from jambo_ml.simulate.reconcile import reconcile

    store = business(seed, index)
    # Isolate the stress assumption inside this worker process, for this run only.
    share = 0.0 if mode == "refund_only" else troubles.SELLABLE_SHARE
    with patch.object(troubles, "SELLABLE_SHARE", share):
        options = assembly.WorldOptions(returns=mode != "no_returns")
        scene = assembly.world_store(seed, index, FIRST, 365, options)
        result = run_batch(
            run_id="returnstudy", seed=seed, scenarios=[scene], code_revision="returnstudy"
        )
        errors = reconcile(result.observed, result.hidden)
        if errors:
            raise ValueError(f"{index}/{mode}: {errors[:2]}")
    o, h = result.observed, result.hidden
    closing = [r for r in o.snapshots if START <= r.day < STOP]
    physical = [r for r in h.balances if START <= r.day < STOP]
    demand = [r for r in h.outcomes if START <= local_day(r.at, store.timezone) < STOP]
    if len(closing) != len(physical) or not closing:
        raise ValueError("stock windows differ or are empty")
    summary = Summary(
        index,
        mode,
        store.currency,
        len(closing),
        sum(r.recorded_units <= 0 for r in closing),
        sum(r.physical_units == 0 for r in physical),
        len(demand),
        sum(r.first_choice != r.fulfilled_variant for r in demand),
        sum(START <= r.day < STOP for r in o.returns),
        sum(r.restocked and START <= r.day < STOP for r in o.returns),
        sum(r.received_units for r in o.receipts if START <= r.day < STOP),
        len({r.day for r in h.deferred_orders if START <= r.day < STOP}),
        min(r.cash_cents for r in o.cash if START <= r.day < STOP),
    )
    return summary, tuple(r.visits for r in h.traffic)


def compare(case: tuple[int, int]) -> list[Summary]:
    seed, index = case
    rows = []
    visits = None
    for mode in ("ordinary", "no_returns", "refund_only"):
        row, traffic = measure(seed, index, mode)
        if visits is not None and (visits != traffic or row.variant_days != rows[0].variant_days):
            raise ValueError(f"mismatched store {index}")
        if (mode != "ordinary" and row.restocked) or (mode == "no_returns" and row.returns):
            raise ValueError(f"return control failed for {index}")
        visits = traffic
        rows.append(row)
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stores", type=int, default=32)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--workers", type=int, default=1)
    args = parser.parse_args()
    if min(args.stores, args.workers) < 1:
        parser.error("stores and workers must be positive")
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        writer = csv.DictWriter(sys.stdout, fieldnames=["seed", *Summary.__annotations__])
        writer.writeheader()
        for rows in pool.map(compare, ((args.seed, i) for i in range(args.stores))):
            writer.writerows({"seed": args.seed, **asdict(row)} for row in rows)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
