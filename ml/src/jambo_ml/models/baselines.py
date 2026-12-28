"""The baselines: simple forecasting methods that every real model has to beat.

A baseline is the answer we would give without any machine learning, such as "the same as last
week". Forecasting is full of clever models that lose to one of these, so a score means
nothing until it stands next to theirs.

Every class here can be handed to run_backtest. A few words used below:

- History: a product's sales before the cut-off, the date we pretend is today.
- Smoothing: keeping a running average that is moved a little towards each new day's sales. The
  smoothing value, between 0 and 1, says how far. At 0.2 it moves a fifth of the way. At 1 it
  jumps to the newest day and forgets the rest.
- Fallback: what a method does for a product it cannot handle, usually a very new one.

The copying and averaging is a few lines of polars. For smoothing we use the statsforecast
library. Nothing here is random, so the same sales always give the same forecast.
"""

import os
from datetime import date
from importlib.metadata import version
from typing import Any, Final

import polars as pl
from statsforecast import StatsForecast
from statsforecast.models import (
    TSB,
    AutoETS,
    CrostonClassic,
    SimpleExponentialSmoothing,
    SimpleExponentialSmoothingOptimized,
)

from jambo_ml.backtest.run import Forecaster
from jambo_ml.backtest.table import KEYS


class Zero:
    """Forecasts 0 every day.

    Nobody should use it. It shows what a score looks like for a forecast that is useless.
    """

    def __init__(self) -> None:
        self.name = "zero"
        self.settings = _settings("polars")

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        _prepare(history, future)
        return _answer(future.with_columns(y_hat=pl.lit(0.0)))


class Naive:
    """Every day will be the same as the last day before the cut-off."""

    def __init__(self) -> None:
        self.name = "naive"
        self.settings = _settings("polars", window_days=1)

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        history, _ = _prepare(history, future)
        return _answer(future.join(_last_day(history), on="series_id"))


class SeasonalNaive7:
    """Each day will be the same as that weekday in the last week before the cut-off.

    A product with less than a week of history repeats its last day.
    """

    def __init__(self) -> None:
        self.name = "seasonal_naive_7"
        self.settings = _settings("polars", season_days=7, fallback="naive, under 7 days")

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        history, cutoff = _prepare(history, future)
        return _answer(
            _copy_season(history, future, cutoff, 7)
            .join(_last_day(history).rename({"y_hat": "last_day"}), on="series_id")
            .with_columns(pl.col("y_hat").fill_null(pl.col("last_day")))
        )


class SeasonalNaive364:
    """Each day will be the same as the day 364 days earlier: "the same week last year".

    364 is 52 whole weeks, so a Saturday is compared with a Saturday. With 365 it would not be.
    A product with less than 364 days of history is forecast by SeasonalNaive7 instead.
    """

    def __init__(self) -> None:
        self.name = "seasonal_naive_364"
        self.settings = _settings(
            "polars", season_days=364, fallback="seasonal_naive_7, under 364 days"
        )

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        history, cutoff = _prepare(history, future)
        last_week = SeasonalNaive7().forecast(history, future).rename({"y_hat": "last_week"})
        return _answer(
            _copy_season(history, future, cutoff, 364)
            .join(last_week, on=KEYS)
            .with_columns(pl.col("y_hat").fill_null(pl.col("last_week")))
        )


class MovingAverage28:
    """Every day will be the average of the last 28 days, or of all days if there are fewer."""

    def __init__(self) -> None:
        self.name = "moving_average_28"
        self.settings = _settings(
            "polars", window_days=28, fallback="average of all days, under 28 days"
        )

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        history, cutoff = _prepare(history, future)
        recent = _last_days(history, cutoff, 28)
        average = recent.group_by("series_id").agg(pl.col("y").mean().alias("y_hat"))
        return _answer(future.join(average, on="series_id"))


