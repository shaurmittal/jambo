"""Running the baselines on a generated run, and writing down how they did.

    uv run python -m jambo_ml.experiments.synthetic_baselines --run <a run or an export>

The twin of m5_baselines.py, for stores made by the simulator: 28 days are forecast from each
of five dates, and every method adds a line to the leaderboard. A good score here says nothing
about real stores.

A method sees only what a store's own systems would show, and at each date only what they had
shown by that morning. The sales come from the observed folder, so an export (simulate/export.py)
does as well as the run it was made from, and gives the same forecasts.

The leaderboard says which data was scored without giving away how to make it again: with the
fingerprint and a code for the seed. For a run, those are all that is taken from run_report.json
and manifest.json. The seed and the run's name, which usually has the seed in it, are not written
down.

Every method gets two scores: the daily ones of the leaderboard, and the four-week miss, which goes
to a file next to it (see four_week_scores.py).

With --score-against-demand, the finished forecasts are scored a second time against what
shoppers really wanted (see demand_scores.py). That is the only step that reads the hidden
folder, and it starts when every method is done. An export has no such folder, so --answer-key
then says which run it was made from. Until that step nothing in that run is opened.

With --yardstick, the last line of the table is a forecast that was told all the hidden settings of
the run. It shows how much of a miss is chance. It is not a method and never in the leaderboard.
"""

import argparse
import json
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Final, get_args

import polars as pl

from jambo_ml.backtest.folds import Fold, make_folds
from jambo_ml.backtest.run import Forecaster
from jambo_ml.backtest.table import KEYS
from jambo_ml.experiments.demand_scores import (
    DEMAND_SCORE_COLUMNS,
    check_answer_key,
    render_demand_scores,
    score_against_demand,
    seed_code_in,
    wanted_by_day,
)
from jambo_ml.experiments.demand_scores import FILE_NAME as DEMAND_FILE
from jambo_ml.experiments.four_week_scores import FILE_NAME as FOUR_WEEK_FILE
from jambo_ml.experiments.four_week_scores import (
    FOUR_WEEK_SCORE_COLUMNS,
    render_four_week_scores,
    score_four_weeks,
    score_yardstick,
)
from jambo_ml.experiments.m5_baselines import choose_baselines
from jambo_ml.experiments.record import run_and_record
from jambo_ml.experiments.show import render, select_runs
from jambo_ml.leaderboard import check_can_add, current_commit, read_leaderboard
from jambo_ml.paths import DATA_DIR, RESULTS_DIR
from jambo_ml.simulate.export import code_for_seed
from jambo_ml.simulate.storage.parquet import read_manifest, run_fingerprint
from jambo_ml.simulate.truth import has_answer_key
from jambo_ml.simulate.weekly import Level, daily_sales_table, observed_table

RUNS_DIR = DATA_DIR / "synthetic_v1"

HORIZON = 28
N_FOLDS = 5
# The oldest fold needs this much history. Two baselines average the last 28 days, and WRMSSE
# weighs the products by the same 28. With less they would still answer, by falling back on
# whatever there is, and that fold would test something else than the other four.
MIN_HISTORY_DAYS = 28
# The first weeks of a run are a store finding its feet: it opens with stock nobody has tuned, and
# far more shoppers leave without their first choice than later. No test window starts in them
# (decided Dec 27, 2026, docs/DECISIONS.md). The history a method reads may still reach back there.
SETTLING_DAYS = 90
MIN_DAYS = max(MIN_HISTORY_DAYS, SETTLING_DAYS) + HORIZON * N_FOLDS

WRMSSE_LEVELS: Final = ((), ("store_id",), ("product",))
NOTES = (
    "wrmsse over 3 levels (total, store, series), weighed by units sold and not by revenue; "
    "not comparable with M5 scores"
)


@dataclass(frozen=True)
class LoadedRun:
    """Everything the experiment needs from one generated run, or from one export."""

    # The sales table with every sale in it, and with the columns that WRMSSE needs. Forecasts are
    # scored against this one.
    data: pl.DataFrame
    folds: list[Fold]
    # The same table as the stores' systems had it on the morning of each cut-off. This is what
    # a method learns from: a sale that was keyed in later than that is missing here.
    histories: dict[date, pl.DataFrame]
    data_version: str
    predictions_dir: Path


def find_run(run: str) -> Path:
    """The folder of a run, given its name in ml/data/synthetic_v1/ or a path to it.

    An export is found the same way.
    """
    for folder in (RUNS_DIR / run, Path(run)):
        if folder.is_dir():
            return folder
    raise ValueError(f"There is no run called {run} in {RUNS_DIR}, and no folder at that path")


