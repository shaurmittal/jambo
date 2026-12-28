"""The four-week miss, on cases small enough to work out by hand."""

from collections.abc import Mapping
from datetime import date, timedelta

import numpy as np
import polars as pl
import pytest

from jambo_ml.metrics.four_weeks import four_week_miss
from jambo_ml.simulate.audit import habits

MONDAY = date(2026, 3, 2)

# What was forecast and what happened, each as {day number: units}. Every other day is 0.
Days = Mapping[int, float]


def item(name: str, forecast: Days, happened: Days, fold: int = 0, days: int = 28) -> pl.DataFrame:
    """The 28 days of one item in one fold, the way run_backtest returns them."""
    cutoff = MONDAY + timedelta(days=28 * fold)
    return pl.DataFrame(
        {
            "fold": [fold] * days,
            "cutoff": [cutoff] * days,
            "series_id": [name] * days,
            "date": [cutoff + timedelta(days=n) for n in range(days)],
            "y": [float(happened.get(n, 0)) for n in range(days)],
            "y_hat": [float(forecast.get(n, 0)) for n in range(days)],
        }
    )


def test_a_perfect_forecast_misses_nothing() -> None:
    sold = {0: 2, 9: 1}
    assert four_week_miss(item("boot", sold, sold)) == 0


def test_forecasting_nothing_misses_everything() -> None:
    made = pl.concat([item("boot", {}, {0: 2, 9: 1}), item("sandal", {}, {5: 4})])
    assert four_week_miss(made) == 1


def test_the_days_of_one_item_make_up_for_each_other() -> None:
    # Three units on the wrong days, and three units in the four weeks. The shop ordered right.
    assert four_week_miss(item("boot", {3: 1, 4: 2}, {20: 3})) == 0


def test_a_unit_too_many_of_one_item_does_not_make_up_for_one_too_few_of_another() -> None:
    made = pl.concat([item("boot", {0: 3}, {0: 1}), item("sandal", {0: 1}, {0: 3})])
    # Two too many and two too few, of the four units that sold. The total is right.
    assert four_week_miss(made) == 4 / 4


def test_one_fold_does_not_make_up_for_another() -> None:
    made = pl.concat([item("boot", {0: 3}, {0: 1}, 0), item("boot", {0: 1}, {0: 3}, 1)])
    assert four_week_miss(made) == 4 / 4


def test_all_folds_and_items_go_into_one_sum_and_so_a_large_item_counts_for_more() -> None:
    made = pl.concat(
        [
            item("boot", {0: 90}, {0: 100}, 0),  # misses 10 of 100
            item("sock", {0: 2}, {0: 1}, 0),  # misses 1 of 1
            item("boot", {0: 20}, {0: 10}, 1),  # misses 10 of 10
        ]
    )
    assert four_week_miss(made) == pytest.approx((10 + 1 + 10) / (100 + 1 + 10))


def test_an_item_that_sold_nothing_still_counts_what_was_forecast_for_it() -> None:
    made = pl.concat([item("boot", {0: 4}, {0: 4}), item("clog", {0: 3}, {})])
    assert four_week_miss(made) == 3 / 4


def test_the_miss_can_be_more_than_everything() -> None:
    assert four_week_miss(item("boot", {0: 5}, {0: 1})) == 4


def test_there_is_no_answer_when_nothing_happened_at_all() -> None:
    # A share of nothing. Also when the forecast was 0 too, and so was right: 0 would then say
    # "perfect" about four weeks in which there was nothing to forecast.
    assert four_week_miss(item("boot", {0: 1}, {})) is None
    assert four_week_miss(item("boot", {}, {})) is None


@pytest.mark.parametrize("days", [7, 27, 29])
def test_only_folds_of_four_weeks_are_scored(days: int) -> None:
    made = pl.concat([item("boot", {0: 1}, {0: 1}), item("sandal", {}, {}, days=days)])
    with pytest.raises(ValueError, match=f"sandal.*fold 0.*{days} days"):
        four_week_miss(made)


def test_28_rows_that_are_not_28_days_in_a_row_are_refused() -> None:
    made = item("boot", {}, {0: 1})
    skips_one = made.with_columns(
        date=pl.when(pl.col("date") == MONDAY + timedelta(days=27))
        .then(pl.col("date").dt.offset_by("1d"))
        .otherwise("date")
    )
    twice = pl.concat([made.head(27), made.head(1)])
    for wrong in (skips_one, twice):
        with pytest.raises(ValueError, match="boot.*fold 0"):
            four_week_miss(wrong)


def test_a_table_that_is_not_a_set_of_forecasts_is_refused() -> None:
    made = item("boot", {}, {0: 1})
    with pytest.raises(ValueError, match="fold"):
        four_week_miss(made.drop("fold"))
    with pytest.raises(ValueError, match="not finite"):
        four_week_miss(made.with_columns(y_hat=pl.lit(float("nan"))))


def test_it_gives_the_number_the_audit_gives_on_the_same_forecasts() -> None:
    rng = np.random.default_rng(7)
    made = pl.concat(
        item(
            f"item-{n}",
            dict(enumerate(rng.gamma(0.5, 1.0, 28))),
            dict(enumerate(rng.poisson(0.4, 28))),
            fold,
        )
        for n in range(20)
        for fold in range(5)
    )
    assert four_week_miss(made) == pytest.approx(habits.four_week_miss(made, "y"), rel=1e-12)
