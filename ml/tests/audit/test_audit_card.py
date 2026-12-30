"""The data card's numbers on a store small enough to count by hand."""

from datetime import UTC, date, datetime, timedelta

import polars as pl
import pytest

from jambo_ml.simulate.audit import card

MONDAY = date(2026, 1, 5)
STORES = pl.DataFrame({"store_id": ["store-0"], "timezone": ["America/Los_Angeles"]})


def asked(*rows: tuple[datetime, str, str | None]) -> pl.DataFrame:
    table = pl.DataFrame(
        [("store-0", *row) for row in rows],
        schema=["store_id", "at", "first_choice", "fulfilled_variant"],
        orient="row",
    )
    return card.first_choices(
        table.with_columns(pl.col("fulfilled_variant").cast(pl.String))
        .with_row_index("event_id")
        .with_columns(pl.col("event_id").cast(pl.String)),
        STORES,
    )


def test_the_three_ways_a_request_can_end() -> None:
    when = datetime(2026, 1, 5, 20, tzinfo=UTC)
    numbers = card.about_shoppers(
        asked((when, "a", "a"), (when, "a", "b"), (when, "a", None), (when, "b", "b")), MONDAY
    )
    assert numbers["Requests"] == 4
    assert numbers["First choice not met"] == pytest.approx(0.5)
    assert numbers["Took something else"] == pytest.approx(0.25)
    assert numbers["Left with nothing"] == pytest.approx(0.25)


def test_somebody_who_comes_again_is_counted_once() -> None:
    rows = pl.DataFrame(
        {
            "store_id": ["store-0"] * 3,
            "event_id": ["day/visit-1", "day/visit-1/again-1", "day/visit-2"],
            "at": [datetime(2026, 1, day, 20, tzinfo=UTC) for day in (5, 7, 7)],
            "first_choice": ["a", "a", "a"],
            "fulfilled_variant": [None, "a", "a"],
        }
    )
    numbers = card.about_shoppers(card.first_choices(rows, STORES), MONDAY)
    assert numbers["Requests"] == 2
    assert numbers["First choice not met"] == pytest.approx(0.5)


def test_an_evening_request_belongs_to_the_stores_own_month() -> None:
    """Six in the evening on 31 January in Los Angeles is already February in UTC."""
    evening = datetime(2026, 2, 1, 2, tzinfo=UTC)
    morning = datetime(2026, 2, 1, 18, tzinfo=UTC)
    months = card.by_month(asked((evening, "a", None), (morning, "a", "a")))
    assert months == {
        "First choice not met, 2026-01": 1.0,
        "First choice not met, 2026-02": 0.0,
    }


def test_the_first_ninety_days_end_on_day_ninety() -> None:
    last = datetime(2026, 1, 5, 20, tzinfo=UTC) + timedelta(days=89)
    numbers = card.about_shoppers(
        asked((last, "a", None), (last + timedelta(days=1), "a", "a")), MONDAY
    )
    assert numbers["First choice not met in the first 90 days"] == 1.0
    assert numbers["First choice not met after them"] == 0.0


def test_a_week_the_run_covers_in_part_is_not_a_week_without_a_sale() -> None:
    days = [MONDAY + timedelta(days=n) for n in range(16)]
    sizes = ["store-0/s/black/M", "store-0/s/black/S"]
    snapshots = pl.DataFrame(
        [("store-0", v, d) for v in sizes for d in days],
        schema=["store_id", "variant_id", "day"],
        orient="row",
    )
    sales = pl.DataFrame(
        {"store_id": ["store-0"], "variant_id": sizes[:1], "day": days[2:3], "units": [1]}
    )
    balances = pl.DataFrame({"physical_units": [0, 1, 2, 3]})
    numbers = card.about_shelves(sales, snapshots, balances)
    # Two whole weeks, and one of them sold something. The two days after them are left out.
    assert numbers["Weeks without a sale, per style and colour"] == pytest.approx(0.5)
    assert numbers["Days without a sale"] == pytest.approx(31 / 32)
    assert numbers["Empty shelf at closing"] == pytest.approx(0.25)


def test_best_sellers_are_told_apart_by_their_pace() -> None:
    when = datetime(2026, 1, 5, 20, tzinfo=UTC)
    rows = [(when, "a", None if n < 10 else "a") for n in range(40)]
    requests = asked(*rows)
    snapshots = pl.DataFrame({"store_id": ["store-0"] * 28, "variant_id": ["a"] * 28})
    numbers = card.by_popularity(requests, snapshots)
    best, slow = numbers.values()
    assert best == pytest.approx(0.25)
    assert slow is None
