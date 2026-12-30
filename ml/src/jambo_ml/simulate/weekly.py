"""The tables a forecast is tested on: units sold per day, and per week.

A saved run lists every sale on its own line. A forecasting method wants one row per product
and day, with a 0 on the days nothing sold. This file turns the first into the second.

It reads the run's observed folder and nothing else. The hidden folder and manifest.json hold
things no store could know, so a table made here cannot leak them.

"On offer" means launched, whether or not any units were left. Two levels are used:

- variant: one style in one colour and one size.
- style_color: one style in one colour, with its sizes added together.

One store is worked on at a time, so a run with many stores needs no more memory than its
largest store and the finished table.
"""

from datetime import UTC, date, datetime
from pathlib import Path
from typing import Final, Literal, get_args

import polars as pl

from jambo_ml.simulate.core.clock import is_utc

Level = Literal["variant", "style_color"]

# What makes up the name of a series. "|" joins the parts, because variant ids contain "/".
_SERIES_PARTS: Final[dict[str, tuple[str, ...]]] = {
    "variant": ("store_id", "variant_id"),
    "style_color": ("store_id", "style_id", "color"),
}
_VARIANT_DAY: Final = ["store_id", "variant_id", "day"]


def daily_sales_table(
    run_dir: Path, *, level: Level, cutoff: datetime | None = None
) -> pl.DataFrame:
    """Units sold per series and day, in the form backtest/table.py asks for.

    The columns are series_id, date (on the store's own calendar) and y. A series starts on
    the day it launched, or on the run's first day if it launched earlier. No day is missing.

    With a cutoff, the table is what the store knew at that instant. Only rows available
    strictly before it count, and only days that were over: the ones whose closing stock count
    was in. That leaves out the day the cutoff falls on, unless the store had already closed.

    A day can be over while its last sales still have to be keyed in. It is in the table all the
    same, with too few sales, and a table made after the entry has them all. A real store's
    export looks just like that on the evening of a bad day, so nothing here hides it. Without
    a cutoff every sale counts, also one that was keyed in after the run ended.
    """
    if level not in get_args(Level):
        raise ValueError(f"The level has to be one of {get_args(Level)}, not {level!r}")
    stores = [
        _variant_days(run_dir, store_id, cutoff)
        .group_by(series_id(level), date=pl.col("day"))
        .agg(y=pl.col("units").sum().cast(pl.Float64))
        for store_id in _store_ids(run_dir)
    ]
    return pl.concat(stores).sort("series_id", "date")


def weekly_sales_table(run_dir: Path, *, cutoff: datetime | None = None) -> pl.DataFrame:
    """Units sold per store, style, colour and week. The cutoff works as in the daily table.

    So a week that has just ended can be short of the sales of its last day.

    Weeks start on Monday, and a week the run only partly covers is left out. The columns:

    - series_id and week_start: which row this is.
    - y and paid_cents: the units sold and what was paid for them.
    - days_on_offer: 7, or fewer in the week of the launch.
    - days_in_stock: on how many days the records showed at least one unit, in any size, at
      closing time. An empty shelf sells nothing whatever people want, so weeks that were in
      stock are scored on their own. None when a stock count is missing: unknown is not 0.
    """
    stores = [_weeks_of(run_dir, store_id, cutoff) for store_id in _store_ids(run_dir)]
    return pl.concat(stores).sort("series_id", "week_start")


def _weeks_of(run_dir: Path, store_id: str, cutoff: datetime | None) -> pl.DataFrame:
    recorded = (
        observed_table(run_dir, "snapshots", cutoff)
        .filter(pl.col("store_id") == store_id)
        .select(*_VARIANT_DAY, "recorded_units")
        .collect()
    )
    days = (
        _variant_days(run_dir, store_id, cutoff)
        .join(recorded, on=_VARIANT_DAY, how="left")
        .group_by(series_id("style_color"), "day", "first_day", "last_day")
        .agg(
            pl.col("units", "paid_cents").sum(),
            in_stock=(pl.col("recorded_units") > 0).any(),
            unknown=pl.col("recorded_units").is_null().any(),
        )
        .with_columns(week_start=pl.col("day").dt.truncate("1w"))
    )
    whole_weeks = days.filter(
        pl.col("week_start") >= pl.col("first_day"),
        pl.col("week_start").dt.offset_by("6d") <= pl.col("last_day"),
    )
    return whole_weeks.group_by("series_id", "week_start").agg(
        y=pl.col("units").sum().cast(pl.Float64),
        paid_cents=pl.col("paid_cents").sum(),
        days_on_offer=pl.len().cast(pl.Int64),
        days_in_stock=pl.when(~pl.col("unknown").any()).then(
            pl.col("in_stock").sum().cast(pl.Int64)
        ),
    )


