"""WRMSSE, the weighted root mean squared scaled error: one score for a whole set of forecasts.

RMSSE (in point.py) scores one product. A store also needs its totals to be right: staffing
follows the whole store's sales, an order follows a department's. So WRMSSE adds the products
up in several ways, scores each total like a product, and combines the scores. Bigger earners
count more.

This is the score of the M5 competition (forecasting Walmart's sales). We have it so that our
results on that data can be checked against published ones. The definition comes from the "M5
Competitors Guide" at https://github.com/Mcompetitions/M5-methods, pages 6 to 9.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, timedelta

import polars as pl

from jambo_ml.backtest.table import KEYS, check_columns, check_no_repeats, check_sales_table
from jambo_ml.metrics.point import rmsse

# A "level" is one way of grouping products, given as the columns to group by. () is
# everything added together, and the last one is each product in each store on its own.
# These are the 12 levels of M5, in the order of Table 1 of the guide.
M5_LEVELS: tuple[tuple[str, ...], ...] = (
    (),
    ("state_id",),
    ("store_id",),
    ("cat_id",),
    ("dept_id",),
    ("state_id", "cat_id"),
    ("state_id", "dept_id"),
    ("store_id", "cat_id"),
    ("store_id", "dept_id"),
    ("item_id",),
    ("item_id", "state_id"),
    ("item_id", "store_id"),
)


@dataclass(frozen=True)
class Wrmsse:
    """The score, and how each level contributed to it. Lower is better and 0 is perfect.

    score: the plain average of the level scores, so every level counts the same.
    per_level has one row per level, in the order they were asked for:
        level: its columns joined by +, such as "store_id+dept_id", or "total" for ().
        n_groups: how many groups it has.
        n_unscored: how many of those were left out, because their history was too short or
            too flat to give a scale.
        score: the weighted sum of the RMSSEs of the other groups.
    """

    score: float
    per_level: pl.DataFrame


def wrmsse(
    predictions: pl.DataFrame,
    history: pl.DataFrame,
    levels: Sequence[Sequence[str]],
    price_col: str = "sell_price",
    weight_days: int = 28,
) -> Wrmsse:
    """Score one fold's forecasts at several levels of adding up.

    For each level:
    1. Add up the sales, and the forecasts, of the products in each group, day by day.
    2. Work out each group's RMSSE from those totals. Its scale comes from the group's own
       past totals, starting on the first day the group sold anything.
    3. Weight each group by its share of the revenue (units times price) in the last
       `weight_days` days before the cut-off. The weights in a level add up to 1.
    A group without a scale is left out, and the others share its weight.

    predictions: series_id, date, y (what sold) and y_hat (the forecast) for one fold. The
        first date in it is taken as the cut-off.
    history: the sales table up to the day before the cut-off, with the price and every column
        named in `levels`. A product with no row on a day counts as 0 that day, and a missing
        price counts as no revenue. Products that were not forecast are ignored: what they
        went on to sell is not in `predictions`, so totals before and after would not match.

    Raises a ValueError when the inputs are not usable, when the products earned nothing in
    the days that set the weights, or when a level has no group that can be scored.
    """
    cutoff = _check_inputs(predictions, history, levels, price_col, weight_days)
    # A "semi" join keeps the rows whose product also appears in the predictions.
    history = history.join(predictions, on="series_id", how="semi")
    products = _products(history, levels)

    in_window = pl.col("date") >= cutoff - timedelta(days=weight_days)
    revenue = (
        history.filter(in_window)
        .group_by("series_id")
        # sum() skips empty cells, so a day without a price adds nothing.
        .agg((pl.col("y") * pl.col(price_col)).sum().alias("revenue"))
    )
    if revenue["revenue"].sum() <= 0:
        raise ValueError(
            f"The products earned no revenue in the {weight_days} days before {cutoff}, so "
            "there is nothing to base the weights on"
        )
    # A product with no rows in those days earned nothing.
    products = products.join(revenue, on="series_id", how="left").with_columns(
        pl.col("revenue").fill_null(0.0)
    )

    rows = [_score_level(predictions, history, products, level) for level in levels]
    per_level = pl.DataFrame(
        rows,
        schema={
            "level": pl.String,
            "n_groups": pl.Int64,
            "n_unscored": pl.Int64,
            "score": pl.Float64,
        },
    )
    return Wrmsse(score=per_level["score"].mean(), per_level=per_level)


def _score_level(
    predictions: pl.DataFrame, history: pl.DataFrame, products: pl.DataFrame, level: Sequence[str]
) -> dict[str, object]:
    """Score one level. Returns its row of the per_level table."""
    name = "+".join(level) or "total"
    # Number the groups. From here on a group is treated like a product with that number as
    # its name, so the RMSSE of point.py can score it.
    if level:
        number = pl.struct(level).rank("dense").cast(pl.String)
    else:
        number = pl.lit("1")
    members = products.select("series_id", "revenue", number.alias("group"))

    scores = rmsse(
        _add_up(predictions, members, ["y", "y_hat"]),
        _fill_missing_days(_add_up(history, members, ["y"])),
    )
    weights = members.group_by(pl.col("group").alias("series_id")).agg(pl.col("revenue").sum())
    groups = scores.join(weights, on="series_id")

    scored = groups.drop_nulls("rmsse")
    # Dividing by the revenue of the scored groups only is what shares out the weight of the
    # others.
    total = scored["revenue"].sum()
    if total <= 0:
        raise ValueError(
            f"Level '{name}' cannot be scored: every group that earned revenue has a history "
            "that is too short, or never changed, so there is no scale to divide by"
        )
    return {
        "level": name,
        "n_groups": groups.height,
        "n_unscored": groups.height - scored.height,
        "score": (scored["rmsse"] * scored["revenue"]).sum() / total,
    }


def _add_up(table: pl.DataFrame, members: pl.DataFrame, columns: list[str]) -> pl.DataFrame:
    """Add up the columns over the products of each group, for each day.

    The group's number is returned as series_id.
    """
    return (
        table.select(*KEYS, *columns)
        .join(members.select("series_id", "group"), on="series_id")
        .group_by(pl.col("group").alias("series_id"), "date")
        .agg(pl.col(columns).sum())
    )


def _fill_missing_days(totals: pl.DataFrame) -> pl.DataFrame:
    """Give every group a row for each day from its first one to the end of the history.

    A day can be missing when none of the group's products has a row for it. That means
    nothing was sold, so the new rows say 0.
    """
    last_day = totals["date"].max()
    every_day = (
        totals.group_by("series_id")
        .agg(pl.col("date").min())
        .with_columns(pl.date_ranges("date", pl.lit(last_day)))
        .explode("date")
    )
    return every_day.join(totals, on=KEYS, how="left").with_columns(pl.col("y").fill_null(0.0))


def _products(history: pl.DataFrame, levels: Sequence[Sequence[str]]) -> pl.DataFrame:
    """One row per product, with the columns that say which groups it belongs to."""
    # dict.fromkeys removes repeats and keeps the order.
    columns = list(dict.fromkeys(name for level in levels for name in level))
    products = history.select("series_id", *columns).unique()
    moved = products.filter(pl.col("series_id").is_duplicated())
    if not moved.is_empty():
        raise ValueError(
            f"The sales table: {moved['series_id'].min()} has more than one value in one of the "
            f"columns {columns}. A product has to stay in the same group"
        )
    return products


def _check_inputs(
    predictions: pl.DataFrame,
    history: pl.DataFrame,
    levels: Sequence[Sequence[str]],
    price_col: str,
    weight_days: int,
) -> date:
    """Raise a ValueError if the score could not be trusted. Returns the cut-off."""
    if not levels:
        raise ValueError("WRMSSE needs at least one level")
    if weight_days < 1:
        raise ValueError(f"weight_days must be at least 1, not {weight_days}")

    check_columns(
        predictions,
        {"series_id": pl.String, "date": pl.Date, "y": pl.Float64, "y_hat": pl.Float64},
        "The predictions",
    )
    check_no_repeats(predictions, "The predictions")
    if predictions.is_empty():
        raise ValueError("The predictions are empty")

    check_sales_table(history)
    for level in levels:
        for name in level:
            if name not in history.columns:
                raise ValueError(f"The sales table: there is no column named '{name}'")
            if empty := history[name].null_count():
                raise ValueError(f"The sales table: column '{name}' has {empty} empty cells")
    if price_col not in history.columns:
        raise ValueError(f"The sales table: there is no column named '{price_col}'")
    # An empty price is allowed, so only the filled-in ones are checked.
    check_columns(
        history.select(price_col).drop_nulls(), {price_col: pl.Float64}, "The sales table"
    )

    # An "anti" join keeps the rows on the left that have no partner on the right.
    unknown = predictions.join(history, on="series_id", how="anti")["series_id"].unique()
    if len(unknown):
        raise ValueError(
            f"The predictions: {len(unknown)} products are not in the sales table, for example "
            f"{unknown.min()}"
        )
    cutoff = predictions["date"].min()
    if history["date"].max() >= cutoff:
        raise ValueError(
            f"The sales table has rows on or after {cutoff}, the first day forecast. Give only "
            "the days before it"
        )
    return cutoff
