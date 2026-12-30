"""Printing the leaderboard as a table that is easy to read.

    uv run python -m jambo_ml.experiments.show

The best run comes first. Only the newest run of each model and settings is shown, unless you
add --all. Runs on different data, or on different dates, get a table each: their scores
cannot be compared.
"""

import argparse
from collections.abc import Sequence
from pathlib import Path
from typing import Final

import polars as pl

from jambo_ml.leaderboard import read_leaderboard
from jambo_ml.paths import RESULTS_DIR

# Runs that agree on all of these answered the same question, so their scores can be compared.
_SAME_TEST: Final = ["dataset", "data_version", "horizon", "cutoffs"]


def select_runs(
    board: pl.DataFrame,
    dataset: str | None = None,
    data_version: str | None = None,
    all_runs: bool = False,
) -> pl.DataFrame:
    """Pick the runs to show, best first within each test.

    dataset and data_version keep only the runs on that data. Unless all_runs is True, an older
    run of the same model with the same settings on the same test is dropped.

    The best WRMSSE comes first. Runs without one follow, sorted by RMSSE. Tests keep the order
    in which they first appear in the leaderboard.
    """
    if dataset is not None:
        board = board.filter(pl.col("dataset") == dataset)
    if data_version is not None:
        board = board.filter(pl.col("data_version") == data_version)

    # maintain_order=True keeps lines with the same time in the order they were written.
    board = board.with_row_index("line").sort("run_at_utc", maintain_order=True)
    if not all_runs:
        board = board.unique(
            [*_SAME_TEST, "model", "settings_json"], keep="last", maintain_order=True
        )
    return (
        board.with_columns(pl.col("line").min().over(_SAME_TEST).alias("first_line"))
        .sort("first_line", "wrmsse", "rmsse", "line", nulls_last=True)
        .drop("line", "first_line")
    )


def render(runs: pl.DataFrame) -> str:
    """Write the runs as text, with a heading and a table for each test."""
    header = ["model", "wrmsse", "rmsse", "mase", "bias", "runtime", "commit", "date"]
    blocks = []
    for (dataset, version, horizon, cutoffs), group in runs.group_by(
        _SAME_TEST, maintain_order=True
    ):
        rows = [
            [
                run["model"],
                number(run["wrmsse"], ".3f"),
                number(run["rmsse"], ".3f"),
                number(run["mase"], ".3f"),
                number(run["bias"], "+.3f"),
                f"{run['runtime_seconds']:.1f}s",
                run["git_commit"],
                run["run_at_utc"][:10],
            ]
            for run in group.iter_rows(named=True)
        ]
        days = cutoffs.replace(";", ", ")
        heading = f"{dataset} | {version} | {horizon} days from {days}"
        blocks.append("\n".join([heading, *line_up([header, *rows])]))
    return "\n\n".join(blocks)


def number(value: float | None, style: str) -> str:
    """Write a number in this style, or a dash when there is none."""
    return "-" if value is None else format(value, style)


def line_up(rows: list[list[str]]) -> list[str]:
    """Pad the cells so the columns line up: the first one to the left, the others to the right."""
    widths = [max(len(cell) for cell in column) for column in zip(*rows, strict=True)]
    return [
        "  ".join(
            cell.ljust(width) if position == 0 else cell.rjust(width)
            for position, (cell, width) in enumerate(zip(row, widths, strict=True))
        )
        for row in rows
    ]


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Print the leaderboard, best run first.")
    parser.add_argument("--dataset", help="only runs on this dataset")
    parser.add_argument("--data-version", help="only runs on this version of the data")
    parser.add_argument(
        "--all", action="store_true", help="every run, not only the newest of each model"
    )
    parser.add_argument("--results-dir", type=Path, default=RESULTS_DIR)
    options = parser.parse_args(arguments)

    path = options.results_dir / "leaderboard.csv"
    if not path.exists():
        print(f"There are no runs yet: {path} does not exist")
        return
    runs = select_runs(
        read_leaderboard(path), options.dataset, options.data_version, all_runs=options.all
    )
    print("No run matches" if runs.is_empty() else render(runs))


if __name__ == "__main__":
    main()