def series_id(level: Level) -> pl.Expr:
    """The name of a series, for example "store-0|style-3|black"."""
    return pl.concat_str(_SERIES_PARTS[level], separator="|").alias("series_id")


def _store_ids(run_dir: Path) -> list[str]:
    """Every store in the folder: the ones with closing stock counts or with a catalog.

    The counts alone would not do. An export from before the first closing time has none, and
    then there would be no store to make an empty table for. The catalog alone would not do
    either: a run that lacks it has to be refused, and not come out as an empty table.
    """
    ids = pl.concat(
        observed_table(run_dir, table).select("store_id") for table in ("snapshots", "catalog")
    )
    return sorted(ids.unique().collect()["store_id"])


def _variant_days(run_dir: Path, store_id: str, cutoff: datetime | None) -> pl.DataFrame:
    """One row per variant and day on offer in one store, with the units sold and money paid.

    first_day and last_day are the first and last day the table covers.
    """

    def rows_of(table: str) -> pl.LazyFrame:
        return observed_table(run_dir, table, cutoff).filter(pl.col("store_id") == store_id)

    # Every variant on offer is counted at every close, so the counts say which days are over.
    calendar = (
        rows_of("snapshots")
        .group_by("store_id")
        .agg(first_day=pl.col("day").min(), last_day=pl.col("day").max())
    )
    offered = (
        rows_of("catalog")
        .select("store_id", "variant_id", "style_id", "color", "launch_day")
        .join(calendar, on="store_id")
        .with_columns(start=pl.max_horizontal("launch_day", "first_day"))
        .filter(pl.col("start") <= pl.col("last_day"))
        .with_columns(day=pl.date_ranges("start", "last_day"))
        .drop("launch_day", "start")
        .explode("day")
        .collect()
    )
    sold = (
        rows_of("sales")
        .join(calendar, on="store_id")
        .filter(pl.col("day") <= pl.col("last_day"))
        .group_by(_VARIANT_DAY)
        .agg(pl.col("units", "paid_cents").sum())
        .collect()
    )
    # A sale with no place in the table would vanish from it without a word.
    lost = sold.join(offered, on=_VARIANT_DAY, how="anti")
    if not lost.is_empty():
        _, variant_id, day = lost.select(_VARIANT_DAY).row(0)
        raise ValueError(
            f"{store_id} sold {variant_id} on {day}, but its catalog does not have it on offer "
            "that day. These tables need a run whose stores have a catalog"
        )
    return offered.join(sold, on=_VARIANT_DAY, how="left").with_columns(
        pl.col("units", "paid_cents").fill_null(0)
    )


def on_the_list(run_dir: Path, rows: pl.LazyFrame) -> pl.LazyFrame:
    """These rows with what their variant costs on that day, and its full price on the brand's list.

    rows needs store_id, variant_id and day. The catalog has the two amounts of the day on which a
    variant was listed, and with price_rises they can be others later. So whoever needs a cost or a
    list price asks here and never the catalog alone. What it does not know has empty ones.

    It is the brand's list and not the tag: a shoe that is sold at less can still have an older full
    price on it. What a shopper pays is in price_changes and in the sales.
    """
    product, amounts = ["store_id", "variant_id"], ["cost_cents", "list_price_cents"]
    catalog = observed_table(run_dir, "catalog").select(*product, *amounts)
    # Only a run in which something got another price has the other table.
    if not _path(run_dir, "price_list_changes").is_file():
        return rows.join(catalog, on=product, how="left", maintain_order="left")
    changes = observed_table(run_dir, "price_list_changes").select(*product, *amounts, day="day")
    lists = pl.concat([catalog.with_columns(day=pl.lit(date.min)), changes], how="diagonal")
    return (
        rows.with_row_index("_place")
        .sort("day")
        .join_asof(lists.sort("day"), on="day", by=product, check_sortedness=False)
        .sort("_place")
        .drop("_place")
    )


def observed_table(run_dir: Path, table: str, cutoff: datetime | None = None) -> pl.LazyFrame:
    """One observed table, with only the rows the store's systems showed before the cutoff."""
    rows = pl.scan_parquet(_path(run_dir, table))
    if cutoff is None:
        return rows
    if not is_utc(cutoff):
        raise ValueError(f"The cutoff has to be a UTC time, not {cutoff!r}")
    return rows.filter(pl.col("available_at") < cutoff.astimezone(UTC))


def _path(run_dir: Path, table: str) -> Path:
    return run_dir / "observed" / f"synthetic_observed_{table}.parquet"
