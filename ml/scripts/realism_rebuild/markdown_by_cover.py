"""By shoe: what the owner's markdowns gained, by the weeks of stock at the first cut.

    uv run python /path/to/markdown_by_cover.py WITH WITHOUT

WITH and WITHOUT are two dataset folders made with base_sample.py from the same seed, shops and
days, the second with markdowns=false. A shoe is all sizes of a style in a colour. Shoes first cut
on the first evening are left out. Also what was ordered of a shoe after its first cut. Read-only.
"""

import sys
from datetime import timedelta
from pathlib import Path

import polars as pl


def table(folder: str, name: str) -> pl.DataFrame:
    return pl.read_parquet(Path(folder) / "observed" / f"synthetic_observed_{name}.parquet")


with_, without = sys.argv[1], sys.argv[2]
vk = ["store_id", "variant_id"]
cat = table(with_, "catalog").select(*vk, "style_id", "color", "cost_cents")
key = ["store_id", "style_id", "color"]
cuts = table(with_, "price_changes").filter(pl.col("discount_bps") > 0)
theirs = table(without, "price_changes").filter(pl.col("discount_bps") > 0)
own = cuts.join(theirs.select(*vk, "day"), on=[*vk, "day"], how="anti").join(cat, on=vk)
first_day = table(with_, "store_days")["day"].min()
first = own.group_by(key).agg(
    pl.col("day").min().alias("first_cut"), pl.col("discount_bps").min().alias("first_bps")
)
first = first.filter((pl.col("first_cut") - first_day).dt.total_days() > 1)
snap = table(with_, "snapshots")
ucol = [c for c in snap.columns if "unit" in c][0]


def money(folder: str, end: str) -> tuple[pl.DataFrame, pl.DataFrame]:
    s = table(folder, "sales").join(cat, on=vk).join(first, on=key)
    s = s.group_by(key).agg(
        pl.col("units").sum().alias(f"sold{end}"),
        pl.col("paid_cents").sum().alias(f"paid{end}"),
        (pl.col("units") * pl.col("cost_cents")).sum().alias(f"cogs{end}"),
        (pl.col("units") * (pl.col("day") > pl.col("first_cut"))).sum().alias(f"sold_after{end}"),
        (
            pl.col("units")
            * (
                (pl.col("day") <= pl.col("first_cut"))
                & (pl.col("day") > pl.col("first_cut") - timedelta(days=28))
            )
        )
        .sum()
        .alias(f"sold28{end}"),
    )
    b = table(folder, "purchase_orders").join(cat, on=vk).join(first, on=key)
    b = b.group_by(key).agg(
        pl.col("units").sum().alias(f"bought{end}"),
        (pl.col("units") * pl.col("cost_cents")).sum().alias(f"bcost{end}"),
        (pl.col("units") * (pl.col("day") > pl.col("first_cut"))).sum().alias(f"bought_after{end}"),
    )
    return s, b


hand = (
    snap.join(cat, on=vk)
    .join(first, on=key)
    .filter(pl.col("day") == pl.col("first_cut"))
    .group_by(key)
    .agg(pl.col(ucol).sum().alias("on_hand"))
)
shoes = first
for fr in (*money(with_, ""), *money(without, "_w"), hand):
    shoes = shoes.join(fr, on=key, how="left")
shoes = shoes.with_columns(pl.exclude(*key, "first_cut").fill_null(0))
shoes = shoes.with_columns(
    pl.when(pl.col("sold28") > 0)
    .then(pl.col("on_hand") / (pl.col("sold28") / 4))
    .otherwise(999.0)
    .alias("weeks"),
    ((pl.col("paid") - pl.col("cogs")) - (pl.col("paid_w") - pl.col("cogs_w"))).alias("gain_cost"),
    ((pl.col("paid") - pl.col("bcost")) - (pl.col("paid_w") - pl.col("bcost_w"))).alias(
        "gain_nothing"
    ),
)
lab = ["under 4", "4-8", "8-16", "16-32", "over 32", "nothing sold in 28 days"]
shoes = shoes.with_columns(
    pl.col("weeks").cut([4, 8, 16, 32, 998], labels=lab).alias("weeks of stock at the first cut")
)
out = (
    shoes.group_by("weeks of stock at the first cut")
    .agg(
        pl.len().alias("shoes"),
        pl.col("on_hand").sum(),
        pl.col("sold_after").sum(),
        pl.col("sold_after_w").sum(),
        (pl.col("gain_cost").sum() / 100).round().alias("gain at cost"),
        (pl.col("gain_nothing").sum() / 100).round().alias("gain at nothing"),
        (pl.col("gain_cost") > 0).sum().alias("up at cost"),
        (pl.col("gain_nothing") > 0).sum().alias("up at nothing"),
        pl.col("bought_after").sum(),
        pl.col("bought_after_w").sum(),
    )
    .sort("weeks of stock at the first cut")
)
with pl.Config(tbl_cols=14, tbl_width_chars=230, tbl_rows=20):
    print(out)
    print(
        shoes.select(
            pl.len(),
            pl.col("on_hand").sum(),
            pl.col("bought_after").sum(),
            pl.col("bought_after_w").sum(),
            (pl.col("bought_after") > 0).sum().alias("shoes reordered after cut"),
        )
    )
