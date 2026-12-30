"""The sales tables a forecast is tested on, made from the observed layer of a saved run."""

import shutil
from collections.abc import Sequence
from dataclasses import replace
from datetime import UTC, date, datetime, timedelta
from pathlib import Path
from typing import get_args

import polars as pl
import pytest
from sim_fixture import (
    DAY_ONE,
    DAY_THREE,
    DAY_TWO,
    SIZE_8,
    SIZE_9,
    FixtureStore,
    at,
    two_size_store,
)
from test_sim_catalog import boot

from jambo_ml.backtest.folds import make_folds
from jambo_ml.backtest.run import run_backtest
from jambo_ml.backtest.table import check_sales_table
from jambo_ml.models.baselines import MovingAverage28
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.interfaces import Request, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.storage.parquet import read_observed, run_to_disk, write_run
from jambo_ml.simulate.weekly import Level, daily_sales_table, weekly_sales_table

SIZE_10 = "boot-black-10"
BOOT = "store-0|boot|black"


def boot_store(
    *,
    days: int = 1,
    units: tuple[int, int] = (1, 1),
    requests: Sequence[Request] | None = None,
    store: FixtureStore | None = None,
    size_10_launch: date | None = None,
    size_10_style: str = "boot",
    launched: date = DAY_ONE,
) -> StoreScenario:
    """The two-size store with its catalog. It can also have a size 10 that launches later."""
    plain = two_size_store(
        store=store, days=days, size_8_units=units[0], size_9_units=units[1], requests=requests
    )
    variants = [
        replace(boot("8", 0, SIZE_8), launch_day=launched),
        replace(boot("9", 1, SIZE_9), launch_day=launched),
    ]
    opening, prices = dict(plain.opening_units), dict(plain.price_cents)
    if size_10_launch is not None:
        size_10 = boot("10", 2, SIZE_10)
        variants.append(replace(size_10, style_id=size_10_style, launch_day=size_10_launch))
        opening[SIZE_10], prices[SIZE_10] = 1, 12000
    return replace(
        plain,
        opening_units=opening,
        price_cents=prices,
        variants=tuple(variants),
        launch_day={variant.variant_id: variant.launch_day for variant in variants},
    )


def run(*scenarios: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=scenarios, code_revision="test")


def save(root: Path, *scenarios: StoreScenario) -> Path:
    return write_run(run(*scenarios), root)


def buy(name: str, day: date, variant_id: str = SIZE_8, hour: int = 12) -> Request:
    return Request(name, at(day, hour), variant_id)


def in_days(count: int) -> date:
    return DAY_ONE + timedelta(days=count)


