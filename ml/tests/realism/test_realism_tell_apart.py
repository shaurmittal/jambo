"""What a product's numbers are, and that the score is about sets and not about stores."""

from datetime import date, timedelta
from pathlib import Path

import numpy as np
import polars as pl
import pytest

from jambo_ml.simulate.realism.tell_apart import (
    LEVEL,
    SHAPE,
    describe_products,
    main,
    pair_up,
    report,
    tell_apart,
)

MONDAY = date(2026, 6, 1)


def test_one_product_by_hand() -> None:
    # Eight weeks. Every week sells on Monday only: 4, 0, 4, 0, 4, 0, 4, 0.
    rows = [("a", "boot", MONDAY + timedelta(days=7 * n), 4.0) for n in (0, 2, 4, 6)]
    sales = pl.DataFrame(rows, schema=["store_id", "series_id", "date", "y"], orient="row")
    row = describe_products(sales, MONDAY, weeks=8).row(0, named=True)
    assert (row["whole_weeks"], row["units"]) == (8, 16)
    assert row["weekly_units"] == 2
    assert row["zero_weeks"] == pytest.approx(1 / 2)
    assert row["zero_days"] == pytest.approx(52 / 56)
    assert row["units_on_a_sale_day"] == 4
    assert row["dispersion"] == pytest.approx((8 * 4 / 7) / 2)
    assert row["best_week_share"] == pytest.approx(1 / 4)
    assert row["second_half_share"] == pytest.approx(1 / 2)
    assert row["week_to_week"] == pytest.approx(-1)
    assert row["saturday_share"] == 0
    assert row["weekday_swing"] == pytest.approx(7)  # 16 on Mondays, 16 / 7 on average
    assert row["quiet_end_share"] == pytest.approx(1 / 8)


def test_a_short_history_is_left_out() -> None:
    rows = [("a", "boot", MONDAY + timedelta(days=7), 1.0)]
    sales = pl.DataFrame(rows, schema=["store_id", "series_id", "date", "y"], orient="row")
    assert describe_products(sales, MONDAY, weeks=8).is_empty()
    assert describe_products(sales, MONDAY, weeks=9).height == 1


def products(rng: np.random.Generator, shift: float) -> pl.DataFrame:
    """20 stores of 30 products. Each store has a level of its own that all its products share."""
    store = np.repeat(np.arange(20), 30)
    columns = {
        name: rng.normal(size=20)[store] + 0.1 * rng.normal(size=600) + shift
        for name in (*LEVEL, *SHAPE)
    }
    return pl.DataFrame({"store_id": [f"s{n}" for n in store], **columns})


def test_two_sets_made_the_same_way_cannot_be_told_apart() -> None:
    # Products of one store are nearly equal here. If a store could be on both sides of the
    # split, the classifier would know it again and score close to 1.
    scores = []
    for n in range(4):
        rng = np.random.default_rng(n)
        scores.append(tell_apart(products(rng, 0), products(rng, 0), SHAPE, seed=n).mean)
    assert 0.3 < np.mean(scores) < 0.7


def test_two_different_sets_can_be_told_apart() -> None:
    rng = np.random.default_rng(0)
    score = tell_apart(products(rng, 0), products(rng, 4), SHAPE, seed=0)
    assert score.mean > 0.95
    assert (score.products, score.stores) == ((600, 600), (20, 20))


def test_a_value_that_does_not_exist_is_missing_and_not_nan() -> None:
    # One sale in the last week. The weeks before the last are all 0, so nothing correlates.
    rows = [("a", "boot", MONDAY, 0.5), ("a", "boot", MONDAY + timedelta(days=49), 1.0)]
    sales = pl.DataFrame(rows, schema=["store_id", "series_id", "date", "y"], orient="row")
    every_week = sales.with_columns(y=pl.lit(1.0))
    assert describe_products(every_week, MONDAY, weeks=8)["week_to_week"].is_nan().sum() == 0
    first_only = describe_products(sales.head(1), MONDAY, weeks=8)
    assert first_only["week_to_week"].is_nan().sum() == 0


