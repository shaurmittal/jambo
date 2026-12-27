from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from itertools import product
from math import cos, tau
from statistics import mean, pvariance

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.environment import Conditions, environment
from jambo_ml.simulate.world.traffic import TrafficRules, traffic_day, traffic_rules

DAY = date(2026, 1, 5)
STORE = replace(business(42, 0), weekly_visits=700, weekend_weight=2.0)
RULES = TrafficRules("none", "poisson", True, True, 0.4, 0.0, 4.0, 0.1)


def test_profiles_repeat_in_reverse_and_cover_every_pair() -> None:
    profiles = [traffic_rules(42, f"store-{i}") for i in range(1000)]
    assert profiles[::-1] == [traffic_rules(42, f"store-{i}") for i in reversed(range(1000))]
    pairs = Counter((p.annual, p.counts) for p in profiles)
    assert set(pairs) == set(
        product(
            ("none", "additive", "multiplicative"), ("poisson", "gamma_poisson", "zero_inflated")
        )
    )
    assert len({(p.weekly, p.hourly) for p in profiles}) == 4
    assert traffic_rules(7, "store-0") != profiles[0]


def test_reference_calendar_and_existing_off_switches() -> None:
    c = Conditions(holiday_factor=1.8, weather_factor=0.7, shock_factor=1.2)
    for i in range(7):
        day = DAY + timedelta(days=i)
        old = environment(42, STORE, day, c, seasonal=False)
        assert traffic_day(42, STORE, day, RULES, c) == old
        for annual in ("additive", "multiplicative"):
            assert (
                traffic_day(42, STORE, day, replace(RULES, annual=annual), c, seasonal=False) == old
            )
        no_week = replace(RULES, weekly=False)
        flat = traffic_day(42, STORE, day, no_week, hourly=False)
        assert len(set(flat.expected_visits)) == 1
        assert sum(flat.expected_visits) == pytest.approx(100)
        assert flat == traffic_day(42, STORE, day, replace(no_week, hourly=False))


@pytest.mark.parametrize("offset", [0, 5])
def test_additive_visits_and_multiplicative_shares_differ(offset: int) -> None:
    day = DAY + timedelta(days=offset)
    base = 700 * (2 if offset == 5 else 1) / 9
    wave = 0.4 * cos(tau * day.toordinal() / 365.2425)
    for annual, expected in (
        ("additive", base + 100 * wave),
        ("multiplicative", base * (1 + wave)),
    ):
        got = traffic_day(
            42, STORE, day, replace(RULES, annual=annual), Conditions(weather_factor=2)
        )
        assert sum(got.expected_visits) == pytest.approx(expected * 2)


def test_mixture_means_day_variance_and_replay() -> None:
    store = replace(STORE, weekend_weight=1)
    for form, variance in (("poisson", 0), ("gamma_poisson", 0.25), ("zero_inflated", 1 / 9)):
        rules = replace(RULES, counts=form)
        dates = [DAY + timedelta(days=i) for i in range(1800)]
        rates = [sum(traffic_day(42, store, d, rules).expected_visits) / 100 for d in dates]
        assert mean(rates) == pytest.approx(1, abs=0.05)
        assert pvariance(rates) == pytest.approx(variance, abs=0.04)
        assert rates[:10][::-1] == [
            sum(traffic_day(42, store, d, rules).expected_visits) / 100
            for d in reversed(dates[:10])
        ]
        assert not any(traffic_day(42, store, DAY, rules, Conditions(closed=True)).expected_visits)
        assert not any(
            traffic_day(42, store, DAY, rules, Conditions(weather_factor=0)).expected_visits
        )
        if form == "zero_inflated":
            assert 100 < rates.count(0) < 260


@pytest.mark.parametrize(
    "change",
    [
        {"annual": "bad"},
        {"counts": "bad"},
        {"weekly": 1},
        {"hourly": 0},
        {"amplitude": float("nan")},
        {"shape": 0},
        {"peak": 1},
        {"quiet_chance": 1},
    ],
)
def test_invalid_traffic_rules(change: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        replace(RULES, **change)
    with pytest.raises(ValueError):
        traffic_rules(42, " ")
