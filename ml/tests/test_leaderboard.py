"""The leaderboard only ever grows, and what goes in comes back out unchanged.

Every test writes to a temporary folder, never to ml/results/.
"""

import json
import re
from dataclasses import asdict, fields, replace
from datetime import date
from pathlib import Path

import polars as pl
import pytest

from jambo_ml import leaderboard
from jambo_ml.backtest.folds import make_folds
from jambo_ml.leaderboard import (
    LEADERBOARD_COLUMNS,
    LeaderboardRow,
    append_row,
    current_commit,
    cutoffs_to_text,
    read_leaderboard,
    settings_to_json,
)

HEADER = (
    "run_at_utc,git_commit,dataset,data_version,model,settings_json,seed,horizon,n_folds,"
    "cutoffs,n_series,mase,rmsse,wrmsse,bias,pinball_q10,pinball_q50,pinball_q90,"
    "coverage_q10_q90,runtime_seconds,notes"
)

ROW = LeaderboardRow(
    run_at_utc="2026-12-27T09:30:00Z",
    git_commit="1234567",
    dataset="synthetic",
    data_version="v1",
    model="last-week-mean",
    settings_json='{"days": 7}',
    seed=None,
    horizon=28,
    n_folds=2,
    cutoffs="2026-10-01;2026-10-29",
    n_series=3,
    mase=0.875,
    rmsse=0.1 + 0.2,  # 0.30000000000000004: every digit has to survive
    wrmsse=None,
    bias=-0.25,
    pinball_q10=None,
    pinball_q50=None,
    pinball_q90=None,
    coverage_q10_q90=None,
    runtime_seconds=1.5,
    notes="a first try",
)


@pytest.fixture
def path(tmp_path: Path) -> Path:
    return tmp_path / "leaderboard.csv"


def test_the_columns_are_the_agreed_ones_and_the_row_matches_them() -> None:
    assert ",".join(LEADERBOARD_COLUMNS) == HEADER
    assert tuple(field.name for field in fields(LeaderboardRow)) == LEADERBOARD_COLUMNS


def test_a_missing_file_is_created_with_the_header(path: Path) -> None:
    append_row(ROW, path)
    header, line = path.read_text().splitlines()
    assert header == HEADER
    assert line.startswith("2026-12-27T09:30:00Z,1234567,synthetic,v1,last-week-mean,")


def test_a_second_row_leaves_the_earlier_bytes_alone(path: Path) -> None:
    append_row(ROW, path)
    before = path.read_bytes()
    append_row(replace(ROW, model="worse-model", mase=9.0), path)
    after = path.read_bytes()

    assert after.startswith(before)
    assert after.count(b"\n") == 3  # the header and two rows
    assert read_leaderboard(path)["model"].to_list() == ["last-week-mean", "worse-model"]


def test_a_file_without_a_final_line_break_still_gets_a_new_line(path: Path) -> None:
    # Some editors remove the last line break. The next row must not join the one before it.
    append_row(ROW, path)
    path.write_bytes(path.read_bytes().rstrip(b"\n"))
    before = path.read_bytes()
    append_row(replace(ROW, model="second"), path)
    assert path.read_bytes().startswith(before)
    assert read_leaderboard(path)["model"].to_list() == ["last-week-mean", "second"]


@pytest.mark.parametrize(
    "content",
    ["model,mase\nold,1.0\n", HEADER.replace("mase,rmsse", "rmsse,mase") + "\n", ""],
    ids=["other columns", "other order", "empty file"],
)
def test_a_wrong_header_is_refused_and_nothing_changes(path: Path, content: str) -> None:
    path.write_text(content)
    with pytest.raises(ValueError, match="header"):
        append_row(ROW, path)
    assert path.read_text() == content
    with pytest.raises(ValueError, match="header"):
        read_leaderboard(path)


def test_none_is_an_empty_cell_and_reads_back_as_null(path: Path) -> None:
    append_row(ROW, path)
    line = path.read_text().splitlines()[1]
    # wrmsse is empty, then the bias, then the three pinball scores and the coverage.
    assert ",,-0.25,,,,,1.5,a first try" in line
    [row] = read_leaderboard(path).rows(named=True)
    assert row["seed"] is None
    assert row["wrmsse"] is None
    assert row["coverage_q10_q90"] is None


