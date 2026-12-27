"""Three switches for owners of very small stores, who got stuck for want of a little money.

With flexible_launch the first buy of a launch starts with the least the supplier sells of each
size. With partial_refills the owner orders the part of a refill the money covers. With
sold_is_established an item that has sold once counts as one that sells, also when that was on its
launch day. All three are off unless asked for.
"""

import json
from dataclasses import replace
from datetime import date, timedelta
from functools import cache
from pathlib import Path

import pytest
from test_sim_world_cartons import CARTON, LARGE, MIDDLE, OTHER, SMALL, SMALL_WORLD, offers
from test_sim_world_quarter import (
    WrittenView,
    days_from,
    sends_everything,
    small_office,
    the_money_adds_up,
)

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_buying_rules import cartons_instead
from jambo_ml.simulate.core.interfaces import Evening
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.buying import Buyer, Plan
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.suppliers import SupplierTerms
from jambo_ml.simulate.world.supply import Order

SEED = 42
MONDAY = date(2026, 1, 5)
QUARTER = 90
DAY = timedelta(days=1)

COMMON = WorldOptions()
NAMES = ("flexible_launch", "partial_refills", "sold_is_established")
ALL = WorldOptions(**dict.fromkeys(NAMES, True))
# With seed 42 these are short of money in their first 90 days, and launch something in them.
STORES = (5, 9)


@cache
def lived(index: int, options: WorldOptions = ALL) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, QUARTER, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def ordered_and_put_off(result: RunResult) -> set[tuple[date, str]]:
    """What was ordered on an evening and is on that evening's list of what was not covered."""
    placed = {(row.day, row.variant_id) for row in result.observed.purchase_orders}
    return placed & {(row.day, row.variant_id) for row in result.hidden.deferred_orders}


@pytest.fixture
def daily_buyer(monkeypatch: pytest.MonkeyPatch) -> None:
    """An owner who reviews every evening, wants 4 packs of a launch and keeps no money back.

    Packs are single units, and everything comes after 7 days.
    """
    monkeypatch.setattr(
        assembly_back_office, "supplier_terms", lambda *_, **__: SupplierTerms(7, 1, 1)
    )
    monkeypatch.setattr(assembly_back_office, "buyer", lambda *_, **__: Buyer(1, 0, 4, 0))
    monkeypatch.setattr(assembly_back_office, "deliveries", sends_everything)


# --- Switched off ---


def test_switched_off_a_small_world_is_the_one_it_was(tmp_path: Path) -> None:
    assert [getattr(COMMON, name) for name in NAMES] == [False, False, False]
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, COMMON), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD


def test_switched_off_the_manifest_says_nothing_new_about_the_store() -> None:
    assert not set(NAMES) & world_store(SEED, 0, MONDAY, 1).source["resolved"].keys()


# --- What the manifest says ---


@pytest.mark.parametrize("name", NAMES)
def test_the_manifest_names_the_one_that_is_on(name: str) -> None:
    usual = world_store(SEED, 0, MONDAY, 1).source
    source = world_store(SEED, 0, MONDAY, 1, WorldOptions(**{name: True})).source
    assert source["options"] == usual["options"] | {name: True}
    assert source["resolved"] == usual["resolved"] | {name: True}
    assert json.loads(json.dumps(source)) == source


def test_a_store_without_an_owner_has_none_of_them() -> None:
    source = world_store(SEED, 0, MONDAY, 1, replace(ALL, buying=False)).source
    assert not set(NAMES) & source["resolved"].keys()


# --- First buys of a launch ---


def test_the_switches_reach_the_owners_policy_and_change_nothing_else_in_it() -> None:
    usual = world_store(SEED, 0, MONDAY, 1).back_office.policy
    assert (usual.flexible_launch, usual.partial_refills) == (False, False)
    for name in ("flexible_launch", "partial_refills"):
        policy = world_store(SEED, 0, MONDAY, 1, WorldOptions(**{name: True})).back_office.policy
        assert policy == replace(usual, **{name: True})


@pytest.mark.usefixtures("daily_buyer")
@pytest.mark.parametrize(("on", "units", "put_off"), [(False, [], 1), (True, [3], 0)])
def test_a_first_buy_starts_with_what_the_money_covers(
    on: bool, units: list[int], put_off: int
) -> None:
    # Four units at 1,000 cents are wanted, and there is money for three.
    office, _ = small_office(launch=MONDAY + 5 * DAY, opening_cash=3_500, flexible_launch=on)
    (tonight,) = days_from(MONDAY, 1)
    evening = office.evening(tonight, WrittenView())
    assert [order.units for order in evening.orders] == units
    assert len(evening.deferred) == put_off


# --- Refills ---


def second_evening(on: bool, rule: str = "owner") -> tuple[str, Evening]:
    """Two units are on order. Four more are wanted at 1,000 cents, and 3,000 are free."""
    office, row = small_office(
        launch=MONDAY - 10 * DAY, opening_cash=5_000, partial_refills=on, buying_rule=rule
    )
    monday, tuesday = days_from(MONDAY, 2)
    sold = {(row.variant_id, MONDAY): 1}
    office.evening(monday, WrittenView({}, sold))
    sold[row.variant_id, tuesday.day] = 4
    return row.variant_id, office.evening(tuesday, WrittenView({}, sold))