def test_pairs_sold_equally_many_units_over_equally_many_weeks() -> None:
    def side(name: str, rows: list[tuple[int, int]]) -> pl.DataFrame:
        return pl.DataFrame(
            {
                "store_id": name,
                "series_id": [f"{name}{n}" for n in range(len(rows))],
                "units": [units for units, _ in rows],
                "whole_weeks": [weeks for _, weeks in rows],
            }
        )

    # Two units over 9 weeks: three against one, so one pair. The others have no partner.
    one = side("a", [(2, 9), (2, 9), (2, 9), (5, 9)])
    other = side("b", [(2, 9), (2, 10), (7, 9)])
    first, second = pair_up(one, other, seed=0)
    assert first.height == 1 and first["units"].item() == 2
    assert second["series_id"].to_list() == ["b0"]
    assert first.columns == one.columns


def test_pairing_takes_away_a_difference_in_level() -> None:
    # The two sets differ in units and in nothing else, and SHAPE follows from the units.
    rng = np.random.default_rng(3)

    def side(low: int, high: int) -> pl.DataFrame:
        units = rng.integers(low, high, size=2000)
        noise = {name: 1 / units + 0.05 * rng.normal(size=2000) for name in SHAPE}
        store = [f"s{n % 20}" for n in range(2000)]
        rows = {"store_id": store, "series_id": [str(n) for n in range(2000)], "units": units}
        return pl.DataFrame(rows | {"whole_weeks": 40} | noise)

    one, other = side(1, 9), side(5, 13)
    assert tell_apart(one, other, SHAPE, seed=0).mean > 0.7
    paired = tell_apart(*pair_up(one, other, seed=0), SHAPE, seed=0, by_store=False)
    assert 0.4 < paired.mean < 0.6


def test_the_command_reads_a_run_and_a_real_file(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rng = np.random.default_rng(1)
    observed = tmp_path / "run" / "observed"
    observed.mkdir(parents=True)
    first = MONDAY - timedelta(days=2)
    calendar = [first + timedelta(days=n) for n in range(2 + 46 * 7)]
    items = pl.DataFrame(
        [(f"store-{s}", f"store-{s}/boot-{b}/8", f"boot-{b}") for s in range(6) for b in range(4)],
        schema=["store_id", "variant_id", "style_id"],
        orient="row",
    )
    sold = items.join(pl.DataFrame({"day": calendar}), how="cross")
    sold = sold.with_columns(units=pl.Series(rng.poisson(0.3, size=sold.height)))
    tables = {
        "store_days": sold.select("store_id", "day").unique(),
        "catalog": items.with_columns(color=pl.lit("black")),
        "sales": sold.filter(pl.col("units") > 0).drop("style_id"),
    }
    for name, table in tables.items():
        table.write_parquet(observed / f"synthetic_observed_{name}.parquet")
    real = sold.select("store_id", series_id="variant_id", date="day", y=pl.col("units") * 1.0)
    real.filter(pl.col("y") > 0).write_parquet(tmp_path / "real.parquet")
    files = ["--runs", str(tmp_path / "run"), "--real", str(tmp_path / "real.parquet")]
    main([*files, "--start", "2026-06-01", "--one-size", "--seeds", "42"])
    printed = capsys.readouterr().out
    assert "| all | SHAPE |" in printed
    # The same rows on both sides, so every product has a partner.
    assert "| pairs with equal units | SHAPE |" in printed and "24 and 24" in printed


def test_pairing_keeps_a_true_difference_in_shape() -> None:
    # Both sets sell six units over eight weeks: one a unit a week, the other all in one week.
    def side(name: str, days: list[int]) -> pl.DataFrame:
        rows = [
            (f"{name}{s}", f"{s}-{p}", MONDAY + timedelta(days=day), 1.0)
            for s in range(10)
            for p in range(20)
            for day in days
        ]
        columns = ["store_id", "series_id", "date", "y"]
        return describe_products(pl.DataFrame(rows, schema=columns, orient="row"), MONDAY, weeks=8)

    pairs = pair_up(side("a", [0, 7, 14, 21, 28, 35]), side("b", [0, 1, 2, 3, 4, 5]), seed=0)
    assert pairs[0].height == 200
    assert tell_apart(*pairs, SHAPE, seed=0, by_store=False).mean > 0.99


def test_too_few_stores_are_said_and_do_not_stop_the_report() -> None:
    few = products(np.random.default_rng(0), 0).head(60)
    described = few.with_columns(series_id=pl.lit("x"), units=pl.lit(4.0), whole_weeks=pl.lit(40))
    assert report(described, described, seeds=[42]).count("too few stores") == 4
