"""Stores that keep their records each in their own way, with record_habits.

Without it every store types 3% of its deliveries in wrong by 1 or 2 units, keys late sales in
within two hours of opening and loses stock at one of three rates. With it each store draws its
own numbers (simulate/record_habits.py). What the draws and the troubles do is tested in
tests/core/test_sim_record_habits.py. These tests are about whole stores: off means today, on
they differ, everything still adds up, and nothing of the habits can be seen in the records.
"""

import json
from collections.abc import Mapping
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import cache
from pathlib import Path

import pytest
from test_sim_world_collections import PROPOSED
from test_sim_world_quarter import QUARTER, rows_of, the_money_adds_up

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.realism.fixed import values_per_number
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.record_habits import RANGES, RecordHabits, record_habits
from jambo_ml.simulate.storage.parquet import run_fingerprint

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
HALF_YEAR = 180
STORES = range(60)

OFF = WorldOptions()
ON = WorldOptions(record_habits=True)
# The settings proposed for training data and every habit that came before this one.
HABITS = replace(
    PROPOSED,
    collections=True,
    catalog_habits=True,
    demand_habits=True,
    drawn_spells=True,
    owner_habits=True,
    supplier_habits=True,
    store_calendar=True,
    season_view=True,
    first_buys_by_sales=True,
)
ALL = replace(HABITS, record_habits=True)

# Stores 0 to 3 for 60 days with HABITS, made by the code without record habits that this was
# merged with (7a52b60). It replaces the one of 9ee649e, from before the store's calendar was wired
# in. A change to the simulator that is meant to change these runs changes this too.
SMALL_HABITS = "c7350d631399729a2260286af4a4d5decc81d29933c3e790828d915a28bb7cc1"
EFFECTS = ("shrinkage", "receipt_errors", "late_entries")
IDLE_WITHOUT = {
    "receipt_errors": {"receipt_error_chance", "most_units_wrong", "typed_too_many_share"},
    "shrinkage": {"daily_loss_chance", "theft_share"},
    "late_entries": {
        "late_day_chance",
        "most_minutes_after_opening",
        "connection_down_share",
    },
}


@cache
def source(index: int, options: WorldOptions = ON, seed: int = SEED) -> Mapping[str, object]:
    return world_store(seed, index, MONDAY, 1, options).source


def lived(index: int, options: WorldOptions = ON, days: int = HALF_YEAR) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


half_year = cache(lived)


def rows_of_effect(effect: str, result: RunResult) -> tuple:
    return getattr(result.hidden, {"shrinkage": "losses"}.get(effect, effect))


# --- Switched off ---


