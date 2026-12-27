"""A store's own demand habits: what is drawn, and what each habit changes.

What the functions answer without habits is held in test_demand_habits_off.py.
"""

from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from math import isfinite, log
from random import Random
from statistics import mean, median

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare
from jambo_ml.simulate.world.demand_habits import (
    LATEST_RETURN_DAYS,
    RANGES,
    USUAL,
    DemandHabits,
    demand_habits,
)
from jambo_ml.simulate.world.lifecycle import (
    Lifecycle,
    Market,
    lifecycle,
    market,
    product_lifecycle,
    trend_factor,
    weight,
)
from jambo_ml.simulate.world.product import product_rules
from jambo_ml.simulate.world.scenarios import conditions
from jambo_ml.simulate.world.shopper import Preferences, preferences, return_delay, shopper
from jambo_ml.simulate.world.traffic import traffic_day, traffic_rules

DAY = date(2026, 1, 5)
STORE = business(42, 0)
ROWS = catalog(42, STORE, DAY, None)
HABITS = [demand_habits(seed, f"store-{n}") for seed in (7, 42) for n in range(200)]
COUNTED = {"return_days_most"}  # whole numbers with few values between the ends

# The few values that stores share today, where there is no single one.
TODAY = {
    "shock_least": (0.1,),
    "shock_most": (2.0, 6.0),
    "holiday_factor": (0.55, 1.0, 1.8, 3.5),
    "weather_reach": (-0.35, 0.0, 0.5, 0.9),
}


# --- What is drawn ---


def test_every_habit_has_a_range_and_every_store_is_inside_it() -> None:
    assert set(RANGES) == {field.name for field in fields(DemandHabits)}
    for name, (low, high) in RANGES.items():
        values = [getattr(habits, name) for habits in HABITS]
        assert low <= min(values) and max(values) <= high, name
        # Stores reach both ends, and nearly all differ.
        assert min(values) < low + (high - low) * 0.1, name
        assert max(values) > high - (high - low) * 0.1, name
        assert len(set(values)) > (25 if name in COUNTED else 390), name


def test_every_range_holds_what_every_store_has_today() -> None:
    for name, (low, high) in RANGES.items():
        usual = getattr(USUAL, name)
        for value in TODAY[name] if usual is None else (usual,):
            assert low <= value <= high, name


def test_habits_follow_from_the_seed_and_the_store_alone() -> None:
    again = [demand_habits(seed, f"store-{n}") for seed in (42, 7) for n in reversed(range(200))]
    assert again[::-1] == HABITS
    assert demand_habits(7, "store-0") != demand_habits(42, "store-0")
    for bad in ("", " ", None):
        with pytest.raises(ValueError):
            demand_habits(42, bad)  # type: ignore[arg-type]


def test_habits_do_not_go_together() -> None:
    # Each has a random stream of its own, so none can be read off another.
    names = [name for name in RANGES if name not in COUNTED]
    ranks = {
        name: {
            i: r for r, i in enumerate(sorted(range(400), key=lambda i: asdict(HABITS[i])[name]))
        }
        for name in names
    }
    for n, one in enumerate(names):
        for other in names[n + 1 :]:
            gaps = sum((ranks[one][i] - ranks[other][i]) ** 2 for i in range(400))
            assert abs(1 - 6 * gaps / (400 * (400**2 - 1))) < 0.25, (one, other)


@pytest.mark.parametrize(
    "bad",
    [
        {"appeal_spread": -0.1},
        {"appeal_spread": float("nan")},
        {"ageing_pace": 0},
        {"fad_floor": 0},
        {"slow_start": 1.1},
        {"season_swing": 1},
        {"trend_pull": True},
        {"closed_chance": 1},
        {"shock_chance": 1.1},
        {"shock_least": 0.1},  # one of the two without the other
        {"shock_least": 3.0, "shock_most": 2.0},
        {"holiday_factor": -1.0},
        {"weather_reach": 1.5},
        {"return_days_most": 0},
        {"return_days_most": 20.5},
        {"return_days_most": LATEST_RETURN_DAYS},
        {"late_return_share": 1.1},
        {"late_return_days": 0},
        {"sellable_share": -0.1},
    ],
)
def test_impossible_habits_are_refused(bad: dict[str, float]) -> None:
    with pytest.raises(ValueError):
        replace(USUAL, **bad)


