"""The four-week scores of a test, in a file next to the leaderboard, and the yardstick."""

import shutil
from datetime import date, timedelta
from pathlib import Path

import polars as pl
import pytest
from test_synthetic_demand_scores import Says

from jambo_ml.backtest.folds import Fold
from jambo_ml.backtest.run import Forecaster
from jambo_ml.experiments import four_week_scores, synthetic_baselines
from jambo_ml.experiments.demand_scores import read_demand_scores
from jambo_ml.experiments.four_week_scores import (
    FOUR_WEEK_SCORE_COLUMNS,
    read_four_week_scores,
    render_four_week_scores,
    score_four_weeks,
)
from jambo_ml.experiments.record import run_and_record
from jambo_ml.experiments.synthetic_baselines import load_run, main
from jambo_ml.leaderboard import LEADERBOARD_COLUMNS, read_leaderboard
from jambo_ml.models.baselines import Zero
from jambo_ml.simulate import generate
from jambo_ml.simulate.audit import habits
from jambo_ml.simulate.audit.ceiling import KnowsTheShoppers
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.truth import daily_true_demand

FILE = "four_week_scores.csv"
FAST = ["zero", "moving_average_28_weekend"]
SCORED, YARDSTICK = "--score-against-demand", "--yardstick"
NAME = "knows all but later dice"
WHICH_LINE = [
    "run_at_utc",
    "git_commit",
    "dataset",
    "data_version",
    "model",
    "settings_json",
    "seed",
    "horizon",
    "n_folds",
    "cutoffs",
    "n_series",
]


# --- Two items worked out by hand ---

FIRST = date(2026, 3, 2)
BOOT, SANDAL = "store-0|boot|black", "store-0|sandal|black"


def by_day(units: dict[tuple[str, int], float], days: range) -> pl.DataFrame:
    """One row per item and day, with these units and 0 for the rest."""
    rows = [
        (who, FIRST + timedelta(days=day), float(units.get((who, day), 0)))
        for who in (BOOT, SANDAL)
        for day in days
    ]
    kinds = {"series_id": pl.String, "date": pl.Date, "units": pl.Float64}
    return pl.DataFrame(rows, schema=kinds, orient="row")


def score_by_hand(root: Path, wanted: pl.DataFrame | None, *methods: Forecaster) -> pl.DataFrame:
    """Four weeks after four weeks. Six boots and two sandals are sold in the second four."""
    sold = {(BOOT, 0): 1, (BOOT, 1): 2, (SANDAL, 5): 1, (BOOT, 30): 6, (SANDAL, 40): 2}
    data = by_day(sold, range(56)).rename({"units": "y"})
    for method in methods:
        run_and_record(
            method,
            data,
            [Fold(0, FIRST + timedelta(days=28), 28)],
            dataset="synthetic_v1",
            data_version="by hand",
            results_dir=root,
            predictions_dir=root / "predictions",
        )
    return score_four_weeks(
        read_leaderboard(root / "leaderboard.csv"),
        wanted,
        predictions_dir=root / "predictions",
        results_dir=root,
    )


def test_a_row_has_the_miss_against_what_sold_and_against_what_was_wanted(tmp_path: Path) -> None:
    # Ten people wanted the boot, on other days than it sold, and two the sandal.
    wanted = by_day({(BOOT, 33): 10, (SANDAL, 40): 2}, range(56)).rename({"units": "wanted"})
    says = Says("says", {(BOOT, 28): 9.0, (SANDAL, 55): 1.0})
    rows = score_by_hand(tmp_path, wanted, says, Zero())
    assert rows["kind"].to_list() == ["method", "method"]
    # Sold 6 and 2: missed by 3 and 1, of 8. Wanted 10 and 2: missed by 1 and 1, of 12.
    assert rows["four_week_miss_sales"].to_list() == pytest.approx([4 / 8, 1])
    assert rows["four_week_miss_demand"].to_list() == pytest.approx([2 / 12, 1])


