"""Owners whose habits come in bundles, with owner_types (ml/docs/world/OWNER-TYPES.md).

Without it no habit of an owner knows of another. With it each owner has one hidden number, how
careful they are, and the habits that are their own lean with it. The world draws the number and
says how a habit leans. These tests hold the runtime to its part: one number per store reaches all
five draws, it changes nothing by itself, and only the manifest says what it is.
"""

import json
from collections.abc import Mapping
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST, FeatureRow
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_manifest, run_fingerprint, run_to_disk
from jambo_ml.simulate.world.buying import buyer
from jambo_ml.simulate.world.calendar import store_calendar
from jambo_ml.simulate.world.late_orders import late_patience
from jambo_ml.simulate.world.level_shelves import level_shelves
from jambo_ml.simulate.world.owner_types import owner_type
from jambo_ml.simulate.world.range_drops import drop_rule
from jambo_ml.simulate.world.season_view import season_view

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
# With seed 42, the type turns one part of a habit round in three of these: the owner of store 3
# cancels late orders or not, and those of stores 9 and 36 see a season coming or not.
STORES = (0, 1, 2, 3, 4, 5, 9, 36)
LONG = 120

OFF = WorldOptions()
ON = WorldOptions(owner_types=True)
# The five settings whose draws lean, and what they need: level_shelves cannot go without
# catalog_habits, and season_view has nothing to see without store_calendar.
HABITS = WorldOptions(
    owner_habits=True,
    late_patience=True,
    range_drops=True,
    level_shelves=True,
    season_view=True,
    catalog_habits=True,
    store_calendar=True,
)
ALL = replace(HABITS, owner_types=True)
# What the manifest calls the five.
LEANING = ("owner_habits", "late_patience", "range_drops", "level_shelves", "season_view")
# The numbers of the buying routine that an owner draws with the habits.
OF_THE_BUYER = ("review_days", "skip_probability", "launch_packs", "cash_buffer_bps", "habits")


def scenario(index: int, options: WorldOptions, days: int = 1) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


def resolved(index: int, options: WorldOptions) -> Mapping[str, object]:
    return scenario(index, options).source["resolved"]


@lru_cache(maxsize=16)
def lived(index: int, options: WorldOptions = ALL, days: int = LONG) -> RunResult:
    made = scenario(index, options, days)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[made], code_revision="test")


# --- Switched off, and on by itself ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.owner_types is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    for options in (OFF, HABITS):
        assert "owner_types" not in resolved(0, options)


@pytest.mark.parametrize("index", [0, 1])
def test_by_itself_it_changes_nothing_that_happens(index: int) -> None:
    on, off = lived(index, ON, 60), lived(index, OFF, 60)
    assert on.observed == off.observed
    assert on.hidden == off.hidden
    says = resolved(index, ON)
    assert says == resolved(index, OFF) | {"owner_types": says["owner_types"]}


def test_a_store_without_an_owner_has_no_type() -> None:
    nobody = replace(HABITS, buying=False)
    assert resolved(0, replace(nobody, owner_types=True)) == resolved(0, nobody)


# --- One number reaches every draw ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with the habits"])
def test_the_manifest_has_how_careful_each_owner_is(options: WorldOptions) -> None:
    seen = set()
    for index in STORES:
        says = resolved(index, options)["owner_types"]
        assert says == asdict(owner_type(SEED, f"store-{index}"))
        assert says.keys() == {"careful"}
        seen.add(says["careful"])
        json.dumps(says)
    assert len(seen) == len(STORES)


@pytest.mark.parametrize("options", [HABITS, ALL], ids=["off", "on"])
def test_each_of_the_five_draws_is_the_one_of_this_owner(options: WorldOptions) -> None:
    for index in STORES:
        name, made = f"store-{index}", scenario(index, options)
        owner = owner_type(SEED, name) if options.owner_types else None
        office, says = made.back_office, made.source["resolved"]
        own = buyer(SEED, name, own_habits=True, owner=owner)
        for number in OF_THE_BUYER:
            assert getattr(office.policy, number) == getattr(own, number)
        assert says["late_patience"] == asdict(late_patience(SEED, name, owner))
        shelves = level_shelves(SEED, name, owner)
        assert says["level_shelves"].items() >= asdict(shelves).items()
        # With level_shelves the number of items that go is its own.
        drops = replace(drop_rule(SEED, name, owner), per_arrival=shelves.per_arrival)
        assert says["range_drops"] == asdict(drops)
        calendar = store_calendar(SEED, made.store)
        assert office.seasons == season_view(SEED, made.store, calendar, owner)


