"""Running the baselines on M5, the Walmart sales data, and writing down how they did.

    uv run python -m jambo_ml.experiments.m5_baselines --store CA_1 --dept FOODS_3

Each method forecasts 28 days from five dates, the last five blocks of 28 days in the data.
Every run adds a line to the leaderboard. The forecasts themselves stay in ml/data/, out of
git, because the terms of the M5 data forbid passing it on.
"""

import argparse
from collections.abc import Sequence
from pathlib import Path

from jambo_ml.backtest.folds import make_folds
from jambo_ml.backtest.run import Forecaster
from jambo_ml.data.m5 import M5_KNOWN_AHEAD, load_m5, m5_data_version
from jambo_ml.experiments.record import run_and_record
from jambo_ml.experiments.show import render, select_runs
from jambo_ml.leaderboard import current_commit, read_leaderboard
from jambo_ml.metrics.wrmsse import M5_LEVELS
from jambo_ml.models.baselines import ALL_BASELINES
from jambo_ml.paths import DATA_DIR, RESULTS_DIR

HORIZON = 28
N_FOLDS = 5


def wrmsse_setup(store: str | None, dept: str | None) -> tuple[tuple[tuple[str, ...], ...], str]:
    """The levels to work out WRMSSE over, and the note that says so in the leaderboard.

    With one store and one department, most of the 12 levels of the competition are the same
    total under another name. Only two are different, so only those are used.
    """
    if store is not None and dept is not None:
        return (
            ((), ("item_id",)),
            "wrmsse over 2 levels (total, product); not comparable with published M5 scores",
        )
    if store is None and dept is None:
        return M5_LEVELS, "wrmsse over the 12 levels of M5, averaged over the folds"
    raise ValueError(
        "This mix of stores and departments is not supported yet. Give both --store and --dept, "
        "or neither to use all of the data"
    )


def choose_baselines(only: str | None) -> tuple[Forecaster, ...]:
    """Pick baselines by name from a list with commas, or all of them when `only` is None."""
    if only is None:
        return ALL_BASELINES
    names = [name.strip() for name in only.split(",")]
    valid = [method.name for method in ALL_BASELINES]
    if unknown := [name for name in names if name not in valid]:
        raise ValueError(f"There is no baseline called {unknown}. Valid: {', '.join(valid)}")
    return tuple(method for method in ALL_BASELINES if method.name in names)


def run_baselines(
    store: str | None,
    dept: str | None,
    methods: Sequence[Forecaster],
    *,
    results_dir: Path,
    predictions_dir: Path,
) -> None:
    """Run the methods one after another, printing the time each took and a table at the end."""
    levels, notes = wrmsse_setup(store, dept)
    data = load_m5(store, dept)
    folds = make_folds(data["date"].max(), horizon=HORIZON, n_folds=N_FOLDS)
    print(f"{data['series_id'].n_unique()} products, {data.height:,} rows, {N_FOLDS} folds")

    board = results_dir / "leaderboard.csv"
    for method in methods:
        print(f"{method.name} ...", end=" ", flush=True)
        run_and_record(
            method,
            data,
            folds,
            dataset="m5",
            data_version=m5_data_version(store, dept),
            known_ahead=M5_KNOWN_AHEAD,
            wrmsse_levels=levels,
            notes=notes,
            results_dir=results_dir,
            predictions_dir=predictions_dir,
        )
        print(f"{read_leaderboard(board)['runtime_seconds'][-1]:.1f}s", flush=True)

    # The lines this command has just added, read back from the file.
    added = read_leaderboard(board).tail(len(methods))
    print(f"\n{render(select_runs(added))}\n\nAdded to {board}")


def main(arguments: Sequence[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Run the baselines on the M5 data.")
    parser.add_argument("--store", help="one store, such as CA_1")
    parser.add_argument("--dept", help="one department, such as FOODS_3")
    parser.add_argument("--only", help="run only these, for example naive,ses")
    parser.add_argument("--results-dir", type=Path, default=RESULTS_DIR)
    options = parser.parse_args(arguments)
    try:
        # Asked before the data is loaded, so that a wrong choice stops at once.
        wrmsse_setup(options.store, options.dept)
        methods = choose_baselines(options.only)
    except ValueError as error:
        parser.error(str(error))

    if current_commit().endswith("-dirty"):
        print(
            "WARNING: something in ml/ is not committed. The commit written in the leaderboard "
            "will not be exactly the code that ran, so these runs cannot be repeated for sure."
        )
    run_baselines(
        options.store,
        options.dept,
        methods,
        results_dir=options.results_dir,
        predictions_dir=DATA_DIR
        / "m5"
        / "predictions"
        / ("all" if options.store is None else f"{options.store}_{options.dept}"),
    )


# The slow method starts helper processes, and each of them imports this file again. Without
# this check they would all start the whole run.
if __name__ == "__main__":
    main()
