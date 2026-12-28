"""Smaller and mid-sized shops with a few of each size (shop_sizes), and many suppliers.

world/catalog.py draws the shop and world/catalog_habits.py the suppliers. Here the runtime has to
ask for them everywhere, write down what it got, and leave every other run as it was.
"""

import json
from collections.abc import Mapping
from dataclasses import replace
from datetime import date
from functools import cache

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import WITH_HABITS, WITH_SHOPS
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.generate import default_run_id, parse
from jambo_ml.simulate.realism.gate import drawn_stores
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.catalog import sized_range
from jambo_ml.simulate.world.catalog_habits import MANY_SUPPLIERS_POOL, catalog_habits

SEED = 42
MONDAY = date(2026, 1, 5)
STORES = range(24)

OFF = WorldOptions()
RANGE = WorldOptions(store_range=True)
SIZED = replace(RANGE, shop_sizes=True)
HABITS = WorldOptions(catalog_habits=True)
MANY = replace(HABITS, many_suppliers=True)


@cache
def scenario(index: int, options: WorldOptions, days: int = 30) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


def resolved(index: int, options: WorldOptions) -> Mapping[str, object]:
    return scenario(index, options).source["resolved"]


def suppliers(index: int, options: WorldOptions) -> set[str]:
    return {variant.supplier_id for variant in scenario(index, options).variants}


def same_store(one: StoreScenario, other: StoreScenario) -> bool:
    said = [json.dumps(made.source["resolved"], default=str) for made in (one, other)]
    return (
        one.variants == other.variants
        and one.opening_units == other.opening_units
        and (said[0] == said[1])
    )


def test_both_are_off_unless_asked_for() -> None:
    assert (OFF.shop_sizes, OFF.many_suppliers) == (False, False)
    assert "shop" not in resolved(0, RANGE)["range"]


@pytest.mark.parametrize(
    ("alone", "without"),
    [
        (WorldOptions(shop_sizes=True), OFF),
        (WorldOptions(many_suppliers=True), OFF),
        (replace(HABITS, shop_sizes=True), HABITS),
        (replace(RANGE, many_suppliers=True), RANGE),
    ],
)
def test_without_what_it_needs_a_switch_means_nothing(
    alone: WorldOptions, without: WorldOptions
) -> None:
    for index in range(4):
        assert same_store(scenario(index, alone), scenario(index, without))


@pytest.mark.parametrize("options", [SIZED, WITH_SHOPS], ids=["alone", "with every habit"])
def test_a_store_has_the_range_the_world_drew_and_the_manifest_says_which(
    options: WorldOptions,
) -> None:
    kinds = set()
    for index in STORES:
        made = scenario(index, options)
        habits = catalog_habits(SEED, made.store.store_id) if options.catalog_habits else None
        profile = made.demand.store
        own = {} if habits is None else {"habits": habits}
        draw = sized_range(SEED, profile, **own)
        says = made.source["resolved"]
        assert says["styles"] == draw.styles
        assert says["range"] == {"factor": draw.factor, "wanted": draw.wanted, "shop": draw.shop}
        assert says["limits"]["styles"] == draw.moved
        kinds.add(draw.shop)
    assert {"smaller", "mid-sized"} <= kinds


def test_most_stores_have_many_more_styles_and_few_of_each_size() -> None:
    wide = sorted(resolved(index, SIZED)["styles"] for index in STORES)
    usual = sorted(resolved(index, RANGE)["styles"] for index in STORES)
    assert wide[len(wide) // 2] >= 50 > usual[len(usual) // 2]


def test_a_collection_grows_with_the_range() -> None:
    """Both calls of the catalog have to get the setting, or the opening range is another one."""
    options = replace(SIZED, collections=True)
    for index in range(8):
        opening = {row.style_id for row in scenario(index, SIZED).variants}
        listed = {row.style_id for row in scenario(index, options, 365).variants}
        assert opening <= listed


def test_many_suppliers_are_drawn_from_a_larger_pool_and_all_have_terms() -> None:
    counts = [len(suppliers(index, replace(WITH_SHOPS, collections=False))) for index in STORES]
    assert max(counts) > 6 and min(counts) < 6
    names = set().union(*(suppliers(index, WITH_SHOPS) for index in STORES))
    assert {int(name.removeprefix("supplier-")) for name in names} <= set(
        range(MANY_SUPPLIERS_POOL)
    )
    for index in range(4):
        assert suppliers(index, WITH_SHOPS) <= set(resolved(index, WITH_SHOPS)["supplier_terms"])


def test_many_suppliers_change_nothing_else_of_the_catalog() -> None:
    for index in range(6):
        few, many = scenario(index, HABITS).variants, scenario(index, MANY).variants
        assert [replace(row, supplier_id="") for row in few] == [
            replace(row, supplier_id="") for row in many
        ]


def test_the_gate_works_every_store_out_again() -> None:
    stores = [{"source": dict(scenario(index, WITH_SHOPS).source)} for index in STORES]
    drawn = drawn_stores(stores)
    assert drawn is not None and len(drawn) == len(stores)
    # And it does not take the manifest's word for it.
    first = stores[0]["source"]
    wrong = first["resolved"] | {"styles": first["resolved"]["styles"] + 1}
    assert drawn_stores([{"source": first | {"resolved": wrong}}]) is None


@pytest.mark.parametrize("index", [3, 14])
def test_a_run_with_all_of_it_adds_up_repeats_and_tells_the_store_nothing(index: int) -> None:
    def made() -> RunResult:
        stores = [world_store(SEED, index, MONDAY, 90, WITH_SHOPS)]
        return run_batch(run_id="wide", seed=SEED, scenarios=stores, code_revision="test")

    result = made()
    assert reconcile(result.observed, result.hidden) == ()
    assert made().observed == result.observed
    observed = repr(result.observed)
    for word in ("mid-sized", "smaller", "exception", "shop_sizes"):
        assert word not in observed


def test_it_has_a_flag_and_a_place_in_the_name() -> None:
    words = ["--seed", "42", "--stores", "2", "--days", "30", "--first-day", "2026-01-05"]
    settings = parse([*words, "--store-range", "--shop-sizes", "--many-suppliers"]).settings
    assert settings.options == replace(SIZED, many_suppliers=True)
    assert "with-shop-sizes" in default_run_id(settings)


def test_the_old_habits_are_the_same_without_the_two() -> None:
    both_off = replace(
        WITH_SHOPS, first_buys_by_sales=False, shop_sizes=False, many_suppliers=False
    )
    assert both_off == WITH_HABITS
