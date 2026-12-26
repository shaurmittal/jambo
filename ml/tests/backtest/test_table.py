"""The harness refuses a sales table it could misread, and says what is wrong with it."""

from datetime import date

import polars as pl
import pytest

from jambo_ml.backtest.table import check_sales_table

GOOD = pl.DataFrame(
    {
        "series_id": ["boot", "boot", "sandal"],
        "date": [date(2026, 1, 1), date(2026, 1, 2), date(2026, 1, 2)],
        "y": [1.0, 0.0, 2.0],
    }
)


def test_a_good_table_passes() -> None:
    check_sales_table(GOOD)
    # Extra columns are none of the harness's business, and neither is the order of the rows.
    check_sales_table(GOOD.with_columns(price=pl.lit("anything")).reverse())


@pytest.mark.parametrize("column", ["series_id", "date", "y"])
def test_a_missing_column_is_refused(column: str) -> None:
    with pytest.raises(ValueError, match=f"no column named '{column}'"):
        check_sales_table(GOOD.drop(column))


@pytest.mark.parametrize(
    ("column", "wrong_type"),
    [("series_id", pl.Categorical), ("date", pl.Datetime), ("y", pl.Int64)],
)
def test_a_column_of_the_wrong_type_is_refused(column: str, wrong_type: type[pl.DataType]) -> None:
    with pytest.raises(ValueError, match=f"'{column}' should be"):
        check_sales_table(GOOD.with_columns(pl.col(column).cast(wrong_type)))


def test_the_same_product_and_day_twice_is_refused() -> None:
    twice = pl.concat([GOOD, GOOD.head(1)])
    with pytest.raises(ValueError, match="more than one row.*boot.*2026-01-01"):
        check_sales_table(twice)


@pytest.mark.parametrize("column", ["series_id", "date", "y"])
def test_an_empty_cell_is_refused(column: str) -> None:
    # An average skips empty cells without a word, which would hide the problem.
    with pytest.raises(ValueError, match=f"'{column}' has 3 empty"):
        check_sales_table(GOOD.with_columns(pl.lit(None, GOOD.schema[column]).alias(column)))


@pytest.mark.parametrize("value", [float("nan"), float("inf")])
def test_sales_that_are_not_a_number_are_refused(value: float) -> None:
    with pytest.raises(ValueError, match="'y' has 3 .*not finite"):
        check_sales_table(GOOD.with_columns(y=pl.lit(value)))


def test_a_missing_day_in_the_middle_is_refused() -> None:
    # Boots have Jan 1 and Jan 3. Was nothing sold on Jan 2, or is the row lost?
    gap = GOOD.head(2).with_columns(date=pl.Series([date(2026, 1, 1), date(2026, 1, 3)]))
    with pytest.raises(ValueError, match="missing days.*boot"):
        check_sales_table(gap)
