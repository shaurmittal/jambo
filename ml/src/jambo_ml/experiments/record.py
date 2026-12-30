"""Testing one method and writing the result down, in one step.

Doing both together means that no run is forgotten, however badly it went.
"""

import time
from collections.abc import Mapping, Sequence
from datetime import UTC, date, datetime
from pathlib import Path

import polars as pl

from jambo_ml.backtest.folds import Fold
from jambo_ml.backtest.run import Forecaster, run_backtest
from jambo_ml.leaderboard import (
    LeaderboardRow,
    append_row,
    current_commit,
    cutoffs_to_text,
    settings_to_json,
)
from jambo_ml.metrics.evaluate import Scores, evaluate
from jambo_ml.paths import RESULTS_DIR


def run_and_record(
    forecaster: Forecaster,
    data: pl.DataFrame,
    folds: Sequence[Fold],
    *,
    dataset: str,
    data_version: str,
    known_ahead: Sequence[str] = (),
    histories: Mapping[date, pl.DataFrame] | None = None,
    wrmsse_levels: Sequence[Sequence[str]] | None = None,
    seed: int | None = None,
    notes: str = "",
    results_dir: Path = RESULTS_DIR,
    predictions_dir: Path | None = None,
) -> Scores:
    """Backtest one method, score it, and add a line to the leaderboard in results_dir.

    dataset, data_version, seed and notes are written down as given. known_ahead and
    histories are explained in run_backtest, and wrmsse_levels in evaluate.

    predictions_dir: where to save every forecast next to what really sold, as
        <name of the method>.parquet, so that charts can be made without running it again. A
        newer run of the same method replaces the file. (Parquet is a compact table format.)

    The runtime that is written down covers the forecasting only, not the scoring. If anything
    goes wrong, nothing is added to the leaderboard.
    """
    horizons = {fold.horizon for fold in folds}
    if len(horizons) > 1:
        raise ValueError(
            f"Every fold has to forecast the same number of days, not {sorted(horizons)}: the "
            "leaderboard has room for one number"
        )
    # Noted before the run, because a long run leaves time for the code to change.
    run_at, commit = datetime.now(UTC), current_commit()

    start = time.perf_counter()
    predictions = run_backtest(forecaster, data, folds, known_ahead, histories=histories)
    runtime_seconds = time.perf_counter() - start

    scores = evaluate(predictions, data, wrmsse_levels)
    row = LeaderboardRow(
        run_at_utc=run_at.strftime("%Y-%m-%dT%H:%M:%SZ"),
        git_commit=commit,
        dataset=dataset,
        data_version=data_version,
        model=forecaster.name,
        settings_json=settings_to_json(forecaster.settings),
        seed=seed,
        horizon=folds[0].horizon,
        n_folds=len(folds),
        cutoffs=cutoffs_to_text(folds),
        # A product that joins in a later fold counts too.
        n_series=predictions["series_id"].n_unique(),
        mase=scores.overall["mase"],
        rmsse=scores.overall["rmsse"],
        wrmsse=scores.overall["wrmsse"],
        bias=scores.overall["bias"],
        # These score a range of forecasts. No method makes one yet.
        pinball_q10=None,
        pinball_q50=None,
        pinball_q90=None,
        coverage_q10_q90=None,
        runtime_seconds=round(runtime_seconds, 3),
        notes=notes,
    )

    # The leaderboard comes last, so that a line in it means everything before it worked.
    if predictions_dir is not None:
        predictions_dir.mkdir(parents=True, exist_ok=True)
        predictions.write_parquet(predictions_dir / f"{forecaster.name}.parquet")
    results_dir.mkdir(parents=True, exist_ok=True)
    append_row(row, results_dir / "leaderboard.csv")
    return scores
