"""Each test date's history is what the stores' systems had shown by that morning, and no more.

A sale can be made on one day and keyed in on the next. Its day is then before the cut-off, and
nobody in the store could have seen it in the records yet.
"""

from collections.abc import Sequence
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import polars as pl
import pytest
from test_synthetic_demand_scores import BOOT, DAY_ONE, Shop, ask, save, shop_scenario

from jambo_ml.backtest.run import run_backtest
from jambo_ml.experiments import synthetic_baselines
from jambo_ml.experiments.m5_baselines import choose_baselines
from jambo_ml.experiments.synthetic_baselines import load_run, main, morning_of
from jambo_ml.leaderboard import read_leaderboard
from jambo_ml.models.baselines import Zero
from jambo_ml.simulate import generate
from jambo_ml.simulate.core.interfaces import LateEntry
from jambo_ml.simulate.weekly import daily_sales_table

DAYS = 230  # so the five cut-offs are on days 90, 118, 146, 174 and 202, counted from 0
THIRD_CUTOFF = 146
THE_DAY_BEFORE = THIRD_CUTOFF - 1
WEST = Shop(store_id="store-1", timezone="America/Los_Angeles")


# One sandal every other week, so that no fold comes after four weeks without a single sale.
# It starts on day 6 so that no sandal falls on the day one test shuts the store.
SANDALS = [request for number in range(6, DAYS, 14) for request in ask(number, 1, "sandal")]


def day(number: int) -> date:
    return DAY_ONE + timedelta(days=number)


class Watches(Zero):
    """Forecasts zero, and keeps every history it was shown, by the first day to forecast."""

    def __init__(self) -> None:
        super().__init__()
        self.seen: dict[date, pl.DataFrame] = {}

    def forecast(self, history: pl.DataFrame, future: pl.DataFrame) -> pl.DataFrame:
        self.seen[future["date"].min()] = history
        return super().forecast(history, future)

    def sold(self, cutoff: int, on: int, series: str = BOOT) -> list[float]:
        """What the history of one fold says about one day. Empty if it has no such day."""
        return self.seen[day(cutoff)].filter(series_id=series, date=day(on))["y"].to_list()


@pytest.fixture
def watches(monkeypatch: pytest.MonkeyPatch) -> Watches:
    method = Watches()
    monkeypatch.setattr(synthetic_baselines, "choose_baselines", lambda only: [method])
    return method


def late(minutes: int, *requests: str) -> dict[str, LateEntry]:
    entry = LateEntry(timedelta(minutes=minutes), "written on paper")
    return dict.fromkeys(requests, entry)


@pytest.mark.parametrize("minutes", [0, 30, 120])
def test_a_sale_keyed_in_the_next_morning_is_not_in_the_history_until_the_next_fold(
    tmp_path: Path, watches: Watches, minutes: int
) -> None:
    # Two boots are sold on the last day before the third cut-off. One of them is keyed in on
    # the morning of the cut-off itself, at the opening or after it.
    sold = [*SANDALS, *ask(THE_DAY_BEFORE, 2, "boot")]
    entries = late(minutes, f"boot-{THE_DAY_BEFORE}-1")
    run_dir = save(
        tmp_path, shop_scenario(sold, days=DAYS, late_entries=entries, boot=9, sandal=99)
    )
    main(["--run", str(run_dir), "--results-dir", str(tmp_path / "results")])

    assert [watches.sold(cutoff, THE_DAY_BEFORE) for cutoff in (90, 118, 146, 174, 202)] == [
        [],
        [],
        [1.0],
        [2.0],
        [2.0],
    ]
    # That day was forecast in the fold before, and what sold on it is both boots. A forecast is
    # scored against what happened and not against what was keyed in at the time.
    saved = pl.read_parquet(next(run_dir.rglob("zero.parquet"))).filter(series_id=BOOT)
    assert saved.filter(date=day(THE_DAY_BEFORE)).select("cutoff", "y").rows() == [(day(118), 2.0)]
    assert saved["y"].sum() == 2


def test_the_wait_can_be_longer_when_the_store_is_shut(tmp_path: Path, watches: Watches) -> None:
    # The store is shut on the last day before the cut-off, so the sales of the day before that
    # one are keyed in on the cut-off too.
    sale_day = THE_DAY_BEFORE - 1
    scenario = shop_scenario(
        [*SANDALS, *ask(sale_day, 1, "boot")],
        days=DAYS,
        late_entries=late(0, f"boot-{sale_day}-0"),
        boot=9,
        sandal=99,
    )
    shut = replace(scenario, closed_days=frozenset({day(THE_DAY_BEFORE)}))
    main(["--run", str(save(tmp_path, shut)), "--results-dir", str(tmp_path / "results")])
    assert watches.sold(THIRD_CUTOFF, sale_day) == [0.0]
    assert watches.sold(174, sale_day) == [1.0]


