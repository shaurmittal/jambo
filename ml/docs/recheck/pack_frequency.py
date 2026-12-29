"""Count a clean subset of one-unit refill opportunities from the saved with-rule runs.

From ml run python docs/recheck/pack_frequency.py. Only the first order of an existing size
before the store's first possible fast decision is eligible. Ignore multi-line style-colour
orders because those may be cartons. Return sales are intentionally not subtracted.
"""

import json
from collections import Counter
from pathlib import Path

import polars as pl
from recount import SEEDS, START, check_run


def measure(folder: Path) -> Counter:
    stores = json.loads((folder / "manifest.json").read_text())["scenario"]["stores"]
    rules = {}
    for shop in stores:
        settings = shop["source"]["resolved"]
        owner = settings["careful_refills"]
        if owner is not None:
            rules[shop["store_id"]] = (owner["proof_days"], settings["supplier_terms"])

    def table(name: str) -> pl.LazyFrame:
        return pl.scan_parquet(folder / "observed" / f"synthetic_observed_{name}.parquet")

    key = ["store_id", "variant_id"]
    items = table("catalog").select(*key, "style_id", "color", "launch_day")
    lines = (
        table("purchase_orders")
        .join(items, on=key, validate="m:1")
        .with_columns(
            first=pl.col("day").min().over(key),
            sizes=pl.len().over("store_id", "day", "style_id", "color"),
        )
        .filter(
            (pl.col("first") == pl.col("day"))
            & (pl.col("launch_day") <= START)
            & (pl.col("sizes") == 1)
            & pl.col("store_id").is_in(list(rules))
        )
        .join(
            table("store_days").select("store_id", "day", "closes_at"),
            on=["store_id", "day"],
            validate="m:1",
        )
        .select(*key, "day", "order_id", "supplier_id", "closes_at", "units")
    )
    sales = table("sales").select(*key, "available_at", sold="units")
    eligible = (
        lines.join(sales, on=key)
        .filter(pl.col("available_at") < pl.col("closes_at"))
        .group_by("store_id", "order_id", "supplier_id", "day", "units")
        .agg(pl.col("sold").sum())
        .filter(pl.col("sold") == 1)
    )
    counts = Counter()
    for sid, _, supplier, day, units, _ in eligible.collect().iter_rows():
        proof, terms = rules[sid]
        if (day - START).days + 1 >= proof:
            continue
        pack = terms[supplier]["pack"]
        if units % pack:
            raise ValueError("Unexpected pack multiple")
        counts[pack, units] += 1
    return counts


if __name__ == "__main__":
    total = Counter()
    for seed in SEEDS:
        total.update(measure(check_run(seed, "with")))
    print("effective_pack eligible_lines over_one at_least_six")
    for size in sorted({1, 6, 12} | {p for p, _ in total}):
        buckets = [(n, c) for (p, n), c in total.items() if p == size]
        print(
            size,
            sum(c for n, c in buckets),
            sum(c for n, c in buckets if n > 1),
            sum(c for n, c in buckets if n >= 6),
        )
