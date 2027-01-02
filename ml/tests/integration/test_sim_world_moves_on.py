"""moves_on in a whole shop (MOVES-ON.md)."""

from collections import Counter
from dataclasses import replace
from datetime import UTC, date, datetime
from functools import lru_cache

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import run_stores
from jambo_ml.simulate.core.checks import check_who_moves_on
from jambo_ml.simulate.core.interfaces import DayDemand, Request
from jambo_ml.simulate.world.markdown_steps import shoe_of

SEED, FIRST, DAYS = 42, date(2026, 1, 5), 150
ON, OFF = replace(REBUILT, moves_on=True), replace(REBUILT, moves_on=False)
STORES = (2, 5)


@lru_cache(maxsize=8)
def lived(index: int, options: WorldOptions) -> tuple:
    scenario = world_store(SEED, index, FIRST, DAYS, options)
    ((observed, hidden),) = run_stores(run_id="p", scenarios=[scenario])
    return scenario, observed, hidden


def test_it_is_off_and_says_what_it_needs() -> None:
    assert not WorldOptions().moves_on
    with pytest.raises(ValueError, match="moves_on is about"):
        WorldOptions(moves_on=True)


def test_fewer_miss_a_shoe_that_is_gone_and_more_ask() -> None:
    missed, asked = Counter(), Counter()
    for index in STORES:
        for options in (ON, OFF):
            _, _, hidden = lived(index, options)
            late = [r for r in hidden.not_on_the_wall if (r.at.date() - FIRST).days >= 75]
            missed[options.moves_on] += len(late)
            asked[options.moves_on] += len(hidden.outcomes)
    assert missed[True] < 0.8 * missed[False]
    assert asked[True] > asked[False]


def test_the_manifest_names_what_was_drawn() -> None:
    for index in STORES:
        drawn = lived(index, ON)[0].source["resolved"]
        assert drawn["moves_on"]["range_pull"] == drawn["demand_habits"]["range_pull"]
        assert 30 <= drawn["moves_on"]["half_life_days"] <= 120
        assert "moves_on" not in lived(index, OFF)[0].source["resolved"]


def day_of(*requests: Request) -> DayDemand:
    return DayDemand(5, requests)


def test_a_day_on_which_somebody_forgets_what_is_there_is_refused() -> None:
    scenario = lived(STORES[0], ON)[0]
    here = next(iter(scenario.shoes))
    there = next(v for v in scenario.shoes if shoe_of(v) != shoe_of(here))
    wish = Request("v-1", datetime(2026, 1, 5, 20, tzinfo=UTC), here)
    made = day_of(wish)
    check_who_moves_on(scenario, made, made, {here, there})
    check_who_moves_on(scenario, made, day_of(replace(wish, first_choice=there)), {there})
    check_who_moves_on(scenario, made, day_of(), {there})
    for now, seen in (
        (day_of(replace(wish, first_choice=there)), {here, there}),
        (day_of(replace(wish, first_choice=there)), set()),
        (day_of(), {here}),
        (day_of(wish, replace(wish, request_id="another")), {here}),
    ):
        with pytest.raises(ValueError, match="forgot what is there"):
            check_who_moves_on(scenario, made, now, seen)
