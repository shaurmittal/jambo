"""The M5 (Walmart) loader: from three raw files to the one table the backtest needs.

The first tests use a tiny made-up copy of the raw files, so they run on any machine. The ones
marked needs_data read the real files and check them against numbers worked out separately.
"""

import time
from collections.abc import Callable
from datetime import date, timedelta
from functools import cache
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.backtest.table import check_sales_table
from jambo_ml.data.m5 import M5_KNOWN_AHEAD, load_m5, m5_data_version

FIRST_DAY = date(2011, 1, 29)  # a Saturday, the day Walmart's weeks start on
WEEK_1, WEEK_2 = 11101, 11102  # days 1 to 7, and days 8 to 10

# Made-up sales of d_1 to d_10. The rows are out of order on purpose.
SYNTHETIC_SALES = {
    ("TX_1", "HOBBIES_1_001"): [0, 1, 0, 0, 0, 0, 0, 0, 0, 0],
    ("TX_1", "FOODS_1_001"): [0, 0, 0, 0, 0, 0, 0, 5, 0, 1],
    ("CA_1", "HOBBIES_1_001"): [1, 0, 0, 0, 0, 0, 0, 0, 0, 4],
    ("CA_1", "FOODS_1_002"): [0, 0, 0, 0, 0, 0, 0, 0, 0, 0],  # never sells
    ("CA_1", "FOODS_1_001"): [0, 0, 3, 0, 1, 0, 0, 2, 0, 0],
}

# FOODS_1_001 costs more in Texas. HOBBIES_1_001 has no price in California in week 2.
SYNTHETIC_PRICES = [
    ("CA_1", "FOODS_1_001", WEEK_1, 2.0),
    ("CA_1", "FOODS_1_001", WEEK_2, 2.5),
    ("CA_1", "HOBBIES_1_001", WEEK_1, 9.0),
    ("TX_1", "FOODS_1_001", WEEK_2, 3.0),
    ("TX_1", "HOBBIES_1_001", WEEK_1, 8.0),
    ("TX_1", "HOBBIES_1_001", WEEK_2, 8.0),
]


def write_tiny_synthetic_m5(folder: Path) -> Path:
    """Write the three raw files with made-up numbers: 2 stores, 2 departments, 10 days."""
    sales = [
        {
            "id": f"{item}_{store}_evaluation",
            "item_id": item,
            "dept_id": item[:-4],  # FOODS_1_001 is in FOODS_1
            "cat_id": item[:-6],  # and FOODS_1 is in FOODS
            "store_id": store,
            "state_id": store[:2],
        }
        | {f"d_{day}": units for day, units in enumerate(units_per_day, start=1)}
        for (store, item), units_per_day in SYNTHETIC_SALES.items()
    ]
    pl.DataFrame(sales).write_csv(folder / "sales_train_evaluation.csv")

    prices = pl.DataFrame(
        SYNTHETIC_PRICES, schema=["store_id", "item_id", "wm_yr_wk", "sell_price"], orient="row"
    )
    prices.write_csv(folder / "sell_prices.csv")

    calendar = []
    # Like the real calendar, it runs past the last day of sales.
    for day in range(1, 13):
        today = FIRST_DAY + timedelta(days=day - 1)
        calendar.append(
            {
                "date": today.isoformat(),
                "wm_yr_wk": WEEK_1 if day <= 7 else WEEK_2,
                "weekday": today.strftime("%A"),
                "wday": (day - 1) % 7 + 1,  # Walmart's own numbering: 1 = Saturday
                "month": today.month,
                "year": today.year,
                "d": f"d_{day}",
                "event_name_1": "SuperBowl" if day == 9 else None,
                "event_type_1": "Sporting" if day == 9 else None,
                "event_name_2": None,
                "event_type_2": None,
                "snap_CA": int(day in (4, 5)),
                "snap_TX": int(day in (8, 10)),
                "snap_WI": 1,
            }
        )
    pl.DataFrame(calendar).write_csv(folder / "calendar.csv")
    return folder


@pytest.fixture
def raw_dir(tmp_path: Path) -> Path:
    return write_tiny_synthetic_m5(tmp_path)


def one_product(table: pl.DataFrame, series_id: str) -> pl.DataFrame:
    return table.filter(pl.col("series_id") == series_id)


def test_one_row_per_product_and_day_from_the_first_sale_on(raw_dir: Path) -> None:
    boots = one_product(load_m5(raw_dir=raw_dir), "FOODS_1_001_CA_1")
    # Days 1 and 2 come before the first sale, so they are gone. The zeros after it stay,
    # including the ones at the very end.
    assert boots["y"].to_list() == [3.0, 0.0, 1.0, 0.0, 0.0, 2.0, 0.0, 0.0]
    # d_3 is two days after January 29, and d_10 is February 7.
    assert boots["date"].to_list() == [date(2011, 1, 31) + timedelta(days=n) for n in range(8)]


