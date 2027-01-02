"""place_year and winters in a whole shop (PLACE-YEAR.md, WINTERS.md)."""

from dataclasses import replace
from datetime import date, timedelta
from math import exp

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.world.climate import climate
from jambo_ml.simulate.world.place import warm_spell, warmth
from jambo_ml.simulate.world.winters import snow_factor

SEED, FIRST = 42, date(2026, 1, 5)
OFF = replace(REBUILT, place_year=False, winters=False)
MONTHS, SNOW = replace(OFF, place_year=True), replace(OFF, winters=True)


def test_both_are_off_and_say_what_they_need() -> None:
    assert not WorldOptions().place_year and not WorldOptions().winters
    with pytest.raises(ValueError, match="place_year is about"):
        WorldOptions(place_year=True)
    with pytest.raises(ValueError, match="winters is about"):
        WorldOptions(winters=True)


def test_the_wave_that_nobody_knew_is_gone_and_the_manifest_says_so() -> None:
    waves = set()
    for index in range(6):
        was = world_store(SEED, index, FIRST, 30, OFF).source["resolved"]
        scenario = world_store(SEED, index, FIRST, 30, MONTHS)
        now = scenario.source["resolved"]
        waves.add(was["traffic_rules"]["annual"])
        assert now["traffic_rules"]["annual"] == "none"
        assert scenario.demand.rules.annual == "none"
        assert "months" not in was["store_calendar"] and "place_year" not in was
        assert len(now["store_calendar"]["months"]) == 12
        assert len(now["place_year"]["months"]) == 12
    assert len(waves) > 1


def test_the_shoppers_come_by_those_months() -> None:
    moved = 0
    for index in range(4):
        scenario = world_store(SEED, index, FIRST, 365, MONTHS)
        plain = replace(scenario.demand, options=replace(MONTHS, place_year=False))
        wanted = scenario.source["resolved"]["store_calendar"]
        for day in business_days(scenario.store, FIRST, 365)[::30]:
            if day.day.day == 15 or day.day in scenario.closed_days:
                continue
            a, b = sum(scenario.demand._traffic(day)), sum(plain._traffic(day))
            if b:
                moved += abs(a / b - 1) > 0.02
        assert wanted["usual_months"] is not None
    assert moved > 10


def test_the_snow_is_in_the_wish_for_goods_for_the_cold_and_in_no_other() -> None:
    was = world_store(SEED, 1, FIRST, 365, OFF).demand.goods
    now = world_store(SEED, 1, FIRST, 365, SNOW).demand.goods
    assert was.snow is None and now.snow
    store = world_store(SEED, 1, FIRST, 7, SNOW).store
    assert now.hard == climate(SEED, store).winter > 0
    for n in range(300, 365, 7):
        day = FIRST + timedelta(days=n)
        before, after = was.draws(day), now.draws(day)
        for item, factor in before.items():
            snow = 1.0
            if was.kinds[item[0]] == "cold":
                # How warm the whole winter is goes out of the weather and the season. It is what
                # says whether there is snow, and must not count twice.
                lean = warmth(SEED, now.region, day) - warm_spell(SEED, now.region, day)
                snow = exp(now.rule.weather * lean) / was._season("cold", day)
                snow *= snow_factor(SEED, now.region, day, now.snow[item[0]], now.hard)
            assert after[item] == pytest.approx(factor * snow)
