"""The rules that came from several branches, connected to the runtime on 31 December.

What each rule says is tested beside the rule (tests/world). These tests hold the runtime to its
part: people get used to a sale, collections come when the trade delivers, a style is a boot or a
running shoe, and a shop has the sizes of its own runs.
"""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache

import pytest

from jambo_ml.simulate.assembly import KnownCuts, WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import run_batch
from jambo_ml.simulate.world.climate import climate, school_begins
from jambo_ml.simulate.world.goods import a_day_later, usual_start
from jambo_ml.simulate.world.size_runs import size_runs

SEED = 42
MONDAY = date(2026, 1, 5)
GOODS = replace(EVERYTHING, goods=True, tag_price=True)
JOINED = replace(GOODS, trades_calendar=True, departments=True, size_runs=True)


@lru_cache(maxsize=32)
def shop(index: int, options: WorldOptions, days: int = 365) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


# --- Used to a sale ---


def test_a_sale_is_noted_on_every_day_of_the_calendar_also_closed_ones() -> None:
    rule = shop(2, GOODS).demand.goods.rule
    item = "style-1", "black"
    by_hand: dict[tuple[str, str], float] = {}
    for off in (2000, 2000, 2000, 0):  # on for a day, two closed days, and one with nothing off
        by_hand = a_day_later(rule, by_hand, {item: off})
    known = KnownCuts()
    known.note(rule, MONDAY, {item: 2000})
    assert known.used_to == {}  # nobody is used to it on its first morning
    known.note(rule, MONDAY + timedelta(days=3), {})
    known.note(rule, MONDAY + timedelta(days=4), {})
    assert known.used_to == pytest.approx(by_hand)


def test_asking_twice_about_a_day_changes_nothing_and_a_new_run_begins_again() -> None:
    rule, item = shop(2, GOODS).demand.goods.rule, ("style-1", "black")
    known = KnownCuts()
    for days in (0, 1, 1, 1, 2):
        assert known.note(rule, MONDAY + timedelta(days=days), {item: 3000}) is False
    once = KnownCuts()
    for days in (0, 1, 2):
        once.note(rule, MONDAY + timedelta(days=days), {item: 3000})
    assert known.used_to == once.used_to != {}
    assert known.note(rule, MONDAY, {}) is True
    assert known.used_to == {}


def test_in_a_shop_a_sale_wins_fewer_people_the_longer_it_goes_on() -> None:
    scenario = world_store(SEED, 2, MONDAY, 150, GOODS)
    demand, days = scenario.demand, business_days(scenario.store, MONDAY, 150)
    row = next(row for row in demand.rows if row.launch < MONDAY)
    cuts = {r.variant_id: 3000 for r in demand.rows if r.style_id == row.style_id}
    item, seen = (row.style_id, row.color), []
    for day in days:
        demand.requests_for(day, cuts)
        used = demand._known_cuts.used_to
        seen.append(demand.goods.priced(day.day, item, 3000, used_to=used))
        if len(seen) == 1:
            assert seen[0] == demand.goods.priced(day.day, item, 3000)
            # Another question about the same day has no say in what people are used to.
            before = dict(used)
            demand._offers(day.day, {})
            assert demand._known_cuts.used_to == before
    assert seen == sorted(seen, reverse=True) and seen[-1] < 0.97 * seen[0]
    # The demand of the shop goes by it, and not only the rule.
    late = days[-1].day
    now = demand._offers(late, cuts)
    demand._known_cuts.used_to.clear()
    demand._last.clear()
    assert demand._offers(late, cuts) != now


# --- The trade's calendar, departments, sizes ---


def test_the_large_collections_come_in_spring_and_late_summer() -> None:
    found: Counter[int] = Counter()
    for index in range(8):
        rows = shop(index, JOINED).demand.rows
        found.update(
            {(index, r.style_id): r.launch.month for r in rows if r.launch > MONDAY}.values()
        )
    assert sum(found.values()) > 50
    assert (found[2] + found[3] + found[8] + found[9]) / sum(found.values()) > 0.6
    assert not found[12] and not found[1] and not found[7]


def test_a_place_without_winters_has_fewer_goods_for_the_cold_and_minds_the_weather_less() -> None:
    cold: dict[bool, list[float]] = {True: [], False: []}
    for index in range(16):
        plain, joined = shop(index, GOODS, 30), shop(index, JOINED, 30)
        place = climate(SEED, joined.store)
        kinds = Counter(joined.source["resolved"]["goods"]["kinds"].values())
        if kinds["cold"] + kinds["warm"] >= 20:
            share = kinds["cold"] / (kinds["cold"] + kinds["warm"])
            cold[place.for_the_cold > 0.45].append(share)
        weather = plain.demand.goods.rule.weather * place.minds_it
        assert joined.demand.goods.rule.weather == pytest.approx(weather)
    assert min(map(len, cold.values())) >= 2
    assert sum(cold[True]) / len(cold[True]) > 0.1 + sum(cold[False]) / len(cold[False])