def test_switched_off_the_rows_are_the_ones_they_were(tmp_path: Path) -> None:
    # The runs without any setting and with the thirteen are in test_sim_world_owner_habits.py.
    assert OFF.record_habits is False
    run_dir = make_dataset(Settings(SEED, 4, 60, MONDAY, HABITS), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_HABITS


def test_switched_off_nobody_draws_a_habit(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object) -> None:
        raise AssertionError("somebody asked how a store keeps its records")

    monkeypatch.setattr(assembly, "record_habits", never)
    for options in (OFF, HABITS):
        made = world_store(SEED, 4, MONDAY, 1, options)
        assert made.troubles.habits is None
        assert "record_habits" not in made.source["resolved"]
        assert made.source["interim"]["receipt_errors"]["chance_per_delivery"] == 0.03


# --- Written down ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_has_the_habits_and_the_store_goes_by_them(options: WorldOptions) -> None:
    for index in STORES:
        made = world_store(SEED, index, MONDAY, 1, options)
        own = record_habits(SEED, f"store-{index}")
        assert made.troubles.habits == own
        says, interim = made.source["resolved"]["record_habits"], made.source["interim"]
        assert json.loads(json.dumps(made.source["interim"])) == interim
        idle = {n for e in EFFECTS if not getattr(made.troubles, e) for n in IDLE_WITHOUT[e]}
        if not own.late_day_chance:
            idle |= IDLE_WITHOUT["late_entries"] - {"late_day_chance"}
        assert says == asdict(own) | dict.fromkeys(idle)
        # Where today's numbers are, the same numbers are, and only for what the store has.
        assert {effect for effect in EFFECTS if effect in interim} == {
            effect for effect in EFFECTS if getattr(made.troubles, effect)
        }
        written = {
            "receipt_errors": ("chance_per_delivery", "receipt_error_chance"),
            "shrinkage": ("daily_loss_chance_per_unit", "daily_loss_chance"),
            "late_entries": ("most_minutes_after_opening", "most_minutes_after_opening"),
        }
        for effect, (name, habit) in written.items():
            if effect in interim:
                assert interim[effect][name] == says[habit]


def test_no_number_of_the_record_keeping_is_the_same_everywhere() -> None:
    def recorded(options: WorldOptions) -> dict[str, tuple[float, ...]]:
        stores = [{"source": source(index, options)} for index in STORES]
        numbers = values_per_number(stores)
        about = (*(f"interim.{effect}." for effect in EFFECTS), "resolved.record_habits.")
        return {name: seen for name, seen in numbers.items() if name.startswith(about)}

    usual, own = recorded(HABITS), recorded(ALL)
    assert sum(len(seen) == 1 for seen in usual.values()) == 4
    few = {name for name, seen in own.items() if len(seen) <= 10}
    # A whole number of units from 1 to 6 has no more values than these six.
    names = {"interim.receipt_errors.most_units_wrong", "resolved.record_habits.most_units_wrong"}
    assert few == names
    assert {own[name] for name in names} == {(1, 2, 3, 4, 5, 6)}


def test_a_store_has_the_same_habits_whatever_else_is_switched_on() -> None:
    for index in range(12):
        alone = world_store(SEED, index, MONDAY, 1, ON).troubles.habits
        assert world_store(SEED, index, MONDAY, 1, ALL).troubles.habits == alone
        assert world_store(7, index, MONDAY, 1, ON).troubles.habits != alone


def test_the_habits_change_nothing_else_about_the_store() -> None:
    for index in range(12):
        on, off = (world_store(SEED, index, MONDAY, 1, options) for options in (ALL, HABITS))
        assert on.opening_units == off.opening_units
        assert (on.variants, on.closed_days, on.store) == (off.variants, off.closed_days, off.store)
        says = {k: v for k, v in on.source["resolved"].items() if k != "record_habits"}
        assert says == off.source["resolved"]
        others = [
            {name: value for name, value in made.source["interim"].items() if name not in EFFECTS}
            for made in (on, off)
        ]
        assert others[0] == others[1]


# --- What happens in the store ---


def test_the_rows_show_the_stores_own_habits() -> None:
    seen = 0
    for index in (0, 2, 3, 4):
        result, own = half_year(index), record_habits(SEED, f"store-{index}")
        opened = {row.day: row.opens_at for row in result.observed.store_days}
        for row in result.hidden.receipt_errors:
            off_by = row.typed_units - row.true_units
            assert 1 <= abs(off_by) <= own.most_units_wrong
        for row in result.hidden.late_entries:
            entered = max(opens_at for opens_at in opened.values() if opens_at <= row.entered_at)
            wait = row.entered_at - entered
            assert wait <= timedelta(minutes=own.most_minutes_after_opening)
        if not own.late_day_chance:
            assert result.hidden.late_entries == ()
        seen += len(result.hidden.receipt_errors) + len(result.hidden.late_entries)
    assert seen > 50


def test_the_shoppers_who_come_are_the_same() -> None:
    changed = 0
    for index in (0, 2, 3, 4):
        on, off = half_year(index), half_year(index, OFF)
        came, usually = (
            [(row.day, row.visits) for row in result.hidden.traffic] for result in (on, off)
        )
        assert came == usually
        changed += rows_of(on, f"store-{index}") != rows_of(off, f"store-{index}")
    assert changed == 4


@pytest.mark.parametrize("effect", EFFECTS)
def test_an_effect_the_store_does_not_have_stays_off(effect: str) -> None:
    own_rules = replace(ON, store_operation_rules=True)
    index = next(
        n for n in STORES if not source(n, own_rules)["resolved"]["operation_rules"][effect]
    )
    for options in (own_rules, replace(ON, **{effect: False})):
        assert rows_of_effect(effect, half_year(index, options)) == ()
        assert effect not in source(index, options)["interim"]
        says = source(index, options)["resolved"]["record_habits"]
        assert all(says[name] is None for name in IDLE_WITHOUT[effect])


# --- Everything still adds up ---


# The habits at the end of every range, and the other way round for each kind of mistake.
WORST = RecordHabits(
    **{
        name: 1.0 if name == "typed_too_many_share" else type(low)(high)
        for name, (low, high) in RANGES.items()
    }
)


@pytest.mark.parametrize("rule", ["owner", "last_month"])
def test_a_year_with_every_setting_adds_up(rule: str) -> None:
    options = replace(ALL, buying_rule=rule)
    for index in (2, 3, 10):
        result = lived(index, options, 365)
        assert reconcile(result.observed, result.hidden) == ()
        assert min(row.cash_cents for row in result.observed.cash) >= 0


def test_the_bill_is_for_what_came_however_wrong_it_was_typed_in() -> None:
    own_mistakes = 0
    for index in (2, 6, 13):
        result = lived(index, ON, QUARTER)
        the_money_adds_up(result, f"store-{index}")
        wrong_by = {abs(row.typed_units - row.true_units) for row in result.hidden.receipt_errors}
        own_mistakes += max(wrong_by) > 2
    assert own_mistakes


@pytest.mark.parametrize("too_many", [0.0, 1.0])
def test_the_most_careless_store_there_can_be_adds_up(
    too_many: float, monkeypatch: pytest.MonkeyPatch
) -> None:
    worst = replace(WORST, typed_too_many_share=too_many)
    monkeypatch.setattr(assembly, "record_habits", lambda *_: worst)
    wrong = set()
    for index in (0, 2, 12):
        result = lived(index, replace(HABITS, store_operation_rules=False, record_habits=True))
        assert reconcile(result.observed, result.hidden) == ()
        assert min(row.cash_cents for row in result.observed.cash) >= 0
        assert result.hidden.late_entries and result.hidden.losses
        wrong |= {row.typed_units - row.true_units for row in result.hidden.receipt_errors}
    assert max(wrong, key=abs) == (6 if too_many else -6)
    assert all((units > 0) is bool(too_many) for units in wrong)


def test_a_run_of_200_days_is_the_beginning_of_one_of_330() -> None:
    for index in (0, 2, 4):
        name = f"store-{index}"
        short, whole = lived(index, ALL, 200), lived(index, ALL, 330)
        assert rows_of(short, name) == rows_of(whole, name, MONDAY + 199 * DAY)


def test_the_same_seed_gives_the_same_rows_twice(tmp_path: Path) -> None:
    settings = Settings(SEED, 3, 60, MONDAY, ALL)
    first, again = (make_dataset(settings, "small", tmp_path / folder) for folder in ("one", "two"))
    assert run_fingerprint(first) == run_fingerprint(again)
    # And a store is the same store in another batch.
    alone = lived(2, ALL, 60)
    three = run_batch(
        run_id="run-1",
        seed=SEED,
        scenarios=[world_store(SEED, index, MONDAY, 60, ALL) for index in (0, 1, 2)],
        code_revision="test",
    )
    assert rows_of(three, "store-2") == rows_of(alone, "store-2")


# --- What is hidden and what is not ---


def test_no_habit_is_in_what_the_store_sees() -> None:
    result, usual = half_year(2), half_year(2, OFF)
    names = {field.name for field in fields(RecordHabits)}
    columns = {column for table in EXPORTED.values() for column in table} | set(FEATURE_ALLOWLIST)
    seen: set[object] = set()
    for table in fields(ObservedLog):
        rows = getattr(result.observed, table.name)
        assert {type(row) for row in rows} == {
            type(row) for row in getattr(usual.observed, table.name)
        }
        columns |= {column.name for row in rows[:1] for column in fields(row)}
        seen |= {value for row in rows for value in vars(row).values()}
    assert not columns & names
    text = " ".join(value for value in seen if isinstance(value, str))
    assert not any(word in text for word in ("habit", "theft", "connection", "paper"))
    own = asdict(record_habits(SEED, "store-2")).values()
    fractions = {value for value in own if isinstance(value, float)}
    assert not fractions & {value for value in seen if isinstance(value, float)}


def test_nothing_of_the_habits_is_in_an_export(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 3, 40, MONDAY, ALL), "small", tmp_path)
    assert "record_habits" in (run_dir / "manifest.json").read_text(encoding="utf-8")
    export = export_run(run_dir, tmp_path / "export")
    files = [file for file in export.rglob("*") if file.is_file()]
    assert files
    for file in files:
        # Parquet keeps the names of its columns as plain text.
        content = file.read_bytes().lower()
        for name in ("record_habits", *(field.name for field in fields(RecordHabits))):
            assert name.encode() not in content, (file.name, name)


# --- The command ---


def test_the_command_takes_it_and_names_the_run_after_it(tmp_path: Path) -> None:
    small = ["--seed", "42", "--stores", "2", "--days", "7", "--first-day", "2026-01-05"]
    usual, on = parse(small), parse([*small, "--record-habits"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-record-habits"
    main([*small, "--record-habits", "--out", str(tmp_path)])
    (manifest,) = tmp_path.rglob("manifest.json")
    stores = json.loads(manifest.read_text(encoding="utf-8"))["scenario"]["stores"]
    assert [store["source"]["resolved"]["record_habits"] for store in stores] == [
        source(index)["resolved"]["record_habits"] for index in range(2)
    ]
