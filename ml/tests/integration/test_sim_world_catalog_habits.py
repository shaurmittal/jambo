"""Every store with a catalog of its own, with catalog_habits.

Without it all stores price, buy and choose suppliers in one way. With it each store has habits
of its own (world/catalog_habits.py). What a habit is belongs in the hidden manifest, and nothing
the store can see may name it.
"""

import json
from collections.abc import Mapping
from dataclasses import fields, replace
from datetime import date
from functools import cache

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.generate import default_run_id, parse
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.catalog_habits import believed_appeal, catalog_habits

SEED = 42
MONDAY = date(2026, 1, 5)
DAYS = 140
STORES = range(8)

OFF = WorldOptions()
ON = WorldOptions(catalog_habits=True)
# The settings proposed for training data (docs/data-card-synthetic-v1.md), with collections.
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
)
ALL = replace(PROPOSED, catalog_habits=True)


@cache
def scenario(index: int, options: WorldOptions = ALL) -> StoreScenario:
    return world_store(SEED, index, MONDAY, DAYS, options)


@cache
def lived(index: int, options: WorldOptions = ALL) -> RunResult:
    return run_batch(
        run_id="run-1", seed=SEED, scenarios=[scenario(index, options)], code_revision="test"
    )


def resolved(index: int, options: WorldOptions = ALL) -> Mapping[str, object]:
    return scenario(index, options).source["resolved"]


def owner(index: int, options: WorldOptions = ALL) -> WorldBackOffice:
    back_office = scenario(index, options).back_office
    assert isinstance(back_office, WorldBackOffice)
    return back_office


def test_it_is_off_unless_asked_for_and_then_says_nothing() -> None:
    assert OFF.catalog_habits is False
    assert "catalog_habits" not in resolved(0, OFF)
    assert owner(0, OFF).catalog_habits is None
    assert owner(0, OFF).policy.belief_pull == 0


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with the proposed settings"])
def test_the_manifest_says_what_the_store_drew(options: WorldOptions) -> None:
    for index in STORES:
        habits = catalog_habits(SEED, f"store-{index}")
        says = resolved(index, options)["catalog_habits"]
        assert set(says) == {field.name for field in fields(habits)}
        assert says["cost_cents"] == list(habits.cost_cents)
        assert says["suppliers"] == [list(supplier) for supplier in habits.suppliers]
        assert says["eye"] == habits.eye
        assert json.loads(json.dumps(says)) == says


def test_the_store_carries_the_rows_its_habits_give() -> None:
    for index in STORES:
        made = scenario(index, ON)
        rows = catalog(
            SEED,
            made.store,
            MONDAY,
            None,
            informed_opening=True,
            habits=catalog_habits(SEED, made.store.store_id),
        )
        assert [(v.variant_id, v.cost_cents, v.supplier_id) for v in made.variants] == [
            (row.variant_id, row.cost_cents, row.supplier_id) for row in rows
        ]
        assert made.price_cents == {row.variant_id: row.price_cents for row in rows}
        assert made.opening_units == {row.variant_id: row.opening_units for row in rows}


def test_collections_leave_the_opening_range_as_it_is() -> None:
    """Both calls of catalog get the habits, so the two agree on the range they share."""
    added = 0
    for index in STORES:
        without = scenario(index, replace(ALL, collections=False)).variants
        with_them = scenario(index, ALL).variants
        assert [replace(v, announced_day=None) for v in with_them[: len(without)]] == list(without)
        added += len(with_them) - len(without)
        bought_from = {name for name, _ in resolved(index)["catalog_habits"]["suppliers"]}
        assert {v.supplier_id for v in with_them} <= bought_from
    assert added > 0


def test_stores_buy_from_more_than_four_suppliers_and_all_have_terms() -> None:
    names = {v.supplier_id for index in STORES for v in scenario(index).variants}
    assert len(names) > 4
    for index in STORES:
        assert set(owner(index).suppliers) == {v.supplier_id for v in scenario(index).variants}


def test_the_owner_judges_first_buys_with_the_eye_of_the_opening_stock() -> None:
    for index in STORES:
        back_office = owner(index)
        habits = catalog_habits(SEED, f"store-{index}")
        assert back_office.policy.belief_pull == habits.eye
        assert back_office._beliefs == {
            (v.style_id, v.color): believed_appeal(
                SEED, f"store-{index}", v.style_id, v.color, habits.eye
            )
            for v in scenario(index).variants
        }


def test_what_the_owner_believes_changes_first_buys_and_nothing_before_them() -> None:
    """The same store with an owner who has no opinion orders other first buys."""
    differ = 0
    for index in STORES:
        made = scenario(index)
        blank = replace(
            made,
            back_office=replace(
                owner(index), catalog_habits=replace(owner(index).catalog_habits, eye=None)
            ),
        )
        other = run_batch(run_id="run-1", seed=SEED, scenarios=[blank], code_revision="test")
        result = lived(index)
        assert other.observed.opening_stock == result.observed.opening_stock
        differ += other.observed.purchase_orders != result.observed.purchase_orders
    assert differ > 0


def test_every_store_reconciles() -> None:
    for index in STORES:
        result = lived(index)
        assert reconcile(result.observed, result.hidden) == ()


def test_no_table_of_the_store_names_a_habit_or_a_belief() -> None:
    observed = repr(lived(0).observed)
    for word in ("eye", "belief", "traffic_guess", "cover_weeks", "appeal"):
        assert word not in observed


def test_it_has_a_flag_and_a_place_in_the_name() -> None:
    words = ["--seed", "42", "--stores", "1", "--days", "7", "--first-day", "2026-01-05"]
    settings = parse([*words, "--catalog-habits"]).settings
    assert settings.options.catalog_habits is True
    assert "with-catalog-habits" in default_run_id(settings)
    assert parse(words).settings.options.catalog_habits is False
