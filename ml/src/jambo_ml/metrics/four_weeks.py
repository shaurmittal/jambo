"""The four-week miss: how far off the total of each item was over 28 days.

One size of one shoe sells 0 or 1 on a day, and which of the two is mostly chance. So a score
that looks at every day, such as WRMSSE, is mostly made of chance too, and a very good forecast
and a plain one get nearly the same. Over four weeks much of that chance evens out. Four weeks of
one item is also close to what an owner has to know to order it again. It stands next to the
daily scores and does not replace them.
"""

import polars as pl

from jambo_ml.backtest.table import check_columns

DAYS = 28


def four_week_miss(predictions: pl.DataFrame) -> float | None:
    """All the misses of the 28-day totals, item by item, as a share of all the units.

    For each item in each fold, the units forecast over the 28 days are put next to the units
    that happened. The sizes of all those misses are added up, over every item and every fold, and
    divided by all the units that happened. Lower is better. 0 is perfect, 1 is what a forecast
    of nothing gets, and it can be more than 1.

    - Days of one item make up for each other: a pair forecast for Monday that sells on Friday
      is no miss.
    - Items do not, and neither do folds: a boot too many does not help the sandal that is short.
    - Every unit counts the same, so an item or a fold that sells a lot counts for more. The
      other scores are worked out per fold and then averaged. This one is a single sum.
    - An item that sold nothing adds what was forecast for it to the misses.

    None when nothing happened in any item, because there is no total to take a share of. That
    is also so when nothing was forecast.

    predictions: what run_backtest returned, with 28 days per fold. What happened is in y. To
        score against something else than sales, put that in y.
    """
    check_columns(
        predictions,
        {
            "fold": pl.Int64,
            "series_id": pl.String,
            "date": pl.Date,
            "y": pl.Float64,
            "y_hat": pl.Float64,
        },
        "The predictions",
    )
    items = (
        predictions.group_by("fold", "series_id")
        .agg(
            pl.col("y", "y_hat").sum(),
            rows=pl.len(),
            days=pl.col("date").n_unique(),
            span=(pl.col("date").max() - pl.col("date").min()).dt.total_days() + 1,
        )
        .sort("fold", "series_id")
    )
    wrong = items.filter(pl.any_horizontal(pl.col("rows", "days", "span") != DAYS))
    if not wrong.is_empty():
        first = wrong.row(0, named=True)
        raise ValueError(
            f"The four-week miss needs one forecast for each of {DAYS} days in a row. "
            f"{first['series_id']} in fold {first['fold']} has {first['rows']} rows for "
            f"{first['days']} days, within a stretch of {first['span']} "
            f"({wrong.height} items and folds have this problem)"
        )
    happened = items["y"].sum()
    if happened == 0:
        return None
    return (items["y_hat"] - items["y"]).abs().sum() / happened
