"""The four-week miss of saved forecasts, in a file next to the leaderboard, and the yardstick.

The leaderboard scores every day by itself, and what one item sells on one day is mostly chance.
So each of its lines gets a row here with the same forecasts scored on the total of each item
over 28 days (see metrics/four_weeks.py). The leaderboard keeps its columns, because its lines are
never changed. Shaurya decided on 28 Dec 2026 to look at both scores.

The miss is worked out against what sold. For a made-up store it can also be worked out against
what shoppers asked for first, which is in the hidden layer. As in demand_scores.py that is for
scoring only, after every forecast is saved.

The yardstick is a forecast that is told everything the simulator decided about each store, and
not the later throws of the dice (simulate/audit/ceiling.py). It shows how much of the miss is
chance. IT READS HIDDEN SETTINGS, so it is not a method: it is never in the leaderboard, its
forecasts are not saved, and its row here says that it is the yardstick.
"""

from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path
from typing import TYPE_CHECKING, Final

import polars as pl

from jambo_ml.backtest.run import run_backtest
from jambo_ml.experiments.demand_scores import SAME_AS_THE_LEADERBOARD, next_to_wanted
from jambo_ml.experiments.show import line_up, number
from jambo_ml.leaderboard import append_lines, check_header, settings_to_json
from jambo_ml.metrics.evaluate import evaluate
from jambo_ml.metrics.four_weeks import four_week_miss
from jambo_ml.simulate.audit.ceiling import KnowsTheShoppers

if TYPE_CHECKING:
    from jambo_ml.experiments.synthetic_baselines import LoadedRun

FILE_NAME = "four_week_scores.csv"
METHOD, YARDSTICK = "method", "yardstick"

SCHEMA: Final = {
    **SAME_AS_THE_LEADERBOARD,
    # "method" for a line of the leaderboard, and "yardstick" for the one that is not in it.
    "kind": pl.String,
    # The daily score, copied from the leaderboard so that the two can be read side by side.
    "wrmsse_sales": pl.Float64,
    "four_week_miss_sales": pl.Float64,
    # Empty unless the forecasts were scored against demand.
    "four_week_miss_demand": pl.Float64,
}
FOUR_WEEK_SCORE_COLUMNS: Final[tuple[str, ...]] = tuple(SCHEMA)


def score_four_weeks(
    runs: pl.DataFrame,
    wanted: pl.DataFrame | None,
    *,
    predictions_dir: Path,
    results_dir: Path,
) -> pl.DataFrame:
    """Work out the four-week miss of saved forecasts, and add a row for each to a file.

    runs: the lines these forecasts have in the leaderboard.
    wanted: from wanted_by_day, or None to score against sales only.
    predictions_dir: where the forecasts were saved.

    The rows go to four_week_scores.csv in results_dir. They are also returned.
    """
    rows = []
    for run in runs.iter_rows(named=True):
        saved = pl.read_parquet(predictions_dir / f"{run['model']}.parquet")
        which = {name: run[name] for name in SAME_AS_THE_LEADERBOARD}
        rows.append(
            which | {"kind": METHOD, "wrmsse_sales": run["wrmsse"]} | _misses(saved, wanted)
        )
    return _add(rows, results_dir)


def score_yardstick(
    run_dir: Path,
    run: "LoadedRun",
    test: dict[str, object],
    wanted: pl.DataFrame | None,
    *,
    wrmsse_levels: Sequence[Sequence[str]],
    results_dir: Path,
) -> pl.DataFrame:
    """Score the yardstick on the same test, and add its row to the file, marked as such.

    run_dir: a run and not an export, because an export does not say how its stores were made.
    test: a line that a method got in the leaderboard for this test. What it says about the test
        is copied, and what it says about the method is not.

    Call it when every forecast is saved. Raises a ValueError for a run whose settings the
    yardstick does not know. Nothing is written then.
    """
    knows = KnowsTheShoppers(run_dir)
    run_at = datetime.now(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")
    made = run_backtest(knows, run.data, run.folds, histories=run.histories)
    row = {name: test[name] for name in SAME_AS_THE_LEADERBOARD} | {
        "run_at_utc": run_at,
        "model": knows.name,
        "settings_json": settings_to_json(knows.settings),
        "seed": None,
        "kind": YARDSTICK,
        "wrmsse_sales": evaluate(made, run.data, wrmsse_levels).overall["wrmsse"],
    }
    return _add([row | _misses(made, wanted)], results_dir)


def _misses(made: pl.DataFrame, wanted: pl.DataFrame | None) -> dict[str, float | None]:
    against_demand = None
    if wanted is not None:
        against_demand = four_week_miss(next_to_wanted(made, wanted).with_columns(y="wanted"))
    return {
        "four_week_miss_sales": four_week_miss(made),
        "four_week_miss_demand": against_demand,
    }


def _add(rows: list[dict[str, object]], results_dir: Path) -> pl.DataFrame:
    results_dir.mkdir(parents=True, exist_ok=True)
    append_lines(
        [[row[name] for name in FOUR_WEEK_SCORE_COLUMNS] for row in rows],
        FOUR_WEEK_SCORE_COLUMNS,
        results_dir / FILE_NAME,
    )
    return pl.DataFrame(rows, schema=SCHEMA)


def read_four_week_scores(path: Path) -> pl.DataFrame:
    """Read the file back. Scores are numbers, and an empty cell is a null."""
    check_header(path, FOUR_WEEK_SCORE_COLUMNS)
    return pl.read_csv(path, schema=SCHEMA)


def render_four_week_scores(rows: pl.DataFrame) -> str:
    """Both scores of one test as text: the best daily score first, and the yardstick last."""
    rows = rows.sort(pl.col("kind") == YARDSTICK, "wrmsse_sales", nulls_last=True)
    table = [["model", "daily (wrmsse)", "four-week miss, sold", "four-week miss, wanted"]]
    for row in rows.iter_rows(named=True):
        name = f"yardstick: {row['model']}" if row["kind"] == YARDSTICK else row["model"]
        misses = [row["four_week_miss_sales"], row["four_week_miss_demand"]]
        table.append(
            [name, number(row["wrmsse_sales"], ".3f"), *(number(miss, ".1%") for miss in misses)]
        )
    lines = [
        "Two scores for the same forecasts, lower is better: day by day against what sold,",
        "and the total of each item over 28 days",
        *line_up(table),
    ]
    if (rows["kind"] == YARDSTICK).any():
        lines += [
            "The yardstick is not a method. It is told all that the simulator decided about each "
            "store, and not the later chance.",
            "On what shoppers wanted, no model is expected to beat it.",
        ]
    return "\n".join(lines)
