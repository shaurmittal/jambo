"""Scores for a forecast that gives one number per product and day.

Why not just average the errors? Being wrong by 2 is a lot for a boot that sells 1 a day and
nothing for a sock that sells 200. So each product's errors are divided by its "scale": how
much its own sales used to jump from one day to the next. That makes a boot and a sock
comparable, and lets us average over products.

In all of this, a product's history starts on its first day with a sale. Zeros before that
mean "not on sale yet" and say nothing about how it sells. The M5 competition (forecasting
Walmart's sales, the best-known test of this kind) used the same rule.
"""

from typing import Literal

import polars as pl

from jambo_ml.backtest.table import check_columns, check_sales_table


def naive_scale(history: pl.DataFrame, kind: Literal["abs", "squared"]) -> pl.DataFrame:
    """How much each product's sales changed from one day to the next, on average.

    This is also the average error of the simplest forecast there is, called the naive
    forecast: "tomorrow will be the same as today".

    kind="abs" averages the size of the changes, ignoring whether they went up or down.
    kind="squared" averages the changes multiplied by themselves, so big jumps count more.

    Returns series_id and scale, one row per product. The scale is empty (null) when there is
    nothing to divide by: the product never sold, had its first sale on the last day, or sold
    the same number every day.
    """
    if kind not in ("abs", "squared"):
        raise ValueError(f"kind must be 'abs' or 'squared', not '{kind}'")
    check_sales_table(history)

    first_sales = (
        history.filter(pl.col("y") != 0)
        .group_by("series_id")
        .agg(pl.col("date").min().alias("first_sale"))
    )
    # diff() is this row minus the row before it. over() keeps each product to itself, so a
    # product's first day has no change instead of a jump from another product.
    change = pl.col("y").diff().over("series_id")
    size = change.abs() if kind == "abs" else change**2
    scales = (
        history.join(first_sales, on="series_id")
        .filter(pl.col("date") >= pl.col("first_sale"))
        .sort("series_id", "date")
        .select("series_id", size.alias("size"))
        .group_by("series_id")
        .agg(pl.col("size").mean().alias("scale"))
        # Dividing by 0 would give infinity, so 0 becomes empty too.
        .with_columns(pl.when(pl.col("scale") > 0).then(pl.col("scale")))
    )
    # Products that never sold were dropped by the first join. Put them back, without a scale.
    everyone = history.select("series_id").unique()
    return everyone.join(scales, on="series_id", how="left").sort("series_id")


def mase(predictions: pl.DataFrame, history: pl.DataFrame) -> pl.DataFrame:
    """MASE, the mean absolute scaled error, for each product. Lower is better.

    The average size of the forecast errors, divided by the "abs" scale. It answers: how big
    are our errors, compared with guessing in the past that each day equals the day before?
    0 is perfect. 1 means our errors are as big as that simple guess's were.

    predictions: series_id, date, y and y_hat for one fold.
    history: the sales table up to the day before that fold's cut-off.

    Returns series_id and mase. It is empty for a product that has no scale.
    """
    _check_predictions(predictions)
    error = (pl.col("y") - pl.col("y_hat")).abs().mean()
    return _scaled(predictions, error, naive_scale(history, "abs")).select(
        "series_id", (pl.col("error") / pl.col("scale")).alias("mase")
    )


def rmsse(predictions: pl.DataFrame, history: pl.DataFrame) -> pl.DataFrame:
    """RMSSE, the root mean squared scaled error, for each product. Lower is better.

    Like MASE, but every error is multiplied by itself first, so one error of 4 costs as much
    as sixteen errors of 1. The square root at the end undoes the squaring. The M5
    competition scored each product this way.

    Takes the same inputs as mase. Returns series_id and rmsse, empty where there is no scale.
    """
    _check_predictions(predictions)
    squared_error = ((pl.col("y") - pl.col("y_hat")) ** 2).mean()
    return _scaled(predictions, squared_error, naive_scale(history, "squared")).select(
        "series_id", (pl.col("error") / pl.col("scale")).sqrt().alias("rmsse")
    )


def bias(predictions: pl.DataFrame) -> float | None:
    """Whether the forecasts are too high or too low overall, as a share of what sold.

    +0.10 means we forecast 10% more than was sold in total, -0.10 means 10% less. Errors in
    opposite directions cancel out, so a bias of 0 does not mean the forecasts are good.

    None when nothing was sold, because there is no total to compare with.
    """
    _check_predictions(predictions)
    sold = predictions["y"].sum()
    if sold == 0:
        return None
    return (predictions["y_hat"].sum() - sold) / sold


def _scaled(predictions: pl.DataFrame, error: pl.Expr, scale: pl.DataFrame) -> pl.DataFrame:
    """Work out one error per product and put the product's scale next to it."""
    return (
        predictions.group_by("series_id")
        .agg(error.alias("error"))
        .join(scale, on="series_id", how="left")
        .sort("series_id")
    )


def _check_predictions(predictions: pl.DataFrame) -> None:
    check_columns(
        predictions,
        {"series_id": pl.String, "date": pl.Date, "y": pl.Float64, "y_hat": pl.Float64},
        "The predictions",
    )
