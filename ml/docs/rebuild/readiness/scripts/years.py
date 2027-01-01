# ruff: noqa: ANN001, ANN003, ANN201, ANN202, B023, B905, E501, E731, E741
"""Is the second year like the first? The same half of the year, one year later, shops still open."""

import polars as pl
from common import KEY, first_day, hidden, show, table

days = first_day()
half = ((pl.col("day") - pl.col("start")).dt.total_days() // 182).alias("half")


def per(frame, what, name):
    return frame.join(days, on=KEY).with_columns(half).group_by(*KEY, "half").agg(what.alias(name))


cost = table("catalog").select(*KEY, "variant_id", "cost_cents").collect()
stock = (
    table("snapshots")
    .filter(pl.col("day").dt.day() == 1)
    .collect()
    .join(cost, on=[*KEY, "variant_id"])
)
on = stock.group_by(*KEY, "day").agg(
    stock=(pl.col("recorded_units").clip(0) * pl.col("cost_cents")).sum(),
    sizes=(pl.col("recorded_units") > 0).sum(),
)
parts = [
    per(hidden("traffic").collect(), pl.col("visits").sum(), "visits"),
    per(hidden("stayed_home").collect(), pl.col("visits").sum(), "stayed_home"),
    per(hidden("outcomes").collect().with_columns(day=pl.col("at").dt.date()), pl.len(), "asked"),
    per(table("sales").collect(), pl.col("paid_cents").sum() / 100, "takings"),
    per(on, pl.col("stock").mean() / 100, "stock_at_cost"),
    per(on, pl.col("sizes").mean(), "sizes_in_stock"),
    per(
        table("purchase_orders").collect(),
        (pl.col("units") * pl.col("unit_cost_cents")).sum() / 100,
        "ordered",
    ),
    per(table("cash").collect(), pl.col("cash_cents").sort_by("day").last() / 100, "bank_at_end"),
]
d = parts[0]
for p in parts[1:]:
    d = d.join(p, on=[*KEY, "half"], how="left").fill_null(0)
d = d.with_columns(set_out=pl.col("visits") + pl.col("stayed_home"))
whole = days.filter(pl.col("end") >= pl.col("start") + pl.duration(days=727)).select(KEY)
print("shops", days.height, "open for the whole two years", whole.height)
names = ["set_out", "visits", "asked", "takings", "stock_at_cost", "sizes_in_stock", "ordered"]
for a, b in ((0, 2), (1, 3)):
    x = (
        d.join(whole, on=KEY)
        .filter(pl.col("half") == a)
        .join(d.filter(pl.col("half") == b), on=KEY, suffix="_2")
    )
    show(
        f"Half-year {b + 1} against half-year {a + 1}: middle of the shops' ratios, and how many of {x.height} fell",
        pl.DataFrame(
            [
                {
                    "what": n,
                    "ratio": x.select((pl.col(n + "_2") / pl.col(n)).median()).item(),
                    "fell": x.select((pl.col(n + "_2") < pl.col(n)).sum()).item(),
                }
                for n in names
            ]
        ),
    )
