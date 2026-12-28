"""The simple methods give the numbers we get by hand, and none of them sees the future."""

import json
from datetime import date, timedelta

import numpy as np
import polars as pl
import pytest
from polars.testing import assert_frame_equal

from jambo_ml.backtest.folds import make_folds
from jambo_ml.backtest.run import Forecaster, run_backtest
from jambo_ml.leaderboard import settings_to_json
from jambo_ml.models.baselines import (
    ALL_BASELINES,
    AutoEts7,
    Croston,
    MovingAverage28,
    MovingAverage28Weekend,
    Naive,
    SeasonalNaive7,
    SeasonalNaive364,
    Ses,
    Tsb,
    WeekdayAverage4w,
    Zero,
)

# A Monday. Histories end the day before, on Sunday, March 1.
CUTOFF = date(2026, 3, 2)


def history(**products: list[float]) -> pl.DataFrame:
    """The past sales of each product, one number a day, ending the day before CUTOFF."""
    return pl.concat(
        pl.DataFrame(
            {
                "series_id": [name] * len(sales),
                "date": [CUTOFF - timedelta(days=len(sales) - n) for n in range(len(sales))],
                "y": [float(value) for value in sales],
            }
        )
        for name, sales in products.items()
    )


def forecast(method: Forecaster, past: pl.DataFrame, days: int) -> dict[str, list[float]]:
    """Forecast `days` days from CUTOFF. Returns each product's numbers in the order of the days."""
    names = past["series_id"].unique().sort().to_list()
    answer = method.forecast(past, future(names, days)).sort("series_id", "date")
    return {name: answer.filter(pl.col("series_id") == name)["y_hat"].to_list() for name in names}


def future(names: list[str], days: int) -> pl.DataFrame:
    rows = [(name, CUTOFF + timedelta(days=n)) for name in names for n in range(days)]
    return pl.DataFrame(rows, schema={"series_id": pl.String, "date": pl.Date}, orient="row")


# --- Copying a past day ---


def test_zero_forecasts_nothing_at_all() -> None:
    assert forecast(Zero(), history(boot=[5, 6, 7]), 3) == {"boot": [0, 0, 0]}


def test_naive_repeats_the_last_day_of_each_product() -> None:
    past = history(boot=[5, 6, 7], sandal=[1, 9, 2])
    assert forecast(Naive(), past, 3) == {"boot": [7, 7, 7], "sandal": [2, 2, 2]}


def test_seasonal_naive_7_repeats_the_last_week_weekday_for_weekday() -> None:
    # The week before last sold 100 a day and must not matter. Last week, Monday to Sunday,
    # sold 1 to 7. The forecast starts on a Monday, so 28 days are that week four times.
    past = history(boot=[100] * 7 + [1, 2, 3, 4, 5, 6, 7])
    assert forecast(SeasonalNaive7(), past, 28) == {"boot": [1, 2, 3, 4, 5, 6, 7] * 4}


def test_seasonal_naive_7_uses_the_last_day_when_there_is_no_full_week() -> None:
    assert forecast(SeasonalNaive7(), history(boot=[1, 2, 3]), 8) == {"boot": [3] * 8}


def test_seasonal_naive_364_takes_the_day_exactly_364_days_earlier() -> None:
    # 400 days that sold 0, 1, 2, ... 399. The cut-off would be day 400, and 400 - 364 = 36.
    # The next days follow on: 37, 38 and so on.
    result = forecast(SeasonalNaive364(), history(boot=list(range(400))), 28)
    assert result == {"boot": list(range(36, 64))}


def test_seasonal_naive_364_falls_back_to_last_week_for_a_young_product() -> None:
    # With 364 days, the first day of the history is exactly 364 days before the cut-off.
    # With 363 there is no such day. That product repeats its last week, days 356 to 362.
    past = history(old=list(range(364)), young=list(range(363)))
    result = forecast(SeasonalNaive364(), past, 8)
    assert result["old"] == [0, 1, 2, 3, 4, 5, 6, 7]
    assert result["young"] == [356, 357, 358, 359, 360, 361, 362, 356]


# --- Averages of past days ---


def test_moving_average_28_is_the_average_of_the_last_28_days() -> None:
    # The two days of 1000 are older than 28 days. The average of 1 to 28 is 14.5.
    past = history(boot=[1000, 1000, *range(1, 29)])
    assert forecast(MovingAverage28(), past, 2) == {"boot": [14.5, 14.5]}


