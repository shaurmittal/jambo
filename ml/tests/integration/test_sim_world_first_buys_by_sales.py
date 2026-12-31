"""First buys sized by what the store sells of the size, with first_buys_by_sales.

Without it the first buy of a launch is the owner's usual number of packs, the same in a quiet
store and in a busy one. With it the owner looks at what the store has sold of that size. The
world works the number out (ml/docs/world/CATALOG-HABITS.md) and tests it. These tests hold the
runtime to its part: the owner is told to do it, sees tonight's whole store when asked about the
launches alone, and nothing changes for anybody while it is off.
"""

import json
from collections.abc import Mapping, Sequence
from dataclasses import fields, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_owner_habits import SMALL_PROPOSED, SMALL_RUN
from test_sim_world_quarter import WrittenView, days_from, rows_of, the_money_adds_up

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit.dice import FOR_TRAINING, WITH_HABITS
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Buyer, Line, Plan, plan
from jambo_ml.simulate.world.catalog import catalog

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
QUARTER = 90
NAME = "first_buys_by_sales"

OFF = WorldOptions()
ON = WorldOptions(first_buys_by_sales=True)
ALL = replace(WITH_HABITS, first_buys_by_sales=True)
SIMPLE = ("last_month", "weeks_of_stock")

# Stores 0 and 1 for 60 days with the thirteen settings and every habit, from before there was
# this setting, and the same under a simple buying rule. They were made by the code that wires
# the store's calendar and the owner's view of the seasons and has no first buys by sales in it
# (c004084), because "every habit" has included those two since then. A change to the simulator
# that is meant to change every run changes these too. Then write the new ones here.
SMALL_WITH_HABITS = "3c4213365f75b8235981801bcf3691ee3cd8cf26eff107356463aa0c3ac73fd2"
SMALL_SIMPLE_RULE = "21a00b44555ea2d125eceb0213bf65c2ca765972f6bdbfe54750ef78be04b4a9"


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


@lru_cache(maxsize=8)
def lived(index: int, options: WorldOptions = ON, days: int = QUARTER) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


# --- Switched off ---


@pytest.mark.parametrize(
    ("options", "fingerprint"),
    [
        (OFF, SMALL_WORLD),
        (FOR_TRAINING, SMALL_PROPOSED),
        (WITH_HABITS, SMALL_WITH_HABITS),
        (replace(WITH_HABITS, buying_rule="last_month"), SMALL_SIMPLE_RULE),
    ],
    ids=["", "all 13", "with habits", "simple rule"],
)
def test_switched_off_a_small_world_is_the_one_it_was(
    options: WorldOptions, fingerprint: str, tmp_path: Path
) -> None:
    assert options.first_buys_by_sales is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, options), "small", tmp_path)
    assert run_fingerprint(run_dir) == fingerprint


