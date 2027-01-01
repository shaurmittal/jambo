"""One shop as it stood on one evening: only the rows that had reached it by then."""

from collections.abc import Iterable, Mapping
from datetime import UTC, date, datetime, time, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import polars as pl

Tables = Mapping[str, pl.DataFrame]
SHOE = ["style_id", "color"]


def load(run: Path, store_id: str, names: Iterable[str], layer: str = "observed") -> Tables:
    """The tables of one shop. A table that the run never wrote is left out."""
    out = {}
    for name in names:
        file = run / layer / f"synthetic_{layer}_{name}.parquet"
        if file.exists():
            out[name] = pl.scan_parquet(file).filter(pl.col("store_id") == store_id).collect()
    return out


def seen(shop: Tables, evening: date) -> Tables:
    """What the shop knew when that day was over. A sale typed in later is not there yet."""
    zone = ZoneInfo(shop["stores"]["timezone"].item())
    midnight = datetime.combine(evening + timedelta(days=1), time(), zone).astimezone(UTC)
    return {k: v.filter(pl.col("available_at") < midnight) for k, v in shop.items()}


def between(rows: pl.DataFrame, evening: date, first: int, last: int) -> pl.DataFrame:
    """Rows of the days after `evening + first` up to and with `evening + last`."""
    a, b = evening + timedelta(days=first), evening + timedelta(days=last)
    return rows.filter(pl.col("day") > a, pl.col("day") <= b)


def sizes(known: Tables) -> pl.DataFrame:
    """Every size that the shop has in its catalogue, once."""
    return known["catalog"].unique("variant_id", keep="last", maintain_order=True)


def on_record(known: Tables, evening: date) -> pl.DataFrame:
    """Units on record that evening, by size."""
    return (
        known["snapshots"].filter(pl.col("day") == evening).select("variant_id", "recorded_units")
    )


def sold(known: Tables, evening: date, first: int, last: int, name: str) -> pl.DataFrame:
    """Units sold in a window of days, by size."""
    rows = between(known["sales"], evening, first, last)
    return rows.group_by("variant_id").agg(pl.col("units").sum().alias(name))


def days_on_sale(known: Tables, evening: date, most: int) -> pl.Expr:
    """Days of the last `most` on which a shoe was on sale and the shop was keeping records.

    At least a week: what sold in two days says nothing about a month.
    """
    opened = known["store_days"]["day"].min()
    begins = pl.max_horizontal(pl.col("launch_day"), pl.lit(opened))
    return ((pl.lit(evening) - begins).dt.total_days() + 1).clip(7, most)


def shoes(known: Tables, evening: date, windows: Mapping[str, tuple[int, int]]) -> pl.DataFrame:
    """Every shoe (a style in a colour) on sale: its stock, its sizes and its sales by window."""
    rows = sizes(known).filter(pl.col("launch_day") <= evening)
    rows = rows.join(on_record(known, evening), on="variant_id", how="left")
    for name, (first, last) in windows.items():
        rows = rows.join(sold(known, evening, first, last, name), on="variant_id", how="left")
    rows = rows.with_columns(pl.col("recorded_units", *windows).fill_null(0))
    return (
        rows.group_by(SHOE, maintain_order=True)
        .agg(
            launch_day=pl.col("launch_day").min(),
            cost_cents=pl.col("cost_cents").max(),
            stock=pl.col("recorded_units").clip(lower_bound=0).sum(),
            sizes=pl.len(),
            sizes_left=(pl.col("recorded_units") > 0).sum(),
            **{w: pl.col(w).sum() for w in windows},
        )
        .sort(SHOE)
    )
