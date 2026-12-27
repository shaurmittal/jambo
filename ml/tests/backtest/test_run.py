"""The harness gives every method the same fair test, and does not let it see the answers."""

from collections.abc import Callable
from dataclasses import dataclass, field
from datetime import date, timedelta

import polars as pl
import pytest
from polars.testing import assert_frame_equal

from jambo_ml.backtest.folds import Fold, make_folds
from jambo_ml.backtest.run import run_backtest

# Twenty days of data, Jan 1 to Jan 20, and two folds of three days:
# fold 0 tests Jan 15, 16, 17 and fold 1 tests Jan 18, 19, 20.
FIRST_DAY = date(2026, 1, 1)
LAST_DAY = date(2026, 1, 20)
FOLDS = make_folds(LAST_DAY, horizon=3, n_folds=2)


def series(name: str, first: date, start: float) -> pl.DataFrame:
    """One product with a row a day until LAST_DAY, selling one more unit every day."""
    days = pl.date_range(first, LAST_DAY, eager=True)
    return pl.DataFrame(
        {
            "series_id": [name] * len(days),
            "date": days,
            "y": [start + n for n in range(len(days))],
            "price": [50.0] * len(days),
            "visitors": [100 + n for n in range(len(days))],
        }
    )


def two_products() -> pl.DataFrame:
    return pl.concat([series("boot", FIRST_DAY, 1.0), series("sandal", FIRST_DAY, 101.0)])


@dataclass
class LastWeekMean:
    """Forecasts every day as the average of the last 7 days of history."""

    name: str = "last-week-mean"
    settings: dict[str, object] = field(default_factory=lambda: {"days": 7})

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        means = (
            history.sort("series_id", "date")
            .group_by("series_id", maintain_order=True)
            .agg(pl.col("y").tail(7).mean().alias("y_hat"))
        )
        return future.select("series_id", "date").join(means, on="series_id", how="left")


@dataclass
class Spy(LastWeekMean):
    """Writes down everything it is given, then forecasts like LastWeekMean."""

    name: str = "spy"
    seen: list[tuple[pl.DataFrame, pl.DataFrame]] = field(default_factory=list)

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        self.seen.append((history, future))
        return super().forecast(history, future)


@dataclass
class Tampered(LastWeekMean):
    """Makes a good forecast, then spoils it in the way a test asks for."""

    name: str = "tampered"
    spoil: Callable[[pl.DataFrame], pl.DataFrame] = lambda answer: answer

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        return self.spoil(super().forecast(history, future))


def test_the_result_holds_forecast_and_truth_side_by_side() -> None:
    result = run_backtest(LastWeekMean(), series("boot", FIRST_DAY, 1.0), FOLDS)
    # Boots sell n units on Jan n. The 7 days before Jan 15 are Jan 8 to 14, average 11.
    # The 7 days before Jan 18 are Jan 11 to 17, average 14.
    expected = pl.DataFrame(
        {
            "fold": [0, 0, 0, 1, 1, 1],
            "cutoff": [date(2026, 1, 15)] * 3 + [date(2026, 1, 18)] * 3,
            "series_id": ["boot"] * 6,
            "date": [date(2026, 1, day) for day in range(15, 21)],
            "y": [15.0, 16.0, 17.0, 18.0, 19.0, 20.0],
            "y_hat": [11.0, 11.0, 11.0, 14.0, 14.0, 14.0],
        }
    )
    assert_frame_equal(result, expected)


def test_the_order_of_the_rows_makes_no_difference() -> None:
    data = two_products()
    result = run_backtest(LastWeekMean(), data, FOLDS)
    assert_frame_equal(result, result.sort("fold", "series_id", "date"))
    assert_frame_equal(result, run_backtest(LastWeekMean(), data, FOLDS))
    shuffled = data.sample(fraction=1.0, shuffle=True, seed=7)
    assert_frame_equal(result, run_backtest(LastWeekMean(), shuffled, FOLDS))


# --- What the method is allowed to see ---


def test_history_arrives_sorted_by_product_and_day() -> None:
    # So a method that takes "the last 7 rows" gets the last 7 days.
    spy = Spy()
    run_backtest(spy, two_products().sample(fraction=1.0, shuffle=True, seed=7), FOLDS)
    for history, _ in spy.seen:
        assert_frame_equal(history, history.sort("series_id", "date"))


