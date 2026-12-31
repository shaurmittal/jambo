"""Last year's model, with carry_over and next_versions (ml/docs/world/CARRY-OVER.md).

The world has the draws (world/carry_over.py). These tests hold the runtime to its part: the
shoppers meet them, core shoes do not lose by age, and the owner is not told how well a shoe
carries over.
"""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.world.carry_over import times_back
from jambo_ml.simulate.world.core_styles import StyleSeasons
from jambo_ml.simulate.world.supplier_stock import still_wanted

SEED = 42
MONDAY = date(2026, 1, 5)
DAYS = 75
CARRIES = replace(EVERYTHING, carry_over=True)
SHOPS = (0, 4, 7)


def shop(index: int, options: WorldOptions, days: int = DAYS) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


@lru_cache(maxsize=64)
def lived(index: int, options: WorldOptions) -> RunResult:
    return run_batch(
        run_id="run-1", seed=SEED, scenarios=[shop(index, options)], code_revision="test"
    )


def wanted(result: RunResult) -> Counter[tuple[str, str]]:
    """The first choices of each style in a colour."""
    found: Counter[tuple[str, str]] = Counter()
    for row in result.hidden.outcomes:
        found[tuple(row.first_choice.split("/")[-3:-1])] += 1
    return found


def test_both_are_off_by_default_and_then_nothing_is_drawn() -> None:
    assert WorldOptions().carry_over is False and WorldOptions().next_versions is False
    assert EVERYTHING.carry_over is False and EVERYTHING.next_versions is False
    scenario = shop(0, EVERYTHING)
    assert not {"carry_over", "next_versions"} & set(scenario.source["resolved"])
    assert type(scenario.demand.seasons) is StyleSeasons
    assert scenario.back_office.last_years_sells == 1.0


def test_settings_that_do_not_go_together_are_refused() -> None:
    with pytest.raises(ValueError, match="carry_over is about"):
        WorldOptions(carry_over=True)
    with pytest.raises(ValueError, match="next_versions is about"):
        WorldOptions(next_versions=True, core_styles=True)