def test_the_row_says_which_line_of_the_leaderboard_it_belongs_to(tmp_path: Path) -> None:
    rows = score_by_hand(tmp_path, None, Zero(), Says("says", {}))
    board = read_leaderboard(tmp_path / "leaderboard.csv")
    assert rows.columns == list(FOUR_WEEK_SCORE_COLUMNS)
    assert rows.select(WHICH_LINE).equals(board.select(WHICH_LINE))
    assert rows["wrmsse_sales"].to_list() == board["wrmsse"].to_list()
    assert read_four_week_scores(tmp_path / FILE).equals(rows)


def test_without_an_answer_key_the_miss_against_demand_is_empty(tmp_path: Path) -> None:
    rows = score_by_hand(tmp_path, None, Zero())
    assert rows["four_week_miss_sales"].to_list() == [1]
    assert rows["four_week_miss_demand"].to_list() == [None]
    assert (tmp_path / FILE).read_text(encoding="utf-8").endswith(",\n")


def test_a_day_that_is_missing_from_the_answer_key_is_refused(tmp_path: Path) -> None:
    wanted = by_day({}, range(55)).rename({"units": "wanted"})
    with pytest.raises(ValueError, match=r"store-0\|boot\|black.*2026-04-26"):
        score_by_hand(tmp_path, wanted, Zero())
    assert not (tmp_path / FILE).exists()


