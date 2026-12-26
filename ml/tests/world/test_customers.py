from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.environment import Conditions, environment
from jambo_ml.simulate.world.shopper import Preferences, preferences, shopper

S = business(42, 0)
D = date(2026, 1, 1)
ROWS = catalog(42, S, D)


def test_calendar() -> None:
    week = [environment(42, S, D + timedelta(days=i), seasonal=False) for i in range(7)]
    assert sum(sum(x.expected_visits) for x in week) == pytest.approx(S.weekly_visits)
    assert len({x.expected_visits for x in week}) > 2
    assert not any(environment(42, S, D, Conditions(closed=True)).expected_visits)
    assert sum(
        environment(42, S, D, Conditions(shock_factor=3)).expected_visits
    ) == pytest.approx(3 * sum(environment(42, S, D).expected_visits))
    with pytest.raises(ValueError):
        environment(42, S, D, Conditions(weather_factor=-1))


def test_counterfactual() -> None:
    policy = Preferences(1, 0, 1, 1)
    empty = tuple(replace(v, opening_units=0) for v in reversed(ROWS))
    by_id = {v.variant_id: v for v in ROWS}
    for i in range(40):
        intent = shopper(42, S, D, str(i), ROWS, policy)
        assert intent is not None
        assert intent == shopper(42, S, D, str(i), empty, policy)
        assert intent.return_after_days and intent.alternatives
        assert intent.first not in intent.alternatives
        for v in (intent.first, *intent.alternatives):
            assert by_id[v].launch <= D
            assert by_id[v].size == by_id[intent.first].size


def test_neutral_and_isolation() -> None:
    p = preferences(1, S)
    assert shopper(1, S, D, "x", ROWS, replace(p, conversion=0)) is None
    assert shopper(1, S, D, "x", [], p) is None
    with pytest.raises(ValueError):
        shopper(1, business(42, 1), D, "x", ROWS, p)
