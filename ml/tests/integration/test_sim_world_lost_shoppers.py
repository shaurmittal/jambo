"""Shoppers who stay away after an empty shelf, with lost_shoppers (ml/docs/world/LOST-SHOPPERS.md).

Without it just as many people come whatever happened to them. With it some of a store's shoppers
stay at home for a while when many have lately left with nothing. The world says who. These tests
hold the runtime to its part: the same people are made either way, the memory hears what really
happened, and those who come are otherwise untouched.
"""

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_fixed_costs import ALL as ALL_BUT
from test_sim_world_quarter import rows_of

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import DayDemand
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import StayedHome
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, read_manifest, run_fingerprint
from jambo_ml.simulate.world.lost_shoppers import (
    LostShoppers,
    after_a_day,
    first_memory,
    lost_shoppers,
    stays_away,
)

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
RULES = ("owner", "last_month", "weeks_of_stock")
FILE = "synthetic_hidden_stayed_home.parquet"

OFF = WorldOptions()
ON = WorldOptions(lost_shoppers=True)
ALL = replace(ALL_BUT, lost_shoppers=True)
LONG = 200


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


def rule_of(index: int) -> LostShoppers:
    return lost_shoppers(SEED, f"store-{index}")


# Small stores, so that this is quick: one whose shoppers mind most, and one where nobody does.
MINDS, NOBODY = 183, 191