# --- The command, on two generated stores ---


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The yardstick knows stores with rules of their own only, so these two have them."""
    root = tmp_path_factory.mktemp("runs")
    settings = ["--seed", "7", "--stores", "2", "--first-day", "2026-01-05", "--days", "231"]
    rules = ["--store-product-rules", "--store-traffic-rules", "--styles", "4"]
    generate.main([*settings, *rules, "--out", str(root), "--run-id", "run"])
    return root / "run"


@pytest.fixture
def run_dir(made: Path, tmp_path: Path) -> Path:
    """A copy, so that a test can change it."""
    return shutil.copytree(made, tmp_path / made.name)


def command(run_dir: Path, results: Path, *more: str) -> pl.DataFrame:
    """Run two baselines the way a person would, and return the four-week scores."""
    main(["--run", str(run_dir), "--only", ",".join(FAST), "--results-dir", str(results), *more])
    return read_four_week_scores(results / FILE)


def lines_of(text: str, *starts: str) -> list[list[str]]:
    """The cells of the lines that start with these names, in the order of the text."""
    return [line.split() for line in text.splitlines() if line.startswith(starts)]


def test_every_method_gets_both_scores_and_the_leaderboard_keeps_its_columns(
    run_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    rows = command(run_dir, tmp_path / "results")
    board = read_leaderboard(tmp_path / "results" / "leaderboard.csv")
    assert board.columns == list(LEADERBOARD_COLUMNS)
    assert rows.select(WHICH_LINE).equals(board.select(WHICH_LINE))
    assert rows["model"].to_list() == FAST
    assert rows["four_week_miss_demand"].null_count() == 2
    for model, miss in rows.select("model", "four_week_miss_sales").rows():
        saved = pl.read_parquet(run_dir / "predictions" / "style_color" / f"{model}.parquet")
        assert miss == pytest.approx(habits.four_week_miss(saved, "y"), rel=1e-12)

    # Both scores of every method are printed side by side, the best daily score first.
    printed = capsys.readouterr().out
    table = printed[printed.index("Two scores") :]
    zero, weekend = rows.sort("model", descending=True).rows(named=True)
    assert lines_of(table, *FAST) == [
        [row["model"], f"{row['wrmsse_sales']:.3f}", f"{row['four_week_miss_sales']:.1%}", "-"]
        for row in (weekend, zero)
    ]
    assert str(tmp_path / "results" / FILE) in table
    assert "yardstick" not in table


def test_against_demand_the_miss_is_that_of_the_audit(run_dir: Path, tmp_path: Path) -> None:
    rows = command(run_dir, tmp_path / "results", SCORED)
    wanted = daily_true_demand(run_dir, level="style_color")
    for model, miss in rows.select("model", "four_week_miss_demand").rows():
        saved = pl.read_parquet(run_dir / "predictions" / "style_color" / f"{model}.parquet")
        days = saved.join(wanted, on=["series_id", "date"])
        expected = habits.four_week_miss(days, "first_choice_requests")
        assert miss == pytest.approx(expected, rel=1e-12)
    # The scores against sales are the same with and without.
    without = command(run_dir, tmp_path / "without")
    same = ["model", "four_week_miss_sales"]
    assert rows.select(same).equals(without.select(same))
    # The other file of scores is written as before.
    assert read_demand_scores(tmp_path / "results" / "demand_scores.csv").height == 2


def test_scoring_twice_adds_rows_and_changes_none(run_dir: Path, tmp_path: Path) -> None:
    command(run_dir, tmp_path / "results")
    before = (tmp_path / "results" / FILE).read_bytes()
    assert command(run_dir, tmp_path / "results", SCORED).height == 4
    assert (tmp_path / "results" / FILE).read_bytes().startswith(before)


def test_a_file_with_other_columns_is_refused_before_anything_runs(
    run_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    results = tmp_path / "results"
    results.mkdir()
    (results / FILE).write_text("model,score\n", encoding="utf-8")
    with pytest.raises(SystemExit):
        command(run_dir, results)
    message = capsys.readouterr().err
    assert str(results / FILE) in message
    assert "new folder with --results-dir" in message
    assert [path.name for path in results.iterdir()] == [FILE]
    assert not (run_dir / "predictions").exists()


# --- The yardstick ---


def test_the_yardstick_is_one_marked_line_and_never_a_method(
    run_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    results = tmp_path / "results"
    rows = command(run_dir, results, SCORED, YARDSTICK)
    assert rows.select("model", "kind").rows() == [
        *((name, "method") for name in FAST),
        (NAME, "yardstick"),
    ]
    # It is about the same test as the others, and has no line in the leaderboard.
    test = ["git_commit", "dataset", "data_version", "horizon", "n_folds", "cutoffs", "n_series"]
    assert rows.select(test).unique().height == 1
    board = read_leaderboard(results / "leaderboard.csv")
    assert board["model"].to_list() == FAST
    assert read_demand_scores(results / "demand_scores.csv")["model"].to_list() == FAST
    # Its forecasts are not left among those of the methods.
    saved = {path.stem for path in (run_dir / "predictions").rglob("*.parquet")}
    assert saved == set(FAST)

    # The numbers are the ones the audit works out.
    run = load_run(run_dir, "style_color")
    wanted = daily_true_demand(run_dir, level="style_color").select(
        "series_id", "date", wanted=pl.col("first_choice_requests").cast(pl.Float64)
    )
    ((_, daily, miss),) = habits.score([KnowsTheShoppers(run_dir)], run, wanted).rows()
    assert rows["wrmsse_sales"][2] == pytest.approx(daily, rel=1e-12)
    assert rows["four_week_miss_demand"][2] == pytest.approx(miss, rel=1e-12)
    assert rows["four_week_miss_sales"][2] > 0

    # It comes last whatever its score, and the text says what it is.
    printed = capsys.readouterr().out
    table = printed[printed.index("Two scores") :]
    *_, last = lines_of(table, *FAST, "yardstick:")
    assert " ".join(last).startswith(f"yardstick: {NAME} {daily:.3f} ")
    assert "not a method" in table
    assert "no model is expected to beat it" in " ".join(table.split())


def test_the_yardstick_opens_nothing_until_every_forecast_is_saved(
    run_dir: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen = []

    class LooksFirst(KnowsTheShoppers):
        def __init__(self, folder: Path) -> None:
            saved = (folder / "predictions").rglob("*.parquet")
            seen.append({path.stem for path in saved})
            seen.append(read_leaderboard(tmp_path / "results" / "leaderboard.csv").height)
            super().__init__(folder)

    monkeypatch.setattr(four_week_scores, "KnowsTheShoppers", LooksFirst)
    command(run_dir, tmp_path / "results", YARDSTICK)
    assert seen == [set(FAST), 2]


def test_the_methods_are_scored_the_same_with_and_without_the_yardstick(
    run_dir: Path, tmp_path: Path
) -> None:
    without = command(run_dir, tmp_path / "without", SCORED)
    files = {path.name: path.read_bytes() for path in (run_dir / "predictions").rglob("*.parquet")}
    with_it = command(run_dir, tmp_path / "with", SCORED, YARDSTICK)
    same = ["model", "settings_json", "four_week_miss_sales", "four_week_miss_demand"]
    assert with_it.head(2).select(same).equals(without.select(same))
    for path in (run_dir / "predictions").rglob("*.parquet"):
        assert path.read_bytes() == files[path.name]


def test_without_scoring_against_demand_the_yardstick_says_nothing_about_it(
    run_dir: Path, tmp_path: Path
) -> None:
    rows = command(run_dir, tmp_path / "results", YARDSTICK)
    assert rows["kind"].to_list() == ["method", "method", "yardstick"]
    assert rows["four_week_miss_demand"].null_count() == 3


def test_an_export_has_no_yardstick_and_is_refused_before_anything_runs(
    run_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    export = export_run(run_dir, tmp_path / "given")
    key = ["--answer-key", str(run_dir)]
    for more in ([], [SCORED, *key]):
        with pytest.raises(SystemExit):
            command(export, tmp_path / "results", YARDSTICK, *more)
        assert "is an export" in capsys.readouterr().err
    assert not (tmp_path / "results").exists()
    assert not (export / "predictions").exists()


def test_a_run_the_yardstick_does_not_know_keeps_the_scores_of_its_methods(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Stores without rules of their own.
    settings = ["--seed", "7", "--stores", "1", "--styles", "3", "--first-day", "2026-01-05"]
    generate.main([*settings, "--days", "231", "--out", str(tmp_path), "--run-id", "plain"])
    capsys.readouterr()
    with pytest.raises(SystemExit):
        command(tmp_path / "plain", tmp_path / "results", YARDSTICK)
    out, err = capsys.readouterr()
    assert "rules per store" in err
    assert "no yardstick" in err
    assert len(lines_of(out[out.index("Two scores") :], *FAST)) == 2
    rows = read_four_week_scores(tmp_path / "results" / FILE)
    assert rows["kind"].to_list() == ["method", "method"]


def test_a_dash_stands_for_a_score_that_does_not_exist() -> None:
    row = dict.fromkeys(FOUR_WEEK_SCORE_COLUMNS) | {"model": "zero", "kind": "method"}
    rows = pl.DataFrame([row], schema=four_week_scores.SCHEMA)
    assert lines_of(render_four_week_scores(rows), "zero") == [["zero", "-", "-", "-"]]


def test_the_command_gives_what_is_wanted_to_the_scoring_only_after_the_forecasts(
    run_dir: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    on_disk = []
    read = synthetic_baselines.wanted_by_day

    def looks_first(*arguments: object, **options: object) -> pl.DataFrame:
        on_disk.append({path.stem for path in (run_dir / "predictions").rglob("*.parquet")})
        return read(*arguments, **options)

    monkeypatch.setattr(synthetic_baselines, "wanted_by_day", looks_first)
    command(run_dir, tmp_path / "without")
    assert on_disk == []
    command(run_dir, tmp_path / "with", SCORED)
    assert on_disk == [set(FAST)]
