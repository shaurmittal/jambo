"""Stores that do not all have the same things go wrong (ml/docs/world/MECHANISMS.md).

Returns, units that vanish, deliveries typed in wrong and sales keyed in late each have a switch
for the whole run. With store_operation_rules every store also has a rule of its own for each of
the four. A store has an effect only when the run and its own rule both allow it.
"""

import json
from collections.abc import Sequence
from dataclasses import asdict, replace
from datetime import date
from functools import cache

import pytest

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.generate import default_run_id, parse
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.operations import operation_rules

SEED = 42
MONDAY = date(2026, 1, 5)
QUARTER = 90

COMMON = WorldOptions()
OWN = WorldOptions(store_operation_rules=True)
EFFECTS = ("returns", "shrinkage", "receipt_errors", "late_entries")
# With seed 42, by effect: a store whose own rule takes it away, although it had it before.
WITHOUT = {"returns": 2, "shrinkage": 6, "receipt_errors": 11, "late_entries": 12}
# And a store that is allowed all four.
ALL_FOUR = 4


def store(
    index: int, options: WorldOptions = OWN, days: int = 1, seed: int = SEED
) -> StoreScenario:
    return world_store(seed, index, MONDAY, days, options)


@cache
def run_of(index: int, options: WorldOptions = OWN) -> RunResult:
    scenario = store(index, options, QUARTER)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def got(scenario: StoreScenario) -> dict[str, bool]:
    """What the manifest says this store really has."""
    return scenario.source["resolved"]["operation_rules"]


def rows_of(effect: str, result: RunResult) -> Sequence[object]:
    """The rows of a run that are there only because of this effect."""
    if effect == "returns":
        return result.observed.returns
    return getattr(result.hidden, {"shrinkage": "losses"}.get(effect, effect))


# --- Switched off ---


def test_switched_off_no_store_has_operation_rules(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object) -> None:
        raise AssertionError("the stores' own rules were asked for")

    monkeypatch.setattr(assembly, "operation_rules", never)
    assert COMMON.store_operation_rules is False
    scenario = store(WITHOUT["returns"], COMMON)
    assert "operation_rules" not in scenario.source["resolved"]
    assert all(getattr(scenario.troubles, effect) for effect in EFFECTS)


# --- Switched on ---


@pytest.mark.parametrize("effect", EFFECTS)
def test_a_store_that_may_not_have_an_effect_has_no_rows_of_it(effect: str) -> None:
    index = WITHOUT[effect]
    assert got(store(index))[effect] is False
    assert rows_of(effect, run_of(index, COMMON))  # it had them before
    assert not rows_of(effect, run_of(index))
    # Another store of the same run still has them.
    assert got(store(ALL_FOUR))[effect] is True
    assert rows_of(effect, run_of(ALL_FOUR))


def test_a_store_that_is_allowed_all_four_is_the_store_it_was() -> None:
    own, usual = run_of(ALL_FOUR), run_of(ALL_FOUR, COMMON)
    assert (own.observed, own.hidden) == (usual.observed, usual.hidden)


@pytest.mark.parametrize("seed", [42, 7])
def test_the_manifest_has_the_rules_of_each_store_and_they_differ(seed: int) -> None:
    drawn = []
    for index in range(20):
        scenario = store(index, seed=seed)
        rules = got(scenario)
        assert rules == asdict(operation_rules(seed, f"store-{index}"))
        assert json.loads(json.dumps(rules)) == rules
        # The list of what the runtime made up names the effects this store has and no others.
        assert {e for e in EFFECTS if e in scenario.source["interim"]} == {
            e for e in EFFECTS if rules[e]
        }
        drawn.append(rules)
    for effect in EFFECTS:
        assert {rules[effect] for rules in drawn} == {True, False}


# --- The switch of the whole run always wins ---


@pytest.mark.parametrize("effect", EFFECTS)
def test_an_effect_the_run_switched_off_is_off_in_every_store(effect: str) -> None:
    off = replace(OWN, **{effect: False})
    for index in range(20):
        own, without = got(store(index)), got(store(index, off))
        assert without == {**own, effect: False}
    assert not rows_of(effect, run_of(ALL_FOUR, off))


def test_no_returns_on_the_command_line_removes_them_everywhere() -> None:
    small = ["--seed", "42", "--stores", "2", "--days", "7", "--first-day", "2026-01-05"]
    options = parse([*small, "--store-operation-rules", "--no-returns"]).settings.options
    assert options == replace(OWN, returns=False)
    assert not any(run_of(index, options).observed.returns for index in (ALL_FOUR, 6))


# --- Everything still adds up ---


@pytest.mark.parametrize("index", [ALL_FOUR, *WITHOUT.values()])
def test_the_stock_adds_up(index: int) -> None:
    result = run_of(index)
    assert result.observed.sales
    assert reconcile(result.observed, result.hidden) == ()


def test_the_same_run_twice_is_the_same() -> None:
    index = WITHOUT["returns"]
    scenario = store(index, days=QUARTER)
    again = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    assert again == run_of(index)


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    small = ["--seed", "42", "--stores", "2", "--days", "7", "--first-day", "2026-01-05"]
    usual, on = parse(small), parse([*small, "--store-operation-rules"])
    assert on.settings.options == OWN
    assert on.run_id == f"{default_run_id(usual.settings)}-with-store-operation-rules"