def test_moving_average_28_uses_every_day_of_a_short_history() -> None:
    # (1 + 2 + 6) / 3 = 3
    assert forecast(MovingAverage28(), history(boot=[1, 2, 6]), 2) == {"boot": [3, 3]}


def test_weekday_average_4w_averages_each_weekday_on_its_own() -> None:
    # Five weeks, Monday to Sunday. The oldest is out of reach. In the other four, Mondays
    # sold 10, 20, 30, 40 (average 25), Tuesdays 11, 21, 31, 41 (average 26), and so on.
    weeks = [[week * 10 + day for day in range(7)] for week in (1, 2, 3, 4)]
    past = history(boot=[1000] * 7 + sum(weeks, []))
    assert forecast(WeekdayAverage4w(), past, 9) == {"boot": [25, 26, 27, 28, 29, 30, 31, 25, 26]}


def test_weekday_average_4w_fills_a_weekday_it_never_saw_with_the_overall_average() -> None:
    # Friday 1, Saturday 2, Sunday 6. The average of all three is 3, used for Monday to Thursday.
    past = history(boot=[1, 2, 6])
    assert forecast(WeekdayAverage4w(), past, 7) == {"boot": [3, 3, 3, 3, 1, 2, 6]}


# --- The last 28 days, with one number per store for weekends ---


def in_stores(past: pl.DataFrame, **stores: str) -> pl.DataFrame:
    """The same history, with the store each product is in."""
    return past.with_columns(store_id=pl.col("series_id").replace_strict(stores))


def test_weekends_are_as_much_busier_as_they_were() -> None:
    # Four weeks, Monday to Sunday: 10 on a weekday and 30 on a weekend day.
    past = history(boot=([10] * 5 + [30] * 2) * 4)
    result = forecast(MovingAverage28Weekend(), past, 8)["boot"]
    assert result == pytest.approx([10] * 5 + [30] * 2 + [10])


def test_the_weekend_comes_from_every_day_so_far_and_the_level_from_the_last_28() -> None:
    # Four weeks of 10 every day, then four with 30 on a weekend day. Over all eight a weekday sold
    # 10 and a weekend day 20, so an average day 90/7: a weekday is 7/9 of it and a weekend day
    # 14/9. How much the boot sells is from the last four weeks alone: 110 a week.
    past = history(boot=[10] * 28 + ([10] * 5 + [30] * 2) * 4)
    result = forecast(MovingAverage28Weekend(), past, 7)["boot"]
    assert result == pytest.approx([110 / 7 * 7 / 9] * 5 + [110 / 7 * 14 / 9] * 2)
    # So an old level is forgotten, and only the shape of its weeks stays.
    past = history(boot=([100] * 5 + [300] * 2) * 4 + ([10] * 5 + [30] * 2) * 4)
    result = forecast(MovingAverage28Weekend(), past, 7)["boot"]
    assert result == pytest.approx([10] * 5 + [30] * 2)


def test_a_store_that_was_shut_for_28_days_keeps_its_weekend_and_sells_nothing() -> None:
    past = history(boot=([10] * 5 + [30] * 2) * 4 + [0] * 28)
    assert forecast(MovingAverage28Weekend(), past, 7) == {"boot": [0] * 7}


def test_every_item_of_a_store_gets_the_stores_weekend_and_not_its_own() -> None:
    # The boot sells on weekdays only and the sandal on weekends only. Together the store sells
    # 2 on a weekday (1 boot of 2) and 4 on a weekend day, so 18 a week: a weekday is 2 / (18/7)
    # = 7/9 of an average day and a weekend day 14/9.
    past = history(boot=([2] * 5 + [0] * 2) * 4, sandal=([0] * 5 + [4] * 2) * 4)
    result = forecast(MovingAverage28Weekend(), past, 7)
    boot, sandal = 10 / 7, 8 / 7  # a day, on average
    assert result["boot"] == pytest.approx([boot * 7 / 9] * 5 + [boot * 14 / 9] * 2)
    assert result["sandal"] == pytest.approx([sandal * 7 / 9] * 5 + [sandal * 14 / 9] * 2)


def test_each_store_has_a_weekend_of_its_own() -> None:
    # The mall is busy on weekends and the office street is closed.
    past = in_stores(
        history(boot=([10] * 5 + [30] * 2) * 4, clog=([14] * 5 + [0] * 2) * 4),
        boot="mall",
        clog="office",
    )
    result = forecast(MovingAverage28Weekend(), past, 7)
    assert result["boot"] == pytest.approx([10] * 5 + [30] * 2)
    assert result["clog"] == pytest.approx([14] * 5 + [0] * 2)


