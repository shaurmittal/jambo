# ruff: noqa: ANN001, ANN201
"""How many shops close, by year, age and size, beside the Census figures (R4-037, R4-038, R4-068).

READY_RUNS=a,b,c PYTHONPATH=src:docs/rebuild/readiness/scripts python .../closings.py
"""

import json
from math import sqrt

import polars as pl
from common import KEY, ROOT, RUNS, first_day, hidden, table

from jambo_ml.simulate.world.costs_of_sales import is_new_opening


def chance(k, n, z=1.645):
    """What k of n can come from, in 90 of 100 cases (Wilson)."""
    if not n:
        return "none"
    p, d = k / n, 1 + z * z / n
    middle, half = p + z * z / (2 * n), z * sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    low, high = (middle - half) / d, (middle + half) / d
    return f"{k} of {n} ({100 * p:.0f}%, {100 * low:.0f} to {100 * high:.0f})"


def seed_of(run):
    found = json.loads((ROOT / run / "manifest.json").read_text())
    return found["seed"] if "seed" in found else found["settings"]["seed"]


seeds = {run: seed_of(run) for run in RUNS}
shops = first_day().select(*KEY, "start")
new = [is_new_opening(seeds[r], s) for r, s in shops.select(KEY).rows()]
shops = shops.with_columns(new=pl.Series(new))
sold = table("sales").select(*KEY, "day", "paid_cents").collect().join(shops, on=KEY)
sold = sold.with_columns(n=(pl.col("day") - pl.col("start")).dt.total_days())
year = (
    sold.filter(pl.col("n") < 364)
    .group_by(KEY)
    .agg(dollars=pl.col("paid_cents").sum() / 100, last=pl.col("n").max() + 1)
)
shops = shops.join(year, on=KEY, how="left").with_columns(
    small=(pl.col("dollars") * 364 / pl.col("last")).fill_null(0) < 250_000
)
gone = hidden("closings")
if gone is None:
    shops = shops.with_columns(after=pl.lit(None, pl.Int64))
else:
    gone = gone.select(*KEY, gone="day").collect()
    shops = shops.join(gone, on=KEY, how="left").with_columns(
        after=(pl.col("gone") - pl.col("start")).dt.total_days()
    )
print("| Closed | First year | Second year, of those still open |")
print("| --- | ---: | ---: |")
groups = {
    "All": pl.lit(True),
    "New openings": pl.col("new"),
    "Older shops": ~pl.col("new"),
    "Older, under $250,000": ~pl.col("new") & pl.col("small"),
    "Older, from $250,000": ~pl.col("new") & ~pl.col("small"),
}
for name, which in groups.items():
    part = shops.filter(which)
    first = part.filter(pl.col("after") < 364).height
    second = part.filter(pl.col("after") >= 364).height
    print(f"| {name} | {chance(first, part.height)} | {chance(second, part.height - first)} |")
