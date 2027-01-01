"""The answer tables, on a handful of wishes."""

from datetime import date, timedelta
from pathlib import Path
from random import Random

import polars as pl
import pytest

from arithmetic.answers import after_two_weeks, left_over, reason, wanted, why_late, why_left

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


@pytest.mark.parametrize(
    ("then", "before", "ahead", "why"),
    [
        (1, 0, 0, "never wanted"),
        (12, 2, 2, "faded"),
        (3, 12, 2, "season over"),
        (12, 12, 8, "too many"),
        # Half of last year, or as much as last year, and too few to call it either.
        (5, 2, 2, "too few to say"),
        (4, 4, 4, "too few to say"),
    ],
)
def test_why_left(then: int, before: int, ahead: int, why: str) -> None:
    stock = pl.DataFrame({"style_id": ["x"], "color": ["red"], "stock": [20]})
    got = why_left(stock, asked(*[-200] * then, *[-100] * before, *[50] * ahead), DAY)
    assert got["why"].to_list() == [why]


def test_a_shoe_that_is_wanted_as_ever_is_seldom_called_faded() -> None:
    """The third cloud Claude's case: demand never changes, and over half of the stock is left.

    Half of them were called faded or out of season by luck alone.
    """
    dice, halves = Random(1), ("then", "before", "ahead")
    for usual in (2, 3, 6, 10, 15):
        rows = [
            [sum(dice.random() < usual / 182 for _ in range(182)) for _ in halves]
            for _ in range(1500)
        ]
        rows = pl.DataFrame(rows, schema=list(halves), orient="row")
        left = rows.filter(pl.col("ahead") < usual).with_columns(why=reason("ahead"))
        assert left["why"].is_in(["faded", "season over"]).mean() < 0.12, usual


def test_why_late(tmp_path: Path) -> None:
    def bill(name: str, cents: int, due: int, paid: int | None) -> list[dict]:
        ref = {"reference": f"b/receipt/{name}", "cents": cents}
        sent = {**ref, "kind": "invoice", "day": DAY, "due_day": DAY + timedelta(due)}
        if paid is None:
            return [sent]
        return [sent, {**ref, "kind": "payment", "day": DAY + timedelta(paid), "due_day": None}]

    lines = [
        *bill("in time", 5, 3, 3),
        *bill("busy", 5, 3, 4),
        *bill("poor", 500, 4, 9),
        *bill("dispute", 5, 5, 20),
        *bill("never", 500, 4, None),
    ]
    days = [DAY + timedelta(n) for n in range(31)]
    shop = {
        "postings": pl.DataFrame(lines, schema_overrides={"due_day": pl.Date}),
        "cash": pl.DataFrame({"day": days, "cash_cents": [100] * 31}),
    }
    (tmp_path / "hidden").mkdir()
    pl.DataFrame({"store_id": "s", "day": days, "bills_left": [n == 3 for n in range(31)]}).cast(
        {"bills_left": pl.Int64}
    ).write_parquet(tmp_path / "hidden/synthetic_hidden_owner_evenings.parquet")
    got = why_late(tmp_path, "s", shop).sort("reference")
    assert dict(got.select("reference", "why").iter_rows()) == {
        "b/receipt/busy": "no time",
        "b/receipt/dispute": "other",
        "b/receipt/never": "no money",
        "b/receipt/poor": "no money",
    }
    assert got["days_late"].to_list() == [1, 15, 26, 5]


def test_a_bill_that_is_kept_back_for_the_wages(tmp_path: Path) -> None:
    def line(day: int, kind: str, name: str, cents: int, due: int | None = None) -> dict:
        due_day = None if due is None else DAY + timedelta(due)
        row = {"day": DAY + timedelta(day), "kind": kind, "reference": name, "cents": cents}
        return row | {"due_day": due_day}

    lines = [
        line(0, "invoice", "big/receipt/1", 900, 2),
        line(2, "payment", "big/receipt/1", 900),
        line(0, "invoice", "small/receipt/1", 300, 3),
        line(12, "payment", "small/receipt/1", 300),
        line(8, "invoice", "staff/june", 900, 8),
        line(8, "payment", "staff/june", 900),
        *(line(n, "sale", f"s{n}", 28) for n in range(-28, 4)),
    ]
    shop = {
        "postings": pl.DataFrame(lines, schema_overrides={"due_day": pl.Date}),
        "cash": pl.DataFrame({"day": [DAY + timedelta(n) for n in range(20)], "cash_cents": 1000}),
    }
    (tmp_path / "hidden").mkdir()
    # 1000 tonight and 28 a day for five days, less 900 of wages: 240 are free, and the bill is 300.
    assert why_late(tmp_path, "s", shop, 7)["why"].to_list() == ["kept back"]
    # Who looks four days ahead sees no wages, and who looks at nothing keeps nothing back.
    assert why_late(tmp_path, "s", shop, 4)["why"].to_list() == ["other"]
    assert why_late(tmp_path, "s", shop)["why"].to_list() == ["other"]
