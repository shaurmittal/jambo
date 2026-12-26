"""Scoring forecasts a second time, against what shoppers wanted and not only what sold.

An empty shelf sells nothing, so a method that forecasts nothing for it looks right against
the sales. Against the shoppers who asked and left, it looks as wrong as it was. No real store
can work that out. A made-up store can, because its run has a hidden layer with every request.

THIS READS THE HIDDEN LAYER. It is for scoring only. Call it when every forecast is finished
and saved: it takes the forecasts from their files, and hands nothing back to a method.

Only what happened in the days that were forecast is swapped: what shoppers asked for first, in
place of what sold. The scale that MASE and RMSSE divide by, and the weights in WRMSSE, stay
those of the sales before the cut-off. So the two scores of one method are measured with one
yardstick, and the gap between them comes from the demand that the sales do not show.
"""

from collections.abc import Sequence
from pathlib import Path
from typing import Final

import polars as pl

from jambo_ml.backtest.table import KEYS
from jambo_ml.experiments.show import line_up, number
from jambo_ml.leaderboard import append_lines, check_header
from jambo_ml.metrics.evaluate import evaluate
from jambo_ml.simulate.truth import daily_true_demand
from jambo_ml.simulate.weekly import Level, weekly_sales_table

FILE_NAME = "demand_scores.csv"

# Which run a row is about. These are copied from its line in the leaderboard.
_SAME_AS_THE_LEADERBOARD: Final = {
    "run_at_utc": pl.String,
    "git_commit": pl.String,
    "dataset": pl.String,
    "data_version": pl.String,
    "model": pl.String,
    "settings_json": pl.String,
    "seed": pl.Int64,
    "horizon": pl.Int64,
    "n_folds": pl.Int64,
    "cutoffs": pl.String,
    "n_series": pl.Int64,
}
_SCORES: Final = ("wrmsse", "rmsse", "mase", "bias")
_UNITS: Final = ("forecast", "sold", "wanted")
# All the days that were forecast, and two parts of them. A week is stocked when the records
# showed at least one unit, in any size, at every closing time. The others are gap weeks. A week
# the run only partly covers is in neither part.
_WEEKS: Final = ("", "_stocked_weeks", "_gap_weeks")

_SCHEMA: Final = {
    **_SAME_AS_THE_LEADERBOARD,
    **{f"{score}_{truth}": pl.Float64 for score in _SCORES for truth in ("sales", "demand")},
    **{f"units_{what}{weeks}": pl.Float64 for weeks in _WEEKS for what in _UNITS},
}
DEMAND_SCORE_COLUMNS: Final[tuple[str, ...]] = tuple(_SCHEMA)


def score_against_demand(
    run_dir: Path,
    runs: pl.DataFrame,
    data: pl.DataFrame,
    *,
    level: Level,
    wrmsse_levels: Sequence[Sequence[str]],
    predictions_dir: Path,
    results_dir: Path,
) -> pl.DataFrame:
    """Score saved forecasts against the true demand, and add a row for each to a file.

    run_dir: the generated run. It needs its hidden folder.
    runs: the lines these forecasts have in the leaderboard. Their scores against sales are
        copied from there.
    data, level, wrmsse_levels, predictions_dir: the ones the forecasts were made with. data is
        the sales table, and only its days before each cut-off are used.

    The rows go to demand_scores.csv in results_dir, next to the leaderboard, which stays as it
    is. They are also returned. The units are totals over all the days that were forecast. The
    ones per kind of week are empty at the level "variant", which has no weekly table.
    """
    wanted = daily_true_demand(run_dir, level=level).select(
        *KEYS, wanted=pl.col("first_choice_requests").cast(pl.Float64)
    )
    weeks = _weeks(run_dir, level)

    rows = []
    for run in runs.iter_rows(named=True):
        saved = pl.read_parquet(predictions_dir / f"{run['model']}.parquet")
        days = saved.join(wanted, on=KEYS, how="left")
        if days["wanted"].null_count():
            name, day = days.filter(pl.col("wanted").is_null()).select(KEYS).row(0)
            raise ValueError(f"The answer key has no row for {name} on {day}, which was forecast")

        scores = evaluate(days.with_columns(y="wanted"), data, wrmsse_levels).overall
        row = {name: run[name] for name in _SAME_AS_THE_LEADERBOARD}
        for name in _SCORES:
            row |= {f"{name}_sales": run[name], f"{name}_demand": scores[name]}
        rows.append(row | _totals(days, weeks))

    results_dir.mkdir(parents=True, exist_ok=True)
    append_lines(
        [[row[name] for name in DEMAND_SCORE_COLUMNS] for row in rows],
        DEMAND_SCORE_COLUMNS,
        results_dir / FILE_NAME,
    )
    return pl.DataFrame(rows, schema=_SCHEMA)