def test_a_row_reads_back_exactly_as_it_was(path: Path) -> None:
    row = replace(ROW, seed=7)
    append_row(row, path)
    table = read_leaderboard(path)
    # A seed is a name and not an amount, so it comes back as text.
    assert table.rows(named=True) == [asdict(row) | {"seed": "7"}]
    # A commit made only of digits must not turn into a number.
    assert table.schema["git_commit"] == pl.String
    assert table.schema["seed"] == pl.String
    assert table.schema["mase"] == pl.Float64


def test_a_seed_of_any_size_can_be_read_back(path: Path) -> None:
    # One line with a seed of 128 bits used to make the whole file unreadable for good.
    append_row(replace(ROW, seed=2**128 - 1), path)
    append_row(replace(ROW, seed=7), path)
    append_row(ROW, path)
    assert read_leaderboard(path)["seed"].to_list() == [str(2**128 - 1), "7", None]


def test_the_leaderboard_in_git_still_loads() -> None:
    board = read_leaderboard()
    m5 = board.filter(pl.col("dataset") == "m5")
    assert m5.height >= 10
    # Those methods use no chance, so they have no seed.
    assert m5["seed"].null_count() == m5.height


def test_commas_quotes_and_line_breaks_survive(path: Path) -> None:
    settings = {"note": 'a "quoted", comma', "size": '9.5"', "days": [7, 28], "name": "café"}
    notes = 'lost, but "only just"\nsecond line'
    append_row(replace(ROW, settings_json=settings_to_json(settings), notes=notes), path)
    append_row(ROW, path)
    first, second = read_leaderboard(path).rows(named=True)
    assert json.loads(first["settings_json"]) == settings
    assert first["notes"] == notes
    assert second["notes"] == ROW.notes


def test_the_same_settings_always_give_the_same_text() -> None:
    one = settings_to_json({"days": 7, "alpha": 0.1, "inner": {"b": 1, "a": 2}})
    two = settings_to_json({"inner": {"a": 2, "b": 1}, "alpha": 0.1, "days": 7})
    assert one == two == '{"alpha": 0.1, "days": 7, "inner": {"a": 2, "b": 1}}'


def test_settings_that_cannot_be_written_down_are_refused() -> None:
    # Better than saving something like "<object at 0x10f3>", which nobody could repeat.
    with pytest.raises(TypeError):
        settings_to_json({"model": object()})
    with pytest.raises(ValueError):
        settings_to_json({"alpha": float("nan")})


def test_cutoffs_are_joined_with_semicolons() -> None:
    folds = make_folds(date(2026, 3, 31), horizon=7, n_folds=2)
    assert cutoffs_to_text(folds) == "2026-03-18;2026-03-25"


# --- Which version of the code made the result ---


def test_current_commit_reads_the_real_repo() -> None:
    assert re.fullmatch(r"[0-9a-f]{7,40}(-dirty)?", current_commit())


@pytest.mark.parametrize(
    ("status", "expected"),
    [("", "abc1234"), (" M ml/README.md\n", "abc1234-dirty"), ("?? ml/new.py\n", "abc1234-dirty")],
    ids=["clean", "changed file", "new file"],
)
def test_uncommitted_changes_are_marked(
    monkeypatch: pytest.MonkeyPatch, status: str, expected: str
) -> None:
    # Git's answers are faked here, so the test does not depend on the state of the repo.
    def fake_git(*arguments: str) -> str:
        if arguments[0] == "rev-parse":
            return "abc1234\n"
        # Everything in ml/ except ml/results/, which holds what runs write.
        assert arguments == ("status", "--porcelain", "--", "ml", ":(exclude)ml/results")
        return status

    monkeypatch.setattr(leaderboard, "_git", fake_git)
    assert current_commit() == expected


def test_without_git_the_commit_is_unknown(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    # An empty folder as the only place to look for programs, so git is not found.
    monkeypatch.setenv("PATH", str(tmp_path))
    assert current_commit() == "unknown"


def test_outside_a_repo_the_commit_is_unknown(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    monkeypatch.setattr(leaderboard, "ML_ROOT", tmp_path / "ml", raising=False)
    monkeypatch.setenv("GIT_CEILING_DIRECTORIES", str(tmp_path.parent))
    assert current_commit() == "unknown"