def test_usual_habits_are_the_same_as_none() -> None:
    usual = DemandHabits()
    policy = preferences(42, STORE)
    for n in range(0, 365, 5):
        day = DAY + timedelta(days=n)
        plain = prepare(42, STORE, day, ROWS, policy, trends=True)
        same = prepare(42, STORE, day, ROWS, policy, trends=True, habits=usual)
        assert same == plain
        assert [same.choose(str(i)) for i in range(20)] == [plain.choose(str(i)) for i in range(20)]
        assert conditions(42, STORE, day, habits=usual) == conditions(42, STORE, day)


# --- How unequal styles are ---


def best_over_middle(seed: int, spread: float) -> float:
    """How many times as wanted the best style of 40 is as the middle one, over 60 stores."""
    ratios = []
    for n in range(60):
        appeals = [
            lifecycle(seed, f"store-{n}", f"style-{i}", "black", spread=spread).appeal
            for i in range(40)
        ]
        ratios.append(max(appeals) / median(appeals))
    return median(ratios)


def test_a_store_with_a_wide_spread_lives_on_its_hits() -> None:
    low, high = RANGES["appeal_spread"]
    even, today, hits = (best_over_middle(42, spread) for spread in (low, 1.1, high))
    assert even < 3
    assert 7 < today < 14
    assert hits > 30


def test_the_spread_keeps_the_order_of_the_styles_and_makes_no_ties() -> None:
    low, high = RANGES["appeal_spread"]
    styles = [f"style-{i}" for i in range(400)]
    usual = [lifecycle(42, "s", style, "black").appeal for style in styles]
    ties = len(usual) - len(set(usual))
    for spread in (low, high):
        own = [lifecycle(42, "s", style, "black", spread=spread).appeal for style in styles]
        assert sorted(range(400), key=lambda i: own[i]) == sorted(
            range(400), key=lambda i: usual[i]
        )
        assert len(own) - len(set(own)) == ties
        assert all(0.05 ** (spread / 1.1) <= x <= 15 ** (spread / 1.1) for x in own)


# --- How a style ages ---


def test_a_slow_store_keeps_its_fads_for_longer() -> None:
    for n in range(200):
        key = 42, "store-1", f"style-{n}", "blue"
        usual, quick, slow = (lifecycle(*key, pace=pace) for pace in (1.0, 0.5, 2.0))
        assert 1 <= quick.scale_days <= usual.scale_days <= slow.scale_days
        assert slow.scale_days == 2 * usual.scale_days
        assert (quick.shape, quick.appeal, quick.peak_day) == (
            usual.shape,
            usual.appeal,
            usual.peak_day,
        )


def test_the_four_shapes_stay_and_each_has_the_store_s_own_size() -> None:
    habits = replace(USUAL, fad_boost=5.0, fad_floor=0.2, slow_start=0.3, season_swing=0.5)

    def at(shape: str, age: int) -> float:
        profile = Lifecycle(shape, 2, 10, 100)  # type: ignore[arg-type]
        return profile.weight(DAY, DAY + timedelta(days=age), habits=habits)

    assert at("basic", 0) == at("basic", 500) == 2
    assert at("fad", 0) == pytest.approx(2 * 5.2)
    assert at("fad", 10) == pytest.approx(2 * 2.7)
    assert at("fad", 900) == pytest.approx(2 * 0.2)
    assert at("slow_start", 0) == pytest.approx(2 * 0.3)
    assert at("slow_start", 900) == pytest.approx(2)
    year = [at("seasonal", age) for age in range(366)]
    assert max(year) == pytest.approx(2 * 1.5, rel=1e-3)
    assert min(year) == pytest.approx(2 * 0.5, rel=1e-3)


# --- How hard a trend of the region lands in this store ---


