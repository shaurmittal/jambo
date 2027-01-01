"""The bench, on one shop made by hand."""

from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import polars as pl
import pytest

from arithmetic import bench
from arithmetic.shop import SHOE, Tables

START = date(2026, 1, 5)
DAYS = 400


def at(day: date) -> datetime:
    return datetime(day.year, day.month, day.day, 20, tzinfo=UTC)


def make(place: Path, sales: list[tuple[int, str, int]], gone: range = range(0)) -> bench.Job:
    """A shop with two shoes, `a` in one size and `b` that begins on day 300. (day, size, units)"""
    day = [START + timedelta(n) for n in range(DAYS)]
    launch = {"a": START, "b": START + timedelta(300)}
    tables = {
        "stores": [{"timezone": "America/New_York", "available_at": at(START)}],
        "store_days": [{"day": d, "available_at": at(d)} for d in day],
        "catalog": [
            {
                "variant_id": v,
                "style_id": v,
                "color": "red",
                "size": "mens-9",
                "cost_cents": 100,
                "launch_day": x,
                "available_at": at(START),
            }
            for v, x in launch.items()
        ],
        "sales": [
            {"variant_id": v, "day": day[n], "units": u, "available_at": at(day[n])}
            for n, v, u in sales
        ],
        "snapshots": [
            {
                "variant_id": v,
                "day": d,
                "recorded_units": 0 if n in gone else 5,
                "available_at": at(d),
            }
            for n, d in enumerate(day)
            for v, x in launch.items()
            if d >= x
        ],
    }
    (place / "observed").mkdir(parents=True)
    for name, rows in tables.items():
        pl.DataFrame(rows).with_columns(store_id=pl.lit("s")).write_parquet(
            place / f"observed/synthetic_observed_{name}.parquet"
        )
    return bench.Job(0, place, place, "s", bench.RULES)


def said(job: bench.Job, **where: object) -> dict[str, float]:
    rows = bench.forecasts(job)
    for column, value in where.items():
        rows = rows.filter(pl.col(column) == value)
    return dict(rows.select("method", "expected").iter_rows())


def test_the_plain_rules_by_hand(tmp_path: Path) -> None:
    # On the evening of day 182: 4 in the last four weeks and 9 more in the quarter.
    job = make(tmp_path, [(175, "a", 4), (100, "a", 9), (89, "a", 50)])
    got = said(job, evening=182, ahead=28)
    assert got["nothing"] == 0
    assert got["last four weeks"] == 4
    assert got["last quarter"] == pytest.approx(13 * 28 / 91)
    assert got["half and half"] == got["last quarter"]  # no last year yet


def test_a_size_that_was_gone_is_read_by_the_days_it_was_there(tmp_path: Path) -> None:
    job = make(tmp_path, [(100, "a", 6)], gone=range(120, 400))
    got = said(job, evening=182, ahead=28)
    # There from day 92 to 119, the last 91 days being days 92 to 182.
    assert got["while in stock"] == pytest.approx(6 * 28 / 28)


def test_a_new_shoe_goes_by_its_own_days(tmp_path: Path) -> None:
    job = make(tmp_path, [(310, "b", 8), (310, "a", 1)])
    rows = bench.forecasts(job).filter(pl.col("evening") == 362, pl.col("ahead") == 28)
    got = rows.filter(pl.col("style_id") == "b", pl.col("method") == "last quarter")
    assert got["expected"].item() == pytest.approx(8 * 28 / 63)
    assert got["age"].item() == 62
    # Before it is on sale nobody is asked about it.
    early = bench.forecasts(job).filter(pl.col("evening") == 242)
    assert early["style_id"].unique().to_list() == ["a"]


def test_what_happens_later_changes_no_forecast(tmp_path: Path) -> None:
    sales = [(175, "a", 4), (100, "a", 9)]
    early = bench.forecasts(make(tmp_path / "1", sales))
    late = bench.forecasts(make(tmp_path / "2", [*sales, (183, "a", 99)], gone=range(183, 190)))
    both = [x.filter(pl.col("evening") == 182) for x in (early, late)]
    assert both[0].equals(both[1])
    assert not early.equals(late)  # the later evenings do see it


