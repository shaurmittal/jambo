"""The baselines on an export, which is what a model is given, and scoring them on its run.

An export has no hidden layer and no seed. So its forecasts have to be the ones its run would
have given, and what shoppers wanted has to come from the run, after the last forecast.
"""

import json
import shutil
from collections.abc import Callable, Sequence
from dataclasses import replace
from datetime import date, timedelta
from pathlib import Path

import polars as pl
import pytest
from test_synthetic_demand_scores import Says

from jambo_ml.experiments import demand_scores, synthetic_baselines
from jambo_ml.experiments.demand_scores import check_answer_key, read_demand_scores
from jambo_ml.experiments.four_week_scores import read_four_week_scores
from jambo_ml.experiments.m5_baselines import choose_baselines
from jambo_ml.experiments.synthetic_baselines import (
    histories_of,
    load_run,
    main,
    morning_of,
    run_baselines,
)
from jambo_ml.leaderboard import read_leaderboard
from jambo_ml.simulate import generate
from jambo_ml.simulate.export import code_for_seed, export_run
from jambo_ml.simulate.truth import daily_true_demand
from jambo_ml.simulate.weekly import daily_sales_table, observed_table

FIRST_DAY = date(2026, 1, 5)
DAYS = 262
FAST = "seasonal_naive_7,moving_average_28,ses,tsb"
SCORED = "--score-against-demand"


def make_run(root: Path, name: str, *more: str, seed: int = 42, stores: int = 3) -> Path:
    settings = ["--seed", str(seed), "--stores", str(stores), "--styles", "4"]
    where = ["--first-day", str(FIRST_DAY), "--out", str(root), "--run-id", name]
    generate.main([*settings, *where, "--days", str(DAYS), *more])
    return root / name


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> tuple[Path, Path]:
    """A run of three stores, and an export of all of it."""
    run_dir = make_run(tmp_path_factory.mktemp("made"), "harbour")
    return run_dir, export_run(run_dir, tmp_path_factory.mktemp("given") / "whole")


@pytest.fixture
def run_dir(made: tuple[Path, Path], tmp_path: Path) -> Path:
    return shutil.copytree(made[0], tmp_path / "harbour")


@pytest.fixture
def export(made: tuple[Path, Path], tmp_path: Path) -> Path:
    return shutil.copytree(made[1], tmp_path / "given")


def command(folder: Path, results: Path, *more: str) -> pl.DataFrame:
    """Run four baselines the way a person would, and return the leaderboard."""
    main(["--run", str(folder), "--only", FAST, "--results-dir", str(results), *more])
    return read_leaderboard(results / "leaderboard.csv")


def forecasts(folder: Path) -> dict[str, bytes]:
    files = (folder / "predictions").rglob("*.parquet")
    return {path.relative_to(folder).as_posix(): path.read_bytes() for path in files}


# --- The forecasts ---


@pytest.mark.parametrize("level", ["style_color", "variant"])
def test_an_export_gives_the_forecasts_of_its_run_byte_for_byte(
    run_dir: Path, export: Path, tmp_path: Path, level: str
) -> None:
    from_run = command(run_dir, tmp_path / "one", "--level", level)
    from_export = command(export, tmp_path / "other", "--level", level)
    assert len(forecasts(run_dir)) == 4
    assert forecasts(export) == forecasts(run_dir)
    for name in ("mase", "rmsse", "wrmsse", "bias"):
        assert from_export[name].to_list() == pytest.approx(from_run[name].to_list(), rel=1e-12)


def test_the_leaderboard_names_an_export_by_its_seed_code_and_its_own_fingerprint(
    export: Path, tmp_path: Path
) -> None:
    board = command(export, tmp_path / "results")
    note = json.loads((export / "export.json").read_text(encoding="utf-8"))
    assert board["data_version"].unique().to_list() == [
        f"seed code {code_for_seed(42)}; style_color; export {note['fingerprint'][:12]}"
    ]
    assert board["seed"].null_count() == board.height
    assert "harbour" not in (tmp_path / "results" / "leaderboard.csv").read_text(encoding="utf-8")


