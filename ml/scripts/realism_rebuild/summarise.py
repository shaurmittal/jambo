"""Boil one run folder down to two small tables (per shop, per shop and day), so it can be deleted.

    uv run python scripts/realism_rebuild/summarise.py NAME

Reads ml/data/rebuild/NAME and writes ml/data/rebuild/summaries/NAME_{stores,days}.parquet and
NAME_meta.json. This reads the hidden layer: its output is for judging the simulator, never for
a model. Adapted from Agent 3's audit script of the same name, with the currency taken from the
run's own manifest.
"""

import json
import sys
from pathlib import Path

import polars as pl

from jambo_ml.simulate.scorecard import scorecard

ROOT = Path(__file__).resolve().parents[2] / "data" / "rebuild"


def summarise(name: str) -> None:
    run = ROOT / name
    out_dir = ROOT / "summaries"
    out_dir.mkdir(exist_ok=True)

    def observed(table: str) -> pl.DataFrame:
        return pl.read_parquet(run / "observed" / f"synthetic_observed_{table}.parquet")

    def hidden(table: str, empty: dict[str, pl.DataType] | None = None) -> pl.DataFrame:
        file = run / "hidden" / f"synthetic_hidden_{table}.parquet"
        if not file.exists():  # a table with no rows in the whole run is not written at all
            return pl.DataFrame(schema=empty)
        return pl.read_parquet(file)

    sales, returns, catalog = observed("sales"), observed("returns"), observed("catalog")
    orders, cash, postings = observed("purchase_orders"), observed("cash"), observed("postings")
    outcomes, traffic, balances = hidden("outcomes"), hidden("traffic"), hidden("balances")
    closings = hidden("closings", {"store_id": pl.Utf8, "day": pl.Date})
    home = hidden(
        "stayed_home",
        {"store_id": pl.Utf8, "day": pl.Date, "visits": pl.Int64, "requests": pl.Int64},
    )
    manifest = json.loads((run / "manifest.json").read_text())
    shops = manifest["scenario"]["stores"]
    currency = pl.DataFrame(
        {"store_id": [s["store_id"] for s in shops], "currency": [s["currency"] for s in shops]}
    )

    cost = catalog.select("store_id", "variant_id", "cost_cents", "list_price_cents").unique(
        subset=["store_id", "variant_id"]
    )
    sold = sales.join(cost, on=["store_id", "variant_id"], how="left")
    first = pl.col("fulfilled_variant") == pl.col("first_choice")
    other = pl.col("fulfilled_variant").is_not_null() & ~first
    by_day = balances.group_by("store_id", "day").agg(pl.col("physical_units").sum())

    def kind(which: str, column: str) -> pl.DataFrame:
        rows = postings.filter(pl.col("kind") == which)
        return rows.group_by("store_id").agg(pl.col("cents").sum().alias(column))

    per_shop = (
        traffic.group_by("store_id")
        .agg(pl.col("visits").sum())
        .join(currency, on="store_id", how="left")
        .join(
            home.group_by("store_id").agg(pl.col("visits").sum().alias("stayed_home")),
            on="store_id",
            how="left",
        )
        .join(
            outcomes.group_by("store_id").agg(
                pl.len().alias("requests"),
                first.sum().alias("got_first"),
                other.sum().alias("got_other"),
            ),
            on="store_id",
            how="left",
        )
        .join(
            sold.group_by("store_id").agg(
                pl.col("units").sum(),
                pl.col("paid_cents").sum(),
                (pl.col("units") * pl.col("cost_cents")).sum().alias("cost_of_sold_cents"),
                (pl.col("units") * pl.col("list_price_cents")).sum().alias("list_value_cents"),
                (pl.col("discount_bps") > 0).mean().alias("share_discounted"),
            ),
            on="store_id",
            how="left",
        )
        .join(
            returns.group_by("store_id").agg(
                pl.len().alias("returns"), pl.col("refund_cents").sum()
            ),
            on="store_id",
            how="left",
        )
        .join(
            orders.group_by("store_id").agg(
                pl.col("units").sum().alias("po_units"),
                (pl.col("units") * pl.col("unit_cost_cents")).sum().alias("po_cents"),
                pl.len().alias("po_lines"),
            ),
            on="store_id",
            how="left",
        )
        .join(
            by_day.group_by("store_id").agg(
                pl.col("physical_units").mean().alias("avg_stock"),
                pl.col("physical_units").max().alias("max_stock"),
                pl.col("physical_units").sort_by("day").last().alias("end_stock"),
            ),
            on="store_id",
            how="left",
        )
        .join(
            cash.sort("day")
            .group_by("store_id")
            .agg(
                pl.col("cash_cents").first().alias("cash0"),
                pl.col("cash_cents").min().alias("cash_min"),
                pl.col("cash_cents").last().alias("cash_end"),
                pl.col("payable_cents").last().alias("payable_end"),
            ),
            on="store_id",
            how="left",
        )
        .join(
            closings.group_by("store_id").agg(pl.col("day").first().alias("closed")),
            on="store_id",
            how="left",
        )
        .join(kind("owner", "owner_cents"), on="store_id", how="left")
        .join(kind("clearing", "clearing_cents"), on="store_id", how="left")
        .with_columns(pl.lit(name).alias("run"))
    )
    per_shop.write_parquet(out_dir / f"{name}_stores.parquet")

    asked = outcomes.group_by(
        "store_id", pl.col("event_id").str.slice(0, 10).str.to_date().alias("day")
    ).agg(pl.len().alias("requests"))
    per_day = (
        traffic.select("store_id", "day", "visits")
        .join(asked, on=["store_id", "day"], how="left")
        .join(
            sales.group_by("store_id", "day").agg(
                pl.col("units").sum(), pl.col("paid_cents").sum()
            ),
            on=["store_id", "day"],
            how="left",
        )
        .join(
            cash.select("store_id", "day", "cash_cents", "payable_cents"),
            on=["store_id", "day"],
            how="left",
        )
        .join(by_day, on=["store_id", "day"], how="left")
        .fill_null(0)
        .with_columns(pl.lit(name).alias("run"))
    )
    per_day.write_parquet(out_dir / f"{name}_days.parquet")
    kinds = postings.group_by("store_id", "kind").agg(pl.col("cents").sum())
    kinds.with_columns(pl.lit(name).alias("run")).write_parquet(out_dir / f"{name}_kinds.parquet")
    score = scorecard(run).with_columns(pl.lit(name).alias("run"))
    score.write_parquet(out_dir / f"{name}_score.parquet")
    heard = hidden(
        "heard_requests",
        {"store_id": pl.Utf8, "event_id": pl.Utf8, "how": pl.Utf8, "busy": pl.Float64},
    )
    if heard.height:
        # Of the wishes that were said and not met, how many the shop kept, by how busy the day
        # was. A day's busyness is on the kept rows only, so each wish takes that of its shop
        # and day, and a day on which nothing was kept has none and is left out.
        day_of = pl.col("at").dt.date()
        busy = heard.group_by("store_id", day_of.alias("day")).agg(pl.col("busy").first())
        missed = (
            outcomes.filter(pl.col("first_choice") != pl.col("fulfilled_variant").fill_null(""))
            .with_columns(day_of.alias("day"))
            .join(
                heard.select("store_id", "event_id", "how"), on=["store_id", "event_id"], how="left"
            )
            .join(busy, on=["store_id", "day"], how="inner")
            .with_columns(
                pl.when(pl.col("busy") > 1.25)
                .then(pl.lit("busy"))
                .when(pl.col("busy") < 0.8)
                .then(pl.lit("quiet"))
                .otherwise(pl.lit("usual"))
                .alias("kind_of_day")
            )
        )
        missed.group_by("store_id", "kind_of_day").agg(
            pl.len().alias("said_and_missed"),
            (pl.col("how") == "written").sum().alias("written"),
            (pl.col("how") == "told").sum().alias("told"),
        ).with_columns(pl.lit(name).alias("run")).write_parquet(out_dir / f"{name}_heard.parquet")
    meta = {"name": name, "code": manifest["code_revision"], "stores": len(shops)}
    (out_dir / f"{name}_meta.json").write_text(json.dumps(meta) + "\n")
    print("summarised", name, per_shop.height, "shops", per_day.height, "shop-days")


if __name__ == "__main__":
    summarise(sys.argv[1])