def test_products_without_a_store_are_taken_for_one_store() -> None:
    past = history(boot=([10] * 5 + [30] * 2) * 4, clog=([14] * 5 + [0] * 2) * 4)
    together = in_stores(past, boot="one", clog="one")
    method = MovingAverage28Weekend()
    assert forecast(method, past, 7) == forecast(method, together, 7)


def test_a_store_that_sold_nothing_is_forecast_at_zero_next_to_one_that_did() -> None:
    past = in_stores(history(boot=[7] * 28, clog=[0] * 28), boot="open", clog="shut")
    result = forecast(MovingAverage28Weekend(), past, 7)
    assert result == {"boot": pytest.approx([7] * 7), "clog": [0] * 7}


def test_a_store_without_both_kinds_of_day_gets_no_weekend_number() -> None:
    # Friday to Sunday has both: 1 on a weekday and 4 on a weekend day, which is 13/7 on an
    # average day, and the item sold 3 a day. Saturday and Sunday alone do not say how a weekday
    # is, so every day gets the average.
    three = forecast(MovingAverage28Weekend(), history(boot=[1, 4, 4]), 7)["boot"]
    assert three == pytest.approx([3 * 7 / 13] * 5 + [3 * 28 / 13] * 2)
    assert forecast(MovingAverage28Weekend(), history(boot=[2, 4]), 7) == {"boot": [3] * 7}


def test_a_new_item_uses_the_days_it_has_and_the_weekend_of_its_store() -> None:
    # The store: 9 boots a weekday and 27 a weekend day. The clog is two days old, a Saturday and
    # a Sunday, and sold none. That moves nothing for the boot.
    past = history(boot=([9] * 5 + [27] * 2) * 4, clog=[0, 0])
    result = forecast(MovingAverage28Weekend(), past, 7)
    assert result["boot"] == pytest.approx([9] * 5 + [27] * 2)
    assert result["clog"] == [0] * 7
    # One that sold 3 and 3 has an average of 3, shaped like the week of the store: 9 a weekday
    # and 27 + 3 / 4 a weekend day, because its two days are two of the store's eight.
    result = forecast(
        MovingAverage28Weekend(), history(boot=([9] * 5 + [27] * 2) * 4, clog=[3, 3]), 7
    )
    usual = (5 * 9 + 2 * 27.75) / 7
    assert result["clog"] == pytest.approx([3 * 9 / usual] * 5 + [3 * 27.75 / usual] * 2)


def test_over_four_weeks_it_is_the_moving_average() -> None:
    # The weekend number moves units between the days of a week and never adds any.
    past = made_up_sales()
    flat, shaped = (
        forecast(method, past, 28) for method in (MovingAverage28(), MovingAverage28Weekend())
    )
    assert flat.keys() == shaped.keys()
    for name in flat:
        assert sum(shaped[name]) == pytest.approx(sum(flat[name]))
        assert shaped[name] != pytest.approx(flat[name])


# --- Exponential smoothing ---


def test_ses_with_a_fixed_smoothing_value_matches_the_hand_worked_number() -> None:
    # The running average starts at the first day's sales: 4. Every later day moves it half
    # of the way (0.5) towards that day's sales.
    # Day 2 sold 8: 4 + 0.5 * (8 - 4) = 6.  Day 3 sold 2: 6 + 0.5 * (2 - 6) = 4.
    # Day 4 sold 7: 4 + 0.5 * (7 - 4) = 5.5, the forecast for every day to come.
    result = forecast(Ses(alpha=0.5), history(boot=[4, 8, 2, 7]), 3)
    assert result["boot"] == pytest.approx([5.5, 5.5, 5.5])


def test_ses_gives_one_flat_number_per_product() -> None:
    past = history(boot=[3, 5, 4, 6, 2, 5, 4, 4], sandal=[0, 0, 9, 0, 0, 0, 1, 0])
    result = forecast(Ses(), past, 5)
    for sales in result.values():
        assert len(set(sales)) == 1
        assert sales[0] >= 0
    assert result["boot"] != result["sandal"]


def test_ses_chooses_the_smoothing_value_for_each_product() -> None:
    # Boots jumped from 1 to 9 a day and stayed there, so the best running average forgets
    # quickly. Sandals go up and down around 5, so the best one hardly moves.
    past = history(boot=[1] * 20 + [9] * 20, sandal=[2, 8] * 20)
    result = forecast(Ses(), past, 1)
    assert result["boot"][0] == pytest.approx(9, abs=0.1)
    assert 2.5 < result["sandal"][0] < 7.5