def test_a_trend_is_stronger_in_some_stores_and_never_changes_direction() -> None:
    row = ROWS[0]
    group = next(g for g in range(8) if trend_factor(42, row, Market(0, g, 5)) == 5)
    mild, strong = (replace(USUAL, trend_pull=RANGES["trend_pull"][i]) for i in (0, 1))
    for factor in (5.0, 0.2):
        state = Market(0, group, factor)
        a, b, c = (trend_factor(42, row, state, habits=h) for h in (mild, USUAL, strong))
        assert b == factor
        assert 1 < a < b < c if factor > 1 else 1 > a > b > c > 0
    for habits in (mild, strong):
        assert trend_factor(42, row, Market(0, group, 1.0), habits=habits) == 1
        assert trend_factor(42, row, Market(0, (group + 1) % 8, 5), habits=habits) == 1


# --- Closed days, shocks, holidays and the weather ---


def days_of(habits: DemandHabits, count: int = 4000) -> list:
    return [conditions(42, STORE, DAY + timedelta(days=n), habits=habits) for n in range(count)]


def test_stores_are_unlucky_at_their_own_rate() -> None:
    never = days_of(replace(USUAL, closed_chance=0.0, shock_chance=0.0))
    assert not any(c.closed or c.shock_factor != 1 for c in never)
    often = days_of(replace(USUAL, closed_chance=0.02, shock_chance=0.06))
    assert 0.012 < mean(c.closed for c in often) < 0.028
    assert 0.045 < mean(c.shock_factor != 1 for c in often) < 0.075
    # The unlucky days of today are among them: it is the same luck with another limit.
    usual = days_of(USUAL)
    assert all(b.closed for a, b in zip(usual, often, strict=True) if a.closed)


def test_a_shock_has_any_size_between_the_store_s_two_limits() -> None:
    habits = replace(USUAL, shock_chance=0.5, shock_least=0.2, shock_most=4.0)
    shocks = [c.shock_factor for c in days_of(habits) if c.shock_factor != 1]
    assert len(set(shocks)) == len(shocks) > 1500
    assert 0.2 <= min(shocks) < 0.25 and 3.5 < max(shocks) <= 4
    assert 0.4 < mean(x < 1 for x in shocks) < 0.7


def test_a_store_has_its_own_holidays_and_its_own_weather() -> None:
    habits = replace(USUAL, holiday_factor=2.75, weather_reach=0.6)
    seen = {DAY + timedelta(days=n): c for n, c in enumerate(days_of(habits, 730))}
    special = {day for day, c in seen.items() if c.holiday_factor != 1}
    assert STORE.currency == "CAD"
    assert {(day.month, day.day) for day in special} == {(1, 1), (12, 25), (12, 26), (7, 1)}
    assert {seen[day].holiday_factor for day in special} == {2.75}
    weather = [c.weather_factor for c in seen.values()]
    assert 0.4 <= min(weather) < 0.45 and 1.55 < max(weather) <= 1.6
    # The weather itself is the region's: a store with the opposite habit gets the opposite.
    other = days_of(replace(habits, weather_reach=-0.6), 730)
    assert all(
        a + b.weather_factor == pytest.approx(2) for a, b in zip(weather, other, strict=True)
    )


# --- Returns ---


def delays(habits: DemandHabits, count: int = 20_000) -> list[int]:
    rng = Random("returns")
    return [return_delay(rng, habits) for _ in range(count)]


def test_a_few_returns_come_after_a_month_and_some_after_three() -> None:
    assert max(delays(USUAL)) == 30
    # Over all stores, as a run would have them.
    every = [d for habits in HABITS for d in delays(habits, 200)]
    assert min(every) == 1 and max(every) <= LATEST_RETURN_DAYS
    assert 0.02 < mean(d > 45 for d in every) < 0.1
    assert 0.001 < mean(d > 90 for d in every) < 0.02
    assert median(every) <= 14
    assert mean(d <= 21 for d in every) > 0.7


def test_the_return_habits_each_do_what_they_say() -> None:
    plain = replace(USUAL, return_days_most=20)
    assert set(delays(plain)) == set(range(1, 21))
    assert mean(delays(replace(plain, return_skew=2.5))) < 0.7 * mean(delays(plain))
    late = delays(replace(plain, late_return_share=0.15, late_return_days=20.0))
    after = [d - 20 for d in late if d > 20]
    assert 0.13 < len(after) / len(late) < 0.17
    assert 17 < mean(after) < 22
    # No day stands out at the end of the tail.
    assert late.count(LATEST_RETURN_DAYS) < 5


