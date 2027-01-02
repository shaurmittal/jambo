# ruff: noqa: ANN001, ANN201, ANN202, E501
"""Does an owner's habit still show in the shop's records in the second year? By rank, over shops.

PYTHONPATH=src:. python docs/rebuild/readiness/scripts/lasts.py RUN-SEED [RUN-SEED ...]
Only shops that were open for two years. The habit is what the simulator drew, the trace is counted
from what the shop itself can export. The traces are crude: campaigns, later markdowns and busy weeks
lie on top of a habit. So a low agreement does not show that a habit does nothing.
"""

import sys
from math import isfinite

import polars as pl
from jambo_ml.simulate.world.pays_first import pays_first

from arithmetic.check import ROOT
from jambo_ml.simulate.world.habits import owner_habits
from jambo_ml.simulate.world.owner_pay import owner_pay
from jambo_ml.simulate.world.owner_types import owner_type


def drawn(seed, store):
    kind = owner_type(seed, store)
    h, first = owner_habits(seed, store, kind), pays_first(seed, store)
    return {
        "how deep they mark down": sum(h.markdown_bps) / 2,
        "what they leave at full price": -h.full_price_share,
        "how soon they mark down": -h.markdown_after_days,
        "how often they count": -h.recount_rest_days,
        "how long a quiet shoe waits for a count": -h.quiet_days,
        "safety margin in an order": h.margin_pct,
        "weeks of bills they want in the bank": owner_pay(seed, store, 1e9).cushion_weeks,
        "how many days ahead they pay": first.looks_ahead_days if first else None,
        "how careful they are": kind.careful,
    }


def traces(run, year):
    seen = ROOT / run / "observed"

    def read(name):
        t = pl.scan_parquet(seen / f"synthetic_observed_{name}.parquet")
        return t.filter((pl.col("day") - start).dt.total_days() // 364 == year)

    days = pl.read_parquet(
        seen / "synthetic_observed_store_days.parquet", columns=["store_id", "day"]
    )
    start = days["day"].min()
    lived = (
        days.group_by("store_id")
        .agg(pl.col("day").max())
        .filter((pl.col("day") - start).dt.total_days() >= 727)
    )
    by, off = "store_id", pl.col("discount_bps")
    sales = (
        read("sales")
        .group_by(by)
        .agg(depth=off.filter(off > 0).mean(), part=(off > 0).mean(), sold=pl.col("units").sum())
    )
    posts = read("postings")
    out = (
        posts.filter(pl.col("kind").is_in(["payment", "owner", "clearing"]))
        .group_by(by)
        .agg(out=pl.col("cents").abs().sum())
    )
    bank = read("cash").group_by(by).agg(bank=pl.col("cash_cents").mean())
    due = (
        posts.filter(pl.col("kind") == "invoice", pl.col("reference").str.contains("/receipt/"))
        .select(by, "reference", "due_day")
        .unique([by, "reference"])
    )
    paid = (
        posts.filter(pl.col("kind") == "payment")
        .select(by, "reference", "day")
        .join(due, on=[by, "reference"])
    )
    early = paid.group_by(by).agg(
        early=(pl.col("due_day") - pl.col("day")).dt.total_days().median()
    )
    counts = read("adjustments").group_by(by).agg(n=pl.len(), goods=pl.col("variant_id").n_unique())
    held = (
        read("snapshots")
        .filter((pl.col("day") - start).dt.total_days() % 28 == 0)
        .group_by(by, "day")
        .agg(u=pl.col("recorded_units").clip(0).sum())
        .group_by(by)
        .agg(held=pl.col("u").mean())
    )
    t = sales
    for x in (out, bank, early, counts, held):
        t = t.join(x, on=by, how="left")
    return lived.lazy().select(by).join(t, on=by).collect()


SHOWS = {
    "how deep they mark down": pl.col("depth"),
    "what they leave at full price": pl.col("part"),
    "how soon they mark down": pl.col("part"),
    "how often they count": pl.col("n") / pl.col("goods"),
    "how long a quiet shoe waits for a count": pl.col("n") / pl.col("goods"),
    "safety margin in an order": pl.col("held") / pl.col("sold"),
    "weeks of bills they want in the bank": pl.col("bank") / pl.col("out"),
    "how many days ahead they pay": pl.col("early"),
    "how careful they are": pl.col("early"),
}

if __name__ == "__main__":
    both = []
    for year in (0, 1):
        rows = []
        for run in sys.argv[1:]:
            seed = int(run.split("-")[1])
            t = traces(run, year)
            d = pl.DataFrame([drawn(seed, s) for s in t["store_id"]])
            rows.append(
                pl.concat(
                    [t.select(x.alias(f"~{n}") for n, x in SHOWS.items()), d], how="horizontal"
                ).with_columns(shop=run + "/" + t["store_id"])
            )
        both.append(pl.concat(rows, how="vertical_relaxed"))
    a, b = both
    a = a.join(b.select("shop", *[pl.col(f"~{n}").alias(f"+{n}") for n in SHOWS]), on="shop")
    print(
        f"{a.height} shops\nhabit | agrees in year 1 | in year 2 | the trace of year 1 with that of year 2"
    )
    for n in SHOWS:
        k = a.select(n, f"~{n}", f"+{n}").filter(
            pl.all_horizontal(pl.all().is_not_null() & pl.all().cast(pl.Float64).is_finite())
        )
        r = [
            k.select(pl.corr(x, y, method="spearman")).item()
            for x, y in ((n, f"~{n}"), (n, f"+{n}"), (f"~{n}", f"+{n}"))
        ]
        print(f"| {n} | {' | '.join(f'{x:.2f}' if isfinite(x) else '-' for x in r)} | {k.height}")