class WeekdayAverage4w:
    """Each day will be the average of the same weekday over the last 4 weeks.

    Like SeasonalNaive7, but one odd Saturday counts for a quarter instead of everything. With
    fewer than 4 weeks it averages the weekdays there are. A weekday that never came up gets
    the average of all the product's days.
    """

    def __init__(self) -> None:
        self.name = "weekday_average_4w"
        self.settings = _settings(
            "polars",
            season_days=7,
            window_weeks=4,
            fallback="average of the weekdays there are, under 4 weeks; "
            "average of all days for a weekday never seen",
        )

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        history, cutoff = _prepare(history, future)
        weekday = pl.col("date").dt.weekday().alias("day_of_week")
        recent = _last_days(history, cutoff, 28)
        by_weekday = recent.group_by("series_id", weekday).agg(pl.col("y").mean().alias("y_hat"))
        overall = recent.group_by("series_id").agg(pl.col("y").mean().alias("all_days"))
        return _answer(
            future.select(*KEYS, weekday)
            .join(by_weekday, on=["series_id", "day_of_week"], how="left")
            .join(overall, on="series_id")
            .with_columns(pl.col("y_hat").fill_null(pl.col("all_days")))
        )


class MovingAverage28Weekend:
    """MovingAverage28, with one number per store for how weekends differ from weekdays.

    For each store it adds up all its products, and compares an average Saturday or Sunday with
    an average weekday, over every day so far. A product's own average, of the last 28 days, is
    then moved up on the kind of day on which its store is busier, and down on the other. A week
    of the forecast adds up to seven times the product's average, so over 28 days the total is
    that of MovingAverage28.

    One product sells too little to show its own week. A whole store sells enough, and that is
    all this knows. How much a product sells changes, so that comes from recent days only. How a
    store's week looks hardly does, and four weekends say too little about it (Shaurya, Dec 28,
    2026).

    A product with less than 28 days averages the days it has. A store that sold nothing, or
    whose days are all weekend days or all weekdays, gets no such number and is forecast flat.

    The store of a product is read from the column store_id. In a table without that column all
    the products are taken for one store.
    """

    def __init__(self) -> None:
        self.name = "moving_average_28_weekend"
        self.settings = _settings(
            "polars",
            window_days=28,
            weekend="Saturday and Sunday, one number per store, from every day so far",
            store="store_id; one store without that column",
            fallback="average of all days, under 28 days; no weekend number for a store without "
            "sales or without both kinds of day",
        )

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        history, cutoff = _prepare(history, future)
        store = "store_id" if "store_id" in history.columns else pl.lit("")
        history = history.select(*KEYS, "y", store=store)
        recent = _last_days(history, cutoff, 28)
        average = recent.group_by("series_id", "store").agg(pl.col("y").mean().alias("average"))

        is_weekend = pl.col("date").dt.weekday() >= 6  # 6 is Saturday and 7 is Sunday
        # An average Saturday or Sunday, and an average weekday, of the whole store.
        shape = (
            history.group_by("store", "date")
            .agg(pl.col("y").sum())
            .group_by("store")
            .agg(
                weekend=pl.col("y").filter(is_weekend).mean(),
                weekday=pl.col("y").filter(~is_weekend).mean(),
            )
            # An average day of a week that has five of one kind and two of the other.
            .with_columns(usual=(5 * pl.col("weekday") + 2 * pl.col("weekend")) / 7)
            .select(
                "store",
                # Empty when one of the two is, and when the store sold nothing. It then counts
                # as 1: every day alike.
                pl.when(pl.col("usual") > 0).then(pl.col("weekend", "weekday") / pl.col("usual")),
            )
        )
        times = pl.when(is_weekend).then("weekend").otherwise("weekday").fill_null(1.0)
        return _answer(
            future.select(KEYS)
            .join(average, on="series_id")
            .join(shape, on="store")
            .with_columns(y_hat=pl.col("average") * times)
        )


class Ses:
    """Simple exponential smoothing: a running average in which recent days count more.

    The average starts at the first day's sales. Each later day moves it part of the way
    towards that day's sales, and where it ends up is the forecast for every day to come.

    alpha is the smoothing value. When it is None the library picks one for each product: the
    value between 0.01 and 0.99 that would have forecast that product's past days best, each
    from the days before it (the smallest sum of squared errors).
    """

    def __init__(self, alpha: float | None = None) -> None:
        self.name = "ses"
        if alpha is None:
            self._model = SimpleExponentialSmoothingOptimized()
            choice: object = "chosen per product between 0.01 and 0.99 (least squared error)"
        else:
            self._model = SimpleExponentialSmoothing(alpha=alpha)
            choice = alpha
        self.settings = _settings("statsforecast", alpha=choice, history="all")

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        history, _ = _prepare(history, future)
        return _run_library(self._model, history, future)


