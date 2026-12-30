"""Running a forecasting method over several pretend dates, without letting it cheat.

The danger in testing on the past is leakage: the method is given, by accident, something it
could not have known on the day. Its scores look brilliant and it fails in real life. Here
the harness (the code that runs the test) hands the method its inputs, so the answers are
never among them.
"""

from collections.abc import Mapping, Sequence
from datetime import date
from typing import Protocol

import polars as pl

from jambo_ml.backtest.folds import Fold, split_fold
from jambo_ml.backtest.table import KEYS, check_columns, check_no_repeats, check_sales_table


class Forecaster(Protocol):
    """What a forecasting method must offer to be tested. Any class with these parts will do.

    name: what to call it in the results.
    settings: the choices that produced it, kept so that the run can be repeated.
    """

    name: str
    settings: dict[str, object]

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        """Forecast the sales for every row of `future`.

        history: every column of the sales table, but only days before the cut-off, sorted by
            product and then by day.
        future: the rows to fill in, one per product and day. It has series_id, date and the
            columns the caller said are known ahead of time (a planned price, a holiday). It
            does not have y, the sales.

        Returns one row for each row of `future`, in any order, with series_id, date and
        y_hat: the forecast, a decimal number (Float64). "Hat" is the usual word for a guess
        at y. More forecast columns are allowed when their names start with y_hat_. For
        example, y_hat_q10 is a low guess that sales should fall below only 10% of the time.
        """
        ...


def run_backtest(
    forecaster: Forecaster,
    data: pl.DataFrame,
    folds: Sequence[Fold],
    known_ahead: Sequence[str] = (),
    *,
    histories: Mapping[date, pl.DataFrame] | None = None,
) -> pl.DataFrame:
    """Test one method on every fold and put its forecasts next to what really happened.

    known_ahead names the columns whose future values a store really has on the cut-off date.
    The harness cannot check that claim. Naming a column that is only known afterwards (how
    many people walked in, say) lets the method cheat.

    histories: what the records said on each cut-off date, for data where that differs from what
    they say now (a sale can be entered days late). A method is then shown these tables and not
    the days of `data` before the cut-off. Each needs the same columns, products and days as
    `data` has there. Forecasts are still put next to what `data` says happened.

    A product with no row before a cut-off is left out of that fold: it was not on sale yet,
    and we do not forecast brand-new products so far.

    Returns fold, cutoff, series_id, date, y (what sold), y_hat (the forecast) and any other
    y_hat_ columns, sorted by fold, product and day.
    """
    check_sales_table(data)
    if not folds:
        raise ValueError("A backtest needs at least one fold")
    if "y" in known_ahead:
        raise ValueError("'y' is what we are forecasting, so it cannot be known ahead of time")
    for name in known_ahead:
        if name not in data.columns:
            raise ValueError(f"known_ahead names '{name}', which is not a column of the data")

    # dict.fromkeys removes repeats and keeps the order.
    future_columns = list(dict.fromkeys([*KEYS, *known_ahead]))
    data = data.sort(KEYS)
    last_date = data["date"].max()

    results = []
    # Oldest first. The same method object is used for every fold, so if it remembers what it
    # was shown, it only ever remembers the past.
    for fold in sorted(folds, key=lambda fold: fold.cutoff):
        if fold.test_end > last_date:
            raise ValueError(
                f"fold {fold.index} ends on {fold.test_end}, but the data stops on {last_date}"
            )
        history, test = split_fold(data, fold)
        if histories is not None:
            history = _as_known_then(histories, fold, history)
        # A "semi" join keeps the test rows whose product also appears in the history.
        test = test.join(history, on="series_id", how="semi")
        if test.is_empty():
            raise ValueError(
                f"fold {fold.index} (cut-off {fold.cutoff}) has nothing to forecast: no product "
                "has rows both before the cut-off and in the test window"
            )

        # A fresh copy without y goes to the method. The true sales stay here.
        future = test.select(future_columns)
        answer = forecaster.forecast(history, future)
        what = f"Forecaster '{forecaster.name}', fold {fold.index} (cut-off {fold.cutoff})"
        forecast_columns = _check_answer(answer, future, what)

        results.append(
            test.select(*KEYS, "y")
            .join(answer.select(*KEYS, *forecast_columns), on=KEYS, how="left")
            .select(
                pl.lit(fold.index, pl.Int64).alias("fold"),
                pl.lit(fold.cutoff, pl.Date).alias("cutoff"),
                pl.all(),
            )
        )
    return pl.concat(results).sort("fold", *KEYS)


def _as_known_then(
    histories: Mapping[date, pl.DataFrame], fold: Fold, complete: pl.DataFrame
) -> pl.DataFrame:
    """The history that was given for this fold, sorted. It may differ in its numbers only.

    A table made for another moment would have a day too many, which is the future, or too few.
    """
    what = f"fold {fold.index} (cut-off {fold.cutoff})"
    if fold.cutoff not in histories:
        raise ValueError(f"{what} has no history, though histories were given")
    history = histories[fold.cutoff]
    if history.schema != complete.schema:
        raise ValueError(f"The history given for {what} does not have the same columns as the data")
    history = history.sort(KEYS)
    if not history.select(KEYS).equals(complete.select(KEYS)):
        raise ValueError(
            f"The history given for {what} does not have the same products and days as the data "
            "has before that date"
        )
    check_sales_table(history)
    return history


def _check_answer(answer: pl.DataFrame, future: pl.DataFrame, what: str) -> list[str]:
    """Check that a method answered exactly the question asked. Returns its forecast columns.

    A method that skips the products it finds hard would otherwise get a better score.
    """
    ranges = sorted(name for name in answer.columns if name.startswith("y_hat_"))
    forecast_columns = ["y_hat", *ranges]
    check_columns(
        answer,
        {"series_id": pl.String, "date": pl.Date} | dict.fromkeys(forecast_columns, pl.Float64),
        what,
    )
    if unexpected := [name for name in answer.columns if name not in [*KEYS, *forecast_columns]]:
        raise ValueError(
            f"{what}: did not expect the columns {unexpected}. Only series_id, date, y_hat and "
            "names that start with y_hat_ are allowed"
        )
    check_no_repeats(answer, what)

    # An "anti" join keeps the rows on the left that have no partner on the right.
    missing = future.join(answer, on=KEYS, how="anti")
    if not missing.is_empty():
        name, day = missing.select(KEYS).row(0)
        raise ValueError(
            f"{what}: {missing.height} forecasts are missing, for example {name} on {day}"
        )
    extra = answer.join(future, on=KEYS, how="anti")
    if not extra.is_empty():
        name, day = extra.select(KEYS).row(0)
        raise ValueError(
            f"{what}: {extra.height} forecasts were not asked for, for example {name} on {day}"
        )
    return forecast_columns
