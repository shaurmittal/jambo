# ruff: noqa: ANN001, ANN201, E501
"""The shoe is there and the size is not: is it on its way, given up, or did nobody order it?

PYTHONPATH=src:.:docs/rebuild/readiness/scripts python docs/rebuild/readiness/scripts/empty_size.py RUN-SEED ...
Older shops, open four years. On its way: ordered and not yet arrived or cancelled, the evening before.
"""

import sys

import polars as pl
from wishes_end import one_run

from arithmetic.check import ROOT

KEY = ["store_id", "variant_id"]


def states(run):
    t = one_run(run)
    seen, hidden = (ROOT / run / x / f"synthetic_{x}_" for x in ("observed", "hidden"))
    orders = pl.read_parquet(f"{seen}purchase_orders.parquet").select(
        *KEY, "order_id", ordered="day"
    )
    ends = (
        pl.read_parquet(f"{seen}receipts.parquet")
        .group_by(*KEY, "order_id")
        .agg(ended=pl.col("day").max())
    )
    orders = orders.join(ends, on=[*KEY, "order_id"], how="left")
    first = pl.col("day").min()
    empty = (
        t.filter(pl.col("shelf") == "the shoe is there, the size is not")
        .select(*KEY, "day", "dropped")
        .unique()
    )
    o = empty.join(orders, on=KEY, how="left").with_columns(
        open=(pl.col("ordered") < pl.col("day"))
        & (pl.col("ended").is_null() | (pl.col("ended") >= pl.col("day")))
    )
    o = o.group_by(*KEY, "day").agg(
        open=pl.col("open").any().fill_null(False),
        last=pl.col("ordered").filter(pl.col("ordered") < pl.col("day")).max(),
    )
    had = (
        pl.scan_parquet(f"{hidden}balances.parquet")
        .filter(pl.col("physical_units") > 0)
        .select(*KEY, held="day")
        .collect()
        .sort("held")
    )
    o = o.sort("day").join_asof(
        had,
        left_on="day",
        right_on="held",
        by=KEY,
        strategy="backward",
        allow_exact_matches=False,
        check_sortedness=False,
    )
    t = t.join(o, on=[*KEY, "day"], how="left")
    gone = (pl.col("day") - pl.col("held")).dt.total_days()
    return (
        t.with_columns(
            gone=gone,
            state=pl.when(pl.col("shelf") != "the shoe is there, the size is not")
            .then(pl.lit("(not this case)"))
            .when(pl.col("dropped") < pl.col("day"))
            .then(pl.lit("the owner had dropped the shoe"))
            .when("open")
            .then(pl.lit("on its way"))
            .when(pl.col("held").is_null())
            .then(pl.lit("never had it since the first day, none on its way"))
            .when(gone <= 14)
            .then(pl.lit("out for two weeks at most, none on its way"))
            .when(gone <= 91)
            .then(pl.lit("out for up to three months, none on its way"))
            .otherwise(pl.lit("out for longer, none on its way")),
        )
        .drop("run")
        .with_columns(run=pl.lit(run), first=first)
    )


if __name__ == "__main__":
    t = pl.concat([states(x) for x in sys.argv[1:]])
    shop = ["run", "store_id", "year"]
    for name, part in (
        ("take in new shoes", t.filter(~pl.col("never"))),
        ("never do", t.filter("never")),
    ):
        n = part.select("run", "store_id").unique().height
        share = (
            part.group_by(*shop, "state")
            .len()
            .with_columns(x=pl.col("len") * 100 / pl.col("len").sum().over(shop))
        )
        print(f"\n{n} shops that {name}. Of 100 who want a shoe, mean of the shops:")
        with pl.Config(tbl_rows=-1, fmt_str_lengths=60):
            print(
                share.group_by("year", "state")
                .agg((pl.col("x").sum() / n).round(1))
                .sort("year")
                .pivot(on="year", index="state", values="x")
                .sort("state")
            )
