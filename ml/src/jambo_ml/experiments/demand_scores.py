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

A method can lower its score against demand by forecasting more of everything. So there is a
second bar: the score of the same forecasts times the one number that makes their total right. A
model that does not beat the best of those has not shown that it knows where the unseen demand is.
"""

import json
from collections.abc import Sequence
from pathlib import Path
from typing import Final

import polars as pl

from jambo_ml.backtest.table import KEYS
from jambo_ml.experiments.show import line_up, number
from jambo_ml.leaderboard import append_lines, check_header
from jambo_ml.metrics.evaluate import evaluate
from jambo_ml.simulate.export import code_for_seed
from jambo_ml.simulate.storage.parquet import read_manifest
from jambo_ml.simulate.truth import daily_true_demand
from jambo_ml.simulate.weekly import Level, observed_table, weekly_sales_table

FILE_NAME = "demand_scores.csv"

# Which run a row is about. These are copied from its line in the leaderboard.
_SAME_AS_THE_LEADERBOARD: Final = {
    "run_at_utc": pl.String,
    "git_commit": pl.String,
    "dataset": pl.String,
    "data_version": pl.String,
    "model": pl.String,
    "settings_json": pl.String,
    "seed": pl.String,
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
    # The second bar: the number that brings a method's total forecast to the total wanted, and
    # the WRMSSE against demand of its forecasts times that number.
    "scale_to_total": pl.Float64,
    "wrmsse_scaled_to_total": pl.Float64,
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

    run_dir: the generated run. It needs its hidden folder. When the forecasts were made on an
        export, this is the run it came from, and check_answer_key has to be asked first.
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
        rows.append(row | _totals(days, weeks) | _scaled_to_total(days, data, wrmsse_levels))

    results_dir.mkdir(parents=True, exist_ok=True)
    append_lines(
        [[row[name] for name in DEMAND_SCORE_COLUMNS] for row in rows],
        DEMAND_SCORE_COLUMNS,
        results_dir / FILE_NAME,
    )
    return pl.DataFrame(rows, schema=_SCHEMA)


def check_can_add(results_dir: Path) -> None:
    """Raise a ValueError if there is a file of demand scores here with other columns.

    An older version of this code wrote fewer. Rows are only ever added to the file, so an older
    one is neither changed nor added to. Call it before the forecasts are made, which takes
    minutes. It looks at the names of the columns and at nothing else in the file.
    """
    path = results_dir / FILE_NAME
    if not path.exists():
        return
    try:
        check_header(path, DEMAND_SCORE_COLUMNS)
    except ValueError as error:
        raise ValueError(
            f"{path} does not have the columns that are written now, so an older version probably "
            "made it. No row can be added to it. Name a new folder with --results-dir"
        ) from error


def check_answer_key(export_dir: Path, run_dir: Path) -> None:
    """Raise a ValueError unless this can be the run that the export was made from.

    First the code for the seed has to be the same, if the export has one. One seed can make many
    runs, so the rows are compared too. The two need the same stores, and every row of the
    export's catalog and sales has to be in the run, with the same value in every column. The time
    of a sale has microseconds, and its number counts everything the store wrote down before it.
    So a run with other settings does not get through. The run may have more rows, because an
    export of one moment stops there.

    This reads the run's seed and its observed tables only. Call it when every forecast is saved,
    all the same: until then nothing in the folder of a run is to be opened.
    """
    code = seed_code_in(export_dir)
    if code is not None and code != code_for_seed(read_manifest(run_dir)["seed"]):
        raise ValueError(
            f"{run_dir.name} is not the run this export was made from: it has another seed"
        )
    for table in ("stores", "catalog", "sales"):
        given, there = observed_table(export_dir, table), observed_table(run_dir, table)
        columns = given.collect_schema().names()
        known = set(columns) <= set(there.collect_schema().names())
        # An "anti" join keeps the rows on the left that have no partner on the right.
        if not known or _has_rows(given.join(there, on=columns, how="anti")):
            raise ValueError(
                f"{run_dir.name} is not the run this export was made from: the export has "
                f"{table} that are not in it"
            )
    stores, in_export = (observed_table(folder, "stores") for folder in (run_dir, export_dir))
    if _has_rows(stores.join(in_export, on="store_id", how="anti")):
        raise ValueError(
            f"{run_dir.name} is not the run this export was made from: it has stores that are "
            "not in the export"
        )


def seed_code_in(export_dir: Path) -> str | None:
    """The code for its seed that an export carries, or None if older code made the export."""
    return json.loads((export_dir / "export.json").read_text(encoding="utf-8")).get("made_from")


def _has_rows(rows: pl.LazyFrame) -> bool:
    return not rows.head(1).collect().is_empty()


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


def _scaled_to_total(
    days: pl.DataFrame, data: pl.DataFrame, wrmsse_levels: Sequence[Sequence[str]]
) -> dict[str, float | None]:
    """One number that makes the total forecast equal the total wanted, and the score with it.

    It is one number for every product, day and fold. It comes from the answer key, so it is a
    yardstick and never something a method may use. Both are None for a method that forecasts
    nothing at all: no number makes zero any larger.
    """
    forecast = days["y_hat"].sum()
    if forecast == 0:
        return {"scale_to_total": None, "wrmsse_scaled_to_total": None}
    scale = days["wanted"].sum() / forecast
    scaled = days.with_columns(y="wanted", y_hat=pl.col("y_hat") * scale)
    return {
        "scale_to_total": scale,
        "wrmsse_scaled_to_total": evaluate(scaled, data, wrmsse_levels).overall["wrmsse"],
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
    text = ["\n".join([title, *line_up(table)]) for title, *table in blocks]
    return "\n\n".join([*text, _render_scaled(rows)])


def _render_scaled(rows: pl.DataFrame) -> str:
    """The scores of the scaled forecasts, best first, and which of them is the one to beat."""
    rows = rows.sort("wrmsse_scaled_to_total", nulls_last=True)
    table = [["model", "times", "wrmsse wanted", "wrmsse scaled"]]
    for row in rows.iter_rows(named=True):
        scores = [row["scale_to_total"], row["wrmsse_demand"], row["wrmsse_scaled_to_total"]]
        table.append([row["model"], *(number(score, ".3f") for score in scores)])
    lines = [
        "Each method's forecasts times one number, so that their total is what shoppers wanted",
        *line_up(table),
    ]
    best = rows.row(0, named=True)
    if best["wrmsse_scaled_to_total"] is not None:
        lines += [
            "The lowest scaled score of any baseline is the number a model has to beat against "
            f"demand: {best['wrmsse_scaled_to_total']:.3f}, from {best['model']}.",
            "Beating only the unscaled scores can be done by forecasting more of everything.",
        ]
    return "\n".join(lines)