def morning_of(run_dir: Path, day: date) -> datetime:
    """The moment a forecast is made on this day: when the first store opens. A UTC time.

    A fold is forecast "on the morning of the cut-off, before the store opens" (folds.py), and
    a table made at a moment has the rows from strictly before it. So at this moment nothing of
    the day itself is in, not even a sale of the evening before that is keyed in right at the
    opening. Every closing count of the day before is in: from Newfoundland to Hawaii, the last
    store has closed long before the first one opens. If that is ever not so, this refuses.

    One moment serves all the stores, as in an export. On a day a store stays shut, its
    calendar still has its usual hours.
    """
    hours = observed_table(run_dir, "store_days").select("day", "opens_at", "closes_at").collect()
    first_opening = hours.filter(pl.col("day") == day)["opens_at"].min()
    if first_opening is None:
        raise ValueError(f"No store in {run_dir.name} has {day} in its calendar")
    last_closing = hours.filter(pl.col("day") < day)["closes_at"].max()
    if last_closing is not None and last_closing >= first_opening:
        raise ValueError(
            f"One store opens on {day} while another is still open from the day before. There is "
            "no moment at which that day is over everywhere, so no fold can start on it"
        )
    return first_opening


def is_export(folder: Path) -> bool:
    """Whether this is an export and not a run. Only an export has a note about itself."""
    return (folder / "export.json").is_file()


def load_run(run_dir: Path, level: Level) -> LoadedRun:
    """Read the sales of a run or an export and lay out the folds.

    Raises a ValueError if it is too short, or if it is a run that was not finished.
    """
    if not is_export(run_dir):
        read_manifest(run_dir)  # this refuses a run that was not finished
    data = _sales(run_dir, level)
    last_day = _last_day(data)
    days = 0  # an export from before the first closing time has no day at all
    if last_day is not None:
        data = data.filter(pl.col("date") <= last_day)
        days = (last_day - data["date"].min()).days + 1
    if days < MIN_DAYS:
        raise ValueError(
            f"{run_dir.name} covers {days} days, and this test needs at least {MIN_DAYS}: "
            f"{N_FOLDS} blocks of {HORIZON} days to forecast, none of them in the first "
            f"{SETTLING_DAYS} days of a run, when a store is still finding its feet. "
            "Generate a longer run"
        )
    folds = make_folds(last_day, horizon=HORIZON, n_folds=N_FOLDS)
    data = _whole_windows_only(data, folds)
    return LoadedRun(
        data=data,
        folds=folds,
        histories={
            # Only a store that closed for good can have a day here that data does not.
            cutoff: table.join(data, on=KEYS, how="semi", maintain_order="left")
            for cutoff, table in histories_of(run_dir, level, folds).items()
        },
        data_version=_data_version(run_dir, level),
        predictions_dir=run_dir / "predictions" / level,
    )


def _last_day(data: pl.DataFrame) -> date | None:
    """The last day that is over in every store that is still there. None without any day.

    An export can be made on an evening when some stores have closed for the night and others have
    not, so their last days can be one day apart. A store that stops earlier than that has closed
    for good, and it must not cut the test short for the others.
    """
    last_days = data.group_by("store_id").agg(pl.col("date").max())["date"]
    if last_days.is_empty():
        return None
    newest = last_days.max()
    return last_days.filter(last_days >= newest - timedelta(days=1)).min()


def _whole_windows_only(data: pl.DataFrame, folds: Sequence[Fold]) -> pl.DataFrame:
    """The table without the days a store had in the window in which it closed for good.

    A method forecasts the same 28 days for everything, and a total over 28 days needs all of
    them. So a store is forecast in every window that it saw to the end, and in no other.
    """
    last_days = data.group_by("store_id").agg(last=pl.col("date").max())
    for fold in folds:
        gone = last_days.filter(pl.col("last") < fold.test_end)["store_id"].to_list()
        if gone:
            in_window = pl.col("date").is_between(fold.test_start, fold.test_end)
            data = data.filter(~(pl.col("store_id").is_in(gone) & in_window))
    return data


def histories_of(run_dir: Path, level: Level, folds: Sequence[Fold]) -> dict[date, pl.DataFrame]:
    """The sales table as it was on the morning of each fold's cut-off, by cut-off date."""
    return {fold.cutoff: _sales(run_dir, level, morning_of(run_dir, fold.cutoff)) for fold in folds}


def _sales(run_dir: Path, level: Level, cutoff: datetime | None = None) -> pl.DataFrame:
    """The daily sales table, with the three columns that WRMSSE needs."""
    return daily_sales_table(run_dir, level=level, cutoff=cutoff).with_columns(
        # A series is named store|style|colour or store|variant.
        store_id=pl.col("series_id").str.split("|").list.first(),
        # The same as series_id, which wrmsse cannot group by under its own name.
        product=pl.col("series_id"),
        # WRMSSE weighs products by units times price. The sales table has no prices, and US
        # and Canadian dollars cannot be added up, so every unit counts as 1.
        sell_price=pl.lit(1.0),
    )


