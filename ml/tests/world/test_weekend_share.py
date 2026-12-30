"""Check the store factor and the independent traffic switch together."""

from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.traffic import traffic_day, traffic_rules


def test_raw_and_effective_weekend_shares() -> None:
    raw = effective = legacy = 0
    for index in range(1000):
        base = business(42, index)
        store = business(42, index, flat_weekends_27=True)
        rules = traffic_rules(42, store.store_id)
        assert replace(store, weekend_weight=base.weekend_weight) == base
        if base.weekend_weight != 1:
            assert store == base
        raw += store.weekend_weight == 1
        effective += not rules.weekly or store.weekend_weight == 1
        legacy += not rules.weekly or base.weekend_weight == 1
    assert (raw, effective, legacy) == (94, 280, 489)


def test_weekend_change_preserves_the_ordinary_week_and_replay() -> None:
    monday = date(2026, 1, 5)
    directions = set()
    for i in reversed(range(80)):
        original = business(7, i, traffic_floor=False)
        assert original == business(7, i, traffic_floor=False, flat_weekends_27=False)
        store = business(7, i, traffic_floor=False, flat_weekends_27=True)
        if store == original:
            continue
        assert original.weekend_weight == 1
        assert (
            business(7, i, flat_weekends_27=True, floor_requests=(4, 6)).weekend_weight
            == store.weekend_weight
        )
        directions.add(store.weekend_weight > 1)
        rules = replace(
            traffic_rules(7, store.store_id), annual="none", counts="poisson", weekly=True
        )
        week = [
            sum(traffic_day(7, store, monday + timedelta(days=j), rules).expected_visits)
            for j in range(7)
        ]
        assert sum(week) == pytest.approx(store.weekly_visits)
        assert week[5] / week[0] == pytest.approx(store.weekend_weight)
        flat = replace(rules, weekly=False)
        assert traffic_day(7, store, monday, flat) == traffic_day(7, original, monday, flat)
    assert directions == {False, True}


def test_weekend_flag_is_boolean() -> None:
    with pytest.raises(ValueError, match="flat_weekends_27"):
        business(42, 0, flat_weekends_27=1)  # type: ignore[arg-type]
