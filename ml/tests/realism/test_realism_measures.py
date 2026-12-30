"""The examples worked by hand in docs/realism/PLAN.md, and the rules about the window."""

from collections.abc import Sequence
from datetime import date, timedelta

import polars as pl
import pytest

from jambo_ml.simulate.realism.measures import first_monday_of_june, measure_stores, peaks

MONDAY = date(2026, 6, 1)


def sales(products: dict[str, Sequence[float]], store: str = "a", step: int = 1) -> pl.DataFrame:
    """Each product's units from MONDAY on, one number every `step` days."""
    rows = [
        (store, name, MONDAY + timedelta(days=step * n), float(units))
        for name, series in products.items()
        for n, units in enumerate(series)
    ]
    return pl.DataFrame(rows, schema=["store_id", "series_id", "date", "y"], orient="row")


def only_row(table: pl.DataFrame) -> dict[str, float]:
    assert table.height == 1
    return table.row(0, named=True)


@pytest.mark.parametrize(
    ("year", "monday"),
    [(2015, date(2015, 6, 1)), (2025, date(2025, 6, 2)), (2026, date(2026, 6, 1))],
)
def test_the_window_starts_on_the_first_monday_of_june(year: int, monday: date) -> None:
    assert first_monday_of_june(year) == monday


def test_days_without_a_sale_count_from_the_first_sale() -> None:
    # 0, 2, 0, 1, 0 and then two more days of the week without a sale.
    row = only_row(measure_stores(sales({"boots": [0, 2, 0, 1, 0]}), MONDAY, weeks=1))
    assert row["zero_days"] == pytest.approx(4 / 6)
    assert row["zero_days_to_last_sale"] == pytest.approx(1 / 3)
    assert row["zero_weeks"] is None  # it was not on sale for one whole week


def test_a_day_with_no_row_is_a_day_without_a_sale() -> None:
    full = sales({"boots": [3, 0, 0, 1, 0, 0, 0]})
    gaps = full.filter(pl.col("y") > 0)
    assert measure_stores(full, MONDAY, 1).equals(measure_stores(gaps, MONDAY, 1))


def test_zero_weeks_use_only_whole_weeks() -> None:
    # The first sale is on a Tuesday, so week 1 is left out. Weeks 2 and 3 sell 0 and 1.
    series = [0, 1, 0, 0, 0, 0, 0] + [0] * 7 + [1]
    row = only_row(measure_stores(sales({"boots": series}), MONDAY, weeks=3))
    assert row["zero_weeks"] == pytest.approx(1 / 2)


def test_dispersion() -> None:
    # Boots would start counting in week 2 if week 1 were empty, so the order is 4, 2, 0.
    table = sales({"boots": [4, 2, 0], "sandals": [1, 1, 1]}, step=7)
    assert only_row(measure_stores(table, MONDAY, weeks=3))["dispersion"] == pytest.approx(4 / 3)


def test_the_best_fifth_of_the_products() -> None:
    table = sales({"a": [6], "b": [1], "c": [1], "d": [1], "e": [1]})
    assert only_row(measure_stores(table, MONDAY, weeks=1))["top_fifth_share"] == pytest.approx(0.6)


def test_a_weekly_pattern_that_explains_everything() -> None:
    row = only_row(measure_stores(sales({"boots": [1, 1, 1, 1, 1, 3, 6] * 2}), MONDAY, weeks=2))
    assert row["weekday_swing"] == pytest.approx(2.5)
    assert row["weekday_strength"] == pytest.approx(1)


def test_a_week_twice_as_busy_does_not_change_the_weekly_pattern() -> None:
    week = [1, 1, 1, 1, 1, 3, 6]
    row = only_row(measure_stores(sales({"boots": week + [2 * y for y in week]}), MONDAY, weeks=2))
    assert row["weekday_swing"] == pytest.approx(2.5)
    assert row["weekday_strength"] == pytest.approx(1)


def test_a_pattern_that_explains_half() -> None:
    # Mondays are 7 and 5, Tuesdays 0 and 2, so the ratios are 7, 5, 0, 2 and ten zeros.
    # The weekday averages are 6, 1 and five zeros. About the mean of 1 the averages have a sum
    # of squares of 2 x (25 + 0 + 5) = 60 and the ratios 36 + 16 + 1 + 1 + 10 = 64.
    row = only_row(measure_stores(sales({"b": [7, 0, 0, 0, 0, 0, 0, 5, 2]}), MONDAY, weeks=2))
    assert row["weekday_swing"] == pytest.approx(6)
    assert row["weekday_strength"] == pytest.approx(60 / 64)


def test_months() -> None:
    # The Mondays of 1 to 29 June sell 10 each, and those of 6 to 27 July sell 30.
    table = sales({"boots": [10, 10, 10, 10, 10, 30, 30, 30, 30]}, step=7)
    row = only_row(measure_stores(table, MONDAY, weeks=9))
    assert row["month_swing"] == pytest.approx(20 / (170 / 9))
    assert row["month_strength"] == pytest.approx(1)


def test_a_store_that_sells_the_same_every_day_has_no_pattern_to_explain() -> None:
    row = only_row(measure_stores(sales({"boots": [2] * 14}), MONDAY, weeks=2))
    assert row["weekday_swing"] == 0
    assert row["weekday_strength"] is None


def test_stores_do_not_change_each_other() -> None:
    a = sales({"boots": [1, 0, 4, 0, 2, 0, 1] * 5})
    b = sales({"boots": [9, 9, 0, 0, 0, 0, 1] * 5}, store="b")
    both = measure_stores(pl.concat([b, a]), MONDAY, weeks=5)
    alone = pl.concat([measure_stores(a, MONDAY, weeks=5), measure_stores(b, MONDAY, weeks=5)])
    assert both.equals(alone)


def test_sales_outside_the_window_do_not_count() -> None:
    inside = sales({"boots": [1, 0, 4, 0, 2, 0, 1]})
    later = inside.with_columns(pl.col("date") + timedelta(days=7))
    earlier = inside.with_columns(pl.col("date") - timedelta(days=7))
    table = pl.concat([earlier, inside, later])
    assert measure_stores(table, MONDAY, 1).equals(measure_stores(inside, MONDAY, 1))


def test_returns_and_a_wrong_first_day_are_refused() -> None:
    with pytest.raises(ValueError, match="returns"):
        measure_stores(sales({"boots": [1, -1]}), MONDAY, weeks=1)
    with pytest.raises(ValueError, match="Monday"):
        measure_stores(sales({"boots": [1]}), MONDAY + timedelta(days=1), weeks=1)


def test_the_best_weekday_and_month() -> None:
    # Ten weeks from Monday 1 June 2026. Saturdays sell 3, other days 1, and July doubles it all.
    start = date(2026, 6, 1)
    calendar = [start + timedelta(days=n) for n in range(70)]
    in_july = [(day - timedelta(days=day.weekday())).month == 7 for day in calendar]
    units = [
        (3.0 if day.weekday() == 5 else 1.0) * (2 if july else 1)
        for day, july in zip(calendar, in_july, strict=True)
    ]
    table = pl.DataFrame({"store_id": "a", "series_id": "boot", "date": calendar, "y": units})
    assert peaks(table, start, 10).rows() == [("a", 6, 7)]


def test_of_two_equal_weekdays_the_earlier_one_is_given() -> None:
    start = date(2026, 6, 1)
    calendar = [start + timedelta(days=n) for n in range(28)]
    table = pl.DataFrame({"store_id": "a", "series_id": "boot", "date": calendar, "y": 1.0})
    assert peaks(table, start, 4).rows() == [("a", 1, 6)]
