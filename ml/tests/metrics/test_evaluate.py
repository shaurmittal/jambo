"""Scoring a whole backtest: fold by fold, then one plain average."""

from datetime import date
from math import sqrt

import polars as pl
import pytest

from jambo_ml.backtest.folds import make_folds
from jambo_ml.backtest.run import run_backtest
from jambo_ml.metrics.evaluate import evaluate

FIRST_CUTOFF = date(2026, 1, 4)
SECOND_CUTOFF = date(2026, 1, 6)

# Jan 1 to 7. The folds test Jan 4-5 and Jan 6-7.
SALES = {
    #        Jan 1  2  3 | 4  5 | 6  7
    "boot": [1.0, 2, 5, 5, 1, 1, 3],
    "clog": [0.0, 0, 0, 2, 4, 0, 0],
}
DATA = pl.DataFrame(
    [
        (name, date(2026, 1, n + 1), float(y))
        for name, units in SALES.items()
        for n, y in enumerate(units)
    ],
    schema={"series_id": pl.String, "date": pl.Date, "y": pl.Float64},
    orient="row",
)

# What run_backtest would give back for some method.
PREDICTIONS = pl.DataFrame(
    [
        (0, FIRST_CUTOFF, "boot", date(2026, 1, 4), 5.0, 3.0),
        (0, FIRST_CUTOFF, "boot", date(2026, 1, 5), 1.0, 5.0),
        (0, FIRST_CUTOFF, "clog", date(2026, 1, 4), 2.0, 2.0),
        (0, FIRST_CUTOFF, "clog", date(2026, 1, 5), 4.0, 2.0),
        (1, SECOND_CUTOFF, "boot", date(2026, 1, 6), 1.0, 1.0),
        (1, SECOND_CUTOFF, "boot", date(2026, 1, 7), 3.0, 3.0),
        (1, SECOND_CUTOFF, "clog", date(2026, 1, 6), 0.0, 1.0),
        (1, SECOND_CUTOFF, "clog", date(2026, 1, 7), 0.0, 1.0),
    ],
    schema={
        "fold": pl.Int64,
        "cutoff": pl.Date,
        "series_id": pl.String,
        "date": pl.Date,
        "y": pl.Float64,
        "y_hat": pl.Float64,
    },
    orient="row",
)

# Fold 0. History is Jan 1 to 3.
#   Boot: sales 1, 2, 5. Changes 1 and 3: abs scale 2, squared scale 5.
#         Errors 2 and 4: MASE 3 / 2 = 1.5, RMSSE sqrt(10 / 5) = sqrt(2).
#   Clog: had not sold yet, so it has no scale and is left out of MASE and RMSSE.
#   Bias: sold 5+1+2+4 = 12, forecast 3+5+2+2 = 12, so 0.
# Fold 1. History is Jan 1 to 5.
#   Boot: a perfect forecast, so 0 and 0.
#   Clog: sales 2, 4 since its first sale. One change of 2: abs scale 2, squared scale 4.
#         Errors 1 and 1: MASE 1 / 2 = 0.5, RMSSE sqrt(1 / 4) = 0.5.
#   Averages over the two products: 0.25 and 0.25.
#   Bias: sold 1+3+0+0 = 4, forecast 1+3+1+1 = 6, so (6 - 4) / 4 = 0.5.


def test_per_fold_by_hand() -> None:
    per_fold = evaluate(PREDICTIONS, DATA).per_fold
    assert per_fold.columns == [
        "fold", "cutoff", "n_series", "n_unscored", "mase", "rmsse", "wrmsse", "bias",
    ]  # fmt: skip
    assert per_fold.rows() == [
        (0, FIRST_CUTOFF, 2, 1, 1.5, pytest.approx(sqrt(2)), None, 0.0),
        (1, SECOND_CUTOFF, 2, 0, 0.25, 0.25, None, 0.5),
    ]


def test_overall_is_the_plain_average_of_the_folds() -> None:
    # MASE (1.5 + 0.25) / 2 = 0.875 and bias (0 + 0.5) / 2 = 0.25.
    overall = evaluate(PREDICTIONS, DATA).overall
    assert overall == {
        "mase": 0.875,
        "rmsse": pytest.approx((sqrt(2) + 0.25) / 2),
        "wrmsse": None,
        "bias": 0.25,
    }