def test_without_level_shelves_the_drops_lean_too() -> None:
    options = WorldOptions(range_drops=True, owner_types=True)
    for index in STORES:
        name = f"store-{index}"
        rule = drop_rule(SEED, name, owner_type(SEED, name))
        assert resolved(index, options)["range_drops"] == asdict(rule)


def test_the_habits_that_lean_move_and_the_others_stay() -> None:
    moved = dict.fromkeys(LEANING, 0)
    for index in STORES:
        on, off = resolved(index, ALL), resolved(index, HABITS)
        for name in LEANING:
            moved[name] += on[name] != off[name]
        for habit in ("look_back_days", "markdown_bps"):
            assert on["owner_habits"][habit] == off["owner_habits"][habit]
        # What is not the owner's, or no matter of care.
        for name in ("catalog_habits", "store_calendar", "supplier_terms", "styles"):
            assert on[name] == off[name]
    assert all(moved.values()), moved


# --- A run with it ---


@pytest.mark.parametrize("rule", ["owner", "last_month", "weeks_of_stock"])
def test_stock_and_money_add_up(rule: str) -> None:
    options = replace(ALL, buying_rule=rule)
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0, "clearing": 1}
    for index in (0, 3):
        result = lived(index, options)
        assert result.observed.purchase_orders
        assert reconcile(result.observed, result.hidden) == ()
        opening = resolved(index, options)["opening_cash_cents"]
        moved = sum(signs[row.kind] * row.cents for row in result.observed.postings)
        assert result.observed.cash[-1].cash_cents == opening + moved


def test_another_owner_makes_another_run() -> None:
    assert any(lived(index).observed != lived(index, HABITS).observed for index in (0, 3))


def test_a_shorter_run_is_the_start_of_a_longer_one() -> None:
    short, long = lived.__wrapped__(3, ALL, 80), lived(3)
    last = MONDAY + 79 * DAY
    assert rows_of(short, "store-3", last) == rows_of(long, "store-3", last)


# --- What is hidden and what is not ---


def test_how_careful_an_owner_is_stands_in_the_manifest_and_nowhere_else(tmp_path: Path) -> None:
    scenarios = [scenario(index, ALL, 60) for index in (0, 3)]
    run_dir = run_to_disk(run_id="on", seed=SEED, scenarios=scenarios, root=tmp_path)
    types = [
        store["source"]["resolved"]["owner_types"]["careful"]
        for store in read_manifest(run_dir)["scenario"]["stores"]
    ]
    assert types == [owner_type(SEED, f"store-{index}").careful for index in (0, 3)]
    exported = export_run(run_dir, tmp_path / "export")
    tables = [*run_dir.rglob("*.parquet"), *exported.rglob("*.parquet")]
    assert tables
    for path in tables:
        table = pl.read_parquet(path)
        assert not [name for name in table.columns if "careful" in name or "owner_type" in name]
        for column in table.select(pl.col(pl.Float64, pl.Float32)):
            assert not column.is_in(types).any()
    for path in exported.rglob("*"):
        if path.is_file():
            assert b"careful" not in path.read_bytes()
            assert b"owner_types" not in path.read_bytes()


def test_how_careful_an_owner_is_is_no_feature() -> None:
    columns = {column for table in EXPORTED.values() for column in table}
    columns |= set(FEATURE_ALLOWLIST) | {field.name for field in fields(FeatureRow)}
    assert not {name for name in columns if "careful" in name or "owner_type" in name}
    for table in fields(ObservedLog):
        for row in getattr(lived(3).observed, table.name):
            assert "careful" not in {field.name for field in fields(row)}


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--owner-types"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-owner-types"


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    flags = [f"--{name.replace('_', '-')}" for name in LEANING]
    flags += ["--catalog-habits", "--store-calendar", "--owner-types"]
    arguments = [*SMALL_RUN, *flags, "--check-repeat", "--jobs", "2", "--out", str(tmp_path)]
    assert main(arguments) == 0
