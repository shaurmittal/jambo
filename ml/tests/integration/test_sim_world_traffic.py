"""Stores whose visitors follow rules of their own (ml/docs/world/MECHANISMS.md).

Without store_traffic_rules every store's traffic is worked out in one and the same way, only with
other numbers. With it, stores also differ in the way itself: how the year moves them, whether
weekends do, whether the hours do, and how much one day differs from the next by chance.
"""

import json
from collections import Counter
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import cache
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import DayDemand, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.core.streams import stream
from jambo_ml.simulate.demand.arrivals import arrival_times
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_manifest, run_to_disk
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.environment import environment
from jambo_ml.simulate.world.scenarios import conditions
from jambo_ml.simulate.world.traffic import TrafficRules, traffic_rules

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
QUARTER = 90

COMMON = WorldOptions()
OWN = WorldOptions(store_traffic_rules=True)
# Each switch, the rule it is about, and what that rule says once the effect is off.
CONTROLS = {
    "traffic_yearly": ("annual", "none"),
    "traffic_weekends": ("weekly", False),
    "traffic_hours": ("hourly", False),
    "traffic_counts": ("counts", "poisson"),
}
# With seed 42: a store with all four effects, one with many quiet days, and one whose days
# are all a bit busier or quieter than expected.
ALL_FOUR, QUIET_DAYS, UNEVEN_DAYS = 19, 12, 7


def store(index: int, options: WorldOptions = OWN, days: int = 1) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


@cache
def run_of(index: int, options: WorldOptions = OWN, days: int = QUARTER) -> RunResult:
    scenario = store(index, options, days)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def rules_of(scenario: StoreScenario) -> dict[str, object]:
    return scenario.source["resolved"]["traffic_rules"]


def shoppers(scenario: StoreScenario, offsets: list[int]) -> dict[int, DayDemand]:
    """Who comes on these days, counted from the first Monday, asked for in this order."""
    demand = {}
    for offset in offsets:
        (day,) = business_days(scenario.store, MONDAY + offset * DAY, 1)
        demand[offset] = scenario.demand.requests_for(day, {})
    return demand


def rows_until(result: RunResult, last_day: date) -> dict[str, list[object]]:
    """Every row of both layers up to the close of this day."""
    end = next(row.at for row in result.observed.cash if row.day == last_day)
    return {
        table.name: [row for row in getattr(log, table.name) if row.at <= end]
        for log in (result.observed, result.hidden)
        for table in fields(log)
    }


# --- Switched off ---


def test_stores_share_one_way_of_working_out_traffic_unless_asked() -> None:
    assert COMMON.store_traffic_rules is False
    assert "traffic_rules" not in store(0, COMMON).source["resolved"]