@pytest.fixture(scope="module")
def generated(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Two generated stores over ten whole weeks. January 5, 2026 is a Monday."""
    first_day, options = date(2026, 1, 5), WorldOptions()
    return run_to_disk(
        run_id="generated",
        seed=42,
        scenarios=[world_store(42, index, first_day, 70, options) for index in (0, 1)],
        root=tmp_path_factory.mktemp("runs"),
    )


# --- One row per series and day ---


def test_every_variant_has_a_row_for_every_day_with_zero_when_nothing_sold(tmp_path: Path) -> None:
    table = daily_sales_table(save(tmp_path, boot_store(days=2)), level="variant")
    assert table.rows() == [
        (f"store-0|{SIZE_8}", DAY_ONE, 1.0),
        (f"store-0|{SIZE_8}", DAY_TWO, 0.0),
        (f"store-0|{SIZE_9}", DAY_ONE, 1.0),
        (f"store-0|{SIZE_9}", DAY_TWO, 0.0),
    ]
    assert table.columns == ["series_id", "date", "y"]
    check_sales_table(table)


def test_a_style_and_colour_adds_its_sizes_together(tmp_path: Path) -> None:
    table = daily_sales_table(save(tmp_path, boot_store(days=2)), level="style_color")
    assert table.rows() == [(BOOT, DAY_ONE, 2.0), (BOOT, DAY_TWO, 0.0)]
    check_sales_table(table)


def test_a_variant_starts_on_its_launch_day(tmp_path: Path) -> None:
    run_dir = save(tmp_path, boot_store(days=3, size_10_launch=DAY_TWO))
    dates = daily_sales_table(run_dir, level="variant").group_by("series_id").agg(pl.col("date"))
    by_series = {name: days for name, days in dates.rows()}
    assert by_series[f"store-0|{SIZE_10}"] == [DAY_TWO, DAY_THREE]
    assert by_series[f"store-0|{SIZE_8}"] == [DAY_ONE, DAY_TWO, DAY_THREE]
    # A style and colour starts with the first of its sizes.
    assert daily_sales_table(run_dir, level="style_color")["date"].to_list() == [
        DAY_ONE,
        DAY_TWO,
        DAY_THREE,
    ]


def test_a_variant_launched_before_the_run_starts_on_the_runs_first_day(tmp_path: Path) -> None:
    table = daily_sales_table(
        save(tmp_path, boot_store(launched=DAY_ONE - timedelta(days=90))), level="variant"
    )
    assert table["date"].unique().to_list() == [DAY_ONE]


def test_a_variant_that_launches_after_the_run_has_no_rows(tmp_path: Path) -> None:
    table = daily_sales_table(save(tmp_path, boot_store(size_10_launch=DAY_THREE)), level="variant")
    assert table["series_id"].unique().sort().to_list() == [
        f"store-0|{SIZE_8}",
        f"store-0|{SIZE_9}",
    ]


def test_a_sale_belongs_to_the_day_on_the_stores_own_calendar(tmp_path: Path) -> None:
    zone = "America/Los_Angeles"
    store = FixtureStore(timezone=zone, close_hour=21)
    # 8 PM in Los Angeles is already the next day in UTC.
    evening = Request("late", at(DAY_ONE, 20, timezone=zone), SIZE_8)
    assert evening.at.date() == DAY_TWO
    run_dir = save(tmp_path, boot_store(days=2, store=store, requests=[evening]))
    table = daily_sales_table(run_dir, level="style_color")
    assert table.rows() == [(BOOT, DAY_ONE, 1.0), (BOOT, DAY_TWO, 0.0)]


def test_the_same_variant_in_two_stores_is_two_series(tmp_path: Path) -> None:
    other = FixtureStore(store_id="store-1")
    run_dir = save(tmp_path, boot_store(), boot_store(store=other, requests=[]))
    table = daily_sales_table(run_dir, level="style_color")
    assert table.rows() == [(BOOT, DAY_ONE, 2.0), ("store-1|boot|black", DAY_ONE, 0.0)]


def test_a_level_that_does_not_exist_is_refused(tmp_path: Path) -> None:
    run_dir = save(tmp_path, boot_store())
    with pytest.raises(ValueError, match="level"):
        daily_sales_table(run_dir, level="size")  # type: ignore[arg-type]


def test_a_run_whose_sales_are_not_in_the_catalog_is_refused(tmp_path: Path) -> None:
    run_dir = save(tmp_path, two_size_store())  # this one has no catalog
    with pytest.raises(ValueError, match="catalog"):
        daily_sales_table(run_dir, level="variant")


# --- What was known at a cutoff ---


def test_the_cutoffs_own_day_and_later_days_are_left_out(tmp_path: Path) -> None:
    requests = [buy("r1", DAY_ONE), buy("r2", DAY_TWO), buy("r3", DAY_THREE)]
    run_dir = save(tmp_path, boot_store(days=3, units=(5, 5), requests=requests))
    # At 3 PM on day two, one sale of that day is in. The day is not over, so it is not a row.
    for hour in (0, 9, 15):
        table = daily_sales_table(run_dir, level="style_color", cutoff=at(DAY_TWO, hour))
        assert table.rows() == [(BOOT, DAY_ONE, 1.0)]


def test_a_day_counts_from_the_moment_its_closing_stock_count_is_in(tmp_path: Path) -> None:
    # The observed layer does not say which time zone a store is in, so the closing count is
    # what tells a finished day from one that is still going.
    run_dir = save(tmp_path, boot_store(days=2))
    closing = at(DAY_ONE, 18)
    assert daily_sales_table(run_dir, level="variant", cutoff=closing).is_empty()
    just_after = closing + timedelta(microseconds=1)
    table = daily_sales_table(run_dir, level="style_color", cutoff=just_after)
    assert table.rows() == [(BOOT, DAY_ONE, 2.0)]


def test_a_sale_counts_only_if_it_was_available_strictly_before_the_cutoff(tmp_path: Path) -> None:
    result = run(boot_store(days=2, requests=[buy("r1", DAY_ONE)]))
    reached_the_records = at(DAY_TWO, 9)
    (sale,) = result.observed.sales
    late = replace(
        result,
        observed=replace(result.observed, sales=(replace(sale, available_at=reached_the_records),)),
    )
    run_dir = write_run(late, tmp_path)

    def units(cutoff: datetime) -> list[float]:
        return daily_sales_table(run_dir, level="style_color", cutoff=cutoff)["y"].to_list()

    assert units(reached_the_records) == [0.0]
    assert units(reached_the_records + timedelta(microseconds=1)) == [1.0]


def test_a_cutoff_before_the_first_day_ends_gives_an_empty_table(tmp_path: Path) -> None:
    run_dir = save(tmp_path, boot_store(days=2))
    daily = daily_sales_table(run_dir, level="variant", cutoff=at(DAY_ONE, 9))
    assert daily.is_empty()
    check_sales_table(daily)
    assert weekly_sales_table(run_dir, cutoff=at(DAY_ONE, 9)).is_empty()


def test_a_cutoff_without_a_time_zone_is_refused(tmp_path: Path) -> None:
    run_dir = save(tmp_path, boot_store())
    naive = datetime(2026, 3, 3, 9)  # noqa: DTZ001
    with pytest.raises(ValueError, match="UTC"):
        daily_sales_table(run_dir, level="variant", cutoff=naive)
    with pytest.raises(ValueError, match="UTC"):
        weekly_sales_table(run_dir, cutoff=naive)


# --- Weeks ---


def test_a_week_holds_its_units_its_money_and_its_days_in_stock(tmp_path: Path) -> None:
    # Two size 8s. One sells on Monday, one on Thursday, so the shelf is empty from Thursday on.
    requests = [buy("r1", DAY_ONE), buy("r2", in_days(3))]
    run_dir = save(tmp_path, boot_store(days=7, units=(2, 0), requests=requests))
    assert weekly_sales_table(run_dir).to_dicts() == [
        {
            "series_id": BOOT,
            "week_start": DAY_ONE,
            "y": 2.0,
            "paid_cents": 24000,
            "days_on_offer": 7,
            "days_in_stock": 3,
        }
    ]


def test_one_size_in_stock_is_enough_for_the_day_to_count(tmp_path: Path) -> None:
    requests = [buy("r1", DAY_ONE)]
    run_dir = save(tmp_path, boot_store(days=7, units=(1, 1), requests=requests))
    assert weekly_sales_table(run_dir)["days_in_stock"].to_list() == [7]


def test_only_whole_weeks_that_start_on_a_monday_are_kept(tmp_path: Path) -> None:
    # Wednesday March 4 to Tuesday March 17: only the week of March 9 is whole.
    wednesday = DAY_THREE
    requests = [buy("r1", wednesday), buy("r2", date(2026, 3, 10)), buy("r3", date(2026, 3, 16))]
    scenario = boot_store(days=14, units=(5, 0), requests=requests, launched=wednesday)
    table = weekly_sales_table(save(tmp_path, replace(scenario, first_day=wednesday)))
    assert table.select("week_start", "y").rows() == [(date(2026, 3, 9), 1.0)]


def test_the_week_of_a_cutoff_is_not_whole_yet(tmp_path: Path) -> None:
    requests = [buy("r1", DAY_ONE), buy("r2", in_days(7))]
    run_dir = save(tmp_path, boot_store(days=14, units=(5, 0), requests=requests))
    last_sunday = in_days(13)
    assert weekly_sales_table(run_dir)["week_start"].to_list() == [DAY_ONE, in_days(7)]
    table = weekly_sales_table(run_dir, cutoff=at(last_sunday, 12))
    assert table["week_start"].to_list() == [DAY_ONE]


def test_a_launch_in_the_middle_of_a_week_says_how_many_days_it_was_on_offer(
    tmp_path: Path,
) -> None:
    scenario = boot_store(days=14, requests=[], size_10_launch=in_days(3), size_10_style="new boot")
    table = weekly_sales_table(save(tmp_path, scenario))
    table = table.filter(series_id="store-0|new boot|black")
    assert table.select("week_start", "days_on_offer", "days_in_stock").rows() == [
        (DAY_ONE, 4, 4),
        (in_days(7), 7, 7),
    ]


def test_a_week_with_a_missing_snapshot_has_unknown_days_in_stock(tmp_path: Path) -> None:
    result = run(boot_store(days=14, requests=[]))
    snapshots = result.observed.snapshots
    lost = next(s for s in snapshots if s.day == DAY_THREE and s.variant_id == SIZE_9)
    kept = tuple(s for s in snapshots if s != lost)
    run_dir = write_run(
        replace(result, observed=replace(result.observed, snapshots=kept)), tmp_path
    )
    assert weekly_sales_table(run_dir)["days_in_stock"].to_list() == [None, 7]


# --- Nothing but the observed layer ---


def test_the_tables_need_nothing_but_the_observed_folder(generated: Path, tmp_path: Path) -> None:
    copy = tmp_path / "copy"
    shutil.copytree(generated, copy)
    shutil.rmtree(copy / "hidden")
    (copy / "manifest.json").unlink()
    cutoff = datetime(2026, 2, 10, 12, tzinfo=UTC)
    for moment in (None, cutoff):
        for level in get_args(Level):
            full = daily_sales_table(generated, level=level, cutoff=moment)
            assert not full.is_empty()
            assert daily_sales_table(copy, level=level, cutoff=moment).equals(full)
        weekly = weekly_sales_table(generated, cutoff=moment)
        assert not weekly.is_empty()
        assert weekly_sales_table(copy, cutoff=moment).equals(weekly)


# --- Generated stores ---


def test_no_generated_sale_is_lost_on_the_way_to_the_tables(generated: Path) -> None:
    sales = read_observed(generated).sales
    units, paid = sum(sale.units for sale in sales), sum(sale.paid_cents for sale in sales)
    assert units > 0
    for level in get_args(Level):
        table = daily_sales_table(generated, level=level)
        check_sales_table(table)
        assert table["y"].sum() == units
    weekly = weekly_sales_table(generated)
    assert (weekly["y"].sum(), weekly["paid_cents"].sum()) == (units, paid)
    assert (weekly["week_start"].dt.weekday() == 1).all()
    assert weekly["days_on_offer"].is_between(1, 7).all()
    assert (weekly["days_in_stock"] <= weekly["days_on_offer"]).all()


def test_a_later_cutoff_only_adds_days(generated: Path) -> None:
    early = datetime(2026, 2, 10, 12, tzinfo=UTC)
    whole = daily_sales_table(generated, level="style_color")
    seen = daily_sales_table(generated, level="style_color", cutoff=early)
    assert seen["date"].max() < date(2026, 2, 10)
    assert seen.equals(whole.filter(pl.col("date") <= seen["date"].max()))


def test_a_baseline_runs_on_the_generated_daily_table(generated: Path) -> None:
    table = daily_sales_table(generated, level="style_color")
    folds = make_folds(table["date"].max(), horizon=7, n_folds=2)
    results = run_backtest(MovingAverage28(), table, folds)
    assert results["fold"].unique().sort().to_list() == [0, 1]
    assert results["y_hat"].is_finite().all()
    assert (results["y_hat"] >= 0).all()
    assert results["y_hat"].sum() > 0