class AutoEts7:
    """The exponential smoothing family with a weekly pattern (ETS: error, trend, season).

    Ses follows only the level of the sales. This family can also follow a trend (rising or
    falling) and a season (here, a pattern that repeats every 7 days). For each product the
    library fits several members and keeps the one that explains its past best, with a penalty
    for complicated ones (a score called AICc). Members that multiply instead of add need sales
    above 0 every day, so the library skips them for a product with even one zero.

    A product with less than two weeks of history is forecast by Ses instead. That is too
    little to see a weekly pattern, and the library fails on the shortest histories. Any other
    failure in the library stops the run, so that it is noticed.

    max_history_days: learn only from this many of the latest days. None means all of them.
    n_jobs: how many processes share the work. None picks by itself. It changes the speed and
        never the answer, so it is not in the settings.
    """

    _MIN_DAYS: Final = 14

    def __init__(self, max_history_days: int | None = None, n_jobs: int | None = None) -> None:
        self.name = "auto_ets_7"
        self._max_history_days = max_history_days
        self._n_jobs = n_jobs
        self.settings = _settings(
            "statsforecast",
            season_days=7,
            model="ZZZ (error, trend and season chosen per product by AICc)",
            history="all" if max_history_days is None else f"last {max_history_days} days",
            fallback=f"ses, under {self._MIN_DAYS} days",
        )

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        history, cutoff = _prepare(history, future)
        if self._max_history_days is not None:
            history = _last_days(history, cutoff, self._max_history_days)
        is_long = pl.len().over("series_id") >= self._MIN_DAYS
        parts = []
        for model, rows in (
            (AutoETS(season_length=7), history.filter(is_long)),
            (SimpleExponentialSmoothingOptimized(), history.filter(~is_long)),
        ):
            if not rows.is_empty():
                # A "semi" join keeps the rows whose product also appears in the other table.
                days = future.join(rows, on="series_id", how="semi")
                parts.append(_run_library(model, rows, days, self._n_jobs))
        return pl.concat(parts)


class Croston:
    """Croston's method, made for products that sell rarely.

    It keeps two running averages: how many are sold on a day that has a sale, and how many
    days pass from one sale to the next. The forecast for each day is the first divided by the
    second: 3 pairs every 6 days is 0.5 a day.

    Both only move on a day with a sale. When a product stops selling, the forecast therefore
    stays where it was, for ever. Tsb fixes that.
    """

    def __init__(self) -> None:
        self.name = "croston"
        # 0.1 is fixed inside the library's classic version.
        self.settings = _settings("statsforecast", variant="classic", alpha=0.1, history="all")

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        history, _ = _prepare(history, future)
        return _run_library(CrostonClassic(), history, future)


class Tsb:
    """TSB (after Teunter, Syntetos and Babai): Croston for products that may stop selling.

    In place of the days between sales it keeps the chance of a sale on any day. That chance
    moves every day, up after a sale and down after a day without one, so the forecast sinks
    towards 0 when a product dies. The forecast is the chance times how many sell at a time.

    alpha_d is the smoothing value for how many sell (d for demand), and alpha_p the one for
    the chance (p for probability). 0.2 for both is a usual starting point. We did not tune it.
    """

    def __init__(self, alpha_d: float = 0.2, alpha_p: float = 0.2) -> None:
        self.name = "tsb"
        self._model = TSB(alpha_d=alpha_d, alpha_p=alpha_p)
        self.settings = _settings("statsforecast", alpha_d=alpha_d, alpha_p=alpha_p, history="all")

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        history, _ = _prepare(history, future)
        return _run_library(self._model, history, future)


def _settings(library: str, **choices: object) -> dict[str, object]:
    """The choices behind a method, with what is the same for all of them."""
    return {
        "library": f"{library} {version(library)}",
        "negative_forecasts": "set to 0",
        **choices,
    }


