"""Checking a table before we trust it.

Every table of sales in this project has the same shape, one row per product and day:

- series_id (text): one product in one store. Its sales over time are called a "series".
- date: the day.
- y (a decimal number): units sold that day. "y" is the usual name for the thing to predict.
- anything else, such as the price or the department. The checks here ignore those columns.

A table that breaks these rules would not crash. It would give wrong scores that look fine,
so we stop and say what is wrong instead.
"""

from collections.abc import Mapping

import polars as pl
from polars.datatypes import DataTypeClass

# One row is named by its product and its day.
KEYS = ["series_id", "date"]


def check_columns(table: pl.DataFrame, required: Mapping[str, DataTypeClass], what: str) -> None:
    """Check that columns exist, have the right type, and hold a usable value in every row.

    `what` says whose table it is, and starts the error message.
    """
    for name, expected in required.items():
        if name not in table.columns:
            raise ValueError(f"{what}: there is no column named '{name}'")
        column = table[name]
        if column.dtype != expected:
            raise ValueError(f"{what}: column '{name}' should be {expected}, not {column.dtype}")
        if empty := column.null_count():
            raise ValueError(f"{what}: column '{name}' has {empty} empty cells")
        if expected == pl.Float64 and (bad := (~column.is_finite()).sum()):
            raise ValueError(
                f"{what}: column '{name}' has {bad} values that are not finite numbers "
                "(NaN, which means 'not a number', or infinity)"
            )


def check_no_repeats(table: pl.DataFrame, what: str) -> None:
    """Check that no product has two rows for the same day."""
    repeated = table.select(KEYS).is_duplicated()
    if repeated.any():
        name, day = table.filter(repeated).select(KEYS).row(0)
        raise ValueError(f"{what}: more than one row for the same product and day: {name}, {day}")


def check_sales_table(data: pl.DataFrame) -> None:
    """Raise a ValueError if this is not a proper sales table, as described in this file.

    Each product also needs a row for every day between its first row and its last. A missing
    day is unclear: it may mean nothing was sold (then the row should say 0) or that data was
    lost. It also breaks anything that counts rows to count days, such as "the last 7 days".
    """
    what = "The sales table"
    check_columns(data, {"series_id": pl.String, "date": pl.Date, "y": pl.Float64}, what)
    check_no_repeats(data, what)

    days_covered = (pl.col("date").max() - pl.col("date").min()).dt.total_days() + 1
    gaps = (
        data.group_by("series_id")
        .agg((days_covered - pl.len()).alias("missing"))
        .filter(pl.col("missing") > 0)
        .sort("series_id")
    )
    if not gaps.is_empty():
        name, missing = gaps.row(0)
        raise ValueError(
            f"{what}: {gaps.height} products have missing days between their first and last row, "
            f"for example {name} ({missing} missing). If nothing was sold on those days, add "
            "rows with y = 0"
        )
