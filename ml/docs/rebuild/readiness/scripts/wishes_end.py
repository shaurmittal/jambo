# ruff: noqa: ANN001, ANN201, ANN202, E501
"""What becomes of everybody who wants a shoe, and whether it was there, by year. Older shops, open four years.

PYTHONPATH=src:. python docs/rebuild/readiness/scripts/wishes_end.py RUN-SEED [RUN-SEED ...]
"There" goes by the evening before. Of each visit only the first wish counts.
"""

import sys

import polars as pl

from arithmetic.check import ROOT
from jambo_ml.simulate.world.new_openings import is_new_opening


def one_run(run):
    seed, key = int(run.split("-")[1]), ["store_id", "variant_id"]
    seen, hidden = (ROOT / run / x / f"synthetic_{x}_" for x in ("observed", "hidden"))
    shut = set(pl.read_parquet(f"{hidden}closings.parquet")["store_id"])
    days = pl.read_parquet(f"{seen}store_days.parquet", columns=["store_id", "day"])
    first = days["day"].min()
    ids = [s for s in days["store_id"].unique() if s not in shut and not is_new_opening(seed, s)]
    ours = pl.col("store_id").is_in(ids)

    def wishes(name, place, wanted, end):
        # A visit is in several tables. The one with the lowest place says what was wanted.
        return (
            pl.scan_parquet(f"{hidden}{name}.parquet")
            .filter(ours, pl.col("event_id").str.contains(r"/visit-\d+$"))
            .select(
                "store_id",
                "event_id",
                variant_id=pl.col(wanted),
                end=end,
                place=pl.lit(place),
                day=pl.col("event_id").str.slice(0, 10).str.to_date(),
            )
        )

    got = pl.col("fulfilled_variant")
    bought = (
        pl.when(got == pl.col("first_choice"))
        .then(pl.lit("bought it"))
        .when(got.is_not_null())
        .then(pl.lit("bought another"))
        .otherwise(pl.lit("asked, got nothing"))
    )
    wall = (
        pl.when(pl.col("asked_for").is_null())
        .then(pl.lit("not on the wall, left"))
        .otherwise(pl.lit("not on the wall, asked for another"))
    )
    all_ = pl.concat(
        [
            wishes("not_on_the_wall", 1, "wanted", wall),
            wishes("walked_out", 2, "wanted", pl.lit("walked out")),
            wishes("outcomes", 3, "first_choice", bought),
            wishes("not_served", 4, "wanted", pl.col("why")),
        ]
    )
    all_ = all_.sort("place").unique(["store_id", "event_id"], keep="first").collect()
    shoe = pl.concat_str("style_id", pl.lit("/"), "color").alias("shoe")
    catalog = pl.read_parquet(f"{seen}catalog.parquet").select(*key, shoe).unique(key)
    stock = (
        pl.scan_parquet(f"{hidden}balances.parquet")
        .filter(ours)
        .select(*key, day=pl.col("day") + pl.duration(days=1), units="physical_units")
        .collect()
    )
    whole = (
        stock.join(catalog, on=key)
        .group_by("store_id", "shoe", "day")
        .agg(sizes=(pl.col("units") > 0).sum())
    )
    dropped = (
        pl.read_parquet(f"{hidden}range_drops.parquet")
        .group_by("store_id", shoe)
        .agg(dropped=pl.col("day").min())
    )
    t = all_.join(catalog, on=key, how="left").join(stock, on=[*key, "day"], how="left")
    t = t.join(whole, on=["store_id", "shoe", "day"], how="left").join(
        dropped, on=["store_id", "shoe"], how="left"
    )
    shelf = (
        pl.when(pl.col("units") > 0)
        .then(pl.lit("the size is there"))
        .when(pl.col("sizes") > 0)
        .then(pl.lit("the shoe is there, the size is not"))
        .when(pl.col("dropped") <= pl.col("day"))
        .then(pl.lit("no size there, the owner dropped it"))
        .otherwise(pl.lit("no size there, not dropped"))
    )
    # Whoever has nothing new after the first year never takes in a shoe.
    new = pl.read_parquet(f"{seen}catalog.parquet").filter(
        (pl.col("launch_day") - first).dt.total_days() > 364
    )
    never = ~pl.col("store_id").is_in(new["store_id"].unique().to_list())
    year = 1 + (pl.col("day") - first).dt.total_days() // 364
    t = t.with_columns(never=never, run=pl.lit(run), shelf=shelf, year=year)
    return t.filter(pl.col("year") <= 4)


if __name__ == "__main__":
    t = pl.concat([one_run(x) for x in sys.argv[1:]])
    shop = ["run", "store_id", "year"]
    for name, part in (
        ("take in new shoes", t.filter(~pl.col("never"))),
        ("never do", t.filter("never")),
    ):
        n = part.select("run", "store_id").unique().height
        print(f"\n{n} shops that {name}. Of 100 who want a shoe, mean of the shops:")
        for what in ("end", "shelf"):
            share = (
                part.group_by(*shop, what)
                .len()
                .with_columns(x=pl.col("len") * 100 / pl.col("len").sum().over(shop))
            )
            with pl.Config(tbl_rows=-1, fmt_str_lengths=60):
                print(
                    share.group_by("year", what)
                    .agg((pl.col("x").sum() / n).round(1))
                    .sort("year")
                    .pivot(on="year", index=what, values="x")
                    .sort(what)
                )