def forget_the_code(export: Path) -> str:
    """Make it an export of older code, which had no code for its seed. Returns its fingerprint."""
    path = export / "export.json"
    note = json.loads(path.read_text(encoding="utf-8"))
    del note["made_from"]
    path.write_text(json.dumps(note), encoding="utf-8")
    return note["fingerprint"]


def test_an_export_of_older_code_says_that_its_seed_code_is_not_known(export: Path) -> None:
    fingerprint = forget_the_code(export)
    assert load_run(export, "style_color").data_version == (
        f"seed code not known (older export); style_color; export {fingerprint[:12]}"
    )


def test_an_export_of_one_morning_gives_what_the_run_gives_for_the_same_dates(
    run_dir: Path, tmp_path: Path
) -> None:
    # Pick the export's last day so that one of its cut-offs is the morning after a day on which
    # sales were still waiting to be keyed in.
    sales = observed_table(run_dir, "sales").collect()
    waited = sales.filter(pl.col("available_at") > pl.col("at"))["day"].unique().sort()
    cutoffs = [day + timedelta(days=1) for day in waited if (day - FIRST_DAY).days >= 90]
    last_days = [cutoff + timedelta(days=27 + 28 * n) for cutoff in cutoffs for n in range(5)]
    last_day = next(day for day in last_days if 230 <= (day - FIRST_DAY).days < DAYS - 1)
    as_of = morning_of(run_dir, last_day + timedelta(days=1))
    export = export_run(run_dir, tmp_path / "given", as_of=as_of)

    given = load_run(export, "style_color")
    assert given.data["date"].max() == last_day
    methods = choose_baselines(FAST)
    run_baselines(given, methods, results_dir=tmp_path / "results")
    # The run knows more days, so its own test dates are others. Ask it about the same ones.
    whole = load_run(run_dir, "style_color")
    assert whole.folds != given.folds
    same_dates = replace(
        whole, folds=given.folds, histories=histories_of(run_dir, "style_color", given.folds)
    )
    run_baselines(same_dates, methods, results_dir=tmp_path / "results")
    for method in methods:
        one, other = (
            pl.read_parquet(run.predictions_dir / f"{method.name}.parquet").drop("y")
            for run in (given, same_dates)
        )
        assert one["fold"].n_unique() == 5
        assert one.equals(other)

    # And the late sales did matter: with them in the history, another forecast comes out.
    lacking = [
        whole.data.filter(pl.col("date") < cutoff)["y"].sum() - history["y"].sum()
        for cutoff, history in given.histories.items()
    ]
    assert max(lacking) > 0


@pytest.mark.parametrize("level", ["style_color", "variant"])
def test_a_history_is_the_sales_table_of_an_export_made_that_morning(
    run_dir: Path, tmp_path: Path, level: str
) -> None:
    run = load_run(run_dir, level)
    for number, (cutoff, history) in enumerate(run.histories.items()):
        export = export_run(
            run_dir, tmp_path / f"given-{number}", as_of=morning_of(run_dir, cutoff)
        )
        table = daily_sales_table(export, level=level)
        assert table.equals(history.select(table.columns))


def test_a_day_that_is_not_over_in_every_store_is_not_forecast(
    run_dir: Path, tmp_path: Path
) -> None:
    # On this evening the stores in the east have closed and the one in Los Angeles has not.
    day = FIRST_DAY + timedelta(days=242)
    hours = observed_table(run_dir, "store_days").filter(pl.col("day") == day).collect()
    closings = hours["closes_at"].sort()
    assert closings[0] < closings[-1]
    export = export_run(run_dir, tmp_path / "given", as_of=closings[-1])
    assert daily_sales_table(export, level="style_color")["date"].max() == day
    run = load_run(export, "style_color")
    assert run.data["date"].max() == run.folds[-1].test_end == day - timedelta(days=1)


