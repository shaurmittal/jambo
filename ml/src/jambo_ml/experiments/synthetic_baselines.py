"""Running the baselines on a generated run, and writing down how they did.

    uv run python -m jambo_ml.experiments.synthetic_baselines --run <name of the run's folder>

The twin of m5_baselines.py, for stores made by the simulator: 28 days are forecast from each
of five dates, and every method adds a line to the leaderboard. A good score here says nothing
about real stores.

A method sees only what a store's own systems would show. The sales come from the run's
observed folder. From manifest.json and run_report.json, which hold hidden numbers too, only
the run's name, seed and fingerprint are taken, to write down which data was scored.

With --score-against-demand, the finished forecasts are scored a second time against what
shoppers really wanted (see demand_scores.py). That is the only step that reads the hidden
folder, and it starts when every method is done.
"""

import argparse
import json
from collections.abc import Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Final, get_args

import polars as pl

from jambo_ml.backtest.folds import Fold, make_folds
from jambo_ml.backtest.run import Forecaster
from jambo_ml.experiments.demand_scores import (
    FILE_NAME,
    render_demand_scores,
    score_against_demand,
)
from jambo_ml.experiments.m5_baselines import choose_baselines
from jambo_ml.experiments.record import run_and_record
from jambo_ml.experiments.show import render, select_runs
from jambo_ml.leaderboard import current_commit, read_leaderboard
from jambo_ml.paths import DATA_DIR, RESULTS_DIR
from jambo_ml.simulate.storage.parquet import read_manifest, run_fingerprint
from jambo_ml.simulate.truth import has_answer_key
from jambo_ml.simulate.weekly import Level, daily_sales_table

RUNS_DIR = DATA_DIR / "synthetic_v1"

HORIZON = 28
N_FOLDS = 5
# The oldest fold needs this much history. Two baselines average the last 28 days, and WRMSSE
# weighs the products by the same 28. With less they would still answer, by falling back on
# whatever there is, and that fold would test something else than the other four.
MIN_HISTORY_DAYS = 28
MIN_DAYS = MIN_HISTORY_DAYS + HORIZON * N_FOLDS

WRMSSE_LEVELS: Final = ((), ("store_id",), ("product",))
NOTES = (
    "wrmsse over 3 levels (total, store, series), weighed by units sold and not by revenue; "
    "not comparable with M5 scores"
)


@dataclass(frozen=True)
class LoadedRun:
    """Everything the experiment needs from one generated run."""

    data: pl.DataFrame  # the sales table, with the columns that WRMSSE needs added
    folds: list[Fold]
    data_version: str
    seed: int  # what the stores were generated from. The baselines themselves use no chance
    predictions_dir: Path


def find_run(run: str) -> Path:
    """The folder of a run, given its name in ml/data/synthetic_v1/ or a path to it."""
    for folder in (RUNS_DIR / run, Path(run)):
        if folder.is_dir():
            return folder
    raise ValueError(f"There is no run called {run} in {RUNS_DIR}, and no folder at that path")


def load_run(run_dir: Path, level: Level) -> LoadedRun:
    """Read a run's sales and lay out the folds. Raises a ValueError if the run is too short."""
    manifest = read_manifest(run_dir)
    data = daily_sales_table(run_dir, level=level).with_columns(
        # A series is named store|style|colour or store|variant.
        store_id=pl.col("series_id").str.split("|").list.first(),
        # The same as series_id, which wrmsse cannot group by under its own name.
        product=pl.col("series_id"),
        # WRMSSE weighs products by units times price. The sales table has no prices, and US
        # and Canadian dollars cannot be added up, so every unit counts as 1.
        sell_price=pl.lit(1.0),
    )
    first_day, last_day = data["date"].min(), data["date"].max()
    days = (last_day - first_day).days + 1
    if days < MIN_DAYS:
        raise ValueError(
            f"{run_dir.name} covers {days} days, and this test needs at least {MIN_DAYS}: "
            f"{N_FOLDS} blocks of {HORIZON} days to forecast, after {MIN_HISTORY_DAYS} days of "
            "history. Generate a longer run"
        )
    return LoadedRun(
        data=data,
        folds=make_folds(last_day, horizon=HORIZON, n_folds=N_FOLDS),
        data_version=f"{manifest['run_id']}; {level}; fingerprint {_fingerprint(run_dir)}",
        seed=manifest["seed"],
        predictions_dir=run_dir / "predictions" / level,
    )