@pytest.mark.parametrize("index", SHOPS)
def test_a_seasonal_shoe_is_wanted_its_own_part_in_its_second_season(index: int) -> None:
    before, after = (shop(index, o).demand.seasons for o in (EVERYTHING, CARRIES))
    middle = timedelta(days=after.rule.season_days // 2)
    lose = 0
    for item, begins in after.begins.items():
        if item[0] in after.core:
            assert all(item not in after.aged(MONDAY + timedelta(days=n)) for n in (0, 400, 800))
            continue
        first = after.new_in[item] + middle
        again = date(first.year + 1, 1, 1) + timedelta(days=first.timetuple().tm_yday - 1)
        # Without the setting the second season is as good as the first.
        assert before.wishes(first)[item] == before.wishes(again)[item] == 1.0
        assert after.wishes(first)[item] == 1.0
        assert after.wishes(again)[item] == pytest.approx(after.keeps[item])
        assert begins.day == after.new_in[item].day
        lose += after.keeps[item] < 1
    assert lose


@pytest.mark.parametrize("index", SHOPS)
def test_fewer_people_come_for_last_years_shoes(index: int) -> None:
    seasons = shop(index, CARRIES).demand.seasons
    old = {
        item
        for item, part in seasons.keeps.items()
        if part < 1 and times_back(seasons.new_in[item], MONDAY)
    }
    off, on = wanted(lived(index, EVERYTHING)), wanted(lived(index, CARRIES))
    assert sum(off[item] for item in old) > sum(on[item] for item in old)


@pytest.mark.parametrize("index", SHOPS)
def test_the_others_get_their_shoppers_and_nobody_stays_away(index: int) -> None:
    menus = []
    for options in (EVERYTHING, CARRIES):
        demand = shop(index, options).demand
        menus.append([m for o in demand._offers(MONDAY, {}).offers.values() for m in o.menus])
    core = shop(index, CARRIES).demand.seasons.core
    more = 0
    for before, after in zip(*menus, strict=True):
        assert after.ids == before.ids
        assert after.conversion == pytest.approx(before.conversion)
        shares = [
            sum(n for name, n in menu.wanted() if name.split("/")[-3] in core)
            / sum(n for _, n in menu.wanted())
            for menu in (before, after)
        ]
        assert shares[1] >= shares[0] - 1e-12
        more += shares[1] > shares[0]
    assert more


def test_a_shoe_that_is_stopped_and_last_years_loses_once() -> None:
    before, after = shop(4, EVERYTHING).demand, shop(4, CARRIES).demand
    both = 0
    for day in (MONDAY + timedelta(days=n) for n in (0, 200, 400, 700)):
        plain, aged = StyleSeasons.wishes(after.seasons, day), after.seasons.aged(day)
        without, with_it = before._wishes(day), after._wishes(day)
        for item, row in {(row.style_id, row.color): row for row in after.rows}.items():
            still = still_wanted(SEED, after.stock_of[row.supplier_id], row, day)
            left = aged.get(item, 1.0)
            both += still < 1 and left < 1
            assert with_it.get(item, 1.0) == pytest.approx(plain.get(item, 1.0) * min(still, left))
            assert without.get(item, 1.0) == pytest.approx(plain.get(item, 1.0) * still)
    assert both


def test_the_owner_has_a_rule_of_thumb_and_not_the_truth() -> None:
    scenario = shop(4, CARRIES)
    owner, truth = scenario.back_office, scenario.source["resolved"]["carry_over"]
    assert type(owner.style_seasons) is StyleSeasons
    assert owner.last_years_sells == truth["owner_reckons"] < 1
    assert len(truth["keeps"]) == len(scenario.demand.seasons.keeps)
    for row in owner.rows:
        begins = owner._seasons_begin.get((row.style_id, row.color))
        if begins is None or row.launch == MONDAY:
            continue
        # Nobody marks a new shoe for last year's when they buy it for the first time.
        assert owner._reckons_with(row, begins) == 1.0
        assert owner._reckons_with(row, begins + timedelta(days=365)) == owner.last_years_sells
    # What a shop's records say of its shoes is the same with and without it.
    assert lived(4, CARRIES).observed.catalog == lived(4, EVERYTHING).observed.catalog


def test_the_next_version_takes_shoppers_from_the_old_one() -> None:
    with_versions = replace(EVERYTHING, next_versions=True)
    scenario = shop(7, with_versions, 365)
    seasons, told = scenario.demand.seasons, scenario.source["resolved"]["next_versions"]
    assert told and {style: new.day.isoformat() for style, new in seasons.replaced.items()} == {
        style: new["day"] for style, new in told.items()
    }
    brands = {row.style_id: row.supplier_id for row in scenario.demand.rows}
    without = shop(7, EVERYTHING, 365).demand
    for style, new in seasons.replaced.items():
        assert {style, new.by} <= seasons.core and brands[style] == brands[new.by]
        item = next(item for item in seasons.begins if item[0] == style)
        the_day_before = new.day - timedelta(days=1)
        assert seasons.aged(the_day_before).get(item, 1.0) == 1.0
        assert seasons.aged(new.day)[item] == new.keeps
        assert scenario.demand._wishes(new.day)[item] <= without._wishes(new.day).get(item, 1.0)
    # The seasonal ones are left alone.
    assert not seasons.keeps


def test_a_run_is_the_beginning_of_a_longer_one() -> None:
    options = replace(CARRIES, next_versions=True)
    short, long = (shop(7, options, days).demand.seasons for days in (200, 500))
    assert all(long.keeps[item] == part for item, part in short.keeps.items())
    assert short.replaced == {
        old: new for old, new in long.replaced.items() if (new.by in {i[0] for i in short.begins})
    }


# --- Together with goods, which has an ageing of its own (goods.py, a_year_later) ---

GOODS = replace(EVERYTHING, goods=True, tag_price=True)
BOTH = replace(GOODS, carry_over=True)
SOME_DAYS = tuple(MONDAY + timedelta(days=n) for n in (0, 100, 250, 400, 700, 1100))


@pytest.mark.parametrize("index", SHOPS)
def test_with_goods_an_item_has_the_larger_loss_by_age_and_never_both(index: int) -> None:
    theirs, both = shop(index, GOODS).demand, shop(index, BOTH).demand
    seasons, ours_larger, theirs_larger = both.seasons, 0, 0
    for day in SOME_DAYS:
        before, after, own = theirs.goods.draws(day), both.goods.draws(day), seasons.aged(day)
        for item, draw in before.items():
            if item[0] in seasons.core:
                assert after[item] == draw
                continue
            age, part = both.goods._age(item, day), own.get(item, 1.0)
            assert after[item] == pytest.approx(draw / age * min(age, part))
            ours_larger += part < age < 1
            theirs_larger += age < part < 1
        # The seasons say when a shoe is wanted, and nothing of its age a second time.
        assert both.goods.wishes(seasons, day) == theirs.goods.wishes(theirs.seasons, day)
    assert ours_larger and theirs_larger


def test_with_goods_a_stopped_shoe_has_the_largest_of_three_losses() -> None:
    demand = shop(4, BOTH).demand
    seen = 0
    for day in SOME_DAYS:
        wishes, plain = demand._wishes(day), demand.goods.wishes(demand.seasons, day)
        aged = demand.goods.aged(day)
        for item, row in {(row.style_id, row.color): row for row in demand.rows}.items():
            still = still_wanted(SEED, demand.stock_of[row.supplier_id], row, day)
            left = aged.get(item, 1.0)
            # What age takes is in the draws. The wishes only add what a stop takes beyond it.
            together = left * wishes.get(item, 1.0) / plain.get(item, 1.0)
            assert together == pytest.approx(min(still, left))
            seen += still < left < 1
    assert seen


def test_goods_does_what_it_did_while_carry_over_is_off() -> None:
    plain = shop(7, GOODS, 365).demand
    versions = shop(7, replace(GOODS, next_versions=True), 365).demand
    assert plain.goods.last_years is None and versions.seasons.replaced
    # Without kinds of goods the losses stay with the seasons.
    assert shop(4, replace(CARRIES, tag_price=True)).demand.goods.last_years is None
    for day in SOME_DAYS:
        gone = {s: new.keeps for s, new in versions.seasons.replaced.items() if day >= new.day}
        after = versions.goods.draws(day)
        for item, draw in plain.goods.draws(day).items():
            assert after[item] == pytest.approx(draw * gone.get(item[0], 1.0))
