"""Choosing the pretend dates for a backtest, and cutting the data at each of them.

A backtest tests a forecasting method on the past. It pretends that today is some earlier
date, called the cut-off. The method sees only what was known before the cut-off and
forecasts the next few weeks. We already know what happened in those weeks, so we can check.

One cut-off together with the days to forecast after it is called a fold. Using several
folds matters: a method can get lucky once, but rarely five times.
"""

from dataclasses import dataclass
from datetime import date, timedelta

import polars as pl


@dataclass(frozen=True)
class Fold:
    """One pretend date and the days to forecast from it.

    The forecast is made on the morning of the cut-off, before the store opens. It may use
    anything dated before the cut-off, and the cut-off itself is the first day to forecast.
    """

    index: int  # 0 for the oldest fold
    cutoff: date
    horizon: int  # how many days to forecast

    @property
    def train_end(self) -> date:
        """The last day a method may learn from: the day before the cut-off."""
        return self.cutoff - timedelta(days=1)

    @property
    def test_start(self) -> date:
        """The first day to forecast: the cut-off itself."""
        return self.cutoff

    @property
    def test_end(self) -> date:
        """The last day to forecast."""
        return self.cutoff + timedelta(days=self.horizon - 1)


def make_folds(
    last_date: date, horizon: int = 28, n_folds: int = 5, step: int | None = None
) -> list[Fold]:
    """Lay out the folds, working backwards from the last day of data.

    The newest fold ends exactly on last_date. Each older fold has its cut-off `step` days
    earlier. When step is not given it equals the horizon, so the test windows sit side by
    side and no day is tested twice. The oldest fold comes first in the list.

    The answer depends only on the inputs, so every method is tested on the same folds.
    """
    if step is None:
        step = horizon
    for name, value in (("horizon", horizon), ("n_folds", n_folds), ("step", step)):
        if value < 1:
            raise ValueError(f"{name} must be at least 1, not {value}")

    last_cutoff = last_date - timedelta(days=horizon - 1)
    return [
        Fold(
            index=index,
            cutoff=last_cutoff - timedelta(days=step * (n_folds - 1 - index)),
            horizon=horizon,
        )
        for index in range(n_folds)
    ]


def split_fold(data: pl.DataFrame, fold: Fold) -> tuple[pl.DataFrame, pl.DataFrame]:
    """Cut the table in two: what was known before the cut-off, and the days to forecast.

    Rows dated after the fold's last test day are in neither part. The test part still holds
    the true sales, so it must never be handed to a forecasting method. run_backtest takes
    care of that.
    """
    train = data.filter(pl.col("date") < fold.cutoff)
    test = data.filter(pl.col("date").is_between(fold.cutoff, fold.test_end, closed="both"))
    return train, test
