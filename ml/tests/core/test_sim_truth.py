"""The answer key: what shoppers really wanted, per style, colour and week."""

from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, DAY_TWO, SIZE_8, SIZE_9, FixtureStore, at, two_size_store
from test_sim_weekly import BOOT, SIZE_10, boot_store, buy, in_days, save

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.core.interfaces import Request
from jambo_ml.simulate.storage.parquet import read_hidden, run_to_disk
from jambo_ml.simulate.truth import weekly_true_demand
from jambo_ml.simulate.weekly import weekly_sales_table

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
