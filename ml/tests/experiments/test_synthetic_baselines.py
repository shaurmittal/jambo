"""The command that runs the baselines on a generated run, tried on two tiny stores."""

import json
import math
import shutil
from pathlib import Path

import polars as pl
import pytest
from polars.testing import assert_frame_equal

from jambo_ml.experiments import synthetic_baselines
from jambo_ml.experiments.demand_scores import read_demand_scores
from jambo_ml.experiments.m5_baselines import choose_baselines
from jambo_ml.experiments.synthetic_baselines import LoadedRun, find_run, load_run, main
from jambo_ml.leaderboard import LEADERBOARD_COLUMNS, read_leaderboard
from jambo_ml.metrics.wrmsse import wrmsse
from jambo_ml.models.baselines import ALL_BASELINES
from jambo_ml.simulate import generate
from jambo_ml.simulate.export import code_for_seed, export_run
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.weekly import daily_sales_table

SCORES = ["mase", "rmsse", "wrmsse", "bias"]
FAST = "zero,moving_average_28"


def make_run(root: Path, days: int) -> Path:
    """Two stores with four styles each, made by the real command."""
    settings = ["--seed", "42", "--stores", "2", "--styles", "4", "--first-day", "2026-01-05"]
    name = f"run-{days}"
    generate.main([*settings, "--days", str(days), "--out", str(root), "--run-id", name])
    return root / name


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The shortest run that is accepted: 90 days to settle, then five blocks of 28 days."""
    return make_run(tmp_path_factory.mktemp("runs"), days=230)


@pytest.fixture
def run_dir(made: Path, tmp_path: Path) -> Path:
    """A copy, so that a test can change it."""
    return shutil.copytree(made, tmp_path / made.name)


def run_command(run_dir: Path, results_dir: Path, *more: str) -> pl.DataFrame:
    """Run two fast baselines the way a person would, and return the leaderboard."""
    main(["--run", str(run_dir), "--only", FAST, "--results-dir", str(results_dir), *more])
    return read_leaderboard(results_dir / "leaderboard.csv")


def assert_same(one: pl.DataFrame, other: pl.DataFrame) -> None:
    """The same to 12 digits. WRMSSE adds its groups up in any order, which can change the 16th."""
    assert_frame_equal(one, other, rel_tol=1e-12, abs_tol=1e-12)


# --- What is written down ---


def test_every_baseline_gets_a_line_that_says_what_was_scored(
    run_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    board = run_command(run_dir, tmp_path / "results")
    assert board["model"].to_list() == ["zero", "moving_average_28"]
    fingerprint = run_fingerprint(run_dir)
    for row in board.iter_rows(named=True):
        assert row["dataset"] == "synthetic_v1"
        assert row["data_version"] == (
            f"seed code {code_for_seed(42)}; style_color; fingerprint {fingerprint}"
        )
        # The column is for the seed of a method, and the baselines use no chance.
        assert (row["seed"], row["horizon"], row["n_folds"]) == (None, 28, 5)
        assert row["cutoffs"] == "2026-04-05;2026-05-03;2026-05-31;2026-06-28;2026-07-26"
        assert "3 levels (total, store, series)" in row["notes"]
        assert "units" in row["notes"]
        assert all(math.isfinite(row[name]) for name in SCORES)
    # Forecasting nothing is 100% too low.
    assert board["bias"][0] == -1
    assert "moving_average_28" in capsys.readouterr().out


def test_wrmsse_is_over_the_total_the_stores_and_the_series_weighed_by_units(
    run_dir: Path, tmp_path: Path
) -> None:
    board = run_command(run_dir, tmp_path / "results")
    saved = pl.read_parquet(run_dir / "predictions" / "style_color" / "moving_average_28.parquet")
    sales = daily_sales_table(run_dir, level="style_color").with_columns(
        store_id=pl.col("series_id").str.extract(r"^(store-\d+)\|"),
        series=pl.col("series_id"),
        sell_price=pl.lit(1.0),
    )
    assert sales["store_id"].unique().sort().to_list() == ["store-0", "store-1"]
    by_fold = [
        wrmsse(
            fold,
            sales.filter(pl.col("date") < fold["cutoff"][0]),
            [(), ("store_id",), ("series",)],
        ).score
        for fold in saved.partition_by("fold", maintain_order=True)
    ]
    assert board["wrmsse"][1] == pytest.approx(sum(by_fold) / 5)


def test_the_same_run_gives_the_same_scores_again(run_dir: Path, tmp_path: Path) -> None:
    first = run_command(run_dir, tmp_path / "first")
    again = run_command(run_dir, tmp_path / "again")
    assert_same(first.select(SCORES), again.select(SCORES))


def test_the_level_decides_what_one_series_is(run_dir: Path, tmp_path: Path) -> None:
    colours = run_command(run_dir, tmp_path / "colours")
    sizes = run_command(run_dir, tmp_path / "sizes", "--level", "variant")
    assert "; variant; " in sizes["data_version"][0]
    for level, board in (("style_color", colours), ("variant", sizes)):
        # Launched before the last cut-off, so forecast in at least one fold.
        known = daily_sales_table(run_dir, level=level).filter(
            pl.col("date") < pl.date(2026, 5, 25)
        )
        assert board["n_series"].to_list() == [known["series_id"].n_unique()] * 2
        assert (run_dir / "predictions" / level / "zero.parquet").is_file()
    assert sizes["n_series"][0] > colours["n_series"][0]


# --- What may not be written down ---

# 128 random bits, as a seed for testing has to be.
BIG_SEED = 271828182845904523536028747135266249775


@pytest.fixture(scope="module")
def big_seed_run(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """A run with a large seed and the usual name, which has the seed in it."""
    root = tmp_path_factory.mktemp("big")
    settings = ["--seed", str(BIG_SEED), "--stores", "1", "--styles", "3", "--days", "230"]
    generate.main([*settings, "--first-day", "2026-01-05", "--out", str(root)])
    (made,) = root.iterdir()
    assert str(BIG_SEED) in made.name
    return made


@pytest.mark.parametrize("more", [[], ["--score-against-demand"]], ids=["sales", "demand"])
def test_a_large_seed_is_not_written_down_and_breaks_no_file(
    big_seed_run: Path, tmp_path: Path, more: list[str]
) -> None:
    results = tmp_path / "results"
    # Twice, because it was the second run into a folder that could not read the first one's line.
    for _ in range(2):
        board = run_command(big_seed_run, results, *more)
    assert board.height == 4
    assert board["seed"].null_count() == 4
    files = ["leaderboard.csv", "four_week_scores.csv"]
    if more:
        files.append("demand_scores.csv")
        assert read_demand_scores(results / "demand_scores.csv").height == 4
    assert sorted(path.name for path in results.iterdir()) == sorted(files)

    run_id = json.loads((big_seed_run / "manifest.json").read_text(encoding="utf-8"))["run_id"]
    for name in files:
        text = (results / name).read_text(encoding="utf-8")
        for secret in (str(BIG_SEED), f"{BIG_SEED:x}", run_id, big_seed_run.name):
            assert secret.lower() not in text.lower()
        assert code_for_seed(BIG_SEED) in text


def test_the_name_of_a_run_is_not_written_down_whatever_it_is(
    run_dir: Path, tmp_path: Path
) -> None:
    run_command(run_dir, tmp_path / "results", "--score-against-demand")
    for path in (tmp_path / "results").iterdir():
        assert run_dir.name not in path.read_text(encoding="utf-8")


def test_two_runs_of_one_seed_get_one_code_and_another_seed_gets_another(tmp_path: Path) -> None:
    def make(name: str, seed: int, days: int) -> Path:
        settings = ["--seed", str(seed), "--stores", "1", "--styles", "2", "--days", str(days)]
        where = ["--first-day", "2026-01-05", "--out", str(tmp_path), "--run-id", name]
        generate.main([*settings, *where])
        return tmp_path / name

    def code_of(folder: Path) -> str:
        return load_run(folder, "style_color").data_version.split("; ")[0]

    short, longer, other = make("ash", 7, 230), make("birch", 7, 232), make("cedar", 8, 230)
    assert code_of(short) == code_of(longer) == f"seed code {code_for_seed(7)}"
    assert code_of(other) == f"seed code {code_for_seed(8)}" != code_of(short)
    # An export has the same code as its run, so its lines are recognised too.
    assert code_of(export_run(longer, tmp_path / "given")) == code_of(short)


# --- What it may read ---


def test_nothing_hidden_is_needed_or_changes_a_forecast(run_dir: Path, tmp_path: Path) -> None:
    before = run_command(run_dir, tmp_path / "before")
    forecasts = run_dir / "predictions" / "style_color" / "moving_average_28.parquet"
    forecasts_before = pl.read_parquet(forecasts)

    shutil.rmtree(run_dir / "hidden")
    (run_dir / "run_report.md").unlink()
    report = json.loads((run_dir / "run_report.json").read_text(encoding="utf-8"))
    only = {"fingerprint": report["fingerprint"]}
    (run_dir / "run_report.json").write_text(json.dumps(only), encoding="utf-8")

    after = run_command(run_dir, tmp_path / "after")
    same = [*SCORES, "data_version", "n_series", "cutoffs"]
    assert_same(after.select(same), before.select(same))
    assert_same(pl.read_parquet(forecasts), forecasts_before)


def test_the_fingerprint_comes_from_the_report_and_is_worked_out_without_one(
    run_dir: Path,
) -> None:
    report = run_dir / "run_report.json"
    report.write_text(json.dumps({"fingerprint": "from-the-report"}), encoding="utf-8")
    assert load_run(run_dir, "style_color").data_version.endswith("fingerprint from-the-report")
    report.unlink()
    assert load_run(run_dir, "style_color").data_version.endswith(run_fingerprint(run_dir))


# --- What is refused ---


def test_a_run_that_is_one_day_too_short_is_refused_and_nothing_is_recorded(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    short = make_run(tmp_path, days=229)
    with pytest.raises(SystemExit):
        run_command(short, tmp_path / "results")
    message = capsys.readouterr().err
    assert "229 days" in message
    assert "at least 230" in message
    assert "first 90 days" in message
    assert not (tmp_path / "results").exists()
    assert not (short / "predictions").exists()


def test_a_folder_that_is_not_there_is_refused_in_plain_words(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit):
        run_command(tmp_path / "no-such-run", tmp_path / "results")
    message = capsys.readouterr().err
    assert "There is no run" in message
    assert "no-such-run" in message
    assert not (tmp_path / "results").exists()


def test_a_run_that_was_not_finished_is_refused(
    run_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    (run_dir / "manifest.json").unlink()
    with pytest.raises(SystemExit):
        run_command(run_dir, tmp_path / "results")
    assert "not finished" in capsys.readouterr().err
    assert not (tmp_path / "results").exists()


def test_a_baseline_that_does_not_exist_is_refused(
    run_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    with pytest.raises(SystemExit):
        run_command(run_dir, tmp_path / "results", "--only", "nave")
    assert "Valid: zero, naive" in capsys.readouterr().err


# --- The options ---


def test_a_run_is_found_by_its_name_or_by_its_path(
    run_dir: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert find_run(str(run_dir)) == run_dir
    monkeypatch.setattr(synthetic_baselines, "RUNS_DIR", run_dir.parent)
    assert find_run(run_dir.name) == run_dir


# What run_baselines returns when it is given nothing to run.
NO_LINES = pl.DataFrame(schema=dict.fromkeys(LEADERBOARD_COLUMNS, pl.String))


def test_all_the_baselines_are_run_unless_told_otherwise(
    run_dir: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    chosen = []

    def only_looks(run: LoadedRun, methods: object, **options: object) -> pl.DataFrame:
        chosen.append(methods)
        return NO_LINES

    monkeypatch.setattr(synthetic_baselines, "run_baselines", only_looks)
    main(["--run", str(run_dir), "--results-dir", str(tmp_path)])
    main(["--run", str(run_dir), "--results-dir", str(tmp_path), "--only", "tsb"])
    assert chosen == [ALL_BASELINES, choose_baselines("tsb")]


def test_a_run_from_uncommitted_code_prints_a_warning(
    run_dir: Path,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
) -> None:
    monkeypatch.setattr(
        synthetic_baselines, "run_baselines", lambda *arguments, **options: NO_LINES
    )
    for commit, warned in (("abc1234-dirty", True), ("abc1234", False)):
        monkeypatch.setattr(synthetic_baselines, "current_commit", lambda commit=commit: commit)
        main(["--run", str(run_dir), "--results-dir", str(tmp_path)])
        assert ("WARNING" in capsys.readouterr().out) == warned