def test_a_method_sees_no_later_row_and_no_name(tmp_path: Path) -> None:
    def nosy(known: Tables, evening: date, days: int) -> pl.DataFrame:
        for name, table in known.items():
            if "day" in table.columns:
                assert table["day"].max() <= evening, name
            assert not {"run_id", "event_id", "sequence"} & set(table.columns)
        return bench.nothing(known, evening, days)

    job = make(tmp_path, [(175, "a", 4), (300, "a", 4)])
    assert bench.forecasts(replace(job, methods={"nosy": nosy})).height > 0


def test_a_method_must_answer_for_every_shoe(tmp_path: Path) -> None:
    def lazy(known: Tables, evening: date, days: int) -> pl.DataFrame:
        return bench.nothing(known, evening, days).head(0)

    job = make(tmp_path, [(175, "a", 4)])
    with pytest.raises(ValueError, match="left a shoe out"):
        bench.forecasts(replace(job, methods={"lazy": lazy}))


def rows(**misses: list[float]) -> pl.DataFrame:
    """One shoe in each of some shops, ten wanted in every one, and how far a method is off."""
    return pl.concat(
        pl.DataFrame(
            {
                "method": [m] * len(off),
                "shop": list(range(len(off))),
                "evening": 182,
                "ahead": 28,
                "style_id": "a",
                "color": "red",
                "expected": [10.0 + x for x in off],
                "low": 0.0,
                "high": 15.0,
                "wanted": 10,
            }
        )
        for m, off in misses.items()
    )


def test_against_counts_shops() -> None:
    data = rows(rule=[10, 10, 10], better=[5, 9, -12])
    middle, low, high, better, shops = bench.against(data, "better", "rule")
    assert (middle, better, shops) == (pytest.approx(10), 2, 3)
    assert low == pytest.approx(-20)
    assert high == pytest.approx(50)
    with pytest.raises(ValueError, match="same shoes"):
        bench.against(rows(rule=[1, 1], other=[1]), "other", "rule")


def test_going_on_takes_both_years() -> None:
    first = rows(rule=[10] * 9, good=[8] * 9, lucky=[2] * 9, little=[9.5] * 9)
    then = rows(rule=[10] * 9, good=[8] * 9, lucky=[10] * 9, little=[9.5] * 9)
    data = pl.concat([first, then.with_columns(evening=pl.lit(420))], how="vertical_relaxed")
    got = {m: bench.goes_on(data, m, ["rule"]) for m in ("good", "lucky", "little")}
    assert got == {"good": {28: True}, "lucky": {28: False}, "little": {28: False}}


def test_told_everything_puts_wishes_for_sales(tmp_path: Path) -> None:
    job = make(tmp_path, [(175, "a", 1)])
    day = START + timedelta(174)
    asked = pl.DataFrame({"variant_id": ["a"] * 3, "day": [day] * 3})
    shop = bench.told_everything(bench.load(job.export, "s", bench.TABLES), asked)
    got = bench._forecasts(job, shop).filter(pl.col("evening") == 182, pl.col("ahead") == 28)
    assert got.filter(pl.col("method") == "last four weeks")["expected"].item() == 3


def test_chance_alone_by_hand() -> None:
    # One wish: heads or tails, always one apart. Four: 4 apart in 2 of 16, 2 apart in 8 of 16.
    assert bench.chance(pl.DataFrame({"wanted": [1, 1, 0]})) == 1
    assert bench.chance(pl.DataFrame({"wanted": [4]})) == pytest.approx(1.5 / 4)


def test_the_miss_and_the_range() -> None:
    data = rows(rule=[5, -5, 6, 0])
    assert bench.miss(data) == pytest.approx(16 / 40)
    got = bench.table(data).to_dicts()[0]
    assert got["bias"] == pytest.approx(6 / 40)
    assert got["in_range"] == 1
    assert SHOE == ["style_id", "color"]