def test_history_stops_before_the_cutoff_and_keeps_every_column() -> None:
    spy = Spy()
    data = two_products()
    run_backtest(spy, data, FOLDS)
    assert len(spy.seen) == 2
    for fold, (history, _) in zip(FOLDS, spy.seen, strict=True):
        assert history["date"].max() == fold.cutoff - timedelta(days=1)
        assert history["date"].min() == FIRST_DAY
        assert history.columns == data.columns


def test_future_covers_each_product_for_exactly_the_test_days() -> None:
    spy = Spy()
    run_backtest(spy, two_products(), FOLDS)
    for fold, (_, future) in zip(FOLDS, spy.seen, strict=True):
        days = [fold.cutoff + timedelta(days=n) for n in range(3)]
        assert sorted(future.rows()) == [(name, day) for name in ("boot", "sandal") for day in days]


def test_future_holds_only_the_columns_declared_as_known_ahead() -> None:
    spy = Spy()
    # The price was set in advance. How many people walked in was not, so nobody declares it.
    run_backtest(spy, two_products(), FOLDS, known_ahead=["price"])
    for _, future in spy.seen:
        assert future.columns == ["series_id", "date", "price"]

    spy = Spy()
    run_backtest(spy, two_products(), FOLDS)
    for _, future in spy.seen:
        assert future.columns == ["series_id", "date"]


def test_no_peeking_changing_the_future_does_not_change_the_forecast() -> None:
    data = two_products()
    first_fold = FOLDS[0]
    before = run_backtest(LastWeekMean(), data, [first_fold])

    # Change every sale on or after the cut-off, and the visitors too, since the method may
    # read that column in its history. A forecast that moves must have seen the future.
    is_future = pl.col("date") >= first_fold.cutoff
    changed = data.with_columns(
        y=pl.when(is_future).then(pl.col("y") * 1000 + 7).otherwise(pl.col("y")),
        visitors=pl.when(is_future).then(0).otherwise(pl.col("visitors")),
    )
    after = run_backtest(LastWeekMean(), changed, [first_fold])

    assert before["y_hat"].to_list() == after["y_hat"].to_list()
    # The change did reach the harness: the truth it compares with is different.
    assert (before["y"] != after["y"]).all()


def test_no_peeking_changing_the_past_does_change_the_forecast() -> None:
    # The other half of the test above. Without it, a method that ignores all data would pass.
    data = two_products()
    changed = data.with_columns(
        y=pl.when(pl.col("date") < FOLDS[0].cutoff).then(pl.col("y") + 5).otherwise(pl.col("y"))
    )
    before = run_backtest(LastWeekMean(), data, [FOLDS[0]])
    after = run_backtest(LastWeekMean(), changed, [FOLDS[0]])
    assert after["y_hat"].to_list() == [value + 5 for value in before["y_hat"]]


def test_a_cheat_that_reads_the_answers_from_future_fails() -> None:
    class Cheat(LastWeekMean):
        def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
            return future.select("series_id", "date", pl.col("y").alias("y_hat"))

    with pytest.raises(pl.exceptions.ColumnNotFoundError, match="y"):
        run_backtest(Cheat(), two_products(), FOLDS)


def test_a_cheat_that_looks_for_the_answers_in_history_fails() -> None:
    class Cheat(LastWeekMean):
        def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
            answers = history.select("series_id", "date", pl.col("y").alias("y_hat"))
            return future.join(answers, on=["series_id", "date"], how="left")

    # None of the test days are in history, so every forecast comes back empty.
    with pytest.raises(ValueError, match="empty"):
        run_backtest(Cheat(), two_products(), FOLDS)


def test_a_method_that_remembers_never_meets_a_later_date_first() -> None:
    # The same method object is used for every fold. If the newest fold ran first, a method
    # that kept its old inputs would know the future when the older folds came.
    spy = Spy()
    result = run_backtest(spy, two_products(), list(reversed(FOLDS)))
    last_days = [history["date"].max() for history, _ in spy.seen]
    assert last_days == [date(2026, 1, 14), date(2026, 1, 17)]
    assert_frame_equal(result, run_backtest(Spy(), two_products(), FOLDS))


