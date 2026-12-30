"""The rules that use a habit, each on a small case where the right answer can be worked out."""

import math
from collections import Counter
from collections.abc import Callable, Sequence
from datetime import date, timedelta

import polars as pl
import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit import ceiling, habits
from jambo_ml.simulate.core.clock import business_days

MONDAY = date(2026, 1, 5)


def table(
    units: Callable[[int, int], float], days: int, items: Sequence[str] = ("store-0|a|black",)
) -> pl.DataFrame:
    """units(item number, day number) for each item and day."""
    rows = [
        (name, MONDAY + timedelta(days=n), float(units(i, n)))
        for i, name in enumerate(items)
        for n in range(days)
    ]
    return pl.DataFrame(rows, schema=["series_id", "date", "y"], orient="row")


def forecast(rule: habits.Rule, history: pl.DataFrame, days: int = 28) -> pl.DataFrame:
    names = history["series_id"].unique(maintain_order=True)
    start = history["date"].max() + timedelta(days=1)
    ahead = pl.date_range(start, start + timedelta(days=days - 1), eager=True).alias("date")
    future = names.to_frame().join(ahead.to_frame(), how="cross")
    return rule.forecast(history, future).sort("series_id", "date")


def rule(total: habits.Whole, shares: habits.Whole | None = None) -> habits.Rule:
    return habits.Rule("test", total, shares or habits.recent_shares(28))


@pytest.mark.parametrize("shape", ["weekend", "seven"])
def test_a_busy_weekend_is_carried_forward(shape: str) -> None:
    history = table(lambda i, n: 30 if n % 7 >= 5 else 10, 140)
    made = forecast(rule(habits.recent_total(28, shape)), history)["y_hat"].to_list()
    assert made[:7] == pytest.approx([10] * 5 + [30] * 2, rel=0.03)


def test_one_weekend_number_cannot_see_a_busy_tuesday() -> None:
    history = table(lambda i, n: 30 if n % 7 == 1 else 10, 140)
    seven = forecast(rule(habits.recent_total(28, "seven")), history)["y_hat"]
    weekend = forecast(rule(habits.recent_total(28, "weekend")), history)["y_hat"]
    assert seven[1] == pytest.approx(30, rel=0.03)
    assert weekend[1] == pytest.approx(weekend[0])


def test_the_wave_follows_a_store_that_has_one() -> None:
    def sold(i: int, n: int) -> float:
        day = (MONDAY + timedelta(days=n)).toordinal()
        return 100 * (1 + 0.5 * math.cos(2 * math.pi * day / habits.YEAR))

    history = table(sold, 280)
    truth = [sold(0, n) for n in range(280, 308)]
    made = forecast(rule(habits.along_a_wave(56)), history)["y_hat"].to_list()
    flat = forecast(rule(habits.recent_total(56, "flat")), history)["y_hat"].to_list()
    assert made == pytest.approx(truth, rel=0.04)
    assert abs(sum(flat) - sum(truth)) > 5 * abs(sum(made) - sum(truth))


def test_blocks_that_start_right_are_not_fooled_by_one_trend() -> None:
    """One item sells five times as much in one of the simulator's own fortnights."""
    start = next(n for n in range(112, 126) if (MONDAY.toordinal() + n) % 14 == 0)

    def sold(i: int, n: int) -> float:
        return 50 if i == 0 and start <= n < start + 14 else 10

    history = table(sold, start + 16, ("store-0|a|black", "store-0|b|black"))
    made = forecast(rule(habits.recent_total(28, "flat"), habits.usual_shares(5, 0)), history)
    parts = made.group_by("series_id").agg(pl.col("y_hat").sum()).sort("series_id")["y_hat"]
    assert parts[0] == pytest.approx(parts[1])
    recent = forecast(rule(habits.recent_total(28, "flat")), history)["y_hat"]
    assert recent[0] > 2 * recent[-1]


def test_a_store_that_sold_nothing_is_forecast_at_zero() -> None:
    history = table(lambda i, n: 0, 140, ("store-0|a|black", "store-0|b|black"))
    for each in habits.RULES:
        made = forecast(each, history)
        assert made["y_hat"].is_finite().all(), each.name
        assert made["y_hat"].sum() == pytest.approx(0, abs=1e-6), each.name


