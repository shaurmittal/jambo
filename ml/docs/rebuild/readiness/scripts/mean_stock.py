# ruff: noqa: ANN001, ANN201, E501
"""Turns over the mean stock of the year and over its last look, and each year against the one before.

PYTHONPATH=src:. python docs/rebuild/readiness/scripts/mean_stock.py RUN-SEED [RUN-SEED ...]
Stock as it truly was, at cost, every 14 days. A year counts for shops that were open all of it.
"""

import sys

import polars as pl

from arithmetic.check import ROOT
from jambo_ml.simulate.world.new_openings import is_new_opening


def one_run(run):
    key, seed = ["store_id", "variant_id"], int(run.split("-")[1])
    seen, hidden = (ROOT / run / x / f"synthetic_{x}_" for x in ("observed", "hidden"))
    start = pl.read_parquet(f"{seen}store_days.parquet", columns=["day"])["day"].min()
    cost = pl.scan_parquet(f"{seen}catalog.parquet").select(*key, "cost_cents").unique(key)
    day = (pl.col("day") - start).dt.total_days()
    year = (1 + day // 364).alias("year")
    stock = (
        pl.scan_parquet(f"{hidden}balances.parquet")
        .filter(day % 14 == 0)
        .join(cost, on=key)
        .group_by("store_id", "day")
        .agg(c=(pl.col("physical_units").clip(0) * pl.col("cost_cents")).sum())
        .with_columns(year)
        .group_by("store_id", "year")
        .agg(mean=pl.col("c").mean(), last=pl.col("c").sort_by("day").last(), looks=pl.len())
        .filter(pl.col("looks") == 26)
    )
    sold = (
        pl.scan_parquet(f"{seen}sales.parquet")
        .join(cost, on=key)
        .with_columns(year)
        .group_by("store_id", "year")
        .agg(sold=(pl.col("units") * pl.col("cost_cents")).sum())
    )
    t = stock.join(sold, on=["store_id", "year"]).collect().with_columns(run=pl.lit(run))
    return t.with_columns(
        new=pl.Series([is_new_opening(seed, x) for x in t["store_id"]], dtype=pl.Boolean)
    )


if __name__ == "__main__":
    t = pl.concat([one_run(x) for x in sys.argv[1:]])
    of = pl.col("sold") / pl.col("mean")
    parts = [of.quantile(q).alias(n) for q, n in ((0.25, "q1"), (0.5, "on_mean"), (0.75, "q3"))]
    last = (pl.col("sold") / pl.col("last")).median().alias("on_last")
    print(t.group_by("new", "year").agg(pl.len(), *parts, last).sort("new", "year"))
    was = t.with_columns(pl.col("year") + 1)
    both = t.join(was, on=["run", "store_id", "year"], suffix="_was")
    ratio = [
        (pl.col(x) / pl.col(x + "_was")).quantile(q).alias(f"{x} {q}")
        for x in ("sold", "mean")
        for q in (0.25, 0.5, 0.75)
    ]
    print(
        "Against the year before:",
        both.group_by("new", "year").agg(pl.len(), *ratio).sort("new", "year"),
    )