def test_auto_ets_7_learns_which_weekday_is_busy() -> None:
    # Ten weeks, Monday to Sunday: Tuesday is quiet (1) and Saturday is busy (10).
    result = forecast(AutoEts7(), history(boot=[3, 1, 3, 3, 3, 10, 6] * 10), 28)["boot"]
    assert min(result) >= 0
    for week in range(4):
        tuesday, saturday = result[week * 7 + 1], result[week * 7 + 5]
        assert saturday > tuesday


def test_auto_ets_7_uses_ses_below_two_weeks_of_history() -> None:
    # The library cannot fit such short histories. A product with one day must work too.
    past = history(boot=[4, 8, 2, 7] * 10, clog=[5], sandal=[4, 8, 2, 7])
    result = forecast(AutoEts7(), past, 3)
    assert result["clog"] == [5, 5, 5]
    assert result["sandal"] == forecast(Ses(), history(sandal=[4, 8, 2, 7]), 3)["sandal"]
    assert len(result["boot"]) == 3


def test_auto_ets_7_gives_the_same_answer_however_many_processes_share_the_work() -> None:
    rng = np.random.default_rng(7)
    past = history(**{f"shoe{n}": rng.poisson(2, 60).tolist() for n in range(4)})
    alone = AutoEts7(n_jobs=1).forecast(past, future(["shoe0", "shoe1", "shoe2", "shoe3"], 7))
    shared = AutoEts7(n_jobs=2).forecast(past, future(["shoe0", "shoe1", "shoe2", "shoe3"], 7))
    assert_frame_equal(alone, shared, check_exact=True)


# --- Methods for products that sell rarely ---

# Ten days with three sales, then nothing for four days.
RARE = [2, 0, 0, 4, 0, 6, 0, 0, 0, 0]


def test_croston_matches_the_hand_worked_number() -> None:
    # How many when it sells: 2, 4, 6. A running average that moves 0.1 of the way each time:
    #   2, then 2 + 0.1 * 2 = 2.2, then 2.2 + 0.1 * 3.8 = 2.58.
    # Days between sales: the first came on day 1, the next 3 days later, the last 2 later:
    #   1, then 1 + 0.1 * 2 = 1.2, then 1.2 + 0.1 * 0.8 = 1.28.
    # Forecast per day: 2.58 / 1.28 = 2.015625. The four zeros at the end change nothing.
    assert forecast(Croston(), history(boot=RARE), 2)["boot"] == pytest.approx([2.015625] * 2)


def test_tsb_matches_the_hand_worked_number() -> None:
    # How many when it sells, moving 0.2 of the way: 2, then 2.4, then 2.4 + 0.2 * 3.6 = 3.12.
    # The chance of a sale starts at 1 (day 1 had one). A day without a sale multiplies it by
    # 0.8. A day with one moves it 0.2 of the way to 1, which is 0.8 * chance + 0.2:
    #   1, 0.8, 0.64, 0.712 (sale), 0.5696, 0.65568 (sale), 0.524544, 0.4196352, 0.33570816,
    #   0.268566528.
    # Forecast per day: 3.12 * 0.268566528 = 0.83792756736.
    result = forecast(Tsb(), history(boot=RARE), 2)["boot"]
    assert result == pytest.approx([0.83792756736] * 2)


def test_tsb_fades_when_a_product_stops_selling_and_croston_does_not() -> None:
    selling = [2, 0, 3, 0, 1, 0, 2, 0]
    before = history(boot=selling)
    after = history(boot=selling + [0] * 60)
    assert forecast(Croston(), after, 1) == forecast(Croston(), before, 1)
    assert forecast(Tsb(), after, 1)["boot"][0] < 0.01
    assert forecast(Tsb(), after, 1)["boot"][0] < forecast(Croston(), after, 1)["boot"][0]


def test_a_product_that_never_sold_is_forecast_at_zero() -> None:
    for method in ALL_BASELINES:
        assert forecast(method, history(boot=[0] * 40), 7) == {"boot": [0] * 7}, method.name


# --- What holds for every baseline ---

every_baseline = pytest.mark.parametrize("method", ALL_BASELINES, ids=lambda method: method.name)
FOLDS = make_folds(date(2026, 3, 1), horizon=14, n_folds=2)