@pytest.mark.parametrize("rule", ["owner", *SIMPLE])
def test_switched_off_the_world_is_asked_as_it_always_was(
    rule: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    given = []

    def watched(*asked: object, **more: object) -> Plan:
        given.append((asked[4].first_buy_by_sales, set(more)))
        return plan(*asked, **more)

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    lived.__wrapped__(0, replace(OFF, buying_rule=rule), 5)
    usual = (False, {"cash_cents", "due_cents", "reserved_cents", "late_by"})
    assert given == [usual] * (5 if rule == "owner" else 10)


# --- Switched on ---


def test_a_new_run_keeps_the_setting() -> None:
    # A run starts with a fresh copy of the owner, so it has to follow from the settings.
    for options in (ON, ALL, *(replace(ALL, buying_rule=rule) for rule in SIMPLE)):
        office = world_store(SEED, 0, MONDAY, 1, options).back_office
        assert office.policy.first_buy_by_sales is True
        assert office.fresh().policy == office.fresh().fresh().policy == office.policy


def test_a_launch_is_bought_by_what_the_store_sells(monkeypatch: pytest.MonkeyPatch) -> None:
    """The orders of a run are the world's own answer for an owner who buys by sales."""
    expected: dict[str, int] = {}
    usually: dict[str, int] = {}

    def watched(
        seed: int, store: str, day: date, lines: list[Line], policy: Buyer, **more: object
    ) -> Plan:
        launches = {
            line.visible.variant_id
            for line in lines
            if line.announced_launch is not None and not line.launch_ordered
        }
        for by_sales, into in ((True, expected), (False, usually)):
            owner = replace(policy, first_buy_by_sales=by_sales)
            answer = plan(seed, store, day, lines, owner, **more)
            into.update(
                (order.order_id, order.units)
                for order in answer.orders
                if order.variant_id in launches
            )
        return plan(seed, store, day, lines, policy, **more)

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    result = lived.__wrapped__(3, ON)
    bought = {row.order_id: row.units for row in result.observed.purchase_orders}
    assert len(expected) > 10
    assert expected.items() <= bought.items()
    both = expected.keys() & usually.keys()
    assert any(expected[order] != usually[order] for order in both)


def a_small_store(rule: str, sold_a_day: int) -> tuple[Mapping[str, int], Plan, Plan]:
    """The first buys of one new style in a store where each size of another sells so much a day.

    Then what the world says of that evening for an owner who buys by sales, and for one with the
    usual packs. There is plenty of money and plenty of stock, so nothing else is in the way.
    """
    store = business(SEED, 1)
    rows = catalog(SEED, store, MONDAY)
    first = rows[0]
    known = [row for row in rows if (row.style_id, row.color) == (first.style_id, first.color)]
    known = [replace(row, launch=MONDAY - 100 * DAY) for row in known]
    style = f"{first.style_id}-new"
    new = [replace(row, style_id=style, launch=MONDAY + 60 * DAY) for row in known]
    office = WorldBackOffice(
        seed=SEED,
        store_id=store.store_id,
        currency=store.currency,
        first_day=MONDAY,
        rows=(*known, *new),
        opening_cash=10**9,
        pack_limit=1,
        campaigns=False,
        buying_rule=rule,
        first_buys_by_sales=True,
    )
    days = days_from(MONDAY, 60)
    sold = {(row.variant_id, day.day): sold_a_day for row in known for day in days}
    view = WrittenView({row.variant_id: 5000 for row in known}, sold)
    tonight: list[tuple[Sequence[object], Mapping[str, object]]] = []

    def watched(*asked: object, **more: object) -> Plan:
        tonight.append((asked, more))
        return plan(*asked, **more)

    names = {row.variant_id for row in new}
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(assembly_back_office, "plan", watched)
        for day in days:
            tonight.clear()
            orders = office.evening(day, view).orders
            if orders:
                break
    bought = {order.variant_id: order.units for order in orders}
    assert bought.keys() == names
    # The first time the world is asked in an evening, it is about the whole store.
    (*rest, policy), more = tonight[0]
    assert len(rest[-1]) == len(known) + len(new)
    money = {name: more[name] for name in ("cash_cents", "due_cents", "reserved_cents")}
    by_sales, usual = (
        plan(*rest, replace(policy, first_buy_by_sales=on), **money) for on in (True, False)
    )
    return bought, by_sales, usual


@pytest.mark.parametrize("rule", ["owner", *SIMPLE])
def test_a_busy_store_buys_more_of_a_launch_than_a_quiet_one_under_every_rule(rule: str) -> None:
    units = []
    for sold_a_day in (1, 6):
        bought, by_sales, usual = a_small_store(rule, sold_a_day)
        assert bought == {order.variant_id: order.units for order in by_sales.orders}
        assert bought != {order.variant_id: order.units for order in usual.orders}
        units.append(sum(bought.values()))
    assert units[0] < units[1]


@pytest.mark.parametrize("rule", SIMPLE)
def test_a_simple_rule_shows_the_world_all_of_tonights_lines(
    rule: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Asked about the launches alone, the world cannot see what sells unless it is shown."""
    evenings: dict[date, list[tuple[list[Line], Mapping[str, object]]]] = {}

    def watched(
        seed: int, store: str, day: date, lines: list[Line], policy: Buyer, **more: object
    ) -> Plan:
        assert policy.first_buy_by_sales is True
        evenings.setdefault(day, []).append((lines, more))
        return plan(seed, store, day, lines, policy, **more)

    monkeypatch.setattr(assembly_back_office, "plan", watched)
    lived.__wrapped__(3, replace(ON, buying_rule=rule), 30)
    assert len(evenings) == 30
    for (everything, _), (waiting, more) in evenings.values():
        assert len(waiting) < len(everything)
        assert more["sales_from"] == everything


@pytest.mark.parametrize("rule", SIMPLE)
def test_it_changes_what_a_simple_rule_buys(rule: str) -> None:
    options = replace(ON, buying_rule=rule)
    on, off = lived(3, options), lived(3, replace(options, first_buys_by_sales=False))
    assert on.observed.purchase_orders != off.observed.purchase_orders


def test_the_shoppers_who_come_are_the_same() -> None:
    on, off = lived(3), lived(3, OFF)
    assert [row.visits for row in on.hidden.traffic] == [row.visits for row in off.hidden.traffic]
    assert on.observed.opening_stock == off.observed.opening_stock


# --- Written down, and what stays hidden ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_private_manifest_says_so(options: WorldOptions) -> None:
    says, usually = source(2, options), source(2, replace(options, first_buys_by_sales=False))
    assert says["options"][NAME] is says["resolved"][NAME] is True
    # Off, the options list it, as they list every other one, and nothing else speaks of it.
    assert usually["options"][NAME] is False
    assert says["resolved"] == usually["resolved"] | {NAME: True}
    assert NAME not in usually["resolved"]
    assert json.loads(json.dumps(says)) == says


def test_nothing_the_store_can_see_says_so() -> None:
    result, usual = lived(3, ALL), lived(3, WITH_HABITS)
    columns = {column for table in EXPORTED.values() for column in table} | set(FEATURE_ALLOWLIST)
    words: set[str] = set()
    for table in fields(ObservedLog):
        rows = getattr(result.observed, table.name)
        assert {type(row) for row in rows} == {
            type(row) for row in getattr(usual.observed, table.name)
        }
        columns |= {column.name for row in rows[:1] for column in fields(row)}
        words |= {value for row in rows for value in vars(row).values() if isinstance(value, str)}
    assert not {column for column in columns if "first_buy" in column or "by_sales" in column}
    assert not {word for word in words if "first" in word or "by_sales" in word}


# --- Without an owner ---


def test_without_an_owner_it_does_nothing() -> None:
    nobody = replace(OFF, buying=False)
    on = replace(nobody, first_buys_by_sales=True)
    assert rows_of(lived(3, on), "store-3") == rows_of(lived(3, nobody), "store-3")
    assert source(3, on)["resolved"] == source(3, nobody)["resolved"]


# --- Everything still adds up ---


@pytest.mark.parametrize("rule", ["owner", *SIMPLE])
def test_the_stock_and_the_money_add_up(rule: str) -> None:
    # Store 2 launches many styles too, and has a delivery typed in wrong under all three rules. The
    # check of the money insists on having seen one.
    result = lived(2, replace(ON, buying_rule=rule))
    assert reconcile(result.observed, result.hidden) == ()
    the_money_adds_up(result, "store-2")


@pytest.mark.parametrize("rule", ["owner", *SIMPLE])
def test_a_year_with_every_setting_adds_up(rule: str) -> None:
    result = lived.__wrapped__(3, replace(ALL, buying_rule=rule), 365)
    assert reconcile(result.observed, result.hidden) == ()
    assert min(row.cash_cents for row in result.observed.cash) >= 0


def test_a_shorter_run_is_the_start_of_a_longer_one() -> None:
    short = lived(3, ALL, 60)
    assert rows_of(short, "store-3") == rows_of(lived(3, ALL), "store-3", MONDAY + 59 * DAY)


# --- The command ---


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--first-buys-by-sales"])
    assert usual.settings.options == OFF
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-first-buys-by-sales"


@pytest.mark.parametrize("more", [[], ["--collections", "--catalog-habits", "--owner-habits"]])
def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path, more: list[str]) -> None:
    # --check-repeat makes the second one in a fresh Python.
    arguments = [*SMALL_RUN, "--first-buys-by-sales", *more, "--check-repeat"]
    assert main([*arguments, "--out", str(tmp_path)]) == 0