def _fingerprint(run_dir: Path) -> str:
    """The run's fingerprint, from its report if it has one: a large run takes a minute."""
    report = run_dir / "run_report.json"
    if report.is_file():
        return json.loads(report.read_text(encoding="utf-8"))["fingerprint"]
    return run_fingerprint(run_dir)


def run_baselines(
    run: LoadedRun, methods: Sequence[Forecaster], *, results_dir: Path
) -> pl.DataFrame:
    """Run the methods one after another, printing the time each took and a table at the end.

    Returns the lines this has added to the leaderboard.
    """
    data = run.data
    print(
        f"{data['series_id'].n_unique()} series, {data.height:,} rows "
        f"({(data['y'] == 0).mean():.1%} of them without a sale), {len(run.folds)} folds"
    )

    board = results_dir / "leaderboard.csv"
    for method in methods:
        print(f"{method.name} ...", end=" ", flush=True)
        run_and_record(
            method,
            data,
            run.folds,
            dataset="synthetic_v1",
            data_version=run.data_version,
            wrmsse_levels=WRMSSE_LEVELS,
            seed=run.seed,
            notes=NOTES,
            results_dir=results_dir,
            predictions_dir=run.predictions_dir,
        )
        print(f"{read_leaderboard(board)['runtime_seconds'][-1]:.1f}s", flush=True)

    # The lines this command has just added, read back from the file.
    added = read_leaderboard(board).tail(len(methods))
    print(f"\n{render(select_runs(added))}\n\nAdded to {board}")
    return added


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run the baselines on a generated run.")
    parser.add_argument(
        "--run", required=True, help="a folder in ml/data/synthetic_v1/, or a path to a run"
    )
    parser.add_argument(
        "--level",
        choices=get_args(Level),
        default="style_color",
        help="forecast each style and colour (the default), or each size of it too",
    )
    parser.add_argument("--only", help="run only these, for example naive,ses")
    parser.add_argument("--results-dir", type=Path, default=RESULTS_DIR)
    parser.add_argument(
        "--score-against-demand",
        action="store_true",
        help=f"also score the forecasts against what shoppers wanted, in {FILE_NAME}",
    )
    options = parser.parse_args(arguments)
    try:
        methods = choose_baselines(options.only)
        run_dir = find_run(options.run)
        run = load_run(run_dir, options.level)
        # Asked before anything runs. It only looks whether the file is there.
        if options.score_against_demand and not has_answer_key(run_dir):
            raise ValueError(
                f"{run_dir.name} has no hidden folder, so nothing says what its shoppers wanted. "
                "Leave out --score-against-demand, or use a run that still has the folder"
            )
    except (ValueError, FileNotFoundError) as error:
        parser.error(str(error))

    if current_commit().endswith("-dirty"):
        print(
            "WARNING: something in ml/ is not committed. The commit written in the leaderboard "
            "will not be exactly the code that ran, so these runs cannot be repeated for sure."
        )
    added = run_baselines(run, methods, results_dir=options.results_dir)
    if options.score_against_demand:
        # Every forecast is finished and saved by now, so nothing hidden can reach one.
        rows = score_against_demand(
            run_dir,
            added,
            run.data,
            level=options.level,
            wrmsse_levels=WRMSSE_LEVELS,
            predictions_dir=run.predictions_dir,
            results_dir=options.results_dir,
        )
        print(f"\n{render_demand_scores(rows)}\n\nAdded to {options.results_dir / FILE_NAME}")


# The slow method starts helper processes, and each of them imports this file again. Without
# this check they would all start the whole run.
if __name__ == "__main__":
    main()