@lru_cache(maxsize=16)
def lived(index: int, options: WorldOptions = ALL, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def crowd(index: int, result: RunResult) -> dict[date, DayDemand]:
    """Everybody who might have come, made again day by day at the prices of the run."""
    scenario = world_store(SEED, index, MONDAY, LONG, ALL)
    offers: dict[str, int] = {}
    changes = {}
    for row in result.observed.price_changes:
        changes.setdefault(row.day, []).append(row)
    made = {}
    for day in business_days(scenario.store, MONDAY, len(result.observed.store_days)):
        for row in changes.get(day.day, ()):
            offers[row.variant_id] = row.discount_bps
        made[day.day] = scenario.demand.requests_for(day, {v: b for v, b in offers.items() if b})
    return made


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.lost_shoppers is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    assert not (run_dir / "hidden" / FILE).exists()
    assert read_hidden(run_dir).stayed_home == ()
    assert "Stayed at home" not in measure_run(run_dir).to_markdown()


# --- Written down ---


def test_the_manifest_has_what_the_store_drew() -> None:
    kinds = set()
    for index in range(20):
        says, rule = source(index)["resolved"], rule_of(index)
        drawn = asdict(rule) if rule.strength else {"strength": 0.0, "half_life_days": None}
        assert says == source(index, OFF)["resolved"] | {"lost_shoppers": drawn}
        kinds.add(rule.strength > 0)
    assert kinds == {True, False}
    json.dumps(says)


def test_the_two_stores_are_the_kinds_this_file_says_they_are() -> None:
    assert rule_of(NOBODY).strength == 0 < 0.5 < rule_of(MINDS).strength
    assert sum(row.requests for row in lived(MINDS).hidden.stayed_home) > 0
    assert sum(row.visits for row in lived(NOBODY).hidden.stayed_home) == 0


# --- Who stays at home ---


@pytest.mark.parametrize("rule", RULES)
def test_the_world_says_who_from_what_happened_to_shoppers(rule: str) -> None:
    """Work out who stays at home again, from the rows of the run and the world's functions."""
    options = replace(ALL, buying_rule=rule)
    result, habit = lived(MINDS, options), rule_of(MINDS)
    scenario = world_store(SEED, MINDS, MONDAY, 1, options)
    weekly = scenario.store.weekly_visits * scenario.demand.policy.conversion
    memory, name = first_memory(habit, weekly), f"store-{MINDS}"
    outcomes = {}
    for row in result.hidden.outcomes:
        outcomes.setdefault(row.event_id.split("/")[0], []).append(row)
    everybody = crowd(MINDS, result)
    traffic = {row.day: row for row in result.hidden.traffic}
    assert len(result.hidden.stayed_home) == len(everybody) == LONG
    for row in result.hidden.stayed_home:
        made = everybody[row.day]
        gone = {
            visit
            for visit in (f"{row.day}/visit-{n:05d}" for n in range(1, made.visits + 1))
            if stays_away(SEED, name, visit, habit, memory)
        }
        came = [r for r in made.requests if r.request_id not in gone]
        asked = outcomes.get(str(row.day), [])
        assert (row.visits, row.requests) == (len(gone), len(made.requests) - len(came))
        assert [(r.request_id, r.first_choice, r.at) for r in came] == [
            (o.event_id, o.first_choice, o.at) for o in asked
        ]
        assert traffic[row.day].visits == made.visits - len(gone)
        memory = after_a_day(
            habit,
            memory,
            asked=len(asked),
            disappointed=sum(o.fulfilled_variant is None for o in asked),
            stayed_away=row.requests,
        )


def test_where_nobody_minds_the_store_is_the_same_as_without() -> None:
    on, off = lived(NOBODY), lived(NOBODY, ALL_BUT)
    assert on.observed == off.observed
    assert replace(on.hidden, stayed_home=()) == off.hidden


def test_nobody_stays_at_home_on_the_first_day() -> None:
    first = lived(MINDS).hidden.stayed_home[0]
    assert (first.day, first.visits, first.requests) == (MONDAY, 0, 0)


def test_it_works_without_an_owner_too() -> None:
    result = lived(MINDS, replace(ALL, buying=False))
    assert sum(row.requests for row in result.hidden.stayed_home) > 0


@pytest.mark.parametrize("rule", RULES)
def test_stock_adds_up(rule: str) -> None:
    result = lived(MINDS, replace(ALL, buying_rule=rule))
    assert reconcile(result.observed, result.hidden) == ()


def test_a_shorter_run_is_the_start_of_a_longer_one() -> None:
    short, long = lived.__wrapped__(MINDS, ALL, 120), lived(MINDS)
    name, last = f"store-{MINDS}", MONDAY + 119 * DAY
    assert any(row.requests for row in short.hidden.stayed_home)
    assert rows_of(short, name, last) == rows_of(long, name, last)


# --- What is hidden and what is not ---


def test_the_hidden_row_is_one_for_every_day_of_the_store() -> None:
    result = lived(MINDS)
    days = Counter(row.day for row in result.hidden.stayed_home)
    assert days == Counter(row.day for row in result.observed.store_days)
    assert [field.name for field in fields(StayedHome)] == [
        *("run_id", "store_id", "event_id", "sequence", "at", "day", "visits", "requests")
    ]


def test_nothing_of_it_can_become_a_feature() -> None:
    names = {"strength", "half_life_days", "visits", "requests", "stayed_home"}
    columns = {column for table in EXPORTED.values() for column in table}
    assert not names & (columns | set(FEATURE_ALLOWLIST))


# --- The command and those who read the run ---

SMALL_RUN = ["--seed", "42", "--stores", "4", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_repeats_it_and_says_who_stayed_at_home(tmp_path: Path) -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--lost-shoppers"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-lost-shoppers"
    # --check-repeat makes the second one in a fresh Python.
    root = tmp_path / "runs"
    assert main([*SMALL_RUN, "--lost-shoppers", "--check-repeat", "--out", str(root)]) == 0
    (run_dir,) = root.iterdir()
    rows = read_hidden(run_dir).stayed_home
    assert read_manifest(run_dir)["tables"][f"hidden/{FILE}"] == len(rows) == 4 * 60
    measures = measure_run(run_dir)
    assert measures.hidden.requests_that_stayed_home == sum(row.requests for row in rows) > 0
    assert "| Stayed at home |" in measures.to_markdown()

    exported = export_run(run_dir, tmp_path / "export")
    assert not list(exported.rglob("*stayed*"))
    for table, columns in EXPORTED.items():
        path = exported / "observed" / f"synthetic_observed_{table}.parquet"
        assert pl.read_parquet(path).columns == list(columns)

    # Two buying rules can be put side by side. Those who stayed at home have their own line.
    table = compare_policies([run_dir, run_dir], labels=["one", "other"])
    at_home = sum(row.requests for row in read_hidden(run_dir).stayed_home)
    for at in (0, 1):
        rows = [money[at] for money in table.currencies.values()]
        assert sum(row.stayed_home_requests for row in rows) == at_home > 0