@pytest.mark.parametrize(("day", "covers"), [(0, "0 days"), (100, "100 days")])
def test_an_export_of_a_moment_too_early_is_refused(
    run_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str], day: int, covers: str
) -> None:
    # Just after the first opening nothing is over yet, and there is not a single row.
    as_of = morning_of(run_dir, FIRST_DAY + timedelta(days=day)) + timedelta(hours=5)
    export = export_run(run_dir, tmp_path / "given", as_of=as_of)
    refused(export, tmp_path / "results")
    message = capsys.readouterr().err
    assert covers in message
    assert "at least 230" in message


# --- Scoring against what shoppers wanted ---


def refused(folder: Path, results: Path, *more: str) -> None:
    with pytest.raises(SystemExit):
        command(folder, results, *more)


def test_scoring_an_export_without_an_answer_key_is_refused_before_anything_runs(
    export: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    refused(export, tmp_path / "results", SCORED)
    message = capsys.readouterr().err
    assert "is an export" in message
    assert "--answer-key" in message
    assert not (tmp_path / "results").exists()
    assert not (export / "predictions").exists()


def test_an_answer_key_that_would_do_nothing_is_refused(
    run_dir: Path, export: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    results = tmp_path / "results"
    refused(export, results, "--answer-key", str(run_dir))
    assert SCORED in capsys.readouterr().err
    # A run is scored against itself, and never against another one.
    refused(run_dir, results, SCORED, "--answer-key", str(run_dir))
    assert "its own answer key" in capsys.readouterr().err
    # An export has no answers in it.
    refused(export, results, SCORED, "--answer-key", str(export))
    assert "no hidden folder" in capsys.readouterr().err
    refused(export, results, SCORED, "--answer-key", str(tmp_path / "nowhere"))
    assert "There is no run" in capsys.readouterr().err
    assert not results.exists()


def test_with_the_right_answer_key_an_export_scores_like_its_run(
    run_dir: Path, export: Path, tmp_path: Path
) -> None:
    command(run_dir, tmp_path / "one", SCORED)
    command(export, tmp_path / "other", SCORED, "--answer-key", str(run_dir))
    one, other = (
        read_demand_scores(tmp_path / name / "demand_scores.csv") for name in ("one", "other")
    )
    same = ["model", "horizon", "n_folds", "cutoffs", "n_series"]
    assert one.select(same).equals(other.select(same))
    numbers = [name for name, kind in one.schema.items() if kind == pl.Float64]
    assert len(numbers) == 19
    assert one["units_wanted"][0] > one["units_sold"][0] > 0
    for name in numbers:
        assert other[name].to_list() == pytest.approx(one[name].to_list(), rel=1e-12)
    one, other = (
        read_four_week_scores(tmp_path / name / "four_week_scores.csv") for name in ("one", "other")
    )
    for name in ("four_week_miss_sales", "four_week_miss_demand"):
        assert other[name].to_list() == pytest.approx(one[name].to_list(), rel=1e-12)
    for name in ("demand_scores.csv", "four_week_scores.csv"):
        text = (tmp_path / "other" / name).read_text(encoding="utf-8")
        assert "harbour" not in text


def test_an_export_of_an_earlier_moment_is_scored_on_the_days_it_forecast(
    run_dir: Path, tmp_path: Path
) -> None:
    as_of = morning_of(run_dir, FIRST_DAY + timedelta(days=242))
    export = export_run(run_dir, tmp_path / "given", as_of=as_of)
    command(export, tmp_path / "results", SCORED, "--answer-key", str(run_dir))
    scores = read_demand_scores(tmp_path / "results" / "demand_scores.csv")
    days = pl.read_parquet(next((export / "predictions").rglob("ses.parquet")))
    wanted = daily_true_demand(run_dir, level="style_color")
    asked = days.join(wanted, on=["series_id", "date"])["first_choice_requests"].sum()
    assert scores["units_wanted"].to_list() == [asked] * 4


def test_a_run_of_another_seed_is_not_the_answer_key_even_if_its_rows_agree(
    run_dir: Path, export: Path
) -> None:
    path = run_dir / "manifest.json"
    manifest = json.loads(path.read_text(encoding="utf-8"))
    path.write_text(json.dumps(manifest | {"seed": 43}), encoding="utf-8")
    with pytest.raises(ValueError, match="another seed"):
        check_answer_key(export, run_dir)


def test_without_a_seed_code_the_rows_decide(run_dir: Path, export: Path, tmp_path: Path) -> None:
    forget_the_code(export)
    check_answer_key(export, run_dir)
    with pytest.raises(ValueError, match="is not the run this export was made from"):
        check_answer_key(export, make_run(tmp_path, "other", seed=43))


def drop_a_sale(folder: Path) -> None:
    path = folder / "observed" / "synthetic_observed_sales.parquet"
    sales = pl.read_parquet(path)
    sales.head(1).vstack(sales.slice(2)).write_parquet(path)


def one_cent_more(folder: Path) -> None:
    path = folder / "observed" / "synthetic_observed_sales.parquet"
    first = pl.int_range(pl.len()) == 0
    pl.read_parquet(path).with_columns(
        paid_cents=pl.when(first).then(pl.col("paid_cents") + 1).otherwise("paid_cents")
    ).write_parquet(path)


@pytest.mark.parametrize("change", [drop_a_sale, one_cent_more])
def test_a_run_whose_sales_are_not_those_of_the_export_is_not_its_answer_key(
    run_dir: Path, export: Path, change: Callable[[Path], None]
) -> None:
    check_answer_key(export, run_dir)
    change(run_dir)
    with pytest.raises(ValueError, match="sales"):
        check_answer_key(export, run_dir)


@pytest.mark.parametrize(
    ("settings", "options"),
    [
        ([], {"seed": 43}),
        (["--no-late-entries"], {}),
        # The first three stores of this one are exactly the stores of the export.
        ([], {"stores": 4}),
    ],
    ids=["another seed", "other settings", "one store more"],
)
def test_a_wrong_answer_key_scores_nothing(
    export: Path,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    settings: Sequence[str],
    options: dict[str, int],
) -> None:
    other = make_run(tmp_path, "other", *settings, **options)
    refused(export, tmp_path / "results", SCORED, "--answer-key", str(other))
    message = capsys.readouterr().err
    assert "is not the run this export was made from" in message
    assert "forecasts are saved" in message
    # It is only looked at when the forecasts are done, so those are there.
    assert len(forecasts(export)) == 4
    assert not (tmp_path / "results" / "demand_scores.csv").exists()
    # The four-week miss against sales needs no answer key, so it is not lost.
    rows = read_four_week_scores(tmp_path / "results" / "four_week_scores.csv")
    assert rows["four_week_miss_sales"].null_count() == 0
    assert rows["four_week_miss_demand"].null_count() == rows.height == 4


def test_the_answer_key_cannot_be_read_until_the_last_forecast_is_saved(
    run_dir: Path, export: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Every file of the run holds rubbish until the last method is asked for its last forecast.
    # Reading any of them before that, observed or hidden, stops with an error.
    real = shutil.copytree(run_dir, tmp_path / "real")
    for path in run_dir.rglob("*"):
        if path.is_file():
            path.write_bytes(b"nothing to read here")
    asked = []

    class PutsItBack(Says):
        def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
            asked.append(self.name)
            if len(asked) == 10:  # two methods, five dates
                shutil.copytree(real, run_dir, dirs_exist_ok=True)
            return super().forecast(history, future)

    methods = tuple(PutsItBack(name, {}) for name in ("first", "last"))
    monkeypatch.setattr(synthetic_baselines, "choose_baselines", lambda only: methods)

    # And at the first look at the run, every forecast is on disk.
    on_disk = []
    read = demand_scores.observed_table

    def looks_first(folder: Path, *arguments: object) -> pl.LazyFrame:
        if folder == run_dir:
            on_disk.append(len(forecasts(export)))
        return read(folder, *arguments)

    monkeypatch.setattr(demand_scores, "observed_table", looks_first)
    command(export, tmp_path / "results", SCORED, "--answer-key", str(run_dir))
    assert asked == ["first"] * 5 + ["last"] * 5
    assert set(on_disk) == {2}
    assert read_demand_scores(tmp_path / "results" / "demand_scores.csv").height == 2
