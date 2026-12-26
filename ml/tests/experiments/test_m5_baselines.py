"""The command that runs the baselines on the Walmart data."""

import math
from collections.abc import Callable
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.experiments.m5_baselines import choose_baselines, main, run_baselines, wrmsse_setup
from jambo_ml.leaderboard import read_leaderboard
from jambo_ml.metrics.wrmsse import M5_LEVELS
from jambo_ml.models.baselines import ALL_BASELINES


def test_one_store_and_department_is_scored_on_two_levels() -> None:
    levels, notes = wrmsse_setup("CA_1", "FOODS_3")
    assert levels == ((), ("item_id",))
    assert notes == "wrmsse over 2 levels (total, product); not comparable with published M5 scores"


def test_the_whole_dataset_is_scored_on_all_the_levels_of_the_competition() -> None:
    levels, _ = wrmsse_setup(None, None)
    assert levels == M5_LEVELS


@pytest.mark.parametrize(("store", "dept"), [("CA_1", None), (None, "FOODS_3")])
def test_any_other_mix_is_refused(store: str | None, dept: str | None) -> None:
    with pytest.raises(ValueError, match="not supported yet"):
        wrmsse_setup(store, dept)


def test_choosing_some_of_the_baselines() -> None:
    assert choose_baselines(None) == ALL_BASELINES
    # In the usual order, however they were typed.
    assert [m.name for m in choose_baselines("tsb, zero")] == ["zero", "tsb"]
    with pytest.raises(ValueError, match="nave.*Valid: zero, naive"):
        choose_baselines("naive,nave")


def test_a_wrong_choice_stops_the_command_with_a_message(
    capsys: pytest.CaptureFixture[str],
) -> None:
    with pytest.raises(SystemExit):
        main(["--store", "CA_1"])
    assert "not supported yet" in capsys.readouterr().err


def test_a_run_from_uncommitted_code_prints_a_warning(
    monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    where = "jambo_ml.experiments.m5_baselines"
    monkeypatch.setattr(f"{where}.run_baselines", lambda *arguments, **options: None)
    monkeypatch.setattr(f"{where}.current_commit", lambda: "abc1234-dirty")
    main(["--store", "CA_1", "--dept", "FOODS_3"])
    assert "WARNING" in capsys.readouterr().out

    monkeypatch.setattr(f"{where}.current_commit", lambda: "abc1234")
    main(["--store", "CA_1", "--dept", "FOODS_3"])
    assert "WARNING" not in capsys.readouterr().out


@pytest.mark.needs_data
def test_two_baselines_on_the_real_data(
    data_path: Callable[[str], Path], tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    data_path("m5/raw/sales_train_evaluation.csv")
    run_baselines(
        "CA_1",
        "FOODS_3",
        choose_baselines("zero,seasonal_naive_7"),
        results_dir=tmp_path / "results",
        predictions_dir=tmp_path / "predictions",
    )
    board = read_leaderboard(tmp_path / "results" / "leaderboard.csv")
    assert board["model"].to_list() == ["zero", "seasonal_naive_7"]
    assert board["data_version"][0].endswith("CA_1/FOODS_3; d_1-d_1941")
    for name in ("mase", "rmsse", "wrmsse", "bias"):
        assert all(math.isfinite(value) for value in board[name])
    # Forecasting nothing is 100% too low.
    assert board["bias"][0] == -1
    assert set(board["cutoffs"]) == {"2016-01-04;2016-02-01;2016-02-29;2016-03-28;2016-04-25"}

    # 28 days for every product on sale before the cut-off, in each of the five folds.
    saved = pl.read_parquet(tmp_path / "predictions" / "seasonal_naive_7.parquet")
    products = saved.group_by("fold").agg(pl.col("series_id").n_unique()).sort("fold")
    assert products["series_id"].to_list() == [821, 822, 823, 823, 823]
    assert saved.height == 28 * (821 + 822 + 3 * 823)

    printed = capsys.readouterr().out
    assert "seasonal_naive_7" in printed
