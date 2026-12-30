"""Shoppers of different kinds, with shopper_types (ml/docs/world/SHOPPER-TYPES.md).

Without it every shopper of a store follows the store's one rule. With it most stores have some who
come for the price, some who want one exact shoe, some who take something else, some who bring a
lot back, and visitors who only try something on. The world says who is who and what they want.
These tests hold the runtime to its part: everybody else is left as they were, and no record of the
store says a word about it.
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
from test_sim_world_late_patience import ALL as WITH_LATE_PATIENCE
from test_sim_world_quarter import rows_of

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.ceiling import expected_requests
from jambo_ml.simulate.audit.luck import knows_every_day
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import ShopperKind, TriedOn
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, run_fingerprint, run_to_disk
from jambo_ml.simulate.world.shopper_types import KINDS, shopper_types

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
RULES = ("owner", "last_month", "weeks_of_stock")
FILES = ("synthetic_hidden_shopper_kinds.parquet", "synthetic_hidden_tried_on.parquet")

OFF = WorldOptions()
ON = WorldOptions(shopper_types=True)
ALL_BUT = WITH_LATE_PATIENCE
ALL = replace(ALL_BUT, shopper_types=True)

# With seed 42: store 22 has all five kinds and many who only try on. Store 4 has the usual kind
# only and nobody tries on.
MIXED, PLAIN = 22, 4
LONG = 150


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


@lru_cache(maxsize=16)
def lived(index: int, options: WorldOptions = ALL, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.shopper_types is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    assert not any((run_dir / "hidden" / name).exists() for name in FILES)
    hidden = read_hidden(run_dir)
    assert hidden.shopper_kinds == hidden.tried_on == ()


@pytest.mark.parametrize("options", [OFF, ALL_BUT], ids=["alone", "with everything"])
def test_a_store_of_usual_shoppers_lives_as_before(options: WorldOptions) -> None:
    drawn = shopper_types(SEED, f"store-{PLAIN}")
    assert drawn.shares[0] == 1 and drawn.tries == 0
    off = lived.__wrapped__(PLAIN, options, 60)
    on = lived.__wrapped__(PLAIN, replace(options, shopper_types=True), 60)
    assert on.observed == off.observed
    assert on.hidden.tried_on == ()
    assert {row.kind for row in on.hidden.shopper_kinds} == {"usual"}
    assert replace(on.hidden, shopper_kinds=()) == off.hidden


# --- Written down ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_has_what_the_store_drew(options: WorldOptions) -> None:
    for index in range(12):
        drawn = shopper_types(SEED, f"store-{index}")
        says = source(index, options)["resolved"]
        shares = dict(zip(KINDS, drawn.shares, strict=True))
        assert says["shopper_types"] == asdict(drawn) | {"shares": shares}
        without = source(index, replace(options, shopper_types=False))["resolved"]
        assert says == without | {"shopper_types": says["shopper_types"]}
    json.dumps(says)


# --- Who comes and what they want ---


def test_the_same_people_come_at_the_same_times_and_usual_ones_want_the_same() -> None:
    on, off = (world_store(SEED, MIXED, MONDAY, 60, o) for o in (ON, OFF))
    kinds, tried = Counter(), 0
    days = business_days(on.store, MONDAY, 60)
    for day in days:
        with_kinds, without = (s.demand.requests_for(day, {}) for s in (on, off))
        assert with_kinds.visits == without.visits
        before = {r.request_id: r for r in without.requests}
        asked = {r.request_id for r in with_kinds.requests}
        for request in with_kinds.requests:
            kinds[request.kind] += 1
            if request.request_id in before:
                assert request.at == before[request.request_id].at
            if request.kind == "usual":
                assert replace(request, kind=None) == before[request.request_id]
            if request.kind == "exact":
                assert request.alternatives == ()
        assert not asked & {visitor.visit_id for visitor in with_kinds.tried_on}
        tried += len(with_kinds.tried_on)
        assert without.tried_on == ()
    assert set(kinds) == set(KINDS)
    assert tried


def test_every_request_has_its_kind_and_who_tried_on_is_no_request() -> None:
    result = lived(MIXED)
    outcomes = {row.event_id: row for row in result.hidden.outcomes}
    assert [row.event_id for row in result.hidden.shopper_kinds] == list(outcomes)
    tried = result.hidden.tried_on
    assert tried
    assert not {row.visit_id for row in tried} & set(outcomes)
    assert len({row.visit_id for row in tried}) == len(tried)
    looked = {row.day: row.visits - row.requests for row in result.hidden.traffic}
    for day, count in Counter(row.day for row in tried).items():
        assert 0 < count <= looked[day]
    # Some tried on what was not on the shelf that evening. That is still no missed demand.
    empty = {(r.day, r.variant_id) for r in result.hidden.balances if r.physical_units == 0}
    assert any((row.day, row.variant_id) in empty for row in tried)


@pytest.mark.parametrize("rule", RULES)
def test_stock_adds_up(rule: str) -> None:
    result = lived(MIXED, replace(ALL, buying_rule=rule))
    assert reconcile(result.observed, result.hidden) == ()


def test_a_shorter_run_is_the_start_of_a_longer_one() -> None:
    short, long = lived.__wrapped__(MIXED, ALL, 90), lived(MIXED)
    name, last = f"store-{MIXED}", MONDAY + 89 * DAY
    assert short.hidden.shopper_kinds and short.hidden.tried_on
    assert rows_of(short, name, last) == rows_of(long, name, last)


def test_two_buying_rules_meet_the_same_people() -> None:
    options = replace(ALL, lost_shoppers=False)
    scenario = world_store(SEED, MIXED, MONDAY, 60, options)
    ways = [replace(options, buying_rule=rule) for rule in RULES]
    made = [world_store(SEED, MIXED, MONDAY, 60, way).demand for way in ways]
    days = business_days(scenario.store, MONDAY, 60)
    for day in days[::10]:
        first, *others = (demand.requests_for(day, {}) for demand in made)
        assert all(other == first for other in others)


# --- What is hidden and what is not ---


def test_the_hidden_tables_are_saved_read_back_and_in_no_export(tmp_path: Path) -> None:
    scenario = world_store(SEED, MIXED, MONDAY, 60, ALL)
    run_dir = run_to_disk(run_id="on", seed=SEED, scenarios=[scenario], root=tmp_path)
    hidden, expected = read_hidden(run_dir), lived.__wrapped__(MIXED, ALL, 60).hidden
    for name in ("shopper_kinds", "tried_on"):
        rows = [replace(row, run_id="run-1") for row in getattr(hidden, name)]
        assert rows and rows == list(getattr(expected, name))
    exported = export_run(run_dir, tmp_path / "export")
    assert not [*exported.rglob("*kinds*"), *exported.rglob("*tried*")]
    for table, columns in EXPORTED.items():
        path = exported / "observed" / f"synthetic_observed_{table}.parquet"
        assert pl.read_parquet(path).columns == list(columns)
    own = {field.name for kind in (ShopperKind, TriedOn) for field in fields(kind)}
    assert not {"visit_id", "tried_at"} & {c for columns in EXPORTED.values() for c in columns}
    assert not {"kind", "visit_id", "tried_at"} & set(FEATURE_ALLOWLIST)
    assert {"kind", "visit_id", "tried_at"} <= own


def test_the_report_counts_who_only_tried_on(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 2, 40, MONDAY, ON), "on", tmp_path)
    measured = measure_run(run_dir)
    assert measured.hidden.only_tried_on == len(read_hidden(run_dir).tried_on) > 0


RULES_PER_STORE = replace(OFF, store_traffic_rules=True, store_product_rules=True)


def test_the_forecast_that_knows_the_shoppers_knows_their_kinds() -> None:
    """The same visitors come with and without kinds, so chance hardly blurs the comparison."""
    expected, asked = [], []
    for options in (RULES_PER_STORE, replace(RULES_PER_STORE, shopper_types=True)):
        scenario = world_store(SEED, MIXED, MONDAY, 120, options)
        days = business_days(scenario.store, MONDAY, 120)
        told = knows_every_day(scenario.demand, [day.day for day in days], lambda day: {})
        expected.append(sum(told.values()))
        asked.append(sum(len(scenario.demand.requests_for(day, {}).requests) for day in days))
    # Who comes for the price buys less at the full price, so fewer ask, and it knows how many.
    assert asked[1] < 0.95 * asked[0]
    assert expected[1] / expected[0] == pytest.approx(asked[1] / asked[0], abs=0.02)


def test_the_yardstick_that_knows_one_kind_says_so() -> None:
    options = replace(RULES_PER_STORE, shopper_types=True)
    demand = world_store(SEED, MIXED, MONDAY, 30, options).demand
    with pytest.raises(ValueError, match="one kind of shopper"):
        expected_requests(demand, MONDAY, 7, MONDAY)


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--shopper-types"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-shopper-types"


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    arguments = [*SMALL_RUN, "--shopper-types", "--check-repeat", "--jobs", "2"]
    assert main([*arguments, "--out", str(tmp_path)]) == 0
