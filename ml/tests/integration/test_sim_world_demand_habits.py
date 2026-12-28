"""Every store with demand of its own (demand_habits), and trends on no grid (drawn_spells).

The first gives each store habits of its own (world/demand_habits.py). The second is the region's:
its trends and moods begin on any day (world/lifecycle.py). They work apart and together. What
the store can see may name neither.
"""

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import asdict, replace
from datetime import date
from functools import cache

import pytest

from jambo_ml.simulate.assembly import WorldDemand, WorldOptions, world_store
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.generate import default_run_id, parse
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.catalog_habits import believed_appeal
from jambo_ml.simulate.world.demand_habits import demand_habits
from jambo_ml.simulate.world.scenarios import conditions

SEED = 42
MONDAY = date(2026, 1, 5)
DAYS = 140
STORES = range(8)

OFF = WorldOptions()
ON = WorldOptions(demand_habits=True)
SPELLS = WorldOptions(drawn_spells=True)
# The settings proposed for training data (docs/data-card-synthetic-v1.md), with what came later.
PROPOSED = WorldOptions(
    price_replay=True,
    store_product_rules=True,
    store_operation_rules=True,
    store_traffic_rules=True,
    cartons=True,
    supplier_bills=True,
    store_range=True,
    low_traffic_floor=True,
    cash_for_range=True,
    flexible_launch=True,
    partial_refills=True,
    sold_is_established=True,
    flat_weekends_27=True,
    collections=True,
    catalog_habits=True,
)
ALL = replace(PROPOSED, demand_habits=True, drawn_spells=True)


@cache
def scenario(index: int, options: WorldOptions = ALL, days: int = DAYS) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


@cache
def lived(index: int, options: WorldOptions = ALL) -> RunResult:
    return run_batch(
        run_id="run-1", seed=SEED, scenarios=[scenario(index, options)], code_revision="test"
    )


def resolved(index: int, options: WorldOptions = ALL) -> Mapping[str, object]:
    return scenario(index, options).source["resolved"]


def shoppers(index: int, options: WorldOptions = ALL) -> WorldDemand:
    demand = scenario(index, options).demand
    assert isinstance(demand, WorldDemand)
    return demand


def test_both_are_off_unless_asked_for_and_then_say_nothing() -> None:
    assert (OFF.demand_habits, OFF.drawn_spells) == (False, False)
    assert "demand_habits" not in resolved(0, OFF)
    assert scenario(0, OFF).source["interim"]["returns"]["sellable_share"] == 0.9


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with the proposed settings"])
def test_the_manifest_says_what_the_store_drew(options: WorldOptions) -> None:
    for index in STORES:
        habits = demand_habits(SEED, f"store-{index}")
        says = resolved(index, options)["demand_habits"]
        assert says == asdict(habits)
        assert json.loads(json.dumps(says)) == says
        assert shoppers(index, options).habits == habits


def test_the_store_is_shut_on_the_days_its_own_habits_say_and_nobody_comes_then() -> None:
    differ = 0
    for index in range(30):
        made = scenario(index, ON, 365)
        habits = demand_habits(SEED, made.store.store_id)
        days = business_days(made.store, MONDAY, 365)
        shut = {
            day.day for day in days if conditions(SEED, made.store, day.day, habits=habits).closed
        }
        assert shut == {day for day in made.closed_days if day <= days[-1].day}
        for day in days:
            if day.day in shut:
                assert made.demand.requests_for(day, {}).visits == 0
        differ += shut != {day for day in scenario(index, OFF, 365).closed_days}
    assert differ > 10


def test_returns_come_later_and_more_of_them_cannot_be_sold_again() -> None:
    """Added up over the stores, each against its own share. Without store_operation_rules,
    which leave some stores without any returns."""
    late = 0
    back, unworn, expected = 0, 0, 0.0
    for index in STORES:
        share = demand_habits(SEED, f"store-{index}").sellable_share
        assert scenario(index, ON).source["interim"]["returns"]["sellable_share"] == share
        kinds = Counter(row.reason for row in lived(index, ON).hidden.return_reasons)
        back += sum(kinds.values())
        unworn += kinds["unworn"]
        expected += share * sum(kinds.values())
        days = business_days(scenario(index, ON).store, MONDAY, 20)
        late += sum(
            (request.return_after_days or 0) > 31
            for day in days
            for request in scenario(index, ON).demand.requests_for(day, {}).requests
        )
    assert late > 0
    # Four standard errors of a share, at its widest.
    assert abs(unworn - expected) < 4 * (back / 4) ** 0.5
    assert unworn < 0.9 * back


def test_spells_change_what_is_asked_for_and_not_who_comes() -> None:
    differ = 0
    for index in STORES:
        for day in business_days(scenario(index, OFF).store, MONDAY, 60):
            off = shoppers(index, OFF).requests_for(day, {})
            on = shoppers(index, SPELLS).requests_for(day, {})
            assert on.visits == off.visits
            differ += [r.first_choice for r in on.requests] != [
                r.first_choice for r in off.requests
            ]
    assert differ > 0


def test_the_owner_judges_styles_that_are_as_unequal_as_they_are_here() -> None:
    for index in STORES:
        spread = demand_habits(SEED, f"store-{index}").appeal_spread
        says = resolved(index)["catalog_habits"]
        assert says["appeal_spread"] == spread
        beliefs = scenario(index).back_office._beliefs
        for (style, color), belief in beliefs.items():
            assert belief == believed_appeal(
                SEED, f"store-{index}", style, color, says["eye"], spread=spread
            )


def test_every_store_reconciles() -> None:
    for index in STORES:
        result = lived(index)
        assert reconcile(result.observed, result.hidden) == ()


def test_no_table_of_the_store_names_a_habit() -> None:
    observed = repr(lived(0).observed)
    for word in ("appeal", "spread", "trend", "shock", "sellable_share", "spell"):
        assert word not in observed


def test_they_have_flags_and_a_place_in_the_name() -> None:
    words = ["--seed", "42", "--stores", "1", "--days", "7", "--first-day", "2026-01-05"]
    settings = parse([*words, "--demand-habits", "--drawn-spells"]).settings
    assert settings.options == replace(OFF, demand_habits=True, drawn_spells=True)
    assert default_run_id(settings).endswith("with-demand-habits-with-drawn-spells")
