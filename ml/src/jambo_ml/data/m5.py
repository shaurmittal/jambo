"""Loading the M5 dataset: daily sales of Walmart products, 2011 to 2016.

It comes as three files, described in ml/data/m5/README.md. This file turns them into the one
table the backtest needs, with one row per product and day.

The sales file is "wide": one row per product and store, and one column per day (d_1, d_2, ...).
We need it "long": one row per product, store and day. Turning columns into rows like that is
called "unpivoting". Matching rows of one table to rows of another, such as each day's sales to
that week's price, is called a "join".

The data is for practice only. Its terms forbid commercial use and passing it on.
"""

from pathlib import Path
from typing import Final

import polars as pl
import polars.selectors as cs

from jambo_ml.paths import DATA_DIR

# What a store knows in advance about a coming day. Events and SNAP days (when food benefits
# can be spent) are on a calendar made beforehand. sell_price is left out on purpose: a future
# price is a decision that may not have been made yet.
M5_KNOWN_AHEAD: Final[tuple[str, ...]] = (
    "wm_yr_wk",
    "weekday",
    "month",
    "year",
    "event_name_1",
    "event_type_1",
    "event_name_2",
    "event_type_2",
    "snap",
)

_PRODUCT_COLUMNS = ["series_id", "item_id", "dept_id", "cat_id", "store_id", "state_id"]
_EVENT_COLUMNS = ["event_name_1", "event_type_1", "event_name_2", "event_type_2"]


def load_m5(
    store_id: str | None = None,
    dept_id: str | None = None,
    raw_dir: Path = DATA_DIR / "m5" / "raw",
) -> pl.DataFrame:
    """Load the sales of one store and department, or of all of them when they are None.

    Returns one row per product and day, sorted by product and then by day:

    - series_id: the product in its store, such as FOODS_3_001_CA_1.
    - date, and y: the units sold that day.
    - item_id, dept_id, cat_id, store_id, state_id: what the product is and where it is sold.
    - wm_yr_wk: Walmart's number for the week, which starts on a Saturday.
    - weekday: 1 is Monday and 7 is Sunday. (Walmart's own wday starts on Saturday instead.)
    - month, year.
    - event_name_1 and event_type_1, such as SuperBowl and Sporting. The _2 columns are for a
      second event on the same day. Empty when there is none.
    - snap: whether food benefits (SNAP) could be spent that day in the store's own state.
    - sell_price: the price that week. Empty when the price file has none.

    A product's rows start on the day of its first sale. Earlier zeros are dropped, because they
    most likely mean "not on sale yet". Zeros after the first sale stay: they are real days
    without a sale, or days when the shelf was empty (the data does not say which). A product
    that never sells is left out.
    """
    sales = pl.scan_csv(raw_dir / "sales_train_evaluation.csv")
    _check_choice(sales, "store_id", store_id)
    _check_choice(sales, "dept_id", dept_id)

    # Nothing is read yet. A "lazy" table only collects the steps, and polars does them all at
    # .collect() at the end, skipping any data the steps do not need.
    # Filtering comes first: while the table is wide, 823 products are 823 rows, not 1.6 million.
    if store_id is not None:
        sales = sales.filter(pl.col("store_id") == store_id)
    if dept_id is not None:
        sales = sales.filter(pl.col("dept_id") == dept_id)

    long = sales.with_columns(
        pl.concat_str("item_id", "store_id", separator="_").alias("series_id")
    ).unpivot(
        on=cs.matches(r"^d_\d+$"),  # the day columns: d_1, d_2, ...
        index=_PRODUCT_COLUMNS,
        variable_name="d",
        value_name="y",
    )

    # validate="m:1" ("many to one") stops with an error if the right-hand table has two rows
    # for the same key. Without it, those sales would quietly be counted twice.
    calendar = _read_calendar(raw_dir)
    prices = pl.scan_csv(raw_dir / "sell_prices.csv", schema_overrides={"sell_price": pl.Float64})
    return (
        long.join(calendar, on=["d", "state_id"], how="left", validate="m:1")
        .filter(pl.col("date") >= _first_sale_date())
        .join(prices, on=["store_id", "item_id", "wm_yr_wk"], how="left", validate="m:1")
        .select(
            "series_id",
            "date",
            pl.col("y").cast(pl.Float64),
            *_PRODUCT_COLUMNS[1:],
            "wm_yr_wk",
            "weekday",
            "month",
            "year",
            *_EVENT_COLUMNS,
            "snap",
            "sell_price",
        )
        .sort("series_id", "date")
        .collect()
    )


def m5_data_version(store_id: str | None, dept_id: str | None) -> str:
    """Say which data was used, for the leaderboard.

    The md5 is a fingerprint of the zip file from Kaggle: any change to the file changes it. It
    was worked out when the zip was downloaded (see ml/data/m5/README.md), not by this function.
    """
    chosen = f"{store_id or 'all stores'}/{dept_id or 'all departments'}"
    return f"m5 kaggle zip md5 86f57416; {chosen}; d_1-d_1941"


def _first_sale_date() -> pl.Expr:
    """The first day each product sold anything.

    .over("series_id") means "work this out for each product separately". A product that never
    sold gets an empty answer, and a filter drops rows it cannot say yes to.
    """
    return pl.col("date").filter(pl.col("y") > 0).min().over("series_id")


def _check_choice(sales: pl.LazyFrame, column: str, choice: str | None) -> None:
    """Raise a ValueError if the store or department asked for is not in the file."""
    if choice is None:
        return
    valid = sales.select(pl.col(column).unique().sort()).collect()[column].to_list()
    if choice not in valid:
        raise ValueError(f"{column} '{choice}' is not in the M5 data. Valid: {', '.join(valid)}")


def _read_calendar(raw_dir: Path) -> pl.LazyFrame:
    """Read the calendar as one row per day and state, with that state's SNAP flag in `snap`.

    The file has one SNAP column per state (snap_CA, snap_TX, snap_WI). Turning them into rows
    lets a store pick up its own state's flag through the join, so it can never get another's.
    """
    # An event column can be empty for a long stretch, so say that it holds text.
    calendar = pl.scan_csv(
        raw_dir / "calendar.csv", schema_overrides=dict.fromkeys(_EVENT_COLUMNS, pl.String)
    )
    date = pl.col("date").str.to_date("%Y-%m-%d")
    return calendar.unpivot(
        on=cs.starts_with("snap_"),
        index=["d", "date", "wm_yr_wk", *_EVENT_COLUMNS],
        variable_name="state_id",
        value_name="snap",
    ).select(
        "d",
        pl.col("state_id").str.strip_prefix("snap_"),
        date,
        "wm_yr_wk",
        date.dt.weekday().alias("weekday"),
        date.dt.month().alias("month"),
        date.dt.year().cast(pl.Int16).alias("year"),
        *_EVENT_COLUMNS,
        pl.col("snap") == 1,
    )