# --- Which products take part ---


def test_a_product_that_starts_later_joins_from_the_first_fold_it_has_history_for() -> None:
    # Clogs first appear on Jan 16: after fold 0's cut-off (Jan 15), before fold 1's (Jan 18).
    data = pl.concat([two_products(), series("clog", date(2026, 1, 16), 5.0)])
    result = run_backtest(LastWeekMean(), data, FOLDS)
    in_fold = {fold: set(rows["series_id"]) for (fold,), rows in result.group_by("fold")}
    assert in_fold == {0: {"boot", "sandal"}, 1: {"boot", "sandal", "clog"}}


def test_a_product_with_its_first_day_on_the_cutoff_is_left_out() -> None:
    data = pl.concat([two_products(), series("clog", FOLDS[0].cutoff, 5.0)])
    result = run_backtest(LastWeekMean(), data, [FOLDS[0]])
    assert set(result["series_id"]) == {"boot", "sandal"}


# --- A history that did not know everything yet ---


def not_all_in(data: pl.DataFrame) -> dict[date, pl.DataFrame]:
    """The history of each fold, where the last day's sales have not been entered yet."""
    return {
        fold.cutoff: data.filter(pl.col("date") < fold.cutoff).with_columns(
            y=pl.when(pl.col("date") < fold.train_end).then("y").otherwise(0.0)
        )
        for fold in FOLDS
    }


def test_a_method_sees_the_histories_it_is_given_and_is_scored_against_the_data() -> None:
    data = two_products()
    given = not_all_in(data)
    spy = Spy()
    results = run_backtest(spy, data, FOLDS, histories=given)
    for fold, (history, _) in zip(FOLDS, spy.seen, strict=True):
        assert_frame_equal(history, given[fold.cutoff].sort("series_id", "date"))
        assert history.filter(date=fold.train_end)["y"].to_list() == [0.0, 0.0]
    truth = run_backtest(LastWeekMean(), data, FOLDS)
    assert_frame_equal(results.drop("y_hat"), truth.drop("y_hat"))
    assert (results["y_hat"] < truth["y_hat"]).all()


def test_histories_that_know_everything_change_nothing() -> None:
    data = two_products()
    complete = {fold.cutoff: data.filter(pl.col("date") < fold.cutoff) for fold in FOLDS}
    with_them = run_backtest(LastWeekMean(), data, FOLDS, histories=complete)
    assert with_them.equals(run_backtest(LastWeekMean(), data, FOLDS))


def test_a_fold_without_its_history_is_refused() -> None:
    given = not_all_in(two_products())
    del given[FOLDS[1].cutoff]
    with pytest.raises(ValueError, match="fold 1.*no history"):
        run_backtest(LastWeekMean(), two_products(), FOLDS, histories=given)


@pytest.mark.parametrize("days", [1, -1], ids=["a day too many", "a day too few"])
def test_a_history_that_stops_on_another_day_is_refused(days: int) -> None:
    data = two_products()
    given = {
        fold.cutoff: data.filter(pl.col("date") < fold.cutoff + timedelta(days=days))
        for fold in FOLDS
    }
    with pytest.raises(ValueError, match="fold 0.*same products and days"):
        run_backtest(LastWeekMean(), data, FOLDS, histories=given)


def test_a_history_with_other_columns_is_refused() -> None:
    data = two_products()
    given = {day: table.drop("price") for day, table in not_all_in(data).items()}
    with pytest.raises(ValueError, match="fold 0.*same columns"):
        run_backtest(LastWeekMean(), data, FOLDS, histories=given)


# --- Requests that make no sense ---


def test_sales_cannot_be_declared_as_known_ahead() -> None:
    with pytest.raises(ValueError, match="'y'"):
        run_backtest(LastWeekMean(), two_products(), FOLDS, known_ahead=["price", "y"])


def test_an_unknown_known_ahead_column_is_refused() -> None:
    with pytest.raises(ValueError, match="'weather'"):
        run_backtest(LastWeekMean(), two_products(), FOLDS, known_ahead=["weather"])