def test_the_same_shoppers_bring_things_back_and_only_later() -> None:
    habits = replace(USUAL, return_days_most=14, late_return_share=0.5)
    policy = Preferences(1, 0, 0.5, 0.5)
    plain = prepare(42, STORE, DAY, ROWS, policy)
    own = prepare(42, STORE, DAY, ROWS, policy, habits=habits)
    moved = 0
    for n in range(500):
        a, b = plain.choose(str(n)), own.choose(str(n))
        assert a and b and replace(a, return_after_days=None) == replace(b, return_after_days=None)
        assert (a.return_after_days is None) == (b.return_after_days is None)
        assert b.return_after_days is None or 1 <= b.return_after_days <= LATEST_RETURN_DAYS
        moved += a.return_after_days != b.return_after_days
        first = shopper(42, STORE, DAY, str(n), ROWS, policy, habits=habits)
        usual = shopper(42, STORE, DAY, str(n), ROWS, policy)
        assert first and usual and first.first == usual.first
        assert (first.return_after_days is None) == (usual.return_after_days is None)
    assert moved > 200


# --- What has to hold whatever is drawn ---


def test_whatever_is_drawn_no_answer_is_impossible() -> None:
    for seed in (3, 11):
        for index in range(60):
            store = business(seed, index)
            habits = demand_habits(seed, store.store_id)
            rules = product_rules(seed, store.store_id)
            traffic = traffic_rules(seed, store.store_id)
            rows = catalog(seed, store, DAY, None)
            policy = preferences(seed, store)
            for n in range(0, 400, 40):
                day = DAY + timedelta(days=n + index % 40)
                state = market(seed, store.timezone, day, drawn_spells=True)
                for v in rows[index % 7 :: 7]:
                    w = weight(seed, v, day, state, mix=rules.mix, habits=habits)
                    assert isfinite(w)
                    assert w > 0 if v.launch <= day else w == 0
                    p = product_lifecycle(
                        seed,
                        v.store_id,
                        v.style_id,
                        v.color,
                        rules.mix,
                        spread=habits.appeal_spread,
                        pace=habits.ageing_pace,
                    )
                    assert p.appeal > 0 and p.scale_days >= 1
                offers = prepare(
                    seed,
                    store,
                    day,
                    rows,
                    policy,
                    products=rules,
                    trends=True,
                    price_replay=True,
                    habits=habits,
                    drawn_spells=True,
                )
                for visit in range(5):
                    intent = offers.choose(f"{day}/{visit}")
                    if intent and intent.return_after_days is not None:
                        assert 1 <= intent.return_after_days <= LATEST_RETURN_DAYS
                today = conditions(seed, store, day, habits=habits)
                visits = traffic_day(seed, store, day, traffic, today).expected_visits
                assert all(isfinite(x) and x >= 0 for x in visits)
            for n in range(400):
                today = conditions(seed, store, DAY + timedelta(days=n), habits=habits)
                assert today.weather_factor > 0 and today.shock_factor > 0
                assert today.holiday_factor > 0
                if today.closed:
                    day = DAY + timedelta(days=n)
                    assert not any(traffic_day(seed, store, day, traffic, today).expected_visits)


def test_answers_do_not_depend_on_the_order_or_on_the_cache() -> None:
    habits = demand_habits(42, STORE.store_id)
    policy = preferences(42, STORE)

    def answer(n: int) -> object:
        day = DAY + timedelta(days=n)
        offers = prepare(42, STORE, day, ROWS, policy, habits=habits, drawn_spells=True)
        chosen = [offers.choose(str(i)) for i in range(5)]
        return offers, chosen, conditions(42, STORE, day, habits=habits)

    forward = [answer(n) for n in range(0, 300, 11)]
    lifecycle.cache_clear()
    product_lifecycle.cache_clear()
    market.cache_clear()
    assert [answer(n) for n in reversed(range(0, 300, 11))][::-1] == forward


def test_by_ratio_means_half_as_much_is_as_likely_as_twice() -> None:
    low, high = RANGES["ageing_pace"]
    assert low * high == pytest.approx(1)
    assert mean(log(h.ageing_pace) > 0 for h in HABITS) == pytest.approx(0.5, abs=0.08)