def _data_version(folder: Path, level: Level) -> str:
    """Which data this is, in words that do not help anybody to make it again.

    The leaderboard is in git, where whoever tunes a model can read it. With the seed and this
    code anybody can make a run again, hidden layer and all. So there is a code for the seed, the
    one an export has too, and never the seed or the run's name. It shows that two lines are
    about one seed. A small seed such as 42 can still be found by trying numbers, which is why a
    seed for testing has to be 128 random bits.
    """
    if is_export(folder):
        note = json.loads((folder / "export.json").read_text(encoding="utf-8"))
        code = seed_code_in(folder) or "not known (older export)"
        return f"seed code {code}; {level}; export {note['fingerprint'][:12]}"
    code = code_for_seed(read_manifest(folder)["seed"])
    return f"seed code {code}; {level}; fingerprint {_fingerprint(folder)}"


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
            histories=run.histories,
            dataset="synthetic_v1",
            data_version=run.data_version,
            wrmsse_levels=WRMSSE_LEVELS,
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
    parser = argparse.ArgumentParser(description="Run the baselines on generated stores.")
    parser.add_argument(
        "--run",
        required=True,
        help="a folder in ml/data/synthetic_v1/, or a path to a run or an export",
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
        help=f"also score the forecasts against what shoppers wanted, in {DEMAND_FILE}",
    )
    parser.add_argument(
        "--answer-key",
        help="for an export: the run it was made from, to score against. It is not opened until "
        "every forecast is saved",
    )
    parser.add_argument(
        "--yardstick",
        action="store_true",
        help="also print how well a forecast does that knows the hidden settings of the run and "
        "not the later chance. It needs a run and not an export, and is never in the leaderboard",
    )
    options = parser.parse_args(arguments)
    try:
        methods = choose_baselines(options.only)
        run_dir = find_run(options.run)
        # Asked before anything runs. It only looks whether the file is there.
        answer_key = _answer_key(run_dir, options.score_against_demand, options.answer_key)
        if options.yardstick and is_export(run_dir):
            raise ValueError(
                f"{run_dir.name} is an export, which does not say how its stores were made. The "
                "yardstick needs that. Leave out --yardstick, or use the run itself"
            )
        check_can_add(options.results_dir / FOUR_WEEK_FILE, FOUR_WEEK_SCORE_COLUMNS)
        if answer_key is not None:
            check_can_add(options.results_dir / DEMAND_FILE, DEMAND_SCORE_COLUMNS)
        run = load_run(run_dir, options.level)
    except (ValueError, FileNotFoundError) as error:
        parser.error(str(error))

    if current_commit().endswith("-dirty"):
        print(
            "WARNING: something in ml/ is not committed. The commit written in the leaderboard "
            "will not be exactly the code that ran, so these runs cannot be repeated for sure."
        )
    added = run_baselines(run, methods, results_dir=options.results_dir)
    # Every forecast is finished and saved by now, so nothing hidden can reach one.
    problem = None
    if answer_key is not None and is_export(run_dir):
        try:
            check_answer_key(run_dir, answer_key)
        except (ValueError, FileNotFoundError) as error:
            answer_key = None
            problem = (
                f"{error}. The forecasts are saved and in the leaderboard, but they were not "
                "scored against demand"
            )
    if answer_key is not None:
        rows = score_against_demand(
            answer_key,
            added,
            run.data,
            level=options.level,
            wrmsse_levels=WRMSSE_LEVELS,
            predictions_dir=run.predictions_dir,
            results_dir=options.results_dir,
        )
        print(f"\n{render_demand_scores(rows)}\n\nAdded to {options.results_dir / DEMAND_FILE}")

    wanted = None if answer_key is None else wanted_by_day(answer_key, level=options.level)
    rows = score_four_weeks(
        added, wanted, predictions_dir=run.predictions_dir, results_dir=options.results_dir
    )
    if options.yardstick:
        try:
            yardstick = score_yardstick(
                run_dir,
                run,
                added.row(0, named=True),
                wanted,
                wrmsse_levels=WRMSSE_LEVELS,
                results_dir=options.results_dir,
            )
            rows = pl.concat([rows, yardstick])
        except ValueError as error:
            problem = f"{error}. The methods are scored, but there is no yardstick for this run"
    print(f"\n{render_four_week_scores(rows)}\n\nAdded to {options.results_dir / FOUR_WEEK_FILE}")
    if problem is not None:
        parser.error(problem)


def _answer_key(run_dir: Path, wanted: bool, named: str | None) -> Path | None:
    """The run to score against, or None if that was not asked for."""
    if not wanted:
        if named is not None:
            raise ValueError("--answer-key does nothing without --score-against-demand")
        return None
    if is_export(run_dir):
        if named is None:
            raise ValueError(
                f"{run_dir.name} is an export, so nothing in it says what shoppers wanted. Name "
                "the run it was made from with --answer-key, or leave out --score-against-demand"
            )
        answer_key = find_run(named)
    elif named is not None:
        raise ValueError("A run is its own answer key. --answer-key is for an export")
    else:
        answer_key = run_dir
    if not has_answer_key(answer_key):
        raise ValueError(
            f"{answer_key.name} has no hidden folder, so nothing says what its shoppers wanted. "
            "Leave out --score-against-demand, or use a run that still has the folder"
        )
    return answer_key


# The slow method starts helper processes, and each of them imports this file again. Without
# this check they would all start the whole run.
if __name__ == "__main__":
    main()