@pytest.mark.usefixtures("daily_buyer")
@pytest.mark.parametrize(("on", "units"), [(False, []), (True, [3])])
def test_a_trimmed_refill_is_ordered_and_is_on_the_list_too(on: bool, units: list[int]) -> None:
    variant_id, evening = second_evening(on)
    assert [order.units for order in evening.orders] == units
    assert evening.deferred == (variant_id,)


@pytest.mark.usefixtures("daily_buyer")
@pytest.mark.parametrize("rule", ["last_month", "weeks_of_stock"])
def test_a_simple_rule_buys_as_it_always_did(rule: str) -> None:
    assert second_evening(True, rule) == second_evening(False, rule)


def test_what_was_put_off_comes_before_what_was_trimmed(monkeypatch: pytest.MonkeyPatch) -> None:
    office, row = small_office(launch=MONDAY - 10 * DAY)
    decided = Plan(0, 0, (), ("s/put-off",), (), (), ("s/capped",), (row.variant_id,))
    monkeypatch.setattr(assembly_back_office, "plan", lambda *_, **__: decided)
    (tonight,) = days_from(MONDAY, 1)
    assert office.evening(tonight, WrittenView()).deferred == ("s/put-off", row.variant_id)


def test_a_trimmed_size_that_comes_in_a_carton_is_off_the_list() -> None:
    def order(variant_id: str, units: int) -> Order:
        return Order(f"{MONDAY}/{variant_id}", variant_id, MONDAY, units, Terms(1000))

    lone = replace(CARTON, contents=((OTHER, 1),), tiers=())
    # Three cartons hold just these units, for the same money.
    sizes = (order(SMALL, 3), order(MIDDLE, 6), order(LARGE, 3), order(OTHER, 2))
    usual = Plan(14_000, 0, sizes, ("s/put-off",), (), (), (), (SMALL, OTHER))
    chosen = cartons_instead(usual, offers() | offers(lone))
    assert [quote.cartons for quote in chosen.quotes] == [3]
    assert chosen.deferred == ("s/put-off", OTHER)
    # One size alone is never bought in cartons, so here nothing leaves the list.
    alone = replace(usual, orders=sizes[:1], trimmed=(SMALL,))
    assert cartons_instead(alone, offers()).deferred == ("s/put-off", SMALL)


# --- What has sold once ---


@pytest.mark.usefixtures("daily_buyer")
@pytest.mark.parametrize("on", [False, True])
def test_an_item_that_only_sold_on_its_launch_day_is_bought_again(on: bool) -> None:
    launch = MONDAY + 7 * DAY
    office, row = small_office(launch=launch, sold_is_established=on)
    placed = []
    for day in days_from(MONDAY, 50):
        # Everything sells on the launch day, and the shelf is empty from then on.
        sold = {(row.variant_id, launch): 4} if day.day >= launch else {}
        office.morning(day, WrittenView({}, sold))
        # While the sales are in the last 28 days the store has no money to order with.
        office.book.cash_cents = 0 if launch <= day.day < launch + 28 * DAY else 1_000_000
        placed += [o.placed_day for o in office.evening(day, WrittenView({}, sold)).orders]
    first_buy, *later = placed
    assert first_buy == MONDAY
    # It never comes back on the shelf here, so once it is wanted again it is ordered every week.
    assert later[:1] == ([launch + 28 * DAY] if on else [])


@pytest.mark.parametrize("on", [False, True])
def test_an_item_that_never_sold_is_still_a_launch(on: bool) -> None:
    launch = MONDAY + 7 * DAY
    office, row = small_office(launch=launch, sold_is_established=on)
    today = launch + 40 * DAY
    line = office._line(row, today, WrittenView())
    assert (line.announced_launch, line.visible.days_since_sale) == (launch, 40)
    line = office._line(row, today, WrittenView({}, {(row.variant_id, launch): 1}))
    assert line.announced_launch == (None if on else launch)


# --- Whole runs ---


def test_in_a_run_trimmed_refills_are_ordered_and_on_the_hidden_list() -> None:
    for index in STORES:
        assert not ordered_and_put_off(lived(index, COMMON))
        assert ordered_and_put_off(lived(index, WorldOptions(partial_refills=True)))


@pytest.mark.parametrize("index", STORES)
@pytest.mark.parametrize("options", [ALL, replace(ALL, cartons=True)])
def test_with_all_three_the_money_and_the_stock_add_up(index: int, options: WorldOptions) -> None:
    result = lived(index, options)
    assert result.observed.purchase_orders != lived(index, COMMON).observed.purchase_orders
    assert reconcile(result.observed, result.hidden) == ()
    the_money_adds_up(result, f"store-{index}")


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]
FLAGS = ["--flexible-launch", "--partial-refills", "--sold-is-established"]


def test_the_command_takes_each_alone_and_all_three() -> None:
    usual = default_run_id(parse(SMALL_RUN).settings)
    for name, flag in zip(NAMES, FLAGS, strict=True):
        alone = parse([*SMALL_RUN, flag])
        assert alone.settings.options == WorldOptions(**{name: True})
        assert alone.run_id == f"{usual}-with-{flag.removeprefix('--')}"
    assert parse([*SMALL_RUN, *FLAGS]).settings.options == ALL


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    # --check-repeat makes the second one in a fresh Python.
    assert main([*SMALL_RUN, *FLAGS, "--check-repeat", "--out", str(tmp_path)]) == 0