def _weeks(run_dir: Path, level: Level) -> pl.DataFrame | None:
    """Every product and week, with whether it was in stock at every closing time."""
    if level != "style_color":
        return None
    return weekly_sales_table(run_dir).select(
        "series_id", "week_start", stocked=pl.col("days_in_stock") == pl.col("days_on_offer")
    )


def _totals(days: pl.DataFrame, weeks: pl.DataFrame | None) -> dict[str, float | None]:
    """The units forecast, sold and wanted: over all days, and per kind of week."""
    columns = [pl.col("y_hat").alias("forecast"), pl.col("y").alias("sold"), pl.col("wanted")]
    units = days.select("series_id", *columns, week_start=pl.col("date").dt.truncate("1w"))
    parts: list[pl.DataFrame | None] = [units, None, None]
    if weeks is not None:
        units = units.join(weeks, on=["series_id", "week_start"], how="left")
        parts[1:] = [units.filter(pl.col("stocked")), units.filter(~pl.col("stocked"))]
    return {
        # Rounded, because adding up fractions leaves dust in the 10th decimal.
        f"units_{what}{name}": None if part is None else round(part[what].sum(), 3)
        for name, part in zip(_WEEKS, parts, strict=True)
        for what in _UNITS
    }


def read_demand_scores(path: Path) -> pl.DataFrame:
    """Read the file back. Scores and units are numbers, and an empty cell is a null."""
    check_header(path, DEMAND_SCORE_COLUMNS)
    return pl.read_csv(path, schema=_SCHEMA)


def render_demand_scores(rows: pl.DataFrame) -> str:
    """Write the rows of one test as text, best against demand first."""
    rows = rows.sort("wrmsse_demand", nulls_last=True)
    scores = [["model", *(f"{score} {truth}" for score in _SCORES for truth in ("sold", "wanted"))]]
    units = [["model", *_UNITS]]
    split = [["model", *(f"{what}{week}" for week in (", stocked", ", gap") for what in _UNITS)]]
    for row in rows.iter_rows(named=True):
        styles = {"bias": "+.3f"}
        scores.append(
            [
                row["model"],
                *(
                    number(row[f"{score}_{truth}"], styles.get(score, ".3f"))
                    for score in _SCORES
                    for truth in ("sales", "demand")
                ),
            ]
        )
        cells = [number(row[f"units_{what}{week}"], ",.0f") for week in _WEEKS for what in _UNITS]
        units.append([row["model"], *cells[:3]])
        split.append([row["model"], *cells[3:]])

    blocks = [
        ["The same forecasts, scored against what sold and against what shoppers wanted", *scores],
        ["Units over all the days that were forecast", *units],
    ]
    if rows["units_wanted_stocked_weeks"].null_count() < rows.height:
        blocks.append(
            ["The same units, in weeks with stock at every closing time and in the others", *split]
        )
    return "\n\n".join("\n".join([title, *line_up(table)]) for title, *table in blocks)
