# ruff: noqa: ANN001, ANN003, ANN201, ANN202, B023, B905, E501, E731, E741
"""Four last questions. Needs dead.py to have been run (it keeps its table in data/, out of git)."""

import polars as pl
from common import KEY, cutoffs, middle, show, signals, table, wishes

V = [*KEY, "variant_id"]
# 1. Silent for 13 weeks: asleep until its season, or dead?
d = (
    pl.read_parquet("data/ready_dead.parquet")
    .filter("old", pl.col("s91") == 0)
    .with_columns(wakes=pl.col("asked182") >= pl.col("stock") / 2)
)
signals(
    "Silent for 13 weeks: at least half its pairs asked for in the next 26",
    d,
    "wakes",
    ["last_year", "s364", "quiet", "stock", "price", "age"],
)
y = d.filter(pl.col("cut") >= pl.col("open_day") + pl.duration(days=364))
signals("The same with a whole year behind it", y, "wakes", ["last_year", "s364", "quiet"])

# 2. Late bills: was the money there?
post = table("postings").collect()
inv = post.filter(pl.col("kind") == "invoice").select(*KEY, "reference", "due_day", "cents")
paid = (
    post.filter(pl.col("kind") == "payment")
    .group_by(*KEY, "reference")
    .agg(paid=pl.col("day").max())
)
bank = table("cash").select(*KEY, due_day="day", bank="cash_cents").collect()
b = (
    inv.join(paid, on=[*KEY, "reference"])
    .join(bank, on=[*KEY, "due_day"])
    .with_columns(
        over=(pl.col("paid") - pl.col("due_day")).dt.total_days(),
        goods=pl.col("reference").str.contains("/receipt/", literal=True),
    )
)
b = b.with_columns(there=pl.col("bank") >= pl.col("cents"))
show(
    "Bills paid late: of 100, how many had the money for it in the bank that evening",
    b.filter(pl.col("over") > 0)
    .with_columns(
        how=pl.when(pl.col("over") <= 7)
        .then(pl.lit("1 to 7 days"))
        .when(pl.col("over") <= 30)
        .then(pl.lit("8 to 30 days"))
        .otherwise(pl.lit("over 30 days"))
    )
    .group_by("goods", "how")
    .agg(
        bills=pl.len(),
        shops=pl.struct(KEY).n_unique(),
        money_was_there=pl.col("there").mean() * 100,
    )
    .sort("goods", "how"),
)

# 3. A size that is gone: does its pace before it went say how many asked in vain?
snap = table("snapshots").select(*V, "day", "recorded_units")
cuts = cutoffs((180, 300, 365, 450, 540))
gone = (
    snap.join(cuts.lazy().select(*KEY, "cut"), on=KEY)
    .filter(pl.col("day") > pl.col("cut"), pl.col("day") <= pl.col("cut") + pl.duration(days=28))
    .group_by(*V, "cut")
    .agg(there=(pl.col("recorded_units") > 0).sum(), n=pl.len())
    .filter(pl.col("there") == 0, pl.col("n") == 28)
    .collect()
)
sales = table("sales").select(*V, "day").collect()
had = (
    gone.select(*V, "cut")
    .join(sales, on=V)
    .filter(pl.col("day") <= pl.col("cut"), pl.col("day") > pl.col("cut") - pl.duration(days=182))
    .group_by(*V, "cut")
    .agg(sold=pl.len())
)
days_in = (
    snap.join(gone.lazy().select(*V, "cut"), on=V)
    .filter(pl.col("day") <= pl.col("cut"), pl.col("day") > pl.col("cut") - pl.duration(days=182))
    .group_by(*V, "cut")
    .agg(had=(pl.col("recorded_units") > 0).sum())
    .collect()
)
asked = (
    gone.select(*V, "cut")
    .join(wishes().collect(), on=V)
    .filter(pl.col("day") > pl.col("cut"), pl.col("day") <= pl.col("cut") + pl.duration(days=28))
    .group_by(*V, "cut")
    .agg(asked=pl.len())
)
g = (
    gone.join(had, on=[*V, "cut"], how="left")
    .join(days_in, on=[*V, "cut"], how="left")
    .join(asked, on=[*V, "cut"], how="left")
    .with_columns(pl.col("sold", "had", "asked").fill_null(0))
    .with_columns(pace=pl.col("sold") / pl.max_horizontal("had", pl.lit(14)) * 28)
)
print(
    "\n## Sizes empty for all of four weeks:",
    g.height,
    "asked for at all",
    f"{100 * (g['asked'] > 0).mean():.0f} of 100",
    "| wishes",
    g["asked"].sum(),
    "| sales on those weeks would say 0; pace while it was there says",
    round(g["pace"].sum()),
)
print("rank agreement inside a shop of that pace with the wishes:", middle(g, "pace", "asked"))

# 4. Which notes does a receipt give away? A part delivery is called so on the day it comes.
r = table("receipts").select(*KEY, "order_id", "delivery_id", "received_units").collect()
print(
    "receipt lines whose own number says that more is coming (/partial):",
    r.filter(pl.col("delivery_id").str.ends_with("/partial")).height,
    "of",
    r.height,
)
