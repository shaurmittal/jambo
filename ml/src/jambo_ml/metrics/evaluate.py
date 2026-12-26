"""Scoring a whole backtest: every fold on its own, then all folds together."""

from collections.abc import Sequence
from dataclasses import dataclass

import polars as pl

from jambo_ml.backtest.table import check_columns
from jambo_ml.metrics.point import bias, mase, rmsse
from jambo_ml.metrics.wrmsse import wrmsse


@dataclass(frozen=True)
class Scores:
    """How one method did.

    per_fold has one row per fold:
        n_series: how many products were forecast.
        n_unscored: how many of those have no MASE and RMSSE, because their history was too
            short or too flat to give a scale. They still count towards the bias.
        mase, rmsse: the average over the other products, each counting the same.
        wrmsse: the score of the M5 competition, over several levels of adding products up.
            Empty in every row unless evaluate was given the levels.
        bias: worked out from the fold's total sales and total forecast.
    overall is the plain average of each score over the folds, so every fold counts the same.

    A score is empty (None) when it cannot be worked out, and the averages skip it.
    """

    per_fold: pl.DataFrame
    overall: dict[str, float | None]


def evaluate(
    predictions: pl.DataFrame,
    data: pl.DataFrame,
    wrmsse_levels: Sequence[Sequence[str]] | None = None,
) -> Scores:
    """Score what run_backtest returned.

    The true sales come from `predictions`. `data` is the full sales table, used only for the
    scale of each product and the weights in WRMSSE, and only up to the day before each fold's
    cut-off. Using later days would let the test period change the yardstick it is measured with.

    wrmsse_levels: the ways of grouping products to score, such as M5_LEVELS. `data` then also
    needs the columns they name, and the price in sell_price. Without it, WRMSSE stays empty.
    """
    check_columns(predictions, {"fold": pl.Int64, "cutoff": pl.Date}, "The predictions")

    rows = []
    for fold, cutoff in predictions.select("fold", "cutoff").unique().sort("fold").rows():
        in_fold = predictions.filter(pl.col("fold") == fold)
        history = data.filter(pl.col("date") < cutoff)
        fold_mase = mase(in_fold, history)["mase"]
        # The abs and squared scales are empty for the same products, so counting the products
        # without a MASE also counts the ones without an RMSSE.
        rows.append(
            {
                "fold": fold,
                "cutoff": cutoff,
                "n_series": len(fold_mase),
                "n_unscored": fold_mase.null_count(),
                "mase": fold_mase.mean(),
                "rmsse": rmsse(in_fold, history)["rmsse"].mean(),
                "wrmsse": (
                    None if wrmsse_levels is None else wrmsse(in_fold, history, wrmsse_levels).score
                ),
                "bias": bias(in_fold),
            }
        )

    per_fold = pl.DataFrame(
        rows,
        schema={
            "fold": pl.Int64,
            "cutoff": pl.Date,
            "n_series": pl.Int64,
            "n_unscored": pl.Int64,
            "mase": pl.Float64,
            "rmsse": pl.Float64,
            "wrmsse": pl.Float64,
            "bias": pl.Float64,
        },
    )
    overall = {name: per_fold[name].mean() for name in ("mase", "rmsse", "wrmsse", "bias")}
    return Scores(per_fold=per_fold, overall=overall)
