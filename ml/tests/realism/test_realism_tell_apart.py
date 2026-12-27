"""What a product's numbers are, and that the score is about sets and not about stores."""

from datetime import date, timedelta

import numpy as np
import polars as pl
import pytest

from jambo_ml.simulate.realism.tell_apart import LEVEL, SHAPE, describe_products, tell_apart

MONDAY = date(2026, 6, 1)


def test_one_product_by_hand() -> None:
    # Eight weeks. Every week sells on Monday only: 4, 0, 4, 0, 4, 0, 4, 0.
    rows = [("a", "boot", MONDAY + timedelta(days=7 * n), 4.0) for n in (0, 2, 4, 6)]
    sales = pl.DataFrame(rows, schema=["store_id", "series_id", "date", "y"], orient="row")
    row = describe_products(sales, MONDAY, weeks=8).row(0, named=True)
    assert row["weekly_units"] == 2
    assert row["zero_weeks"] == pytest.approx(1 / 2)
    assert row["zero_days"] == pytest.approx(52 / 56)
    assert row["units_on_a_sale_day"] == 4
    assert row["dispersion"] == pytest.approx((8 * 4 / 7) / 2)
    assert row["best_week_share"] == pytest.approx(1 / 4)
    assert row["second_half_share"] == pytest.approx(1 / 2)
    assert row["week_to_week"] == pytest.approx(-1)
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