def test_the_moment_is_the_first_opening_of_the_day_in_any_store(
    tmp_path: Path, watches: Watches
) -> None:
    # Toronto opens three hours before Los Angeles. A sale of Toronto that is keyed in between
    # the two openings is an entry of the cut-off day.
    east = [*SANDALS, *ask(THE_DAY_BEFORE, 1, "boot")]
    west = ask(THE_DAY_BEFORE, 1, "boot", zone=WEST.timezone)
    entries = late(60, f"boot-{THE_DAY_BEFORE}-0")
    run_dir = save(
        tmp_path,
        shop_scenario(east, days=DAYS, late_entries=entries, boot=9, sandal=99),
        shop_scenario(west, days=DAYS, store=WEST, boot=9),
    )
    assert morning_of(run_dir, day(THIRD_CUTOFF)) == datetime(2026, 7, 26, 14, tzinfo=UTC)
    main(["--run", str(run_dir), "--results-dir", str(tmp_path / "results")])
    assert watches.sold(THIRD_CUTOFF, THE_DAY_BEFORE) == [0.0]
    # Los Angeles closed at 6 PM on its own clock, long after midnight UTC, and its day is in.
    assert watches.sold(THIRD_CUTOFF, THE_DAY_BEFORE, "store-1|boot|black") == [1.0]


def test_stores_that_never_all_sleep_at_once_are_refused(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    # Toronto opens at 1 AM, which is 10 PM in Los Angeles, where a store is still open.
    run_dir = save(
        tmp_path,
        shop_scenario([], days=DAYS, store=Shop(open_hour=1), boot=1),
        shop_scenario([], days=DAYS, store=replace(WEST, close_hour=23), boot=1),
    )
    with pytest.raises(SystemExit):
        main(["--run", str(run_dir), "--results-dir", str(tmp_path / "results")])
    assert "still open" in capsys.readouterr().err


# --- On generated stores ---


def generated(root: Path, *more: str) -> Path:
    settings = ["--seed", "42", "--stores", "3", "--styles", "4", "--days", "230"]
    where = ["--first-day", "2026-01-05", "--out", str(root), "--run-id", "run"]
    generate.main([*settings, *where, *more])
    return root / "run"


FAST: Sequence[str] = ["naive", "seasonal_naive_7", "moving_average_28", "ses", "croston", "tsb"]


def test_without_late_sales_every_forecast_is_what_it_was_byte_for_byte(tmp_path: Path) -> None:
    run_dir = generated(tmp_path, "--no-late-entries")
    results = tmp_path / "results"
    main(["--run", str(run_dir), "--results-dir", str(results), "--only", ",".join(FAST)])
    run = load_run(run_dir, "style_color")
    for method in choose_baselines(",".join(FAST)):
        # This is how it was done before: one table with everything, split by day.
        before = tmp_path / "before.parquet"
        run_backtest(method, run.data, run.folds).write_parquet(before)
        after = run_dir / "predictions" / "style_color" / f"{method.name}.parquet"
        assert after.read_bytes() == before.read_bytes()
    assert read_leaderboard(results / "leaderboard.csv").height == len(FAST)


def test_a_history_only_ever_lacks_sales_that_were_keyed_in_later(tmp_path: Path) -> None:
    run_dir = generated(tmp_path)
    run = load_run(run_dir, "style_color")
    sales = pl.read_parquet(run_dir / "observed" / "synthetic_observed_sales.parquet")
    assert list(run.histories) == [fold.cutoff for fold in run.folds]
    for cutoff, history in run.histories.items():
        moment = morning_of(run_dir, cutoff)
        waiting = sales.filter(pl.col("day") < cutoff, pl.col("available_at") >= moment)
        complete = run.data.filter(pl.col("date") < cutoff)
        assert complete["y"].sum() - history["y"].sum() == waiting["units"].sum()
        assert history.drop("y").equals(complete.drop("y"))
        assert (history["y"] <= complete["y"]).all()
    assert run.data["y"].sum() == daily_sales_table(run_dir, level="style_color")["y"].sum()
