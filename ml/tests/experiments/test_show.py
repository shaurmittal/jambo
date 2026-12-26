"""The leaderboard is shown with the right runs, in the right order."""

from pathlib import Path

import polars as pl
import pytest

from jambo_ml.experiments.show import main, render, select_runs
from jambo_ml.leaderboard import LeaderboardRow, append_row, read_leaderboard


def run(model: str, run_at: str = "2026-12-27T09:00:00Z", **changes: object) -> LeaderboardRow:
    """One leaderboard row. A test names only the cells it is about."""
    cells: dict[str, object] = {
        "run_at_utc": run_at,
        "git_commit": "abc1234",
        "dataset": "m5",
        "data_version": "v1",
        "model": model,
        "settings_json": "{}",
        "seed": None,
        "horizon": 28,
        "n_folds": 1,
        "cutoffs": "2016-04-25",
        "n_series": 10,
        "mase": 1.0,
        "rmsse": 1.0,
        "wrmsse": 1.0,
        "bias": 0.0,
        "pinball_q10": None,
        "pinball_q50": None,
        "pinball_q90": None,
        "coverage_q10_q90": None,
        "runtime_seconds": 2.0,
        "notes": "",
    }
    return LeaderboardRow(**(cells | changes))


@pytest.fixture
def board(tmp_path: Path, request: pytest.FixtureRequest) -> pl.DataFrame:
    """The rows given by the test, written to a leaderboard and read back."""
    for row in request.param:
        append_row(row, tmp_path / "leaderboard.csv")
    return read_leaderboard(tmp_path / "leaderboard.csv")


def with_rows(*rows: LeaderboardRow) -> pytest.MarkDecorator:
    return pytest.mark.parametrize("board", [rows], indirect=True, ids=["board"])


@with_rows(run("naive", wrmsse=1.4), run("ses", wrmsse=0.7), run("tsb", wrmsse=0.9))
def test_the_best_wrmsse_comes_first(board: pl.DataFrame) -> None:
    assert select_runs(board)["model"].to_list() == ["ses", "tsb", "naive"]


@with_rows(
    run("a", wrmsse=None, rmsse=0.8),
    run("b", wrmsse=None, rmsse=0.5),
    run("c", wrmsse=1.4, rmsse=0.9),
    run("d", wrmsse=None, rmsse=None),
)
def test_runs_without_wrmsse_follow_and_are_sorted_by_rmsse(board: pl.DataFrame) -> None:
    # The two scores are not on the same scale, so they are never compared with each other.
    assert select_runs(board)["model"].to_list() == ["c", "b", "a", "d"]


@with_rows(
    run("ses", "2026-12-27T10:00:00Z", wrmsse=0.9),
    run("ses", "2026-12-27T09:00:00Z", wrmsse=0.1),
    run("ses", "2026-12-27T09:00:00Z", wrmsse=0.5, settings_json='{"alpha": 0.2}'),
)
def test_only_the_newest_run_of_a_model_and_its_settings_is_kept(board: pl.DataFrame) -> None:
    # The newest, even though the older one scored better. Other settings are another method.
    assert select_runs(board)["wrmsse"].to_list() == [0.5, 0.9]
    assert select_runs(board, all_runs=True)["wrmsse"].to_list() == [0.1, 0.5, 0.9]


@with_rows(run("ses", wrmsse=0.9), run("ses", wrmsse=0.8))
def test_of_two_runs_in_the_same_second_the_later_line_is_newer(board: pl.DataFrame) -> None:
    assert select_runs(board)["wrmsse"].to_list() == [0.8]


@with_rows(
    run("ses", data_version="v1", wrmsse=0.9),
    run("ses", data_version="v2", wrmsse=0.8),
    run("ses", data_version="v2", dataset="shoes", wrmsse=0.7),
)
def test_filters_and_runs_on_other_data_are_kept_apart(board: pl.DataFrame) -> None:
    # The same model on other data is another experiment, so it does not replace the first.
    assert select_runs(board).height == 3
    assert select_runs(board, dataset="shoes")["wrmsse"].to_list() == [0.7]
    assert select_runs(board, data_version="v2")["wrmsse"].to_list() == [0.8, 0.7]
    assert select_runs(board, dataset="m5", data_version="v2")["wrmsse"].to_list() == [0.8]
    assert select_runs(board, dataset="nothing").is_empty()


@with_rows(
    run("naive", wrmsse=1.41421, data_version="v1"),
    run("ses", wrmsse=0.5, data_version="v2"),
    run("tsb", wrmsse=None, mase=0.12345, bias=-0.25, runtime_seconds=3.21, data_version="v1"),
)
def test_the_printed_table(board: pl.DataFrame) -> None:
    text = render(select_runs(board))
    lines = text.splitlines()
    # Scores on different data cannot be compared, so each gets a table of its own.
    assert [line for line in lines if line.startswith("m5")] == [
        "m5 | v1 | 28 days from 2016-04-25",
        "m5 | v2 | 28 days from 2016-04-25",
    ]
    assert lines[1].split() == [
        "model", "wrmsse", "rmsse", "mase", "bias", "runtime", "commit", "date",
    ]  # fmt: skip
    assert "naive 1.414 1.000 1.000 +0.000 2.0s abc1234 2026-12-27".split() in [
        line.split() for line in lines
    ]
    assert "tsb - 1.000 0.123 -0.250 3.2s abc1234 2026-12-27".split() in [
        line.split() for line in lines
    ]


def test_the_command(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    main(["--results-dir", str(tmp_path)])
    assert "no runs yet" in capsys.readouterr().out

    append_row(run("naive"), tmp_path / "leaderboard.csv")
    main(["--results-dir", str(tmp_path)])
    assert "naive" in capsys.readouterr().out

    main(["--results-dir", str(tmp_path), "--dataset", "shoes"])
    assert "No run matches" in capsys.readouterr().out