def test_a_product_that_never_sells_is_dropped(raw_dir: Path) -> None:
    table = load_m5(raw_dir=raw_dir)
    assert table["series_id"].unique(maintain_order=True).to_list() == [
        "FOODS_1_001_CA_1",
        "FOODS_1_001_TX_1",
        "HOBBIES_1_001_CA_1",
        "HOBBIES_1_001_TX_1",
    ]


def test_the_table_has_the_promised_columns_and_order(raw_dir: Path) -> None:
    table = load_m5(raw_dir=raw_dir)
    assert dict(table.schema) == {
        "series_id": pl.String,
        "date": pl.Date,
        "y": pl.Float64,
        "item_id": pl.String,
        "dept_id": pl.String,
        "cat_id": pl.String,
        "store_id": pl.String,
        "state_id": pl.String,
        "wm_yr_wk": pl.Int64,
        "weekday": pl.Int8,
        "month": pl.Int8,
        "year": pl.Int16,
        "event_name_1": pl.String,
        "event_type_1": pl.String,
        "event_name_2": pl.String,
        "event_type_2": pl.String,
        "snap": pl.Boolean,
        "sell_price": pl.Float64,
    }
    assert table.equals(table.sort("series_id", "date"))
    check_sales_table(table)


def test_each_row_keeps_its_own_product_details(raw_dir: Path) -> None:
    rows = one_product(load_m5(raw_dir=raw_dir), "HOBBIES_1_001_TX_1")
    details = rows.select("item_id", "dept_id", "cat_id", "store_id", "state_id").unique()
    assert details.rows() == [("HOBBIES_1_001", "HOBBIES_1", "HOBBIES", "TX_1", "TX")]


def test_the_price_is_the_one_for_that_product_store_and_week(raw_dir: Path) -> None:
    table = load_m5(raw_dir=raw_dir)
    # On sale from d_3: five days in week 1, then three in week 2 at a new price.
    assert one_product(table, "FOODS_1_001_CA_1")["sell_price"].to_list() == [2.0] * 5 + [2.5] * 3
    assert one_product(table, "FOODS_1_001_TX_1")["sell_price"].to_list() == [3.0] * 3


def test_a_week_without_a_price_is_empty_and_keeps_its_rows(raw_dir: Path) -> None:
    prices = one_product(load_m5(raw_dir=raw_dir), "HOBBIES_1_001_CA_1")["sell_price"]
    assert prices.to_list() == [9.0] * 7 + [None] * 3


def test_snap_is_the_flag_of_the_stores_own_state(raw_dir: Path) -> None:
    table = load_m5(raw_dir=raw_dir).filter(pl.col("snap"))
    days = {
        store: table.filter(pl.col("store_id") == store)["date"].unique().sort().to_list()
        for store in ("CA_1", "TX_1")
    }
    assert days == {
        "CA_1": [date(2011, 2, 1), date(2011, 2, 2)],  # d_4 and d_5
        "TX_1": [date(2011, 2, 5), date(2011, 2, 7)],  # d_8 and d_10
    }


def test_calendar_columns_describe_the_day(raw_dir: Path) -> None:
    table = one_product(load_m5(raw_dir=raw_dir), "HOBBIES_1_001_CA_1")
    calendar = ["wm_yr_wk", "weekday", "month", "year", "event_name_1", "event_type_1"]
    by_day = {row["date"]: row for row in table.select("date", *calendar).to_dicts()}

    # Saturday is 6 when Monday is 1. Walmart's own column would say 1.
    assert by_day[date(2011, 1, 29)] == {
        "date": date(2011, 1, 29),
        "wm_yr_wk": WEEK_1,
        "weekday": 6,
        "month": 1,
        "year": 2011,
        "event_name_1": None,
        "event_type_1": None,
    }
    assert by_day[date(2011, 2, 6)] == {
        "date": date(2011, 2, 6),
        "wm_yr_wk": WEEK_2,
        "weekday": 7,
        "month": 2,
        "year": 2011,
        "event_name_1": "SuperBowl",
        "event_type_1": "Sporting",
    }


def test_store_and_department_filters(raw_dir: Path) -> None:
    def products(**filters: str) -> set[str]:
        return set(load_m5(**filters, raw_dir=raw_dir)["series_id"])

    assert products(store_id="TX_1") == {"FOODS_1_001_TX_1", "HOBBIES_1_001_TX_1"}
    assert products(dept_id="FOODS_1") == {"FOODS_1_001_CA_1", "FOODS_1_001_TX_1"}
    assert products(store_id="CA_1", dept_id="FOODS_1") == {"FOODS_1_001_CA_1"}