def test_running_shoes_are_wanted_more_before_school_and_boots_are_not() -> None:
    demand = next(
        s.demand
        for index in range(16)
        if (s := shop(index, JOINED, 30)).store.segment == "footwear"
        and {"athletic", "boots"} <= set(s.demand.school.truly.values())
    )
    height = school_begins(SEED, demand.store, 2026) - timedelta(days=10)
    for name, more in (("athletic", True), ("boots", False)):
        style = next(
            style
            for style, truly in demand.school.truly.items()
            if truly == name and style not in demand.school.for_children
        )
        item = next(item for item in demand.goods.launches if item[0] == style)
        draws = demand.goods.draws(height)
        times = demand.school.on_top_of(draws, height)[item] / draws[item]
        assert times > 1.05 if more else times == 1.0


def test_the_shoppers_of_a_shop_go_by_the_school_year() -> None:
    demand = shop(2, JOINED, 30).demand
    height = school_begins(SEED, demand.store, 2026) - timedelta(days=10)
    assert demand._offers(height, {}) != replace(demand, school=None)._offers(height, {})


def test_who_buys_for_children_goes_by_the_sizes() -> None:
    children = 0
    for index in range(16):
        demand = shop(index, JOINED, 30).demand
        names = size_runs(SEED, demand.store).runs
        if not any(run.name.startswith("kids") for run in names):
            assert not demand.school.for_children
            continue
        for row in demand.rows:
            assert (row.style_id in demand.school.for_children) == ("kids" in row.size)
        children += len(demand.school.for_children)
    assert children > 20


def test_every_seasonal_item_begins_with_the_season_that_its_goods_are_for() -> None:
    months = {"cold": {8, 9, 10, 11}, "warm": {2, 3, 4, 5}}
    later = 0
    for index in range(8):
        demand = shop(index, JOINED).demand
        for item, begins in demand.seasons.begins.items():
            kind = demand.goods.kinds[item[0]]
            if kind != "all_year":
                assert begins.month in months[kind], (index, item, kind, begins)
                usual = {
                    usual_start(SEED, demand.store.store_id, item, kind, year)
                    for year in range(2023, 2029)
                }
                assert begins in usual, (index, item, kind, begins)
                later += demand.goods.launches[item] > MONDAY
    assert later > 50


def test_a_shop_has_the_sizes_of_its_own_runs_and_nobody_steps_from_the_largest_to_a_wide() -> None:
    scenario = next(s for i in range(16) if (s := shop(i, JOINED, 30)).store.segment == "footwear")
    sizes = {row.size for row in scenario.demand.rows}
    assert any(".5" in size for size in sizes)
    assert not any(".5" in row.size for row in shop(2, GOODS, 30).demand.rows)
    names = {row.variant_id: row.size for row in scenario.demand.rows}
    for name, beside in scenario.demand.beside.items():
        for other in (beside.below, beside.above):
            assert other is None or ("wide" in names[name].lower()) == (
                "wide" in names[other].lower()
            )


# --- All of it in a run ---


def test_a_run_with_all_of_it_adds_up_and_comes_out_the_same_twice() -> None:
    options = replace(
        JOINED,
        carry_over=True,
        next_versions=True,
        reasoned_sales=True,
        seasonal_sells_out=True,
        stock_costs=True,
        staff_roster=True,
        busy_floor=True,
        able_staff=True,
        stretched_mistakes=True,
        boxes_wait=True,
        owner_evenings=True,
        owner_hears=True,
        sound_returns=True,
        settled_stock=True,
        sound_shops=True,
        adviser="notes",
    )
    scenario = world_store(SEED, 2, MONDAY, 90, options)
    # The second time it is the same scenario object, whose shoppers knew a sale by the end.
    runs = [
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
        for _ in range(2)
    ]
    assert runs[0].hidden.outcomes == runs[1].hidden.outcomes
    assert runs[0].observed == runs[1].observed


def test_settings_that_need_others_are_refused_without_them() -> None:
    with pytest.raises(ValueError, match="trades_calendar is about"):
        WorldOptions(trades_calendar=True, core_styles=True, goods=True)
    with pytest.raises(ValueError, match="departments is about"):
        WorldOptions(departments=True, core_styles=True)
