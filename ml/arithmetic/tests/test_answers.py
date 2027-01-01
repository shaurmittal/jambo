"""The answer tables, on a handful of wishes."""

from datetime import date, timedelta

import polars as pl

from arithmetic.answers import after_two_weeks, left_over, wanted

DAY = date(2026, 6, 30)


def asked(*after: int) -> pl.DataFrame:
    days = [DAY + timedelta(n) for n in after]
    return pl.DataFrame(
        {"day": days, "style_id": "x", "color": "red"}, schema_overrides={"day": pl.Date}
    )


def test_the_evening_itself_is_not_the_future() -> None:
    got = wanted(asked(-1, 0, 1, 28, 29), DAY, 0, 28)
    assert got["wanted"].to_list() == [2]


def test_left_over_and_awake() -> None:
    stock = pl.DataFrame({"style_id": ["x", "y"], "color": ["red", "red"], "stock": [4, 3]})
    got = left_over(stock, asked(5, 182, 183), DAY)
    assert got["left"].to_list() == [2, 3]
    assert got["wakes"].to_list() == [True, False]


def test_weeks_three_to_thirteen() -> None:
    # On sale from DAY on: its first two weeks are days 0 to 13, and week 13 ends on day 90.
    got = after_two_weeks(asked(0, 13, 14, 90, 91), DAY)
    assert got["wanted"].to_list() == [2]
