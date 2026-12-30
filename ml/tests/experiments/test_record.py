"""One run leaves one complete line in the leaderboard, and a failed run leaves none."""

import json
import time
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import polars as pl
import pytest
from polars.testing import assert_frame_equal

from jambo_ml.backtest.folds import Fold, make_folds
from jambo_ml.backtest.run import run_backtest
from jambo_ml.experiments.record import run_and_record
from jambo_ml.leaderboard import current_commit, read_leaderboard
from jambo_ml.metrics.evaluate import evaluate
from jambo_ml.models.baselines import MovingAverage28, Naive

# Forty days for each product, and two folds of 7 days: Jan 27 to Feb 2 and Feb 3 to Feb 9.
FIRST_DAY = date(2026, 1, 1)
LAST_DAY = date(2026, 2, 9)
FOLDS = make_folds(LAST_DAY, horizon=7, n_folds=2)
LEVELS = [(), ("item_id",)]


def made_up_sales() -> pl.DataFrame:
    days = pl.date_range(FIRST_DAY, LAST_DAY, eager=True)
    return pl.concat(
        pl.DataFrame(
            {
                "series_id": [name] * 40,
                "date": days,
                "y": [float(start + n % cycle) for n in range(40)],
                "item_id": [name] * 40,
                "sell_price": [price] * 40,
            }
        )
        # Different patterns and prices, so that no two of the scores come out the same.
        for name, start, cycle, price in (
            ("boot", 1, 5, 90.0),
            ("sandal", 4, 3, 30.0),
            ("clog", 2, 8, 50.0),
        )
    )


class Broken(Naive):
    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        raise RuntimeError("this method is broken")


def test_the_row_holds_everything_about_the_run(tmp_path: Path) -> None:
    data = made_up_sales()
    before = datetime.now(UTC).replace(microsecond=0)
    scores = run_and_record(
        MovingAverage28(),
        data,
        FOLDS,
        dataset="made up",
        data_version="v1",
        wrmsse_levels=LEVELS,
        seed=3,
        notes="a test, with a comma",
        results_dir=tmp_path,
    )
    expected = evaluate(run_backtest(MovingAverage28(), data, FOLDS), data, LEVELS)
    # approx, because WRMSSE adds up in an order that varies, which can change the 16th digit.
    assert scores.overall == pytest.approx(expected.overall)
    assert_frame_equal(scores.per_fold, expected.per_fold)

    board = read_leaderboard(tmp_path / "leaderboard.csv")
    assert board.height == 1
    row = board.row(0, named=True)
    ran_at = datetime.strptime(row["run_at_utc"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)
    assert before <= ran_at <= before + timedelta(minutes=1)
    assert row["git_commit"] == current_commit()
    assert (row["dataset"], row["data_version"]) == ("made up", "v1")
    assert row["model"] == "moving_average_28"
    assert json.loads(row["settings_json"]) == MovingAverage28().settings
    assert row["seed"] == "3"
    assert (row["horizon"], row["n_folds"], row["n_series"]) == (7, 2, 3)
    assert row["cutoffs"] == "2026-01-27;2026-02-03"
    for name in ("mase", "rmsse", "wrmsse", "bias"):
        assert row[name] == pytest.approx(expected.overall[name])
    # These methods give one number and no range, so there is nothing to score here.
    for name in ("pinball_q10", "pinball_q50", "pinball_q90", "coverage_q10_q90"):
        assert row[name] is None
    assert row["notes"] == "a test, with a comma"


def test_wrmsse_stays_empty_without_levels(tmp_path: Path) -> None:
    scores = run_and_record(
        Naive(), made_up_sales(), FOLDS, dataset="d", data_version="v", results_dir=tmp_path
    )
    assert scores.overall["wrmsse"] is None
    row = read_leaderboard(tmp_path / "leaderboard.csv").row(0, named=True)
    assert row["wrmsse"] is None
    assert row["rmsse"] is not None


def test_a_product_that_joins_in_a_later_fold_is_counted(tmp_path: Path) -> None:
    # Clogs start on Jan 28: after the first cut-off (Jan 27), before the second (Feb 3).
    data = made_up_sales().filter(
        (pl.col("series_id") != "clog") | (pl.col("date") >= date(2026, 1, 28))
    )
    run_and_record(Naive(), data, FOLDS, dataset="d", data_version="v", results_dir=tmp_path)
    assert read_leaderboard(tmp_path / "leaderboard.csv")["n_series"].to_list() == [3]


def test_only_the_forecasting_is_timed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    def slow_evaluate(*arguments: object) -> object:
        time.sleep(0.5)
        return evaluate(*arguments)

    monkeypatch.setattr("jambo_ml.experiments.record.evaluate", slow_evaluate)
    run_and_record(
        Naive(), made_up_sales(), FOLDS, dataset="d", data_version="v", results_dir=tmp_path
    )
    runtime = read_leaderboard(tmp_path / "leaderboard.csv")["runtime_seconds"][0]
    assert 0 < runtime < 0.5


def test_predictions_are_saved_and_read_back(tmp_path: Path) -> None:
    data = made_up_sales()
    folder = tmp_path / "predictions" / "a_new_folder"
    run_and_record(
        Naive(),
        data,
        FOLDS,
        dataset="d",
        data_version="v",
        results_dir=tmp_path / "results",
        predictions_dir=folder,
    )
    assert_frame_equal(
        pl.read_parquet(folder / "naive.parquet"), run_backtest(Naive(), data, FOLDS)
    )


def test_known_ahead_columns_reach_the_method(tmp_path: Path) -> None:
    seen = []

    class Spy(Naive):
        def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
            seen.append(future.columns)
            return super().forecast(history, future)

    run_and_record(
        Spy(),
        made_up_sales(),
        FOLDS,
        dataset="d",
        data_version="v",
        known_ahead=["sell_price"],
        results_dir=tmp_path,
    )
    assert seen == [["series_id", "date", "sell_price"]] * 2


def test_a_method_that_fails_writes_nothing(tmp_path: Path) -> None:
    with pytest.raises(RuntimeError, match="this method is broken"):
        run_and_record(
            Broken(),
            made_up_sales(),
            FOLDS,
            dataset="d",
            data_version="v",
            results_dir=tmp_path / "results",
            predictions_dir=tmp_path / "predictions",
        )
    assert list(tmp_path.rglob("*.csv")) == []
    assert list(tmp_path.rglob("*.parquet")) == []


def test_two_runs_give_two_rows(tmp_path: Path) -> None:
    for method in (Naive(), MovingAverage28()):
        run_and_record(
            method, made_up_sales(), FOLDS, dataset="d", data_version="v", results_dir=tmp_path
        )
    board = read_leaderboard(tmp_path / "leaderboard.csv")
    assert board["model"].to_list() == ["naive", "moving_average_28"]


def test_folds_of_different_lengths_are_refused(tmp_path: Path) -> None:
    # The leaderboard has one cell for the number of days, so it could not say what was run.
    folds = [FOLDS[0], Fold(index=1, cutoff=date(2026, 2, 3), horizon=3)]
    with pytest.raises(ValueError, match="same number of days"):
        run_and_record(
            Naive(), made_up_sales(), folds, dataset="d", data_version="v", results_dir=tmp_path
        )
    assert list(tmp_path.iterdir()) == []
