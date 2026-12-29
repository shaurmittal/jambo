"""The answer key: what shoppers really wanted, per week and per day."""

import shutil
from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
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
from test_sim_weekly import BOOT, SIZE_10, boot_store, buy, in_days, save

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.core.interfaces import Request
from jambo_ml.simulate.storage.parquet import read_hidden, run_to_disk
from jambo_ml.simulate.truth import daily_true_demand, has_answer_key, weekly_true_demand
from jambo_ml.simulate.weekly import Level, daily_sales_table, weekly_sales_table

KEYS = ["series_id", "week_start"]


@pytest.fixture(scope="module")
def generated(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Two generated stores over three whole weeks. January 5, 2026 is a Monday."""
    return run_to_disk(
        run_id="generated",
        seed=42,
        scenarios=[world_store(42, index, date(2026, 1, 5), 21) for index in (0, 1)],
        root=tmp_path_factory.mktemp("runs"),
    )


def test_three_shoppers_for_one_shoe_leave_one_served_one_switched_one_lost(
    tmp_path: Path,
) -> None:
    # Three want size 8 and there is one of each size. The second also takes a size 9.
    assert weekly_true_demand(save(tmp_path, boot_store(days=7))).to_dicts() == [
        {
            "series_id": BOOT,
            "week_start": DAY_ONE,
            "first_choice_requests": 3,
            "got_first_choice": 1,
            "took_something_else": 1,
            "left_with_nothing": 1,
            "exchange_requests": 0,
        }
    ]


def test_demand_belongs_to_the_product_asked_for_not_the_one_bought(tmp_path: Path) -> None:
    # Size 10 is another style here. The shopper wanted a boot and bought that instead.
    request = Request("r1", at(DAY_ONE, 12), SIZE_8, alternatives=(SIZE_10,))
    scenario = boot_store(
        days=7, units=(0, 0), requests=[request], size_10_launch=DAY_ONE, size_10_style="clog"
    )
    run_dir = save(tmp_path, scenario)
    demand = weekly_true_demand(run_dir).select("series_id", "first_choice_requests")
    assert demand.rows() == [(BOOT, 1), ("store-0|clog|black", 0)]
    sales = weekly_sales_table(run_dir).select("series_id", "y")
    assert sales.rows() == [(BOOT, 0.0), ("store-0|clog|black", 1.0)]


def test_a_request_belongs_to_the_week_on_the_stores_own_calendar(tmp_path: Path) -> None:
    zone = "America/Los_Angeles"
    store = FixtureStore(timezone=zone, close_hour=21)
    # 8 PM on Sunday in Los Angeles is already Monday in UTC.
    sunday = in_days(6)
    request = Request("late", at(sunday, 20, timezone=zone), SIZE_8)
    assert request.at.date() == in_days(7)
    run_dir = save(tmp_path, boot_store(days=14, store=store, requests=[request]))
    demand = weekly_true_demand(run_dir)
    assert demand.select("week_start", "first_choice_requests").rows() == [
        (DAY_ONE, 1),
        (in_days(7), 0),
    ]


def test_each_store_uses_its_own_time_zone(tmp_path: Path) -> None:
    # The same instant: 10:30 PM on Sunday in one store, 1:30 AM on Monday in the other.
    west = FixtureStore("store-0", timezone="America/Los_Angeles", open_hour=0, close_hour=23)
    east = FixtureStore("store-1", timezone="America/Toronto", open_hour=0, close_hour=23)
    instant = at(in_days(7), 1, 30)
    stores = [
        boot_store(days=14, store=store, requests=[Request("r1", instant, SIZE_8)])
        for store in (west, east)
    ]
    demand = weekly_true_demand(save(tmp_path, *stores))
    assert demand.filter(first_choice_requests=1).select(KEYS).rows() == [
        ("store-0|boot|black", DAY_ONE),
        ("store-1|boot|black", in_days(7)),
    ]


def test_a_week_the_run_only_partly_covers_is_left_out(tmp_path: Path) -> None:
    requests = [buy("r1", DAY_TWO), buy("r2", in_days(8), SIZE_9)]
    demand = weekly_true_demand(save(tmp_path, boot_store(days=10, requests=requests)))
    assert demand.select("week_start", "first_choice_requests").rows() == [(DAY_ONE, 1)]


def test_a_run_without_a_catalog_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="catalog"):
        weekly_true_demand(save(tmp_path, replace(two_size_store(), days=7)))


def test_every_generated_request_is_counted_once_and_has_one_ending(generated: Path) -> None:
    demand = weekly_true_demand(generated)
    outcomes = read_hidden(generated).outcomes
    assert demand["first_choice_requests"].sum() == len(outcomes) > 0
    assert demand["took_something_else"].sum() == sum(o.substituted for o in outcomes) > 0
    assert demand["left_with_nothing"].sum() == sum(o.walked_away for o in outcomes) > 0
    endings = demand.select("got_first_choice", "took_something_else", "left_with_nothing")
    assert endings.sum_horizontal().to_list() == demand["first_choice_requests"].to_list()


def test_the_answer_key_lines_up_with_the_sales_table_row_for_row(generated: Path) -> None:
    demand, sales = weekly_true_demand(generated), weekly_sales_table(generated)
    assert demand.select(KEYS).equals(sales.select(KEYS))
    both = sales.join(demand, on=KEYS, validate="1:1")
    # What sold is the first choices that were met, plus shoppers who came from another product.
    assert (both["got_first_choice"] <= both["y"]).all()
    assert (both["got_first_choice"] <= both["first_choice_requests"]).all()
    assert both["y"].sum() == both["got_first_choice"].sum() + both["took_something_else"].sum()


# --- Per day ---


def wanted(run_dir: Path, level: Level) -> list[tuple[str, date, int]]:
    demand = daily_true_demand(run_dir, level=level)
    assert demand["exchange_requests"].sum() == 0  # see test_sim_exchanges.py
    return demand.drop("exchange_requests").rows()


def ask_earlier(run_dir: Path, days: int) -> None:
    """Move every request of a saved run back. The simulator refuses to make such a run."""
    path = run_dir / "hidden" / "synthetic_hidden_outcomes.parquet"
    pl.read_parquet(path).with_columns(pl.col("at").dt.offset_by(f"-{days}d")).write_parquet(path)


def test_shoppers_who_got_nothing_count_on_the_day_they_asked(tmp_path: Path) -> None:
    # The shelf is empty. Three ask for size 8 and two for size 9, and nobody buys anything.
    requests = [
        *(buy(f"r{n}", DAY_TWO, hour=11 + n) for n in range(3)),
        *(buy(f"s{n}", DAY_TWO, SIZE_9, hour=11 + n) for n in range(2)),
    ]
    run_dir = save(tmp_path, boot_store(days=3, units=(0, 0), requests=requests))
    assert daily_sales_table(run_dir, level="variant")["y"].sum() == 0
    assert wanted(run_dir, "variant") == [
        (f"store-0|{SIZE_8}", DAY_ONE, 0),
        (f"store-0|{SIZE_8}", DAY_TWO, 3),
        (f"store-0|{SIZE_8}", DAY_THREE, 0),
        (f"store-0|{SIZE_9}", DAY_ONE, 0),
        (f"store-0|{SIZE_9}", DAY_TWO, 2),
        (f"store-0|{SIZE_9}", DAY_THREE, 0),
    ]
    assert wanted(run_dir, "style_color") == [
        (BOOT, DAY_ONE, 0),
        (BOOT, DAY_TWO, 5),
        (BOOT, DAY_THREE, 0),
    ]


def test_a_shopper_who_switched_counts_for_what_they_asked_for_first(tmp_path: Path) -> None:
    # One of each size. Three want size 8, and the second takes the size 9 instead.
    run_dir = save(tmp_path, boot_store())
    assert daily_sales_table(run_dir, level="variant")["y"].to_list() == [1.0, 1.0]
    assert wanted(run_dir, "variant") == [
        (f"store-0|{SIZE_8}", DAY_ONE, 3),
        (f"store-0|{SIZE_9}", DAY_ONE, 0),
    ]


def test_a_request_belongs_to_the_day_on_its_own_stores_calendar(tmp_path: Path) -> None:
    # The same instant: 10:30 PM on Monday in one store, 1:30 AM on Tuesday in the other.
    west = FixtureStore("store-0", timezone="America/Los_Angeles", open_hour=0, close_hour=23)
    east = FixtureStore("store-1", timezone="America/Toronto", open_hour=0, close_hour=23)
    instant = at(DAY_TWO, 1, 30)
    stores = [
        boot_store(days=2, store=store, requests=[Request("r1", instant, SIZE_8)])
        for store in (west, east)
    ]
    assert wanted(save(tmp_path, *stores), "style_color") == [
        ("store-0|boot|black", DAY_ONE, 1),
        ("store-0|boot|black", DAY_TWO, 0),
        ("store-1|boot|black", DAY_ONE, 0),
        ("store-1|boot|black", DAY_TWO, 1),
    ]


def test_the_daily_answer_key_has_the_rows_of_the_sales_table(generated: Path) -> None:
    outcomes = read_hidden(generated).outcomes
    for level in get_args(Level):
        demand, sales = (
            daily_true_demand(generated, level=level),
            daily_sales_table(generated, level=level),
        )
        assert demand.select("series_id", "date").equals(sales.select("series_id", "date"))
        asked = ["first_choice_requests", "exchange_requests"]
        assert demand.columns == ["series_id", "date", *asked]
        assert demand["first_choice_requests"].sum() == len(outcomes) > sales["y"].sum() > 0
    # Per variant and over all days, against a count that does not go through the tables.
    asked = Counter(f"{o.store_id}|{o.first_choice}" for o in outcomes)
    totals = (
        daily_true_demand(generated, level="variant")
        .group_by("series_id")
        .agg(pl.col("first_choice_requests").sum())
        .filter(pl.col("first_choice_requests") > 0)
    )
    assert dict(totals.rows()) == asked


def test_the_days_add_up_to_the_weeks(generated: Path) -> None:
    by_week = (
        daily_true_demand(generated, level="style_color")
        .group_by("series_id", week_start=pl.col("date").dt.truncate("1w"))
        .agg(daily=pl.col("first_choice_requests").sum())
    )
    # A product that launched in the middle of a week still has that week.
    both = weekly_true_demand(generated).join(by_week, on=KEYS, validate="1:1")
    assert both.height == by_week.height
    assert both["daily"].to_list() == both["first_choice_requests"].to_list()


@pytest.mark.parametrize("level", get_args(Level))
def test_a_request_for_something_not_yet_on_offer_is_refused_by_the_simulator(
    tmp_path: Path, level: Level
) -> None:
    # Size 10 comes out on day three. The boot itself is on offer from day one.
    early = [buy("early", DAY_ONE, SIZE_10)]
    with pytest.raises(ValueError, match="does not offer"):
        save(tmp_path, boot_store(days=3, requests=early, size_10_launch=DAY_THREE))

    # And if a run ever holds one, the answer key says so and does not leave it out.
    run_dir = save(
        tmp_path,
        boot_store(days=3, requests=[buy("r1", DAY_THREE, SIZE_10)], size_10_launch=DAY_THREE),
    )
    ask_earlier(run_dir, days=1)
    with pytest.raises(ValueError, match=f"asked for {SIZE_10} on 2026-03-03.*not on offer"):
        daily_true_demand(run_dir, level=level)


def test_a_request_on_a_day_outside_the_run_is_refused(tmp_path: Path) -> None:
    # Launched long ago, so only the calendar of the run can tell that the day is wrong.
    launched = DAY_ONE - timedelta(days=90)
    run_dir = save(tmp_path, boot_store(requests=[buy("r1", DAY_ONE)], launched=launched))
    ask_earlier(run_dir, days=7)
    with pytest.raises(ValueError, match="2026-02-23.*not on offer"):
        daily_true_demand(run_dir, level="style_color")


def test_the_daily_answer_key_refuses_a_run_without_a_catalog(tmp_path: Path) -> None:
    run_dir = save(tmp_path, two_size_store(requests=[buy("r1", DAY_ONE)], size_8_units=0))
    with pytest.raises(ValueError, match="catalog"):
        daily_true_demand(run_dir, level="variant")


def test_a_level_that_does_not_exist_is_refused(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="level"):
        daily_true_demand(save(tmp_path, boot_store()), level="size")  # type: ignore[arg-type]


def test_a_run_has_an_answer_key_only_with_its_hidden_folder(tmp_path: Path) -> None:
    run_dir = save(tmp_path, boot_store())
    assert has_answer_key(run_dir)
    shutil.rmtree(run_dir / "hidden")
    assert not has_answer_key(run_dir)
