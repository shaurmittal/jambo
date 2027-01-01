"""The economy, the neighbours and the hours of the door in the runtime (THE-STREET.md)."""

import json
from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world import neighbours as near
from jambo_ml.simulate.world.economy import (
    Economy,
    TownNews,
    economy,
    minds_prices,
    slumps,
)
from jambo_ml.simulate.world.known_dates import Fair, KnownDates, known_dates
from jambo_ml.simulate.world.opening_hours import OpeningHours, opening_hours
from jambo_ml.simulate.world.owner_types import owner_type

SEED = 42
MONDAY = date(2026, 1, 5)
OFF = replace(EVERYTHING, goods=True, tag_price=True)
ON = replace(OFF, economy=True, neighbours=True, opening_hours=True, known_dates=True)


def test_all_four_are_written_down_and_a_longer_run_says_the_same() -> None:
    said = world_store(SEED, 1, MONDAY, 14, ON).source["resolved"]
    json.dumps(said)
    longer = world_store(SEED, 1, MONDAY, 60, ON).source["resolved"]
    for name in ("neighbours", "opening_hours", "known_dates"):
        assert said[name] == longer[name]
    assert said["economy"]["town"] == longer["economy"]["town"]
    off = world_store(SEED, 1, MONDAY, 14, OFF).source["resolved"]
    assert not {"economy", "neighbours", "opening_hours", "known_dates"} & set(off)


def test_each_reaches_how_many_come() -> None:
    demand = world_store(SEED, 1, MONDAY, 40, OFF).demand
    day = business_days(demand.store, MONDAY, 40)[30]
    before = demand._traffic(day)
    opens = near.Change(near.OPENS, MONDAY, -0.2, 1)
    around = replace(demand, around=near.Neighbours((opens,), 0, 0.0, 0.0))
    assert around._traffic(day) == pytest.approx([0.8 * x for x in before])
    news = TownNews("an employer comes", MONDAY, 0.1, 1, None)
    town = replace(demand, times=Economy(0.0, 0.7, (news,)))
    assert town._traffic(day) == pytest.approx([1.1 * x for x in before])
    fair = Fair("parade", day.day.isocalendar().week, 1, 1.5)
    parade = replace(demand, dates=KnownDates(0, 0.0, 0.0, 0.0, 0.0, (fair,)))
    monday = day.day - timedelta(days=day.day.weekday())
    saturday = business_days(demand.store, monday + timedelta(days=5), 1)[0]
    usual = demand._traffic(saturday)
    assert parade._traffic(saturday) == pytest.approx([1.5 * x for x in usual])
    assert sum(usual) > 0
    late = replace(demand, hours=OpeningHours(0, 0, 2, 0.0, 0.0))
    assert late._traffic(day)[-2:] == (0.0, 0.0)
    assert late._traffic(day)[:-2] == before[:-2]


def test_a_new_rival_makes_people_choose_cheaper_shoes() -> None:
    demand = world_store(SEED, 1, MONDAY, 40, OFF).demand
    price = {row.variant_id: row.price_cents for row in demand.rows}

    def asked(minds: float) -> float:
        opens = near.Change(near.OPENS, MONDAY, -0.1, 1, minds=minds)
        shoppers = replace(demand, around=near.Neighbours((opens,), 0, 0.0, 0.0))
        cents = []
        for day in business_days(demand.store, MONDAY, 40):
            wishes = shoppers.requests_for(day, {}).requests
            cents += [price[wish.first_choice] for wish in wishes]
        return mean(cents)

    assert asked(0.9) < 0.97 * asked(0.0)


def test_nobody_buys_when_the_door_is_shut_and_the_books_add_up() -> None:
    scenario = world_store(SEED, 1, MONDAY, 45, ON)
    demand = replace(scenario.demand, hours=OpeningHours(1, 2, 0, 0.0, 0.5))
    runs = run_stores(run_id="synthetic-v1-test", scenarios=[replace(scenario, demand=demand)])
    ((observed, _),) = runs
    days = business_days(scenario.store, MONDAY, 45)
    for day in (d for d in days if d.day.weekday() == 6):
        for wish in demand.requests_for(day, {}).requests:
            assert day.opens_at + timedelta(hours=1) <= wish.at < day.closes_at - timedelta(hours=2)
    assert observed.sales


def test_what_a_shop_drew_is_what_its_shoppers_go_by() -> None:
    scenario = world_store(SEED, 1, MONDAY, 14, ON)
    demand, shop = scenario.demand, scenario.store.store_id
    assert demand.times == economy(SEED, shop, MONDAY)
    assert demand.around == near.neighbours(SEED, shop, MONDAY)
    assert demand.dates == known_dates(SEED, shop, scenario.store.currency)
    # EVERYTHING has owner types, so a careless owner comes late more often.
    assert demand.hours == opening_hours(SEED, shop, owner_type(SEED, shop))
    assert demand.hours != opening_hours(SEED, shop)
    off = world_store(SEED, 1, MONDAY, 14, OFF).demand
    assert (off.times, off.around, off.dates, off.hours) == (None, None, None, None)


def test_bad_times_and_a_rival_add_up_in_how_much_people_mind_a_price() -> None:
    demand = world_store(SEED, 1, MONDAY, 14, OFF).demand
    slump = next(s for s in slumps(SEED) if s.begins > MONDAY)
    opens = near.Change(near.OPENS, MONDAY, -0.1, 1, minds=0.2)
    both = replace(demand, times=Economy(1.0, 0.6), around=near.Neighbours((opens,), 0, 0.0, 0.0))
    bad = minds_prices(Economy(1.0, 0.6), SEED, demand.store.currency, slump.ends)
    assert bad > 0.05
    assert both._minds(slump.ends) == pytest.approx(0.2 + bad)
    assert demand._minds(slump.ends) == 0