def test_switched_off_the_visits_are_those_of_the_common_calendar(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("the stores' own rules were asked for")

    monkeypatch.setattr(assembly, "traffic_rules", never)
    monkeypatch.setattr(assembly, "traffic_day", never)
    offsets = list(range(28))
    seen = 0
    for index in (ALL_FOUR, QUIET_DAYS):
        profile = business(SEED, index)
        for offset, demand in shoppers(store(index, COMMON), offsets).items():
            (day,) = business_days(profile, MONDAY + offset * DAY, 1)
            expected = environment(SEED, profile, day.day, conditions(SEED, profile, day.day))
            rng = stream(SEED, "arrivals", profile.store_id, day.day.isoformat())
            times = arrival_times(rng, day.opens_at, expected.expected_visits)
            assert demand.visits == len(times)
            assert {request.at for request in demand.requests} <= set(times)
            seen += demand.visits
    assert seen > 1000


@pytest.mark.parametrize("control", CONTROLS)
def test_a_control_means_nothing_while_the_main_switch_is_off(control: str) -> None:
    off = replace(COMMON, **{control: False})
    assert shoppers(store(ALL_FOUR, off), [0, 5]) == shoppers(store(ALL_FOUR, COMMON), [0, 5])


# --- Switched on: stores differ in more than their numbers ---


def test_the_stores_of_one_seed_get_different_rules() -> None:
    drawn = [rules_of(store(index)) for index in range(30)]
    assert {rules["annual"] for rules in drawn} == {"none", "additive", "multiplicative"}
    assert {rules["counts"] for rules in drawn} == {"poisson", "gamma_poisson", "zero_inflated"}
    assert {rules["weekly"] for rules in drawn} == {rules["hourly"] for rules in drawn}
    assert {rules["weekly"] for rules in drawn} == {True, False}


def test_a_store_with_quiet_days_has_days_when_it_is_open_and_nobody_comes() -> None:
    def empty_open_days(options: WorldOptions) -> int:
        result = run_of(QUIET_DAYS, options)
        is_open = {row.day for row in result.observed.store_days if row.is_open}
        return sum(row.visits == 0 and row.day in is_open for row in result.hidden.traffic)

    assert rules_of(store(QUIET_DAYS))["counts"] == "zero_inflated"
    # It expects over 200 visits a day, so an empty day is never just bad luck.
    assert empty_open_days(COMMON) == 0
    assert empty_open_days(OWN) > 5


def test_a_closed_day_stays_closed_and_empty() -> None:
    result = run_of(QUIET_DAYS)
    shut = {row.day for row in result.observed.store_days if not row.is_open}
    before = {row.day for row in run_of(QUIET_DAYS, COMMON).observed.store_days if not row.is_open}
    assert shut == before != set()
    assert {row.visits for row in result.hidden.traffic if row.day in shut} == {0}


# --- Switched on: the same store every time ---


def test_the_same_settings_give_the_same_rows_twice() -> None:
    again = run_batch(
        run_id="run-1", seed=SEED, scenarios=[store(ALL_FOUR, days=30)], code_revision="test"
    )
    assert again == run_of(ALL_FOUR, days=30)


@pytest.mark.parametrize("index", [ALL_FOUR, QUIET_DAYS, UNEVEN_DAYS])
def test_a_store_has_the_same_rules_and_the_same_first_week_in_a_longer_run(index: int) -> None:
    assert rules_of(store(index, days=7)) == rules_of(store(index, days=QUARTER))
    last_day = MONDAY + 6 * DAY
    week, quarter = run_of(index, days=7), run_of(index)
    assert rows_until(week, last_day) == rows_until(quarter, last_day)


def test_a_days_shoppers_do_not_depend_on_the_days_asked_for_before_it() -> None:
    offsets = [0, 5, 6, 40, 200]
    for index in (ALL_FOUR, QUIET_DAYS, UNEVEN_DAYS):
        forwards, backwards = shoppers(store(index), offsets), shoppers(store(index), offsets[::-1])
        assert forwards == backwards
        assert any(day.visits for day in forwards.values())


@pytest.mark.parametrize("index", [ALL_FOUR, QUIET_DAYS, UNEVEN_DAYS])
def test_the_same_shoppers_come_whatever_is_on_the_shelf(index: int) -> None:
    # Without offers. With them, a full shelf can lower a price and that can change a wish.
    options = replace(OWN, markdowns=False, campaigns=False)

    def asked(multiplier: float) -> list[tuple[object, ...]]:
        result = run_of(index, replace(options, stock_multiplier=multiplier), 28)
        return [
            (o.event_id, o.at, o.first_choice, o.alternatives, o.return_after_days)
            for o in result.hidden.outcomes
        ]

    assert asked(0) == asked(1) == asked(3) != []
    empty, full = (
        run_of(index, replace(options, stock_multiplier=times), 28).observed.sales
        for times in (0, 3)
    )
    assert len(empty) < len(full)


@pytest.mark.parametrize("index", [0, ALL_FOUR, QUIET_DAYS, UNEVEN_DAYS])
def test_the_stock_adds_up(index: int) -> None:
    result = run_of(index)
    assert result.observed.sales
    assert reconcile(result.observed, result.hidden) == ()


# --- One effect off for every store ---


@pytest.mark.parametrize("control", CONTROLS)
def test_each_effect_can_be_taken_away_from_every_store(control: str) -> None:
    rule, neutral = CONTROLS[control]
    off = replace(OWN, **{control: False})
    had_it = 0
    for index in range(20):
        own, without = rules_of(store(index)), rules_of(store(index, off))
        assert without[rule] == neutral
        # Nothing else about the store's rules moves.
        assert {**without, rule: own[rule]} == own
        had_it += own[rule] != neutral
    assert had_it > 5
    assert rules_of(store(ALL_FOUR))[rule] != neutral
    fortnight = list(range(14))
    assert shoppers(store(ALL_FOUR, off), fortnight) != shoppers(store(ALL_FOUR), fortnight)


@pytest.mark.parametrize(
    ("effect", "control"), [("seasonal", "traffic_yearly"), ("hourly", "traffic_hours")]
)
def test_the_older_switch_for_the_year_or_the_hours_still_works(effect: str, control: str) -> None:
    older, newer = (replace(OWN, **{name: False}) for name in (effect, control))
    # The manifest says what the store really got, whichever of the two took it away.
    assert rules_of(store(ALL_FOUR, older)) == rules_of(store(ALL_FOUR, newer))
    assert shoppers(store(ALL_FOUR, older), [0, 5]) == shoppers(store(ALL_FOUR, newer), [0, 5])


# --- The rules are hidden ---


def test_the_manifest_has_the_rules_of_a_store_and_nothing_else_in_a_run_does(
    tmp_path: Path,
) -> None:
    run_dir = run_to_disk(
        run_id="run-1", seed=SEED, scenarios=[store(ALL_FOUR, days=14)], root=tmp_path
    )
    (settings,) = read_manifest(run_dir)["scenario"]["stores"]
    rules = settings["source"]["resolved"]["traffic_rules"]
    assert rules == asdict(traffic_rules(SEED, f"store-{ALL_FOUR}"))
    json.dumps(rules)

    out = export_run(run_dir, tmp_path / "export")
    words = {rules["annual"], rules["counts"]}
    numbers = {rules["amplitude"], rules["peak"], rules["quiet_chance"]}
    files = [*(run_dir / "observed").glob("*.parquet"), *out.rglob("*.parquet")]
    assert len(files) == 2 * len(EXPORTED)
    for file in files:
        table = pl.read_parquet(file)
        assert not {"traffic_rules", *rules} & set(table.columns), file
        for column in table:
            values = set(column.drop_nulls().to_list())
            assert not values & words and not values & numbers, (file, column.name)
    for note in out.rglob("*.json"):
        text = note.read_text(encoding="utf-8")
        assert not any(word in text for word in (*words, "traffic"))


def test_no_rule_has_the_name_of_an_observed_column_or_a_model_input() -> None:
    names = Counter(field.name for field in fields(TrafficRules))
    names.update(["traffic_rules", "store_traffic_rules", *CONTROLS])
    observed = {
        column.name
        for table in fields(ObservedLog)
        for row in getattr(run_of(ALL_FOUR).observed, table.name)[:1]
        for column in fields(row)
    }
    assert len(observed) > 20
    assert not set(names) & (observed | set(FEATURE_ALLOWLIST))
