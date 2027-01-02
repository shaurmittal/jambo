# ruff: noqa: ANN001, ANN201, E501
"""Does a shop's stock drift up, when, and in which shoes? What truly stood there, not the record.

READY_RUNS=a,b,c PYTHONPATH=src:docs/rebuild/readiness/scripts python .../drift.py
"""

from datetime import date

import polars as pl
from common import KEY, V, hidden, show, table

from jambo_ml.simulate.world.new_openings import is_new_opening

LATER = (0, 90, 181, 273, 364, 546, 728)
SHOE = [*KEY, "style_id", "color"]


def middle(name):
    return pl.col(name).median()


def main():
    days = table("store_days").select(*KEY, "day").collect()
    start = days["day"].min()
    shops = days.group_by(KEY).agg(end=pl.col("day").max())
    seed = pl.col("run_id").str.extract(r"(\d+)$").cast(pl.Int64)
    shops = shops.with_columns(
        new=pl.Series([is_new_opening(*x) for x in shops.select(seed, "store_id").iter_rows()])
    )
    older = shops.filter(~pl.col("new"))
    goods = (
        table("catalog")
        .select(*V, "style_id", "color", "cost_cents")
        .unique(V, keep="first")
        .collect()
    )
    at = [date.fromordinal(start.toordinal() + d) for d in LATER]
    stock = (
        hidden("balances")
        .filter(pl.col("day").is_in(at))
        .select(*V, "day", "physical_units")
        .collect()
        .with_columns(after=(pl.col("day") - start).dt.total_days())
        .join(goods, on=V)
        .join(older, on=KEY)
        .with_columns(cents=pl.col("physical_units").clip(0) * pl.col("cost_cents"))
    )
    sold = (
        table("sales")
        .select(*V, "day", "units")
        .collect()
        .with_columns(half=(pl.col("day") - start).dt.total_days() // 182)
        .join(goods, on=V)
        .join(older, on=KEY)
        .with_columns(cents=pl.col("units") * pl.col("cost_cents"))
    )
    year1 = sold.filter(pl.col("half") < 2)
    whole = older.filter((pl.col("end") - start).dt.total_days() >= 364)
    print(f"{older.height} older shops, {whole.height} open for a year. Stock at cost.")

    by = stock.group_by(*KEY, "after").agg(
        cents=pl.col("cents").sum(),
        empty=100 * (pl.col("physical_units") <= 0).mean(),
        shoes=pl.struct("style_id", "color").filter(pl.col("physical_units") > 0).n_unique(),
    )
    first = by.filter(pl.col("after") == 0).select(*KEY, was="cents", had="shoes")
    a_year = year1.group_by(KEY).agg(sold=pl.col("cents").sum())
    table_ = by.join(first, on=KEY).join(a_year, on=KEY).join(whole.select(KEY), on=KEY)
    table_ = table_.with_columns(
        rel=pl.col("cents") / pl.col("was"),
        turns=pl.col("sold") / pl.col("cents"),
        more_shoes=pl.col("shoes") / pl.col("had"),
    )
    show(
        "Stock against the first day, middle older shop. Turns: first year's sales over that stock",
        table_.group_by("after")
        .agg(
            shops=pl.len(),
            stock=middle("rel"),
            q1=pl.col("rel").quantile(0.25),
            q3=pl.col("rel").quantile(0.75),
            sizes_empty=middle("empty"),
            shoes=middle("more_shoes"),
            turns=middle("turns"),
        )
        .sort("after"),
    )

    stay = table_.filter(pl.col("after") == 728).select(KEY)
    show(
        "The same, only shops that were open to the last day",
        table_.join(stay, on=KEY)
        .group_by("after")
        .agg(shops=pl.len(), stock=middle("rel"))
        .sort("after"),
    )
    size = table_.filter(pl.col("after") == 364).with_columns(
        third=(pl.col("was").rank("ordinal") - 1) * 3 // pl.len()
    )
    show(
        "Stock after a year, by what the shop had on the first day (thirds)",
        size.group_by("third").agg(dollars=middle("was") / 100, stock=middle("rel")).sort("third"),
    )

    # In which sizes does the stock of day 364 sit, by how many pairs of them the year sold?
    moved = year1.group_by(V).agg(moved=pl.col("units").sum())
    sits = (
        stock.filter(pl.col("after").is_in([0, 364]))
        .join(whole.select(KEY), on=KEY)
        .join(moved, on=V, how="left")
        .with_columns(
            sells=pl.col("moved")
            .fill_null(0)
            .cut([0, 2, 6, 20], labels=["none", "1 to 2", "3 to 6", "7 to 20", "over 20"])
        )
        .group_by(*KEY, "after", "sells")
        .agg(pl.col("cents").sum())
        .join(first, on=KEY)
        .with_columns(part=100 * pl.col("cents") / pl.col("was"))
    )
    show(
        "Where it sits, by pairs of the size sold in the year, of 100 dollars of the first day's stock (mean)",
        sits.group_by("sells")
        .agg(
            first_day=pl.col("part").filter(pl.col("after") == 0).sum() / whole.height,
            after_a_year=pl.col("part").filter(pl.col("after") == 364).sum() / whole.height,
        )
        .sort("sells"),
    )

    got = (
        table("receipts")
        .select(*V, "day", "received_units")
        .collect()
        .with_columns(half=(pl.col("day") - start).dt.total_days() // 182)
        .join(goods, on=V)
        .join(older, on=KEY)
        .group_by(*KEY, "half")
        .agg(got=(pl.col("received_units") * pl.col("cost_cents")).sum())
    )
    out = sold.group_by(*KEY, "half").agg(out=pl.col("cents").sum())
    both = got.join(out, on=[*KEY, "half"]).join(shops, on=KEY)
    both = both.filter((pl.col("end") - start).dt.total_days() >= 182 * (pl.col("half") + 1) - 1)
    show(
        "Booked in for 100 sold, at cost, by half-year",
        both.with_columns(r=100 * pl.col("got") / pl.col("out"))
        .group_by("half")
        .agg(
            shops=pl.len(),
            q1=pl.col("r").quantile(0.25),
            middle=middle("r"),
            q3=pl.col("r").quantile(0.75),
        )
        .sort("half")
        .filter(pl.col("half") < 4),
    )


main()