def test_the_four_week_miss_counts_items_and_not_days() -> None:
    made = pl.DataFrame(
        {
            "fold": [0, 0, 0, 0],
            "series_id": ["a", "a", "b", "b"],
            "y_hat": [1.0, 1.0, 5.0, 0.0],
            "wanted": [0.0, 2.0, 1.0, 1.0],
        }
    )
    # a: right over the two days together. b: three too many. Four units were wanted.
    assert habits.four_week_miss(made, "wanted") == pytest.approx(3 / 4)


def test_the_size_curve_moves_sales_to_where_the_store_sells_them() -> None:
    items = pl.DataFrame(
        {
            "store_id": ["store-0"] * 4,
            "variant_id": [f"store-0/{s}/black/{z}" for s in ("a", "b") for z in ("M", "S")],
            "size": ["M", "S", "M", "S"],
            "launch_day": [MONDAY] * 4,
        }
    )
    cutoff = MONDAY + timedelta(days=100)
    long_ago, just_now = cutoff - timedelta(days=60), cutoff - timedelta(days=3)
    sales = pl.DataFrame(
        {
            "variant_id": ["store-0/a/black/M", "store-0/a/black/S", "store-0/b/black/S"],
            "day": [long_ago, long_ago, just_now],
            "units": [70, 20, 10],
        }
    )
    made = habits.size_forecasts(sales, items, cutoff)
    b = made.filter(pl.col("variant_id").str.contains("/b/"))
    assert b["own"].to_list() == [0, 10]
    # The whole store sold 70 of M and 30 of S, so the ten units of b are divided 7 to 3.
    assert b["curve"].to_list() == pytest.approx([7, 3], rel=1e-3)
    assert made.filter(pl.col("variant_id").str.contains("/a/"))["curve"].sum() == 0


def test_the_yardstick_expects_what_the_shoppers_ask_for() -> None:
    """Over many days the average has to come out, for the store and for its best item."""
    options = WorldOptions(
        styles=None,
        store_range=True,
        store_product_rules=True,
        store_traffic_rules=True,
        price_replay=True,
        trends=False,
        conditions=False,
        buying=False,
    )
    store = world_store(7, 1, MONDAY, 200, options).demand
    # The taste for cheap or dear goods holds for 91 days. The yardstick is told today's, and
    # averages the later ones, so this stays within one of those stretches.
    first = next(d for n in range(91) if (d := MONDAY + timedelta(90 + n)).toordinal() % 91 == 0)
    expected = ceiling.expected_requests(store, first, 91, first)
    per_item = dict(expected.group_by("series_id").agg(pl.col("y_hat").sum()).rows())
    asked: Counter[str] = Counter()
    for day in business_days(store.store, first, 91):
        for request in store.requests_for(day, {}).requests:
            store_id, style, color, _ = request.first_choice.split("/")
            asked[f"{store_id}|{style}|{color}"] += 1
    total = asked.total()
    assert total > 3000
    assert sum(per_item.values()) == pytest.approx(total, rel=0.1)
    for item, units in per_item.items():
        assert units / sum(per_item.values()) == pytest.approx(asked[item] / total, abs=0.015), item


def test_the_yardstick_refuses_a_run_it_does_not_know() -> None:
    store = world_store(7, 0, MONDAY, 30, WorldOptions()).demand
    with pytest.raises(ValueError, match="rules per store"):
        ceiling.expected_requests(store, MONDAY, 1, MONDAY)


@pytest.mark.parametrize("name", ["demand_habits", "drawn_spells", "store_calendar"])
def test_the_yardstick_refuses_demand_it_cannot_work_out(name: str) -> None:
    options = WorldOptions(store_product_rules=True, store_traffic_rules=True, **{name: True})
    store = world_store(7, 0, MONDAY, 30, options).demand
    with pytest.raises(ValueError, match="does not know"):
        ceiling.expected_requests(store, MONDAY, 1, MONDAY)
