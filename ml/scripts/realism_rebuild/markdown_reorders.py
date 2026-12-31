"""Is a shoe ordered again while it stands marked down?

    uv run python /path/to/markdown_reorders.py WITH WITHOUT

The same two dataset folders as markdown_split.py. Counts the order lines placed for an item that
stands at an owner's markdown on the day of the order, by shop. Read-only.
"""

import sys
from pathlib import Path

import polars as pl


def table(folder: str, name: str) -> pl.DataFrame:
    return pl.read_parquet(Path(folder) / "observed" / f"synthetic_observed_{name}.parquet")


with_, without = sys.argv[1], sys.argv[2]
vk = ["store_id", "variant_id"]
cat = table(with_, "catalog").select(*vk, "style_id", "color", "cost_cents")
pc = table(with_, "price_changes").sort("day", "sequence")
theirs = table(without, "price_changes").filter(pl.col("discount_bps") > 0)
# The state of each item's own markdown on each day it changed. An offer is in the other run too.
pc = pc.join(
    theirs.select(*vk, "day").with_columns(pl.lit(True).alias("offer")), on=[*vk, "day"], how="left"
)
po = table(with_, "purchase_orders").sort("day")
first_day = table(with_, "store_days")["day"].min()
state = pc.select(*vk, "day", "discount_bps", pl.col("offer").fill_null(False))
j = po.join_asof(state.sort("day"), on="day", by=vk, strategy="backward")
j = j.with_columns(pl.col("discount_bps").fill_null(0))
marked = j.filter((pl.col("discount_bps") > 0) & ~pl.col("offer").fill_null(False))
print("order lines:", j.height, "units", j["units"].sum())
print(
    "placed for an item that stands marked down that day (not an offer):",
    marked.height,
    "units",
    marked["units"].sum(),
)
print(
    marked.group_by("store_id")
    .agg(pl.len().alias("lines"), pl.col("units").sum(), pl.col("discount_bps").mean().round())
    .sort("store_id")
)
print(j.group_by("store_id").agg(pl.len().alias("lines"), pl.col("units").sum()).sort("store_id"))
# and sales: units sold at a markdown of pairs... how long does a markdown stand
own = pc.filter((pl.col("discount_bps") > 0) & pl.col("offer").is_null())
ends = pc.filter(pl.col("discount_bps") == 0)
f = own.group_by(vk).agg(pl.col("day").min().alias("cut"))
e = (
    ends.join(f, on=vk)
    .filter(pl.col("day") > pl.col("cut"))
    .group_by(vk)
    .agg(pl.col("day").min().alias("back"))
)
f = f.join(e, on=vk, how="left")
print(
    "items with a markdown:",
    f.height,
    "of which go back to the full price:",
    f["back"].is_not_null().sum(),
)
print(
    f.filter(pl.col("back").is_not_null())
    .select((pl.col("back") - pl.col("cut")).dt.total_days().alias("days marked down"))[
        "days marked down"
    ]
    .describe()
)
print(
    marked.join(cat, on=vk)
    .group_by("store_id", "style_id", "color")
    .agg(
        pl.col("units").sum(),
        pl.col("day").min().alias("first"),
        pl.col("day").max().alias("last"),
        pl.col("discount_bps").max(),
    )
    .sort("units", descending=True)
    .head(12)
)
