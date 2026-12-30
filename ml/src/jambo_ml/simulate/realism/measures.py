"""How often nothing sells, how sales spread, and how strong their patterns are, per store.

The same code runs on generated and on real stores. docs/realism/PLAN.md defines every measure
and works one small example of each by hand; the tests use those examples.

The table handed in has one row per product and day that had a sale, or more rows than that:
store_id, series_id, date and y. Days without a row count as days without a sale.
"""

from datetime import date, timedelta
from typing import Final

import polars as pl

WEEKS: Final = 46

MEASURES: Final[tuple[str, ...]] = (
    "zero_days",
    "zero_days_to_last_sale",
    "zero_weeks",
    "dispersion",
    "top_fifth_share",
    "weekday_swing",
    "weekday_strength",
    "month_swing",
    "month_strength",
)

_SERIES: Final = ["store_id", "series_id"]


def first_monday_of_june(year: int) -> date:
    """The day the window starts."""
    first = date(year, 6, 1)
    return first + timedelta(days=-first.weekday() % 7)


def measure_stores(sales: pl.DataFrame, start: date, weeks: int = WEEKS) -> pl.DataFrame:
    """One row per store with every measure, over whole weeks from a Monday.

    A store that sold nothing in the window has no row.
    """
    if start.weekday() != 0:
        raise ValueError(f"The window has to start on a Monday, not on {start:%A} {start}")
    days = filled_days(sales, start, weeks)
    parts = [_zero_days(days), _weekly_measures(days, start), _top_fifth(days)]
    parts += [_weekday_pattern(days, start, weeks), _month_pattern(days, start, weeks)]
    table = parts[0]
    for part in parts[1:]:
        table = table.join(part, on="store_id", how="left", validate="1:1")
    return table.select("store_id", "products", "units", *MEASURES).sort("store_id")


def peaks(sales: pl.DataFrame, start: date, weeks: int = WEEKS) -> pl.DataFrame:
    """The best weekday (1 is Monday, 7 is Sunday) and month (1 to 12) of every store.

    The ratios are the ones behind the swings, so the best is the one the swing is measured
    from. Of two that are equally good the earlier one is given.
    """
    if start.weekday() != 0:
        raise ValueError(f"The window has to start on a Monday, not on {start:%A} {start}")
    days = filled_days(sales, start, weeks)
    weekday = _best(_weekday_ratios(days, start, weeks)).rename({"group": "best_weekday"})
    month = _best(_month_ratios(days, start, weeks)).select(
        "store_id", best_month=pl.col("group").dt.month()
    )
    return weekday.join(month, on="store_id", how="left", validate="1:1").sort("store_id")


def filled_days(sales: pl.DataFrame, start: date, weeks: int) -> pl.DataFrame:
    """Every day of each product from its first sale in the window on, with 0 where none sold."""
    end = start + timedelta(days=7 * weeks - 1)
    sold = (
        sales.filter(pl.col("date").is_between(start, end))
        .group_by(*_SERIES, "date")
        .agg(pl.col("y").sum())
        .filter(pl.col("y") != 0)
    )
    if not sold.filter(~(pl.col("y") > 0)).is_empty():
        raise ValueError("Units sold cannot be below 0 or unknown. Take returns out first")
    return (
        sold.group_by(_SERIES)
        .agg(first=pl.col("date").min(), last=pl.col("date").max())
        .with_columns(date=pl.date_ranges("first", pl.lit(end)))
        .explode("date")
        .join(sold, on=[*_SERIES, "date"], how="left", validate="1:1")
        .with_columns(pl.col("y").fill_null(0))
    )


def _zero_days(days: pl.DataFrame) -> pl.DataFrame:
    none_sold = pl.col("y") == 0
    return days.group_by("store_id").agg(
        products=pl.col("series_id").n_unique(),
        units=pl.col("y").sum(),
        zero_days=none_sold.mean(),
        zero_days_to_last_sale=none_sold.filter(pl.col("date") <= pl.col("last")).mean(),
    )