def test_only_sales_before_the_cutoff_set_the_scale() -> None:
    # Change everything from the second cut-off on. Neither fold's history includes it, and
    # the true sales are read from the predictions, so no score may move.
    changed = DATA.with_columns(
        y=pl.when(pl.col("date") >= SECOND_CUTOFF).then(999.0).otherwise(pl.col("y"))
    )
    assert evaluate(PREDICTIONS, changed).per_fold.equals(evaluate(PREDICTIONS, DATA).per_fold)

    # Changing the cut-off day of fold 0 leaves fold 0 alone. It does move fold 1, for which
    # that day is in the past: a sign that this test can tell the difference.
    changed = DATA.with_columns(
        y=pl.when(pl.col("date") == FIRST_CUTOFF).then(999.0).otherwise(pl.col("y"))
    )
    before = evaluate(PREDICTIONS, DATA).per_fold
    after = evaluate(PREDICTIONS, changed).per_fold
    assert after.row(0) == before.row(0)
    assert after["mase"][1] != before["mase"][1]


def test_a_score_that_cannot_be_worked_out_is_none() -> None:
    # Only clogs, only fold 0: no scale. The true sales are set to 0, so no bias either.
    clogs = PREDICTIONS.filter(pl.col("series_id") == "clog", pl.col("fold") == 0)
    scores = evaluate(clogs.with_columns(y=pl.lit(0.0)), DATA)
    assert scores.per_fold.rows() == [(0, FIRST_CUTOFF, 1, 1, None, None, None, None)]
    assert scores.overall == {"mase": None, "rmsse": None, "wrmsse": None, "bias": None}


# WRMSSE needs a price and the columns to group by. Every price is 1, and the two levels are
# everything together, and each item.
PRICED = DATA.with_columns(sell_price=pl.lit(1.0), item_id=pl.col("series_id"))
LEVELS = [(), ("item_id",)]

# Fold 0. History is Jan 1 to 3.
#   Together: sold 1, 2, 5 (the clog adds 0). Scale 5. Then sold 7 and 5, forecast 5 and 7.
#         Errors 2 and 2: sqrt(4 / 5).
#   Items: the clog cannot be scored, so the boot has all the weight: sqrt(2).
FOLD_0 = (sqrt(4 / 5) + sqrt(2)) / 2
# Fold 1. History is Jan 1 to 5.
#   Together: sold 1, 2, 5, 7, 5. Changes 1, 3, 2, 2: (1 + 9 + 4 + 4) / 4 = 4.5.
#         Then sold 1 and 3, forecast 2 and 4. Errors 1 and 1: sqrt(1 / 4.5).
#   Items: boot 0, clog 0.5. Revenue 14 and 6, so the clog's weight is 0.3: 0.3 * 0.5 = 0.15.
FOLD_1 = (sqrt(1 / 4.5) + 0.15) / 2


def test_wrmsse_is_added_when_levels_are_given() -> None:
    scores = evaluate(PREDICTIONS, PRICED, wrmsse_levels=LEVELS)
    assert scores.per_fold["wrmsse"].to_list() == [pytest.approx(FOLD_0), pytest.approx(FOLD_1)]
    assert scores.overall["wrmsse"] == pytest.approx((FOLD_0 + FOLD_1) / 2)
    # Nothing else changes, and the table has the same shape as without levels.
    without = evaluate(PREDICTIONS, PRICED)
    assert scores.per_fold.schema == without.per_fold.schema
    assert scores.per_fold.drop("wrmsse").equals(without.per_fold.drop("wrmsse"))


def test_wrmsse_uses_only_sales_and_prices_before_the_cutoff() -> None:
    late = pl.col("date") >= SECOND_CUTOFF
    changed = PRICED.with_columns(
        y=pl.when(late).then(999.0).otherwise(pl.col("y")),
        sell_price=pl.when(late).then(50.0).otherwise(pl.col("sell_price")),
    )
    scores = evaluate(PREDICTIONS, changed, wrmsse_levels=LEVELS)
    assert scores.per_fold["wrmsse"].to_list() == [pytest.approx(FOLD_0), pytest.approx(FOLD_1)]


def test_wrmsse_levels_must_be_columns_of_the_data() -> None:
    with pytest.raises(ValueError, match="'store_id'"):
        evaluate(PREDICTIONS, PRICED, wrmsse_levels=[("store_id",)])


def test_it_reads_what_run_backtest_returns() -> None:
    class AlwaysTwo:
        name = "always-two"
        settings: dict[str, object] = {}

        def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
            return future.with_columns(y_hat=pl.lit(2.0))

    folds = make_folds(date(2026, 1, 7), horizon=2, n_folds=2)
    scores = evaluate(run_backtest(AlwaysTwo(), DATA, folds), DATA)
    # Fold 0, boot: sold 5 and 1, errors 3 and 1, average 2, scale 2, so MASE 1.
    # Fold 1, boot: sold 1, 2, 5, 5, 1. Changes 1, 3, 0, 4, scale 2. Sold 1 and 3 in the
    # test, errors 1 and 1, so 0.5. Clog: sold 0 and 0, errors 2 and 2, scale 2, so 1.
    # The average of 0.5 and 1 is 0.75.
    assert scores.per_fold["mase"].to_list() == [1.0, 0.75]
    assert scores.overall["mase"] == 0.875
