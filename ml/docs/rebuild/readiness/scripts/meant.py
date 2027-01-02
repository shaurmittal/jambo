# ruff: noqa: ANN001, ANN201, E501, SLF001
"""Does an owner end up with the weeks of stock that they mean to hold? Older shops, at cost.

PYTHONPATH=src:. python docs/rebuild/readiness/scripts/meant.py 364 RUN-SEED [RUN-SEED ...]
"""

import sys
from datetime import timedelta
from types import SimpleNamespace

import polars as pl
from jambo_ml.simulate.world.settled_stock import SOLD_OF_ASKED, settled_weeks

from arithmetic.check import ROOT
from jambo_ml.simulate import assembly
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import options_with
from jambo_ml.simulate.world.catalog_habits import catalog_habits
from jambo_ml.simulate.world.new_openings import is_new_opening


def meant(seed, store):
    options = options_with([], REBUILT)
    demand = assembly._demand_habits(seed, SimpleNamespace(store_id=store), options)
    habits = catalog_habits(
        seed, store, appeal_spread=demand.appeal_spread, many_suppliers=options.many_suppliers
    )
    return settled_weeks(habits.cover_weeks, of_sales=True) / SOLD_OF_ASKED


def one_run(run, after):
    seed, key = int(run.split("-")[1]), ["store_id", "variant_id"]
    seen, hidden = (ROOT / run / x / f"synthetic_{x}_" for x in ("observed", "hidden"))
    start = pl.read_parquet(f"{seen}store_days.parquet", columns=["day"])["day"].min()
    cost = pl.scan_parquet(f"{seen}catalog.parquet").select(*key, "cost_cents").unique(key)
    day = (pl.col("day") - start).dt.total_days()
    worth = pl.col("physical_units").clip(0) * pl.col("cost_cents")
    stock = (
        pl.scan_parquet(f"{hidden}balances.parquet")
        .filter(day.is_in([0, after]))
        .join(cost, on=key)
        .group_by("store_id")
        .agg(first=worth.filter(day == 0).sum(), last=worth.filter(day == after).sum())
    )
    sold = (
        pl.scan_parquet(f"{seen}sales.parquet")
        .filter(
            pl.col("day") > start + timedelta(after - 364),
            pl.col("day") <= start + timedelta(after),
        )
        .join(cost, on=key)
        .group_by("store_id")
        .agg(sold=(pl.col("units") * pl.col("cost_cents")).sum())
    )
    for x in (
        stock.join(sold, on="store_id").filter(pl.col("last") > 0).collect().iter_rows(named=True)
    ):
        if not is_new_opening(seed, x["store_id"]):
            weeks = 52 / x["sold"]
            yield meant(seed, x["store_id"]), weeks * x["first"], weeks * x["last"]


if __name__ == "__main__":
    rows = [x for run in sys.argv[2:] for x in one_run(run, int(sys.argv[1]))]
    t = pl.DataFrame(rows, schema=["meant", "first_day", "after"], orient="row")
    print(f"{t.height} shops. Agreement with what they mean to hold:")
    print(t.select(pl.corr("meant", x, method="spearman").alias(x) for x in ("first_day", "after")))
    band = 1 + sum((pl.col("meant") > x).cast(pl.Int8) for x in (10, 15, 20))
    grew = (pl.col("after") / pl.col("first_day")).median()
    print(t.group_by(band=band).agg(pl.len(), pl.all().median(), grew=grew).sort("band"))
