"""Reproducible V2 offer preparation workload. Emit menu snapshots to stdout."""

import sys
from datetime import date, timedelta
from statistics import median
from time import perf_counter

from .business import business
from .catalog import catalog
from .choice import prepare
from .promotions import prices
from .shopper import preferences


def run() -> int:
    start = date(2026, 1, 1)
    variants = 0
    for i in range(6):
        store = business(42, i)
        rows = catalog(42, store, start)
        policy = preferences(42, store)
        for j in range(60):
            day = start + timedelta(days=j)
            p = prices(store.store_id, day, rows)
            menu = prepare(42, store, day, rows, policy, discounts=p.discounts)
            print(repr(menu))
            variants += len(p.cents)
    return variants


if __name__ == "__main__":
    times = []
    for _ in range(3):
        t = perf_counter()
        n = run()
        times.append(perf_counter() - t)
    print(f"{n} variant-days per run, median {median(times):.3f}s", file=sys.stderr)
