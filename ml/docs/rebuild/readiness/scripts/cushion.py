"""Days of outgoings in the bank, on an average day, beside bank records of real small retailers.

    PYTHONPATH=src python docs/rebuild/readiness/scripts/cushion.py RUN...

Counted as JPMorgan Chase did (R4-039): February to October, the average balance over what leaves
the bank on an average day. There 10, 19 and 45 days at the quartiles, of all small retail. What
leaves is every payment and what the owner takes. Refunds are left out, for a card company takes
them off what it pays in. Only shops that were open to the end of October.
"""

import sys
from datetime import date
from pathlib import Path

import polars as pl

ROOT = Path("data/synthetic_v1")
OUT = ["payment", "owner"]


def quartiles(name: str, days: pl.Series) -> str:
    at = [f"{days.quantile(q, 'linear'):.0f}" for q in (0.25, 0.5, 0.75)]
    return f"{name} | {len(days)} | {' | '.join(at)} | {100 * (days < 10).mean():.0f}"


def main(runs: list[str]) -> None:
    rows = []
    for run in runs:
        table = f"{ROOT / run}/observed/synthetic_observed_"
        cash = pl.read_parquet(table + "cash.parquet", columns=["store_id", "day", "cash_cents"])
        lines = pl.read_parquet(
            table + "postings.parquet", columns=["store_id", "day", "kind", "cents"]
        )
        begins = cash["day"].min()
        for year in (1, 2):
            first, last = (date(begins.year + year - 1, *day) for day in ((2, 1), (10, 31)))
            window = pl.col("day").is_between(first, last)
            balance = (
                cash.filter(window)
                .group_by("store_id")
                .agg(mean=pl.col("cash_cents").mean(), days=pl.len())
            )
            moved = (
                lines.filter(window)
                .group_by("store_id")
                .agg(
                    out=pl.col("cents").filter(pl.col("kind").is_in(OUT)).sum(),
                    sold=pl.col("cents").filter(pl.col("kind") == "sale").sum(),
                )
            )
            full = (last - first).days + 1
            whole = balance.filter(pl.col("days") == full).join(moved, on="store_id")
            rows.append(
                whole.select(
                    year=pl.lit(year),
                    sales=pl.col("sold") / 100 * 365 / full,
                    days=pl.col("mean") * full / pl.col("out"),
                )
            )
    shops = pl.concat(rows)
    print("year, sales | shops | a quarter under | middle | a quarter over | under 10 days, of 100")
    for year in (1, 2):
        then = shops.filter(pl.col("year") == year)
        print(quartiles(f"{year}, all", then["days"]))
        print(quartiles(f"{year}, under $250,000", then.filter(pl.col("sales") < 250_000)["days"]))
        print(quartiles(f"{year}, from $250,000", then.filter(pl.col("sales") >= 250_000)["days"]))


if __name__ == "__main__":
    main(sys.argv[1:])
