"""Where the owner's markdowns win or lose, item by item, from two datasets of the same shops.

    uv run python /path/to/markdown_split.py WITH WITHOUT

WITH and WITHOUT are two dataset folders made with base_sample.py from the same seed, shops and
days, the second with markdowns=false. Offers (campaigns) are in both, so what differs is the
owner's markdowns. Each item (a size of a shoe) is put in one of two groups: first marked down on
the evening of the first day, or not. For each group: the units sold and sold at a discount in both
runs, and what the markdowns gained, with the pairs that were not sold counted at cost and at
nothing. Then the days on which most items get their first discount. Read-only.
"""

import sys
from pathlib import Path

import polars as pl


def table(folder: Path, name: str) -> pl.DataFrame:
    return pl.read_parquet(folder / "observed" / f"synthetic_observed_{name}.parquet")


def main(argv: list[str]) -> None:
    with_, without = Path(argv[0]), Path(argv[1])
    key = ["store_id", "variant_id"]
    cuts = table(with_, "price_changes").filter(pl.col("discount_bps") > 0)
    theirs = table(without, "price_changes").filter(pl.col("discount_bps") > 0)
    # A discount on a day when the other run has one on the same item is an offer.
    own = cuts.join(theirs.select(*key, "day"), on=[*key, "day"], how="anti")
    first_day = table(with_, "store_days")["day"].min()
    first = own.group_by(key).agg(pl.col("day").min().alias("first_cut"))
    early = first.filter((pl.col("first_cut") - first_day).dt.total_days() <= 1).select(key)
    early = early.with_columns(pl.lit("cut on the first evening").alias("group"))
    cost = table(with_, "catalog").select(*key, "cost_cents")

    def sold(folder: Path, end: str) -> pl.DataFrame:
        return (
            table(folder, "sales")
            .group_by(key)
            .agg(
                pl.col("units").sum().alias(f"sold{end}"),
                pl.col("paid_cents").sum().alias(f"paid{end}"),
                (pl.col("units") * (pl.col("discount_bps") > 0)).sum().alias(f"off{end}"),
            )
        )

    def bought(folder: Path, end: str) -> pl.DataFrame:
        orders = table(folder, "purchase_orders")
        return orders.group_by(key).agg(pl.col("units").sum().alias(f"bought{end}"))

    both = cost
    for frame in (sold(with_, ""), sold(without, "_w"), bought(with_, ""), bought(without, "_w")):
        both = both.join(frame, on=key, how="left")
    both = both.join(early, on=key, how="left").with_columns(
        pl.col("group").fill_null("the rest"), pl.exclude(*key, "group").fill_null(0)
    )
    more_paid = pl.col("paid") - pl.col("paid_w")
    split = (
        both.group_by("group")
        .agg(
            pl.len().alias("items"),
            pl.col("sold").sum(),
            pl.col("sold_w").sum().alias("sold without"),
            pl.col("off").sum().alias("at a discount"),
            pl.col("off_w").sum().alias("at a discount without"),
            (more_paid.sum() / 100).round().alias("more paid"),
            ((more_paid - (pl.col("sold") - pl.col("sold_w")) * pl.col("cost_cents")).sum() / 100)
            .round()
            .alias("gain, unsold at cost"),
            (
                (more_paid - (pl.col("bought") - pl.col("bought_w")) * pl.col("cost_cents")).sum()
                / 100
            )
            .round()
            .alias("gain, unsold at nothing"),
        )
        .sort("group")
    )
    with pl.Config(tbl_cols=12, tbl_width_chars=200):
        print(split)
        days = first.group_by("first_cut").agg(pl.len().alias("items first cut"))
        print(days.sort("items first cut", descending=True).head(5))
        months = (
            table(with_, "sales")
            .filter(pl.col("discount_bps") > 0)
            .join(early, on=key, how="left")
            .with_columns(
                pl.col("group").fill_null("the rest"), pl.col("day").dt.strftime("%Y-%m").alias("m")
            )
            .group_by("group", "m")
            .agg(pl.col("units").sum())
            .pivot(on="m", index="group", values="units", sort_columns=True)
        )
        print("units sold at a discount (offers too), by month")
        print(months.sort("group"))


if __name__ == "__main__":
    main(sys.argv[1:])