def test_a_bad_sales_table_is_refused() -> None:
    data = two_products()
    with pytest.raises(ValueError, match="more than one row"):
        run_backtest(LastWeekMean(), pl.concat([data, data.head(1)]), FOLDS)


def test_no_folds_is_refused() -> None:
    with pytest.raises(ValueError, match="at least one fold"):
        run_backtest(LastWeekMean(), two_products(), [])


def test_a_fold_that_runs_past_the_data_is_refused() -> None:
    # Otherwise this fold would quietly be scored on two days instead of three.
    late = Fold(index=0, cutoff=date(2026, 1, 19), horizon=3)
    with pytest.raises(ValueError, match="fold 0.*2026-01-21.*2026-01-20"):
        run_backtest(LastWeekMean(), two_products(), [late])


def test_a_fold_with_nothing_to_forecast_is_refused() -> None:
    # The cut-off is the first day of data, so there is no history at all.
    early = Fold(index=0, cutoff=FIRST_DAY, horizon=3)
    with pytest.raises(ValueError, match="fold 0.*nothing to forecast"):
        run_backtest(LastWeekMean(), two_products(), [early])


# --- Answers that cannot be scored ---


def set_first_y_hat(value: float | None) -> Callable[[pl.DataFrame], pl.DataFrame]:
    return lambda answer: answer.with_columns(
        y_hat=pl.when(pl.int_range(pl.len()) == 0).then(value).otherwise(pl.col("y_hat"))
    )


@pytest.mark.parametrize(
    ("spoil", "complaint"),
    [
        (lambda a: a.slice(1), "1 .*missing"),
        (lambda a: pl.concat([a, a.head(1)]), "more than one row"),
        (
            lambda a: pl.concat([a, a.head(1).with_columns(series_id=pl.lit("slipper"))]),
            "1 .*not asked for.*slipper",
        ),
        (
            lambda a: pl.concat([a, a.head(1).with_columns(date=pl.lit(date(2026, 6, 1)))]),
            "1 .*not asked for.*2026-06-01",
        ),
        (set_first_y_hat(None), "'y_hat' has 1 empty"),
        (set_first_y_hat(float("nan")), "'y_hat' has 1 .*not finite"),
        (set_first_y_hat(float("inf")), "'y_hat' has 1 .*not finite"),
        (set_first_y_hat(float("-inf")), "'y_hat' has 1 .*not finite"),
        (lambda a: a.drop("y_hat"), "no column named 'y_hat'"),
        (lambda a: a.with_columns(pl.col("y_hat").cast(pl.Int64)), "'y_hat' should be Float64"),
        (
            lambda a: a.with_columns(y_hat_q10=pl.lit(float("nan"))),
            "'y_hat_q10' has 6 .*not finite",
        ),
        (lambda a: a.with_columns(q10=pl.lit(1.0)), "did not expect.*'q10'"),
    ],
    ids=[
        "missing row",
        "duplicate row",
        "extra product",
        "extra day",
        "null",
        "nan",
        "inf",
        "minus inf",
        "no y_hat",
        "whole numbers",
        "nan in a range column",
        "unknown column",
    ],
)
def test_a_bad_answer_is_refused_by_name(
    spoil: Callable[[pl.DataFrame], pl.DataFrame], complaint: str
) -> None:
    with pytest.raises(ValueError, match=f"tampered.*fold 0.*{complaint}"):
        run_backtest(Tampered(spoil=spoil), two_products(), FOLDS)


def test_range_columns_are_passed_through() -> None:
    def add_range(answer: pl.DataFrame) -> pl.DataFrame:
        return answer.with_columns(
            y_hat_q10=pl.col("y_hat") - 2, y_hat_q90=pl.col("y_hat") + 3
        ).reverse()

    result = run_backtest(Tampered(spoil=add_range), two_products(), FOLDS)
    assert result.columns == [
        "fold", "cutoff", "series_id", "date", "y", "y_hat", "y_hat_q10", "y_hat_q90",
    ]  # fmt: skip
    assert (result["y_hat"] - result["y_hat_q10"] == 2).all()
    assert (result["y_hat_q90"] - result["y_hat"] == 3).all()