def test_an_unknown_store_or_department_is_refused(raw_dir: Path) -> None:
    with pytest.raises(ValueError, match="store_id 'NY_1'.*CA_1, TX_1"):
        load_m5(store_id="NY_1", raw_dir=raw_dir)
    with pytest.raises(ValueError, match="dept_id 'SHOES_1'.*FOODS_1, HOBBIES_1"):
        load_m5(dept_id="SHOES_1", raw_dir=raw_dir)


def test_two_prices_for_the_same_week_are_refused(raw_dir: Path) -> None:
    # Otherwise the join would quietly give that week's days two rows each.
    path = raw_dir / "sell_prices.csv"
    path.write_text(path.read_text() + f"CA_1,FOODS_1_001,{WEEK_1},1.99\n")
    with pytest.raises(pl.exceptions.ComputeError, match="m:1"):
        load_m5(raw_dir=raw_dir)


def test_known_ahead_leaves_out_sales_and_price(raw_dir: Path) -> None:
    assert set(M5_KNOWN_AHEAD) == {
        "wm_yr_wk",
        "weekday",
        "month",
        "year",
        "event_name_1",
        "event_type_1",
        "event_name_2",
        "event_type_2",
        "snap",
    }
    assert set(M5_KNOWN_AHEAD) <= set(load_m5(raw_dir=raw_dir).columns)


def test_data_version_names_the_file_and_the_slice() -> None:
    assert (
        m5_data_version("CA_1", "FOODS_3") == "m5 kaggle zip md5 86f57416; CA_1/FOODS_3; d_1-d_1941"
    )
    assert (
        m5_data_version(None, None)
        == "m5 kaggle zip md5 86f57416; all stores/all departments; d_1-d_1941"
    )


# --- The real files -------------------------------------------------------------------------

SALES_FILE = "m5/raw/sales_train_evaluation.csv"


@cache
def load_real(store_id: str, dept_id: str) -> pl.DataFrame:
    """Load a slice of the real data once, and share it between the tests below."""
    return load_m5(store_id, dept_id)


@pytest.mark.needs_data
def test_real_slice_has_the_expected_size_and_dates(data_path: Callable[[str], Path]) -> None:
    data_path(SALES_FILE)
    table = load_real("CA_1", "FOODS_3")
    assert table["series_id"].n_unique() == 823
    assert table.height == 1_278_549
    assert table["date"].min() >= date(2011, 1, 29)
    assert table["date"].max() == date(2016, 5, 22)
    # Rounded, as they were first measured.
    assert round((table["y"] == 0).mean(), 3) == 0.413
    assert round(table["y"].mean(), 2) == 3.12
    check_sales_table(table)


@pytest.mark.needs_data
def test_real_totals_match_the_raw_file_read_another_way(data_path: Callable[[str], Path]) -> None:
    """Add up the raw text file with plain Python, without polars and without the loader."""
    rows, units = 0, 0
    with data_path(SALES_FILE).open() as file:
        next(file)  # the line with the column names
        for line in file:
            if line.startswith("FOODS_3_") and "_CA_1_evaluation" in line:
                sales = [int(cell) for cell in line.split(",")[6:]]
                units += sum(sales)
                first_sale = next(day for day, sold in enumerate(sales) if sold > 0)
                rows += len(sales) - first_sale
    table = load_real("CA_1", "FOODS_3")
    assert table["y"].sum() == units
    assert table.height == rows


@pytest.mark.needs_data
def test_real_calendar_starts_on_january_29_2011(data_path: Callable[[str], Path]) -> None:
    data_path(SALES_FILE)
    # Some products sold on d_1, the first day in the file, so the table must start there.
    assert load_real("CA_1", "FOODS_3")["date"].min() == date(2011, 1, 29)


@pytest.mark.needs_data
def test_real_price_of_one_product_in_one_week(data_path: Callable[[str], Path]) -> None:
    data_path(SALES_FILE)
    week = load_real("CA_1", "HOBBIES_1").filter(
        pl.col("item_id") == "HOBBIES_1_001", pl.col("wm_yr_wk") == 11325
    )
    assert week["sell_price"].unique().to_list() == [9.58]


@pytest.mark.needs_data
def test_real_slice_loads_in_under_ten_seconds(data_path: Callable[[str], Path]) -> None:
    data_path(SALES_FILE)
    start = time.perf_counter()
    load_m5("CA_1", "FOODS_3")
    assert time.perf_counter() - start < 10
