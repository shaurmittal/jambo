"""The same forecasts, scored a second time against what shoppers really wanted."""

import math
import shutil
from collections import Counter
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import polars as pl
import pytest

from jambo_ml.backtest.folds import Fold
from jambo_ml.backtest.run import Forecaster
from jambo_ml.experiments import demand_scores, synthetic_baselines
from jambo_ml.experiments.demand_scores import (
    DEMAND_SCORE_COLUMNS,
    read_demand_scores,
    render_demand_scores,
    score_against_demand,
)
from jambo_ml.experiments.record import run_and_record
from jambo_ml.experiments.synthetic_baselines import main
from jambo_ml.leaderboard import LEADERBOARD_COLUMNS, read_leaderboard
from jambo_ml.metrics.evaluate import evaluate
from jambo_ml.models.baselines import Zero
from jambo_ml.simulate import generate
from jambo_ml.simulate.core.interfaces import LateEntry, Request, StoreScenario, VariantInfo
from jambo_ml.simulate.core.run import run_batch
from jambo_ml.simulate.storage.parquet import read_hidden, write_run
from jambo_ml.simulate.truth import daily_true_demand
from jambo_ml.simulate.weekly import daily_sales_table

ZONE = "America/Toronto"
DAY_ONE = date(2026, 3, 2)  # a Monday, and no clock change in the week after it
WEEK_TWO = DAY_ONE + timedelta(days=7)
BOOT, SANDAL = "store-0|boot|black", "store-0|sandal|black"
FAST = ["zero", "moving_average_28"]
SAME_AS_THE_LEADERBOARD = [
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


# --- A store small enough to work out by hand ---


@dataclass(frozen=True)
class Shop:
    store_id: str = "store-0"
    segment: str = "footwear"
    currency: str = "CAD"
    timezone: str = ZONE
    open_hour: int = 10
    close_hour: int = 18
    weekly_visits: int = 100
    weekend_weight: float = 1.0
    size_weights: tuple[float, ...] = (1.0,)


def ask(day: int, count: int, first: str, *then: str, zone: str = ZONE) -> list[Request]:
    """Some shoppers, a minute apart, on this day of the run (0 is the first day)."""
    noon = datetime(2026, 3, 2, 12, tzinfo=ZoneInfo(zone)) + timedelta(days=day)
    return [
        Request(
            f"{first}-{day}-{n}", (noon + timedelta(minutes=n)).astimezone(UTC), first, tuple(then)
        )
        for n in range(count)
    ]


def shop_scenario(
    requests: Sequence[Request],
    *,
    days: int = 14,
    store: Shop | None = None,
    late_entries: Mapping[str, LateEntry] | None = None,
    **units: int,
) -> StoreScenario:
    """One store with one size of each style. units is the opening stock."""
    return StoreScenario(
        store=store or Shop(),
        first_day=DAY_ONE,
        days=days,
        opening_units=units,
        price_cents=dict.fromkeys(units, 9000),
        requests=tuple(requests),
        launch_day=dict.fromkeys(units, DAY_ONE),
        variants=tuple(
            VariantInfo(
                variant_id=style,
                style_id=style,
                color="black",
                size="8",
                size_index=0,
                supplier_id="supplier-1",
                launch_day=DAY_ONE,
                cost_cents=4000,
                list_price_cents=9000,
            )
            for style in units
        ),
        late_entries=late_entries or {},
    )


def save(root: Path, *scenarios: StoreScenario, run_id: str = "run-1") -> Path:
    result = run_batch(run_id=run_id, seed=1, scenarios=scenarios, code_revision="test")
    return write_run(result, root)


def shop(root: Path, requests: Sequence[Request], *, days: int = 14, **units: int) -> Path:
    """Save a run of one such store."""
    return save(root, shop_scenario(requests, days=days, **units))


class Says:
    """Forecasts the numbers it is given, by series and day of the run, and 0 for the rest."""

    def __init__(self, name: str, units: dict[tuple[str, int], float]) -> None:
        self.name = name
        self.settings: dict[str, object] = {}
        self.units = {(who, DAY_ONE + timedelta(days=day)): n for (who, day), n in units.items()}

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        return future.with_columns(
            y_hat=pl.Series([self.units.get(row, 0.0) for row in future.rows()], dtype=pl.Float64)
        )


def score(run_dir: Path, *methods: Forecaster, horizon: int = 7) -> pl.DataFrame:
    """Forecast from the second Monday on, and score it both ways."""
    results, predictions = run_dir.parent / "results", run_dir.parent / "predictions"
    data = daily_sales_table(run_dir, level="style_color").with_columns(
        product=pl.col("series_id"), sell_price=pl.lit(1.0)
    )
    levels = [(), ("product",)]
    for method in methods:
        run_and_record(
            method,
            data,
            [Fold(0, WEEK_TWO, horizon)],
            dataset="synthetic_v1",
            data_version="by hand",
            wrmsse_levels=levels,
            results_dir=results,
            predictions_dir=predictions,
        )
    return score_against_demand(
        run_dir,
        read_leaderboard(results / "leaderboard.csv"),
        data,
        level="style_color",
        wrmsse_levels=levels,
        predictions_dir=predictions,
        results_dir=results,
    )


def empty_shelf(root: Path) -> Path:
    """One boot. Week one sells 1 and 2 units, and that was all there was.

    A third shopper on the second day already finds nothing. In week two five shoppers ask on
    the Tuesday and nobody buys.
    """
    return shop(root, [*ask(0, 1, "boot"), *ask(1, 3, "boot"), *ask(8, 5, "boot")], boot=3)


def test_forecasting_nothing_is_perfect_against_sales_and_bad_against_demand(
    tmp_path: Path,
) -> None:
    (row,) = score(empty_shelf(tmp_path), Zero()).to_dicts()
    # Five shoppers asked, nobody bought.
    assert (row["units_forecast"], row["units_sold"], row["units_wanted"]) == (0, 0, 5)
    assert (row["mase_sales"], row["rmsse_sales"], row["wrmsse_sales"]) == (0, 0, 0)
    assert row["bias_sales"] is None  # nothing sold, so there is no share of it
    # The scale is that of the sales in week one: 1, 2, 0, 0, 0, 0, 0. They changed by 1, 2, 0,
    # 0, 0 and 0, which is 3/6 on average, or 5/6 with every change squared.
    assert row["mase_demand"] == pytest.approx((5 / 7) / (3 / 6))
    assert row["rmsse_demand"] == pytest.approx(math.sqrt((25 / 7) / (5 / 6)))
    # With one product the total is the product, so WRMSSE is its RMSSE.
    assert row["wrmsse_demand"] == pytest.approx(row["rmsse_demand"])
    assert row["bias_demand"] == -1


def test_a_forecast_of_what_people_wanted_is_perfect_against_demand_only(tmp_path: Path) -> None:
    scores = score(empty_shelf(tmp_path), Says("knows", {(BOOT, 8): 5.0}), Zero())
    knows, zero = scores.to_dicts()
    assert (knows["model"], zero["model"]) == ("knows", "zero")
    for name in ("mase", "rmsse", "wrmsse"):
        assert knows[f"{name}_demand"] == zero[f"{name}_sales"] == 0
        assert knows[f"{name}_sales"] == pytest.approx(zero[f"{name}_demand"])
    assert knows["bias_demand"] == 0
    assert (knows["units_forecast"], knows["units_wanted"]) == (5, 5)


def test_a_shopper_who_switched_is_demand_for_the_first_choice(tmp_path: Path) -> None:
    # The boot sells out in week one. In week two one shopper asks for it and takes a sandal.
    requests = [*ask(0, 1, "boot"), *ask(1, 1, "sandal"), *ask(8, 1, "boot", "sandal")]
    run_dir = shop(tmp_path, requests, boot=1, sandal=5)
    sold = Says("what_sold", {(SANDAL, 8): 1.0})
    asked = Says("what_was_asked", {(BOOT, 8): 1.0})
    scores = score(run_dir, sold, asked)
    assert scores["rmsse_sales"][0] == scores["rmsse_demand"][1] == 0
    assert scores["rmsse_sales"][1] == scores["rmsse_demand"][0] > 0
    # Added together the two cannot be told apart.
    totals = scores.select("units_forecast", "units_sold", "units_wanted")
    assert totals.rows() == [(1, 1, 1), (1, 1, 1)]


def test_the_totals_are_split_by_whether_the_shelf_was_ever_empty_that_week(
    tmp_path: Path,
) -> None:
    requests = [
        *ask(0, 1, "boot"),
        *ask(1, 3, "boot"),
        *ask(8, 5, "boot"),
        *ask(0, 1, "sandal"),
        *ask(9, 2, "sandal"),
    ]
    says = Says("says", {(BOOT, 8): 1.0, (SANDAL, 9): 4.0})
    (row,) = score(shop(tmp_path, requests, boot=3, sandal=9), says).to_dicts()

    def totals(weeks: str) -> list[float]:
        return [row[f"units_{what}{weeks}"] for what in ("forecast", "sold", "wanted")]

    assert totals("") == [5, 2, 7]
    assert totals("_stocked_weeks") == [4, 2, 2]  # the sandal was there every day
    assert totals("_gap_weeks") == [1, 0, 5]  # the boot was gone


def test_a_week_the_run_only_partly_covers_is_in_neither_part(tmp_path: Path) -> None:
    requests = [*ask(0, 1, "boot"), *ask(8, 2, "boot")]
    (row,) = score(shop(tmp_path, requests, days=10, boot=9), Zero(), horizon=3).to_dicts()
    assert row["units_wanted"] == 2
    assert row["units_wanted_stocked_weeks"] == row["units_wanted_gap_weeks"] == 0


def test_one_number_brings_the_total_forecast_up_to_the_total_wanted(tmp_path: Path) -> None:
    requests = [
        *ask(0, 1, "boot"),
        *ask(1, 3, "boot"),
        *ask(8, 5, "boot"),
        *ask(0, 1, "sandal"),
        *ask(9, 2, "sandal"),
    ]
    says = Says("says", {(BOOT, 8): 1.0, (SANDAL, 9): 4.0})
    # The same forecasts times 7/5, worked out here and handed in as a method of their own.
    by_hand = Says("by_hand", {(BOOT, 8): 1.4, (SANDAL, 9): 5.6})
    first, second = score(shop(tmp_path, requests, boot=3, sandal=9), says, by_hand).to_dicts()
    assert (first["units_forecast"], first["units_wanted"]) == (5, 7)
    assert first["scale_to_total"] == pytest.approx(7 / 5)
    assert first["scale_to_total"] * first["units_forecast"] == pytest.approx(7)
    # One number for both products: the boot is still too low and the sandal too high.
    assert first["wrmsse_scaled_to_total"] == pytest.approx(second["wrmsse_demand"])
    assert first["wrmsse_scaled_to_total"] > 0
    # Forecasts that already have the right total stay as they are.
    assert second["scale_to_total"] == pytest.approx(1)
    assert second["wrmsse_scaled_to_total"] == pytest.approx(second["wrmsse_demand"])


def test_half_of_what_people_wanted_is_perfect_once_it_is_doubled(tmp_path: Path) -> None:
    (row,) = score(empty_shelf(tmp_path), Says("half", {(BOOT, 8): 2.5})).to_dicts()
    assert row["wrmsse_demand"] > 0
    assert (row["scale_to_total"], row["wrmsse_scaled_to_total"]) == (2, 0)


def test_no_number_can_scale_up_a_forecast_of_nothing(tmp_path: Path) -> None:
    (row,) = score(empty_shelf(tmp_path), Zero()).to_dicts()
    assert row["units_wanted"] == 5
    assert (row["scale_to_total"], row["wrmsse_scaled_to_total"]) == (None, None)
    path = tmp_path / "results" / "demand_scores.csv"
    header, line = path.read_text(encoding="utf-8").splitlines()
    assert header.endswith(",scale_to_total,wrmsse_scaled_to_total")
    assert line.endswith(",,")
    assert read_demand_scores(path).to_dicts() == [row]


def test_the_summary_names_the_number_a_model_has_to_beat(tmp_path: Path) -> None:
    # Two shoppers want the boot on one day and four on another. "flat" has them equal.
    run_dir = shop(
        tmp_path,
        [*ask(0, 1, "boot"), *ask(1, 2, "boot"), *ask(8, 2, "boot"), *ask(9, 4, "boot")],
        boot=3,
    )
    half = Says("half", {(BOOT, 8): 1.0, (BOOT, 9): 2.0})
    flat = Says("flat", {(BOOT, 8): 3.0, (BOOT, 9): 3.0})
    rows = score(run_dir, Zero(), flat, half)
    # As they are, flat is the better one. Doubling half makes it perfect.
    zero, flat_score, half_score = rows["wrmsse_demand"].to_list()
    assert flat_score < half_score < zero
    text = render_demand_scores(rows)
    block = text.split("\n\n")[-1].splitlines()
    assert [line.split() for line in block[1:5]] == [
        ["model", "times", "wrmsse", "wanted", "wrmsse", "scaled"],
        ["half", "2.000", f"{half_score:.3f}", "0.000"],
        ["flat", "1.000", f"{flat_score:.3f}", f"{flat_score:.3f}"],
        ["zero", "-", f"{zero:.3f}", "-"],
    ]
    assert " ".join(block[5:]) == (
        "The lowest scaled score of any baseline is the number a model has to beat against "
        "demand: 0.000, from half. Beating only the unscaled scores can be done by forecasting "
        "more of everything."
    )
    # With nothing but zeros there is no such number, and the text does not make one up.
    assert "to beat" not in render_demand_scores(rows.head(1))


def test_a_day_that_is_missing_from_the_answer_key_is_refused(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    run_dir = empty_shelf(tmp_path)
    complete = demand_scores.daily_true_demand

    def one_day_short(*arguments: object, **options: object) -> pl.DataFrame:
        return complete(*arguments, **options).filter(pl.col("date") != date(2026, 3, 12))

    monkeypatch.setattr(demand_scores, "daily_true_demand", one_day_short)
    with pytest.raises(ValueError, match=r"store-0\|boot\|black.*2026-03-12"):
        score(run_dir, Zero())
    assert not (tmp_path / "results" / "demand_scores.csv").exists()


# --- The command, on two generated stores ---


@pytest.fixture(scope="module")
def made(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """The shortest accepted run of whole weeks: 33 of them, the last 20 of them forecast.

    Seed 7, because its last 20 weeks have weeks with an empty shelf in them. Seed 42 has none
    that late in so small a run, and the test about hidden demand would compare nothing.
    """
    root = tmp_path_factory.mktemp("runs")
    settings = ["--seed", "7", "--stores", "2", "--styles", "4", "--first-day", "2026-01-05"]
    generate.main([*settings, "--days", "231", "--out", str(root), "--run-id", "run"])
    return root / "run"


@pytest.fixture
def run_dir(made: Path, tmp_path: Path) -> Path:
    """A copy, so that a test can change it."""
    return shutil.copytree(made, tmp_path / made.name)


def command(run_dir: Path, results: Path, *more: str, only: Sequence[str] = FAST) -> None:
    """Run some baselines the way a person would."""
    main(["--run", str(run_dir), "--only", ",".join(only), "--results-dir", str(results), *more])


SCORED = "--score-against-demand"


def test_every_method_gets_one_row_next_to_the_leaderboard(
    run_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    results = tmp_path / "results"
    command(run_dir, results, SCORED)
    board = read_leaderboard(results / "leaderboard.csv")
    scores = read_demand_scores(results / "demand_scores.csv")
    assert scores.columns == list(DEMAND_SCORE_COLUMNS)
    assert scores["model"].to_list() == FAST
    same = SAME_AS_THE_LEADERBOARD
    assert scores.select(same).equals(board.select(same))
    # The scores against sales are the ones in the leaderboard, not worked out again.
    for name in ("wrmsse", "rmsse", "mase", "bias"):
        assert scores[f"{name}_sales"].to_list() == board[name].to_list()

    first, second = capsys.readouterr().out.split("Added to", 1)
    assert "wanted" not in first
    assert "wanted" in second
    assert "moving_average_28" in second
    assert str(results / "demand_scores.csv") in second


def test_the_scores_agree_with_the_hidden_rows_counted_another_way(
    run_dir: Path, tmp_path: Path
) -> None:
    command(run_dir, tmp_path / "results", SCORED)
    scores = read_demand_scores(tmp_path / "results" / "demand_scores.csv")

    # Count the requests one by one, on each store's own calendar.
    stores = pl.read_parquet(run_dir / "observed" / "synthetic_observed_stores.parquet")
    zones = dict(stores.select("store_id", "timezone").rows())
    asked = Counter()
    for outcome in read_hidden(run_dir).outcomes:
        style, color = outcome.first_choice.split("/")[1:3]
        day = outcome.at.astimezone(ZoneInfo(zones[outcome.store_id])).date()
        asked[f"{outcome.store_id}|{style}|{color}", day] += 1

    data = daily_sales_table(run_dir, level="style_color").with_columns(
        store_id=pl.col("series_id").str.split("|").list.first(),
        product=pl.col("series_id"),
        sell_price=pl.lit(1.0),
    )
    for row in scores.iter_rows(named=True):
        saved = pl.read_parquet(run_dir / "predictions" / "style_color" / f"{row['model']}.parquet")
        wanted = [float(asked[key]) for key in saved.select("series_id", "date").rows()]
        assert row["units_wanted"] == sum(wanted) > row["units_sold"] == saved["y"].sum() > 0
        assert row["units_forecast"] == pytest.approx(saved["y_hat"].sum(), abs=0.001)
        levels = [(), ("store_id",), ("product",)]
        expected = evaluate(saved.with_columns(y=pl.Series(wanted)), data, levels).overall
        for name, value in expected.items():
            assert row[f"{name}_demand"] == pytest.approx(value)
        # Every week of this run is whole, so the two parts are everything.
        for what in ("forecast", "sold", "wanted"):
            parts = row[f"units_{what}_stocked_weeks"] + row[f"units_{what}_gap_weeks"]
            assert parts == pytest.approx(row[f"units_{what}"], abs=0.01)
        # An empty shelf is what hides demand: shoppers want more for each unit sold in the weeks
        # with a gap than in the weeks without one. Multiplied out, because in a small run the
        # weeks with a gap can be weeks in which nothing was sold at all.
        assert row["units_wanted_gap_weeks"] > 0 < row["units_sold_stocked_weeks"]
        assert (
            row["units_wanted_gap_weeks"] * row["units_sold_stocked_weeks"]
            > row["units_wanted_stocked_weeks"] * row["units_sold_gap_weeks"]
        )


def test_the_five_test_dates_share_one_number(run_dir: Path, tmp_path: Path) -> None:
    command(run_dir, tmp_path / "results", SCORED, only=["moving_average_28"])
    (row,) = read_demand_scores(tmp_path / "results" / "demand_scores.csv").to_dicts()
    folder = run_dir / "predictions" / "style_color"
    truth = daily_true_demand(run_dir, level="style_color")
    days = pl.read_parquet(folder / "moving_average_28.parquet").join(
        truth, on=["series_id", "date"]
    )
    scale = days["first_choice_requests"].sum() / days["y_hat"].sum()
    # Each date by itself would need another number.
    own = days.group_by("fold").agg(pl.col("first_choice_requests").sum() / pl.col("y_hat").sum())
    assert own["first_choice_requests"].n_unique() == 5
    assert row["scale_to_total"] == pytest.approx(scale)

    data = synthetic_baselines.load_run(run_dir, "style_color").data
    scaled = days.with_columns(
        y=pl.col("first_choice_requests").cast(pl.Float64), y_hat=pl.col("y_hat") * scale
    )
    expected = evaluate(scaled, data, synthetic_baselines.WRMSSE_LEVELS).overall["wrmsse"]
    assert row["wrmsse_scaled_to_total"] == pytest.approx(expected)


def test_sizes_are_scored_too_but_without_the_split_by_week(run_dir: Path, tmp_path: Path) -> None:
    command(run_dir, tmp_path / "sizes", SCORED, "--level", "variant")
    sizes = read_demand_scores(tmp_path / "sizes" / "demand_scores.csv")
    assert all(math.isfinite(sizes[f"{name}_demand"][1]) for name in ("wrmsse", "rmsse", "mase"))
    assert sizes["units_wanted"][0] > sizes["units_sold"][0] > 0
    # The weekly table has styles and colours only.
    split = sizes.select(pl.selectors.ends_with("_weeks"))
    assert split.width == 6
    assert split.null_count().row(0) == (2,) * 6


def test_the_leaderboard_is_the_same_with_and_without_the_demand_scores(
    run_dir: Path, tmp_path: Path
) -> None:
    command(run_dir, tmp_path / "without")
    command(run_dir, tmp_path / "with", SCORED)
    without, scored = (
        read_leaderboard(tmp_path / name / "leaderboard.csv") for name in ("without", "with")
    )
    assert scored.columns == without.columns == list(LEADERBOARD_COLUMNS)
    differ = ["run_at_utc", "runtime_seconds", "wrmsse"]
    assert scored.drop(differ).equals(without.drop(differ))
    # WRMSSE adds its groups up in any order, which can change the 16th digit.
    assert scored["wrmsse"].to_list() == pytest.approx(without["wrmsse"].to_list(), rel=1e-12)
    # Off unless asked for.
    assert not (tmp_path / "without" / "demand_scores.csv").exists()


def test_scoring_against_demand_does_not_touch_a_byte_of_the_leaderboard(
    run_dir: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    board = tmp_path / "results" / "leaderboard.csv"
    before = []

    def keeps_a_copy(*arguments: object, **options: object) -> pl.DataFrame:
        before.append(board.read_bytes())
        return score_against_demand(*arguments, **options)

    monkeypatch.setattr(synthetic_baselines, "score_against_demand", keeps_a_copy)
    command(run_dir, tmp_path / "results", SCORED)
    assert before == [board.read_bytes()]
    assert b"scale" not in before[0]


def test_an_older_file_of_demand_scores_is_refused_before_anything_runs(
    run_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    results = tmp_path / "results"
    results.mkdir()
    path = results / "demand_scores.csv"
    path.write_text(",".join(DEMAND_SCORE_COLUMNS[:-2]) + "\nan older row\n", encoding="utf-8")
    before = path.read_bytes()
    with pytest.raises(SystemExit):
        command(run_dir, results, SCORED)
    message = capsys.readouterr().err
    assert str(path) in message
    assert "new folder with --results-dir" in message
    assert path.read_bytes() == before
    assert [file.name for file in results.iterdir()] == ["demand_scores.csv"]
    assert not (run_dir / "predictions").exists()

    # Without scores against demand nothing is added to that file, so it is in nobody's way.
    command(run_dir, results)
    assert path.read_bytes() == before


def test_scoring_twice_adds_rows_and_changes_none(run_dir: Path, tmp_path: Path) -> None:
    path = tmp_path / "results" / "demand_scores.csv"
    command(run_dir, tmp_path / "results", SCORED)
    before = path.read_bytes()
    command(run_dir, tmp_path / "results", SCORED, only=["zero"])
    assert path.read_bytes().startswith(before)
    assert read_demand_scores(path)["model"].to_list() == [*FAST, "zero"]


# --- Nothing hidden may reach a forecast ---


def forecasts(run_dir: Path) -> dict[str, bytes]:
    """Every saved forecast as the bytes of its file. The files are then removed."""
    folder = run_dir / "predictions"
    files = {path.name: path.read_bytes() for path in folder.rglob("*.parquet")}
    shutil.rmtree(folder)
    return files


def test_the_forecasts_are_the_same_byte_for_byte_with_and_without_the_hidden_layer(
    run_dir: Path, tmp_path: Path
) -> None:
    methods = ["zero", "seasonal_naive_7", "moving_average_28", "ses", "croston", "tsb"]
    command(run_dir, tmp_path / "off", only=methods)
    off = forecasts(run_dir)
    command(run_dir, tmp_path / "on", SCORED, only=methods)
    on = forecasts(run_dir)
    shutil.rmtree(run_dir / "hidden")
    command(run_dir, tmp_path / "gone", only=methods)
    gone = forecasts(run_dir)
    assert len(off) == len(methods)
    assert off == on == gone


def test_the_hidden_layer_cannot_be_read_until_the_last_forecast_is_made(
    run_dir: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # The hidden files hold rubbish until the last method is asked for its last forecast. If
    # anything reads them before that, polars stops with an error.
    hidden, real = run_dir / "hidden", tmp_path / "real"
    shutil.copytree(hidden, real)
    for path in hidden.iterdir():
        path.write_bytes(b"not a table")
    asked = []

    class PutsItBack(Says):
        def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
            asked.append(self.name)
            if len(asked) == 10:  # two methods, five dates
                shutil.copytree(real, hidden, dirs_exist_ok=True)
            return super().forecast(history, future)

    methods = tuple(PutsItBack(name, {}) for name in ("first", "last"))
    monkeypatch.setattr(synthetic_baselines, "choose_baselines", lambda only: methods)

    # And whenever they are read, every forecast is on disk. That is once for each file of scores.
    read = demand_scores.daily_true_demand
    on_disk = []

    def looks_first(*arguments: object, **options: object) -> pl.DataFrame:
        on_disk.append(sorted(path.stem for path in (run_dir / "predictions").rglob("*.parquet")))
        return read(*arguments, **options)

    monkeypatch.setattr(demand_scores, "daily_true_demand", looks_first)
    command(run_dir, tmp_path / "results", SCORED)
    assert asked == ["first"] * 5 + ["last"] * 5
    assert on_disk == [["first", "last"]] * 2
    assert read_demand_scores(tmp_path / "results" / "demand_scores.csv").height == 2


def test_what_was_wanted_is_not_saved_with_the_forecasts(run_dir: Path, tmp_path: Path) -> None:
    before = {path for path in run_dir.rglob("*") if path.is_file()}
    command(run_dir, tmp_path / "results", SCORED)
    added = {path for path in run_dir.rglob("*") if path.is_file()} - before
    folder = run_dir / "predictions" / "style_color"
    assert added == {folder / f"{name}.parquet" for name in FAST}
    for path in added:
        columns = pl.read_parquet(path).columns
        assert columns == ["fold", "cutoff", "series_id", "date", "y", "y_hat"]


def test_a_run_without_its_hidden_folder_is_refused_before_anything_runs(
    run_dir: Path, tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    shutil.rmtree(run_dir / "hidden")
    with pytest.raises(SystemExit):
        command(run_dir, tmp_path / "results", SCORED)
    message = capsys.readouterr().err
    assert "no hidden folder" in message
    assert SCORED in message
    assert not (tmp_path / "results").exists()
    assert not (run_dir / "predictions").exists()