def _weekly_measures(days: pl.DataFrame, start: date) -> pl.DataFrame:
    """Weeks count from the first one the product was on sale for in full."""
    weeks = (
        days.group_by(*_SERIES, week=week_of(start))
        .agg(pl.col("y").sum(), days=pl.len())
        .filter(pl.col("days") == 7)
    )
    products = weeks.group_by(_SERIES).agg(
        weeks=pl.len(),
        zeros=(pl.col("y") == 0).sum(),
        mean=pl.col("y").mean(),
        variance=pl.col("y").var(),  # None for a product with a single week
    )
    enough = pl.col("weeks") > 1
    return products.group_by("store_id").agg(
        zero_weeks=pl.col("zeros").sum() / pl.col("weeks").sum(),
        dispersion=ratio(
            pl.col("variance").filter(enough).sum(), pl.col("mean").filter(enough).sum()
        ),
    )


def _top_fifth(days: pl.DataFrame) -> pl.DataFrame:
    units = days.group_by(_SERIES).agg(pl.col("y").sum())
    best = pl.col("y").sort(descending=True).head((pl.len() / 5).ceil().cast(pl.Int64))
    return units.group_by("store_id").agg(top_fifth_share=best.sum() / pl.col("y").sum())


def _weekday_pattern(days: pl.DataFrame, start: date, weeks: int) -> pl.DataFrame:
    return _pattern(_weekday_ratios(days, start, weeks), "weekday")


def _weekday_ratios(days: pl.DataFrame, start: date, weeks: int) -> pl.DataFrame:
    totals = _store_days(days, start, weeks).with_columns(
        average=pl.col("y").mean().over("store_id", "week")
    )
    return totals.filter(pl.col("average") > 0).select(
        "store_id", group=pl.col("date").dt.weekday(), ratio=pl.col("y") / pl.col("average")
    )


def _month_pattern(days: pl.DataFrame, start: date, weeks: int) -> pl.DataFrame:
    return _pattern(_month_ratios(days, start, weeks), "month")


def _month_ratios(days: pl.DataFrame, start: date, weeks: int) -> pl.DataFrame:
    totals = (
        _store_days(days, start, weeks)
        .group_by("store_id", "week")
        .agg(pl.col("y").sum(), monday=pl.col("date").min())
    )
    return totals.select(
        "store_id",
        group=pl.col("monday").dt.truncate("1mo"),
        ratio=pl.col("y") / pl.col("y").mean().over("store_id"),
    )


def _best(ratios: pl.DataFrame) -> pl.DataFrame:
    average = ratios.group_by("store_id", "group").agg(pl.col("ratio").mean())
    ranked = average.sort("store_id", -pl.col("ratio").round(9), "group")
    return ranked.group_by("store_id", maintain_order=True).agg(pl.col("group").first())


def _pattern(ratios: pl.DataFrame, name: str) -> pl.DataFrame:
    """The size of a pattern, and the share of the ratios' variance it explains."""
    in_group = ratios.with_columns(index=pl.col("ratio").mean().over("store_id", "group"))
    return in_group.group_by("store_id").agg(
        (pl.col("index").max() - pl.col("index").min()).alias(f"{name}_swing"),
        ratio(pl.col("index").var(), pl.col("ratio").var()).alias(f"{name}_strength"),
    )


def _store_days(days: pl.DataFrame, start: date, weeks: int) -> pl.DataFrame:
    """The store's total on every day of the window, also the days before any sale."""
    calendar = pl.DataFrame({"date": [start + timedelta(days=n) for n in range(7 * weeks)]})
    totals = days.group_by("store_id", "date").agg(pl.col("y").sum())
    return (
        days.select(pl.col("store_id").unique())
        .join(calendar, how="cross")
        .join(totals, on=["store_id", "date"], how="left", validate="1:1")
        .with_columns(pl.col("y").fill_null(0), week=week_of(start))
    )


def week_of(start: date) -> pl.Expr:
    return (pl.col("date") - pl.lit(start)).dt.total_days() // 7


def ratio(part: pl.Expr, whole: pl.Expr) -> pl.Expr:
    """None where there is nothing to divide by, for example when every day is the same."""
    return pl.when(whole > 1e-12).then(part / whole)