def made_up_sales() -> pl.DataFrame:
    """Three made-up products: a steady one, a rare one, and one that is only 40 days old."""
    rng = np.random.default_rng(7)
    return history(
        steady=(rng.poisson(5, 420) + 1).tolist(),
        rare=rng.poisson(0.2, 420).tolist(),
        young=(rng.poisson(3, 40) + 1).tolist(),
    )


def test_the_baselines_are_listed_in_the_order_of_the_plan() -> None:
    assert [method.name for method in ALL_BASELINES] == [
        "zero",
        "naive",
        "seasonal_naive_7",
        "seasonal_naive_364",
        "moving_average_28",
        "weekday_average_4w",
        "moving_average_28_weekend",
        "ses",
        "auto_ets_7",
        "croston",
        "tsb",
    ]


@every_baseline
def test_it_passes_the_backtest_and_gives_the_same_answer_twice(method: Forecaster) -> None:
    data = made_up_sales()
    first = run_backtest(method, data, FOLDS)
    # 3 products, 2 folds, 14 days.
    assert first.height == 84
    assert first["y_hat"].min() >= 0
    assert_frame_equal(first, run_backtest(method, data, FOLDS), check_exact=True)


@every_baseline
def test_no_peeking_changing_the_future_does_not_change_the_forecast(method: Forecaster) -> None:
    data = made_up_sales()
    fold = FOLDS[0]
    is_future = pl.col("date") >= fold.cutoff
    changed = data.with_columns(
        y=pl.when(is_future).then(pl.col("y") * 1000 + 7).otherwise(pl.col("y"))
    )
    before, after = (run_backtest(method, table, [fold]) for table in (data, changed))
    assert before["y_hat"].to_list() == after["y_hat"].to_list()
    assert (before["y"] != after["y"]).all()


@every_baseline
def test_changing_the_past_does_change_the_forecast(method: Forecaster) -> None:
    # The other half of the test above. Only `zero` may ignore what happened.
    data = made_up_sales()
    changed = data.with_columns(pl.col("y") + 5)
    before, after = (run_backtest(method, table, [FOLDS[0]]) for table in (data, changed))
    same = before["y_hat"].to_list() == after["y_hat"].to_list()
    assert same == (method.name == "zero")


@every_baseline
def test_forecasts_come_back_in_any_case_never_below_zero(method: Forecaster) -> None:
    # Sales that drop by one a day, down to 1. A method that follows the trend goes below 0.
    result = forecast(method, history(boot=list(range(60, 0, -1))), 28)["boot"]
    assert min(result) >= 0


@every_baseline
def test_its_settings_can_be_saved_and_say_what_was_used(method: Forecaster) -> None:
    saved = json.loads(settings_to_json(method.settings))
    assert saved["negative_forecasts"] == "set to 0"
    # The name and version of the library that did the work.
    assert saved["library"].split()[0] in ("polars", "statsforecast")


@every_baseline
def test_a_product_whose_history_stops_early_is_refused(method: Forecaster) -> None:
    past = history(boot=[1, 2, 3], sandal=[1, 2, 3])
    stops_early = past.filter((pl.col("series_id") == "boot") | (pl.col("y") < 3))
    with pytest.raises(ValueError, match="sandal.*2026-03-01"):
        method.forecast(stops_early, future(["boot", "sandal"], 2))


@every_baseline
def test_a_product_without_history_is_refused(method: Forecaster) -> None:
    with pytest.raises(ValueError, match="clog.*2026-03-01"):
        method.forecast(history(boot=[1, 2, 3]), future(["boot", "clog"], 2))


@every_baseline
def test_days_that_differ_between_products_or_skip_one_are_refused(method: Forecaster) -> None:
    past = history(boot=[1, 2, 3], sandal=[1, 2, 3])
    asked = future(["boot", "sandal"], 3)
    second_day = pl.col("date") == CUTOFF + timedelta(days=1)

    one_product_shorter = asked.filter(~((pl.col("series_id") == "sandal") & second_day))
    with pytest.raises(ValueError, match="same days in a row.*sandal"):
        method.forecast(past, one_product_shorter)
    with pytest.raises(ValueError, match="same days in a row"):
        method.forecast(past, asked.filter(~second_day))
    with pytest.raises(ValueError, match="nothing to forecast"):
        method.forecast(past, asked.clear())


@every_baseline
def test_products_nobody_asked_about_are_left_out(method: Forecaster) -> None:
    past = history(boot=[1, 2, 3], sandal=[1, 2, 3])
    answer = method.forecast(past, future(["boot"], 2))
    assert answer["series_id"].to_list() == ["boot", "boot"]
