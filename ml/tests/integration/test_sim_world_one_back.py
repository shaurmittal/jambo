"""Owners who buy one back after a single sale, with one_back (ml/docs/world/LEVEL-SHELVES.md).

Without it every owner takes one sale for a pace and buys two or three back. The world says who
buys one, and its own tests hold the rule to its words. These tests hold the runtime to its part:
the draw reaches the owner, is written down, and changes nobody else.
"""

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of
from test_sim_world_shopper_types import ALL as WITH_SHOPPER_TYPES

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.level_shelves import puts_one_back

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)

OFF = WorldOptions()
ON = WorldOptions(one_back=True)
ALL_BUT = WITH_SHOPPER_TYPES
ALL = replace(ALL_BUT, one_back=True)

DOES = next(index for index in range(30) if puts_one_back(SEED, f"store-{index}"))
DOES_NOT = next(index for index in range(30) if not puts_one_back(SEED, f"store-{index}"))
LONG = 120


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


@lru_cache(maxsize=16)
def lived(index: int, options: WorldOptions = ALL, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.one_back is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_says_whether_the_owner_does_it(options: WorldOptions) -> None:
    drawn = Counter()
    for index in range(20):
        says = source(index, options)["resolved"]
        assert says["one_back"] is puts_one_back(SEED, f"store-{index}")
        drawn[says["one_back"]] += 1
        without = source(index, replace(options, one_back=False))["resolved"]
        assert says == without | {"one_back": says["one_back"]}
    assert min(drawn[True], drawn[False]) > 0
    json.dumps(says)


def test_an_owner_who_does_not_do_it_lives_as_before() -> None:
    on, off = lived(DOES_NOT), lived(DOES_NOT, ALL_BUT)
    assert (on.observed, on.hidden) == (off.observed, off.hidden)


@pytest.mark.parametrize("rule", ["last_month", "weeks_of_stock"])
def test_a_simple_rule_refills_as_before_and_the_manifest_says_so(rule: str) -> None:
    on, off = (lived(DOES, replace(o, buying_rule=rule)) for o in (ALL, ALL_BUT))
    assert (on.observed, on.hidden) == (off.observed, off.hidden)
    assert source(DOES, replace(ALL, buying_rule=rule))["resolved"]["one_back"] is None


def test_an_owner_who_does_it_buys_other_things_and_stock_adds_up() -> None:
    on, off = lived(DOES), lived(DOES, ALL_BUT)
    assert on.observed.purchase_orders != off.observed.purchase_orders
    assert reconcile(on.observed, on.hidden) == ()


def test_a_shorter_run_is_the_start_of_a_longer_one() -> None:
    short, long = lived.__wrapped__(DOES, ALL, 80), lived(DOES)
    name, last = f"store-{DOES}", MONDAY + 79 * DAY
    assert rows_of(short, name, last) == rows_of(long, name, last)


SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--one-back"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-one-back"


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    arguments = [*SMALL_RUN, "--one-back", "--check-repeat", "--jobs", "2", "--out", str(tmp_path)]
    assert main(arguments) == 0
