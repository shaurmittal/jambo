# ruff: noqa: ANN001, ANN003, ANN201, ANN202, B023, B905, E501, E731, E741
"""Why do the shops that stay open sell less in their second year? Only what the rows say, no new run."""

import polars as pl
from common import KEY, first_day, hidden, show, table, wishes

days = first_day()
whole = days.filter(pl.col("end") >= pl.col("start") + pl.duration(days=727))
I = [*KEY, "style_id", "color"]
half = ((pl.col("day") - pl.col("start")).dt.total_days() // 182).alias("half")
cat = table("catalog").collect()
item = cat.group_by(I).agg(launch=pl.col("launch_day").min())
new = (
    item.join(whole, on=KEY)
    .filter(pl.col("launch") > pl.col("start") + pl.duration(days=3))
    .rename({"launch": "day"})
    .with_columns(half)
    .group_by(*KEY, "half")
    .agg(new=pl.len())
)
drop = (
    hidden("range_drops")
    .collect()
    .join(whole, on=KEY)
    .with_columns(half)
    .group_by(*KEY, "half")
    .agg(dropped=pl.len())
)
ask = (
    wishes()
    .collect()
    .join(cat.select(*I, "variant_id", "launch_day"), on=[*KEY, "variant_id"])
    .join(whole, on=KEY)
    .with_columns(
        half,
        fresh=(pl.col("launch_day") > pl.col("day") - pl.duration(days=182))
        & (pl.col("launch_day") > pl.col("start") + pl.duration(days=3)),
    )
)
a = ask.group_by(*KEY, "half").agg(
    asked=pl.len(), of_new=pl.col("fresh").sum(), nothing=pl.col("got").is_null().mean()
)
sale = (
    table("sales")
    .collect()
    .join(whole, on=KEY)
    .with_columns(half)
    .group_by(*KEY, "half")
    .agg(
        sold=pl.len(),
        price=pl.col("paid_cents").mean() / 100,
        on_offer=(pl.col("discount_bps") > 0).mean(),
    )
)
live = (
    hidden("traffic")
    .collect()
    .join(whole, on=KEY)
    .with_columns(half)
    .group_by(*KEY, "half")
    .agg(visits=pl.col("visits").sum(), wanted=pl.col("requests").sum())
)
home = (
    table("postings")
    .filter(pl.col("reference").str.starts_with("owner/home"))
    .collect()
    .join(whole, on=KEY)
    .with_columns(half)
    .group_by(*KEY, "half")
    .agg(home=pl.col("cents").sum() / 100)
)
d = (
    a.join(sale, on=[*KEY, "half"])
    .join(live, on=[*KEY, "half"])
    .join(new, on=[*KEY, "half"], how="left")
    .join(drop, on=[*KEY, "half"], how="left")
    .join(home, on=[*KEY, "half"], how="left")
    .fill_null(0)
    .filter(pl.col("half") < 4)
)
show(
    "Shops open for two years, the middle shop by half-year",
    d.group_by("half")
    .agg(
        shops=pl.len(),
        visits=pl.col("visits").median(),
        wishes_a_visit=(pl.col("asked") / pl.col("visits")).median(),
        sold=pl.col("sold").median(),
        price=pl.col("price").median(),
        on_offer=(pl.col("on_offer") * 100).median(),
        nothing=(pl.col("nothing") * 100).median(),
        new_shoes=pl.col("new").median(),
        dropped=pl.col("dropped").median(),
        wishes_for_new=(pl.col("of_new") / pl.col("asked") * 100).median(),
        owners_took_profit_home=(pl.col("home") > 0).sum(),
    )
    .sort("half"),
)
# Did the shops that closed have less money, or fewer people?
p = table("postings").collect().join(days, on=KEY).with_columns(half).filter(pl.col("half") == 0)
g = p.group_by(KEY).agg(
    take=pl.col("cents").filter(pl.col("kind") == "sale").sum()
    - pl.col("cents").filter(pl.col("kind") == "refund").sum(),
    fixed=pl.col("cents")
    .filter(
        (pl.col("kind") == "invoice") & ~pl.col("reference").str.contains("/receipt/", literal=True)
    )
    .sum(),
    goods=pl.col("cents")
    .filter(
        (pl.col("kind") == "invoice") & pl.col("reference").str.contains("/receipt/", literal=True)
    )
    .sum(),
    home=pl.col("cents").filter(pl.col("kind") == "owner").sum(),
)
g = g.join(hidden("closings").select(*KEY, gone="day").collect(), on=KEY, how="left").with_columns(
    closed=pl.col("gone").is_not_null()
)
cash = table("cash").group_by(KEY).agg(first=pl.col("cash_cents").sort_by("day").first()).collect()
g = g.join(cash, on=KEY)
show(
    "The first half-year of shops that closed and that did not, middle shop",
    g.group_by("closed").agg(
        shops=pl.len(),
        takings=pl.col("take").median() / 100,
        fixed_of_takings=(pl.col("fixed") / pl.col("take") * 100).median(),
        goods_of_takings=(pl.col("goods") / pl.col("take") * 100).median(),
        owner_took=(pl.col("home") / pl.col("take") * 100).median(),
        bank_first_day_of_takings=(pl.col("first") / pl.col("take") * 100).median(),
    ),
)
