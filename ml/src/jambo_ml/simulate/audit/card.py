"""The numbers of the data card, worked out a second time.

    uv run python -m jambo_ml.simulate.audit.card --run <a run's name or folder>

It prints the rows of the two tables in "The newest runs in numbers" for one run, straight from
the Parquet files. It shares no code with simulate/measure.py, which made the card, so a mistake
in one of the two shows up as a difference. Time and memory are not here: they depend on the
computer.
"""

import argparse
import sys
from collections.abc import Callable, Sequence
from datetime import date, timedelta
from pathlib import Path

import polars as pl

from jambo_ml.experiments.synthetic_baselines import find_run
from jambo_ml.simulate.audit.tables import first_asks, with_local_day

SETTLING_DAYS = 90
ITEM = ["store_id", "variant_id"]
Read = Callable[[str], pl.DataFrame]


def first_choices(outcomes: pl.DataFrame, stores: pl.DataFrame) -> pl.DataFrame:
    """One row per person, with the store's own day and whether the first choice was missed."""
    got = pl.col("fulfilled_variant")
    return with_local_day(first_asks(outcomes), stores).with_columns(
        missed=got.ne_missing(pl.col("first_choice")), nothing=got.is_null()
    )


def about_shoppers(asked: pl.DataFrame, first_day: date) -> dict[str, float]:
    """How often a shopper did not get what they asked for first, as shares of all requests."""
    settled = pl.col("day") >= first_day + timedelta(days=SETTLING_DAYS)
    second_half = (pl.col("day").dt.month() >= 7) & (pl.col("day").dt.year() == first_day.year)
    stores = asked.group_by("store_id").agg(pl.len(), pl.col("missed").mean())
    return {
        "Requests": asked.height,
        "First choice not met": asked["missed"].mean(),
        "Took something else": (asked["missed"] & ~asked["nothing"]).mean(),
        "Left with nothing": asked["nothing"].mean(),
        "First choice not met in the first 90 days": asked.filter(~settled)["missed"].mean(),
        "First choice not met after them": asked.filter(settled)["missed"].mean(),
        "First choice not met, July to December": asked.filter(second_half)["missed"].mean(),
        "Stores where over 30% are not met": (stores["missed"] > 0.3).sum(),
        "The worst store": stores["missed"].max(),
        "Requests in the year, quietest store": stores["len"].min(),
        "Requests in the year, busiest store": stores["len"].max(),
    }


def by_month(asked: pl.DataFrame) -> dict[str, float]:
    months = asked.group_by(month=pl.col("day").dt.strftime("%Y-%m")).agg(pl.col("missed").mean())
    return {f"First choice not met, {month}": share for month, share in months.sort("month").rows()}


def by_popularity(asked: pl.DataFrame, snapshots: pl.DataFrame) -> dict[str, float | None]:
    """First choices not met for the items asked for most and least often."""
    items = (
        asked.group_by("store_id", variant_id="first_choice")
        .agg(pl.len(), pl.col("missed").sum())
        .join(snapshots.group_by(ITEM).agg(days=pl.len()), on=ITEM)
        .with_columns(pace=pl.col("len") * 28 / pl.col("days"))
    )

    def share(which: pl.Expr) -> float | None:
        some = items.filter(which)
        return some["missed"].sum() / some["len"].sum() if some.height else None

    return {
        "First choice not met, items asked for 40 times or more in 28 days": share(
            pl.col("pace") >= 40
        ),
        "First choice not met, items asked for less than once": share(pl.col("pace") < 1),
    }


def about_shelves(
    sales: pl.DataFrame, snapshots: pl.DataFrame, balances: pl.DataFrame
) -> dict[str, float]:
    """How often nothing sells and how often the shelf is empty. One variant on one day counts 1."""
    sold = sales.group_by(*ITEM, "day").agg(pl.col("units").sum())
    days = snapshots.join(sold, on=[*ITEM, "day"], how="left").with_columns(
        pl.col("units").fill_null(0),
        colour=pl.col("variant_id").str.replace(r"/[^/]*$", ""),
        week=pl.col("day").dt.truncate("1w"),
    )
    first, last = days["day"].min(), days["day"].max()
    weeks = (
        days.filter(pl.col("week") >= first, pl.col("week") + pl.duration(days=6) <= last)
        .group_by("store_id", "colour", "week")
        .agg(pl.col("units").sum())
    )
    return {
        "Empty shelf at closing": (balances["physical_units"] == 0).mean(),
        "Days without a sale": (days["units"] == 0).mean(),
        "Weeks without a sale, per style and colour": (weeks["units"] == 0).mean(),
    }


def card_numbers(run_dir: Path) -> dict[str, float | None]:
    def reader(layer: str) -> Read:
        place = run_dir / layer / f"synthetic_{layer}_"
        return lambda name: pl.read_parquet(f"{place}{name}.parquet")

    seen, hidden = reader("observed"), reader("hidden")
    sales, snapshots = seen("sales"), seen("snapshots")
    asked = first_choices(hidden("outcomes"), seen("stores"))
    reduced = sales.filter(pl.col("discount_bps") > 0)["units"].sum()
    files = list(run_dir.rglob("*.parquet"))
    return (
        {"Visits": hidden("traffic")["visits"].sum(), "Units sold": sales["units"].sum()}
        | about_shoppers(asked, seen("store_days")["day"].min())
        | about_shelves(sales, snapshots, hidden("balances"))
        | {
            "Sold at a discount, share of units": reduced / sales["units"].sum(),
            "Sales that came back": seen("returns").height / sales.height,
            "Rows": sum(pl.scan_parquet(f).select(pl.len()).collect().item() for f in files),
            "Space on disk, in bytes": sum(f.stat().st_size for f in files),
        }
        | by_month(asked)
        | by_popularity(asked, snapshots)
    )


def as_table(numbers: dict[str, float | None]) -> str:
    def shown(value: float | None) -> str:
        if value is None:
            return "-"
        return f"{value:.1%}" if isinstance(value, float) else f"{value:,}"

    lines = ["| Number | This run |", "|---|---:|"]
    return "\n".join(lines + [f"| {name} | {shown(value)} |" for name, value in numbers.items()])


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Work out the data card's numbers again.")
    parser.add_argument("--run", required=True, help="the run, with its hidden folder")
    given = parser.parse_args(argv)
    try:
        print(as_table(card_numbers(find_run(given.run))))
    except ValueError as error:
        parser.error(str(error))
    return 0


if __name__ == "__main__":
    sys.exit(main())