def _prepare(history: pl.DataFrame, future: pl.DataFrame) -> tuple[pl.DataFrame, date]:
    """Check the question, and return the history of the products asked about and the cut-off.

    All the methods count days back from the cut-off, so every product needs a history that
    runs up to the day before it, and the same days to forecast.
    """
    if future.is_empty():
        raise ValueError("There is nothing to forecast: `future` has no rows")
    cutoff, last_day = future["date"].min(), future["date"].max()
    asked = pl.date_range(cutoff, last_day, eager=True).to_list()
    uneven = (
        future.group_by("series_id")
        .agg(pl.col("date").sort())
        .filter(pl.col("date").list.len() != len(asked))
        .sort("series_id")
    )
    if not uneven.is_empty():
        raise ValueError(
            f"Every product in `future` needs the same days in a row, from {cutoff} to "
            f"{last_day}. {uneven.height} products do not have them, for example "
            f"{uneven['series_id'][0]}"
        )

    # A "semi" join keeps the rows whose product also appears in the other table.
    history = history.join(future, on="series_id", how="semi")
    day_before = pl.lit(cutoff).dt.offset_by("-1d")
    wrong_end = (
        future.select("series_id")
        .unique()
        .join(history.group_by("series_id").agg(pl.col("date").max()), on="series_id", how="left")
        .filter(pl.col("date").is_null() | (pl.col("date") != day_before))
        .sort("series_id")
    )
    if not wrong_end.is_empty():
        name, last = wrong_end.row(0)
        raise ValueError(
            f"The history of {name} ends on {last}, but it has to end on "
            f"{date.fromordinal(cutoff.toordinal() - 1)}, the day before the first forecast "
            f"({wrong_end.height} products have this problem)"
        )
    return history.sort(KEYS), cutoff


def _answer(table: pl.DataFrame) -> pl.DataFrame:
    """The three columns the backtest expects, with no forecast below 0."""
    return table.select(*KEYS, pl.col("y_hat").clip(lower_bound=0.0))


def _last_day(history: pl.DataFrame) -> pl.DataFrame:
    """Each product's sales on the last day of its history, as y_hat."""
    return history.group_by("series_id").agg(pl.col("y").sort_by("date").last().alias("y_hat"))


def _last_days(history: pl.DataFrame, cutoff: date, days: int) -> pl.DataFrame:
    """The part of the history that falls in the last `days` days before the cut-off."""
    return history.filter(pl.col("date") >= pl.lit(cutoff).dt.offset_by(f"-{days}d"))


def _copy_season(
    history: pl.DataFrame, future: pl.DataFrame, cutoff: date, season: int
) -> pl.DataFrame:
    """Give each day the sales of the latest day before the cut-off that is a whole number of
    seasons earlier. With a season of 7, that is the same weekday in the last week.

    y_hat is empty for a product with less than one full season of history. It could copy some
    of the days, but the rest would need another rule, and a product should follow one.
    """
    full = history.filter(pl.len().over("series_id") >= season)
    days_ahead = (pl.col("date") - pl.lit(cutoff)).dt.total_days()
    # The first season after the cut-off looks back one season, the second one two, and so on.
    seasons_back = days_ahead // season + 1
    source = pl.col("date") - pl.duration(days=seasons_back * season)
    return future.select(*KEYS, source.alias("source")).join(
        full.select("series_id", pl.col("date").alias("source"), pl.col("y").alias("y_hat")),
        on=["series_id", "source"],
        how="left",
    )


def _run_library(
    model: Any,  # noqa: ANN401 - the library has no public type that covers all its models
    history: pl.DataFrame,
    future: pl.DataFrame,
    n_jobs: int | None = 1,
) -> pl.DataFrame:
    """Forecast every product with one statsforecast model.

    The library treats each product on its own, so sharing the products out over several
    processes cannot change the numbers. When n_jobs is None, that is done for 100 products or
    more. Below that, starting the processes takes longer than the work.
    """
    if n_jobs is None:
        n_jobs = (os.cpu_count() or 1) if history["series_id"].n_unique() >= 100 else 1
    table = StatsForecast(models=[model], freq="1d", n_jobs=n_jobs).forecast(
        h=future["date"].n_unique(),
        df=history.select(*KEYS, "y"),
        id_col="series_id",
        time_col="date",
        target_col="y",
    )
    return _answer(table.rename({repr(model): "y_hat"}))


# One of each, from the simplest to the most involved.
ALL_BASELINES: Final[tuple[Forecaster, ...]] = (
    Zero(),
    Naive(),
    SeasonalNaive7(),
    SeasonalNaive364(),
    MovingAverage28(),
    WeekdayAverage4w(),
    MovingAverage28Weekend(),
    Ses(),
    AutoEts7(),
    Croston(),
    Tsb(),
)
