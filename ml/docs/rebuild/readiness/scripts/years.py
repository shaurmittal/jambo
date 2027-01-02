# ruff: noqa: ANN001, ANN201, E501
"""Year by year: who closes, of those open at its start, and the takings of those who lived to the end.

PYTHONPATH=src:. python docs/rebuild/readiness/scripts/years.py RUN-SEED [RUN-SEED ...]
"""

import sys

import polars as pl

from arithmetic.check import ROOT
from jambo_ml.simulate.world.new_openings import is_new_opening


def one_run(run):
    seen, hidden = ROOT / run / "observed", ROOT / run / "hidden"
    days = pl.read_parquet(
        seen / "synthetic_observed_store_days.parquet", columns=["store_id", "day"]
    )
    start = days["day"].min()
    n = (pl.col("day") - start).dt.total_days()
    shut = pl.read_parquet(hidden / "synthetic_hidden_closings.parquet").select("store_id", shut=n)
    shops = days.select("store_id").unique().join(shut, on="store_id", how="left")
    sold = (
        pl.scan_parquet(seen / "synthetic_observed_postings.parquet")
        .filter(pl.col("kind") == "sale")
        .group_by("store_id", y=n // 364)
        .agg(c=pl.col("cents").sum())
        .filter(pl.col("y") < 4)
        .collect()
        .pivot(on="y", index="store_id", values="c")
    )
    t = shops.join(sold, on="store_id", how="left")
    seed = int(run.split("-")[1])
    new = pl.Series([is_new_opening(seed, x) for x in t["store_id"]], dtype=pl.Boolean)
    return t.with_columns(new=new).select("new", "shut", *map(str, range(4)))


if __name__ == "__main__":
    t = pl.concat([one_run(x) for x in sys.argv[1:]])
    end = pl.col("shut").fill_null(10**6)
    for name, part in (
        ("older", t.filter(~pl.col("new"))),
        ("older, under $400,000 in year one", t.filter(~pl.col("new"), pl.col("0") < 400_000_00)),
        ("new", t.filter("new")),
    ):
        print(f"\n{name}: {part.height} shops")
        for y in range(4):
            there = part.filter(end >= 364 * y)
            gone = there.filter(end < 364 * (y + 1))
            line = f"year {y + 1}: closed {gone.height} of {there.height}"
            if y:
                r = there.filter(end >= 364 * (y + 1)).select(
                    x=pl.col(str(y)) / pl.col(str(y - 1))
                )["x"]
                line += (
                    f"; takings against the year before {r.quantile(0.25):.2f} {r.median():.2f} {r.quantile(0.75):.2f} ({r.len()} shops)"
                    if r.len()
                    else ""
                )
            print(line)
        lived = part.filter(end >= 364 * 4).select(x=(pl.col("3") / pl.col("1")) ** 0.5)["x"]
        if lived.len():
            print(
                f"open all four years: {lived.len()}, a year from the second to the fourth {lived.quantile(0.25):.2f} {lived.median():.2f} {lived.quantile(0.75):.2f}"
            )
