"""Shortcuts a model could take: does anything a shop can see give away what is hidden?

    uv run python scripts/realism_rebuild/leak_probes.py DATASET

DATASET is a folder with `observed/` and `hidden/` (as `base_sample.py` writes). Six probes of one
dataset, each a line of output. They look for a generator's fingerprints: counters with gaps where
hidden events happen, numbers in a name that follow demand, rows known before they happen. A probe
that finds nothing shows only that this shortcut is not there. The hidden tables are read.
"""

import sys
from datetime import date
from pathlib import Path

import polars as pl


def read(folder: Path, part: str, name: str) -> pl.DataFrame:
    return pl.read_parquet(folder / part / f"synthetic_{part}_{name}.parquet")


def rank_corr(table: pl.DataFrame, a: str, b: str) -> float:
    return table.select(pl.corr(a, b, method="spearman")).item()


def main(folder: Path) -> None:
    names = sorted(p.name[len("synthetic_observed_") : -8] for p in (folder / "observed").glob("*"))

    # 1. One counter over the observed rows of a shop: a gap would count hidden events.
    rows = []
    for name in names:
        table = read(folder, "observed", name)
        if {"sequence", "store_id"} <= set(table.columns):
            rows.append(table.select("store_id", "sequence", pl.lit(name).alias("table")))
    counted = pl.concat(rows)
    for shop in sorted(counted["store_id"].unique()):
        mine = counted.filter(pl.col("store_id") == shop).sort("sequence")
        steps = mine["sequence"].diff().drop_nulls()
        print(
            f"1. {shop}: {mine.height:,} observed rows, numbers 1 to {mine['sequence'].max():,}, "
            f"{(steps > 1).sum()} gaps, {(steps == 0).sum()} numbers used twice"
        )

    # 2. A row known before it happened, or dated after it is known.
    for name in names:
        table = read(folder, "observed", name)
        if {"at", "available_at"} <= set(table.columns):
            early = table.filter(pl.col("available_at") < pl.col("at")).height
            late = table.filter(pl.col("available_at") > pl.col("at")).height
            if early or late:
                print(f"2. {name}: {early} rows known before they happened, {late} known later")
    print("2. every other observed table: each row is known at the moment it happens")

    # 3. A day's stock record that is written twice.
    again = read(folder, "observed", "snapshots").group_by("variant_id", "day").len()
    twice = again.filter(pl.col("len") > 1).height
    print(f"3. sizes and days with more than one stock record: {twice}")

    # 4. A style's number and how much it is asked for.
    catalog = read(folder, "observed", "catalog").with_columns(
        pl.col("style_id").str.extract(r"(\d+)$").cast(pl.Int64).alias("style_n"),
        pl.col("supplier_id").str.extract(r"(\d+)$").cast(pl.Int64).alias("supplier_n"),
    )
    asked = read(folder, "hidden", "outcomes").group_by("first_choice").len()
    sizes = catalog.join(asked, left_on="variant_id", right_on="first_choice", how="left")
    days = read(folder, "observed", "store_days")["day"]
    first, last = days.min(), days.max()
    assert isinstance(first, date) and isinstance(last, date)
    styles = (
        sizes.group_by("store_id", "style_n", "launch_day")
        .agg(pl.col("len").fill_null(0).sum().alias("asked"))
        .with_columns(
            (pl.lit(last) - pl.max_horizontal(pl.col("launch_day"), pl.lit(first)))
            .dt.total_days()
            .add(1)
            .alias("days")
        )
        .with_columns((pl.col("asked") / pl.col("days")).alias("a_day"))
    )
    for shop in sorted(styles["store_id"].unique()):
        mine = styles.filter(pl.col("store_id") == shop)
        old = mine.filter(pl.col("launch_day") <= first)
        print(
            f"4. {shop}: a style's number against what is asked a day, rank correlation "
            f"{rank_corr(mine, 'style_n', 'a_day'):+.2f} over {mine.height} styles, "
            f"{rank_corr(old, 'style_n', 'a_day'):+.2f} over the {old.height} there from the start"
        )

    # 5. A supplier's number and the share of its pairs that never come.
    plans = (
        read(folder, "hidden", "delivery_plans")
        .with_columns(
            pl.col("order_id").str.replace(r"^\d{4}-\d{2}-\d{2}/", "").alias("variant_id")
        )
        .join(catalog.select("variant_id", "supplier_n"), on="variant_id")
        .group_by("supplier_n")
        .agg(pl.col("units_to_cancel").sum(), pl.col("units_to_receive").sum())
        .with_columns((pl.col("units_to_cancel") + pl.col("units_to_receive")).alias("units"))
        .filter(pl.col("units") >= 100)
        .with_columns((pl.col("units_to_cancel") / pl.col("units")).alias("share"))
    )
    print(
        f"5. a supplier's number against the share it cancels: rank correlation "
        f"{rank_corr(plans, 'supplier_n', 'share'):+.2f} over {plans.height} suppliers"
    )

    # 6. The order of a style's rows in the catalog and which sizes are wanted.
    order = sizes.with_columns(
        pl.col("sequence").rank().over("store_id", "style_id", "color").alias("row"),
        pl.col("variant_id").rank().over("store_id", "style_id", "color").alias("by_name"),
    )
    print(
        f"6. catalog rows within a colour are in the order of their names: rank correlation "
        f"{rank_corr(order, 'row', 'by_name'):+.2f}"
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
