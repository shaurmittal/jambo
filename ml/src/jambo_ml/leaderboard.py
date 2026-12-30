"""The record of every experiment, in ml/results/leaderboard.csv.

Every run gets a line, including the ones that lose. Keeping only the winners would hide how
many things were tried, and the same dead ends would be walked twice. Lines are only ever
added, never changed or removed, and each holds what is needed to run the experiment again.

The file is a CSV: plain text, one row per line, commas between the cells. It opens in any
spreadsheet program, and git shows exactly which lines were added.
"""

import csv
import io
import json
import subprocess
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import astuple, dataclass, fields
from pathlib import Path
from typing import Final

import polars as pl

from jambo_ml.backtest.folds import Fold
from jambo_ml.paths import ML_ROOT, RESULTS_DIR


@dataclass(frozen=True)
class LeaderboardRow:
    """One experiment. A score that does not apply is None, and becomes an empty cell."""

    run_at_utc: str  # when it ran, for example 2026-12-27T09:30:00Z
    git_commit: str  # the version of the code, from current_commit()
    dataset: str
    data_version: str
    model: str
    settings_json: str  # from settings_to_json()
    # The starting point for the method's own random choices. None if it makes none. It is never
    # the seed that generated stores were made from: that one may not be written down at all.
    seed: int | None
    horizon: int  # how many days each fold forecasts
    n_folds: int
    cutoffs: str  # from cutoffs_to_text()
    n_series: int
    mase: float | None
    rmsse: float | None
    wrmsse: float | None
    bias: float | None
    pinball_q10: float | None
    pinball_q50: float | None
    pinball_q90: float | None
    coverage_q10_q90: float | None
    runtime_seconds: float
    notes: str


# The header of the file: the names above, in the same order.
LEADERBOARD_COLUMNS: Final[tuple[str, ...]] = tuple(field.name for field in fields(LeaderboardRow))

# How to read each column back. Everything not listed here is text. The seed is text too: nobody
# adds seeds up, and one of 128 bits does not fit in a number column. A single line like that
# would make the whole file unreadable.
_NUMBER_TYPES: Final = {
    **dict.fromkeys(["horizon", "n_folds", "n_series"], pl.Int64),
    **dict.fromkeys(["mase", "rmsse", "wrmsse", "bias"], pl.Float64),
    **dict.fromkeys(["pinball_q10", "pinball_q50", "pinball_q90"], pl.Float64),
    **dict.fromkeys(["coverage_q10_q90", "runtime_seconds"], pl.Float64),
}


def settings_to_json(settings: Mapping[str, object]) -> str:
    """Write a method's settings as text (JSON), so they can be saved in one cell.

    The names are sorted, so the same settings always give the same text and two runs can be
    compared at a glance. A setting that JSON cannot express raises an error.
    """
    return json.dumps(settings, sort_keys=True, ensure_ascii=False, allow_nan=False)


def cutoffs_to_text(folds: Sequence[Fold]) -> str:
    """The folds' cut-off dates in one cell, for example 2026-03-18;2026-03-25."""
    return ";".join(fold.cutoff.isoformat() for fold in folds)


def current_commit() -> str:
    """The short name of the git commit the code is at, to record which version ran.

    "-dirty" is added when something in ml/ has changed since that commit. The commit alone
    then does not describe the code that ran, so the result may not be repeatable.
    ml/results/ is left out of that check: it holds what runs write (this leaderboard), not
    code, and otherwise every run after the first would be marked dirty by the row before it.
    Returns "unknown" when git cannot answer.
    """
    try:
        commit = _git("rev-parse", "--short", "HEAD").strip()
        changes = _git("status", "--porcelain", "--", "ml", ":(exclude)ml/results").strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"
    return f"{commit}-dirty" if changes else commit


def append_row(row: LeaderboardRow, path: Path = RESULTS_DIR / "leaderboard.csv") -> None:
    """Add one line to the end of the leaderboard, creating the file if it is missing.

    Raises a ValueError, and writes nothing, if the file's header is not the expected one.
    Its cells would otherwise land under the wrong names.
    """
    append_lines([astuple(row)], LEADERBOARD_COLUMNS, path)


def append_lines(lines: Iterable[Sequence[object]], columns: Sequence[str], path: Path) -> None:
    """Add lines to the end of a CSV file with these columns, as append_row describes."""
    text = io.StringIO()
    # The csv module puts quotes around cells that hold a comma, a quote or a line break.
    writer = csv.writer(text, lineterminator="\n")
    if not path.exists():
        writer.writerow(columns)
    else:
        check_header(path, columns)
        # An editor may have removed the last line break. Without one, this row would be
        # glued to the end of the row before it.
        if not path.read_bytes().endswith(b"\n"):
            text.write("\n")
    writer.writerows(lines)

    # "a" is append mode: it can only add to the end, so earlier lines are safe.
    with path.open("a", encoding="utf-8", newline="") as file:
        file.write(text.getvalue())


def read_leaderboard(path: Path = RESULTS_DIR / "leaderboard.csv") -> pl.DataFrame:
    """Read the leaderboard. Scores and counts are numbers, and everything else is text.

    That includes the seed. An empty cell comes back as null, also in notes.
    """
    check_header(path, LEADERBOARD_COLUMNS)
    schema = {name: _NUMBER_TYPES.get(name, pl.String) for name in LEADERBOARD_COLUMNS}
    return pl.read_csv(path, schema=schema)


def check_header(path: Path, columns: Sequence[str]) -> None:
    """Raise a ValueError if the file does not start with exactly these column names."""
    with path.open(encoding="utf-8", newline="") as file:
        header = next(csv.reader(file), [])
    if header != list(columns):
        raise ValueError(
            f"The header of {path} is not the expected one.\n"
            f"Expected: {','.join(columns)}\nFound:    {','.join(header)}"
        )


def check_can_add(path: Path, columns: Sequence[str]) -> None:
    """Raise a ValueError if there is a file of scores here with other columns.

    For the files next to the leaderboard, which an older version of the code may have written
    with fewer. Rows are only ever added to them, so an older one is neither changed nor added to.
    Call it before the forecasts are made, which takes minutes. It looks at the names of the
    columns and at nothing else in the file.
    """
    if not path.exists():
        return
    try:
        check_header(path, columns)
    except ValueError as error:
        raise ValueError(
            f"{path} does not have the columns that are written now, so an older version probably "
            "made it. No row can be added to it. Name a new folder with --results-dir"
        ) from error


def _git(*arguments: str) -> str:
    """Ask git a question from the top folder of the repo and return its answer.

    --no-optional-locks keeps this read-only. Without it, "git status" may update a file of
    git's own and get in the way of another git command running at the same time.
    """
    return subprocess.run(
        ["git", "--no-optional-locks", *arguments],
        cwd=ML_ROOT.parent,
        capture_output=True,
        text=True,
        check=True,
    ).stdout
