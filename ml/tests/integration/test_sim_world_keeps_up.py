"""A shop that replaces what wears out, in the runtime (world/keeps_up.py)."""

from dataclasses import asdict, replace
from datetime import date

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.interfaces import StoreScenario, VariantInfo
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.carry_over import carry_rule
from jambo_ml.simulate.world.collections import collection_rule
from jambo_ml.simulate.world.core_styles import core_rule
from jambo_ml.simulate.world.keeps_up import keeps_up
from jambo_ml.simulate.world.line_sheets import place_of

SEED, MONDAY, YEAR = 42, date(2026, 1, 5), 364
OFF, ON = replace(REBUILT, keeps_up=False), replace(REBUILT, keeps_up=True)


def test_it_is_refused_without_what_says_what_wears_out() -> None:
    assert WorldOptions().keeps_up is False
    with pytest.raises(ValueError, match="keeps_up is about .* core_styles and carry_over"):
        WorldOptions(keeps_up=True)


def first_range(shop: StoreScenario) -> dict[VariantInfo, int]:
    """What is there before any collection, with how many of each."""
    drawn = shop.source["resolved"]["styles_drawn"]
    return {
        replace(row, new_prices=()): shop.opening_units[row.variant_id]
        for row in shop.variants
        if place_of(row.style_id) < drawn
    }


def test_every_shop_gets_what_its_own_way_says_and_keeps_its_first_range() -> None:
    another = 0
    for index in range(8):
        was, now = (world_store(SEED, index, MONDAY, YEAR, options) for options in (OFF, ON))
        shop = now.store.store_id
        way = keeps_up(SEED, shop, core_rule(SEED, shop), carry_rule(SEED, shop))
        said, old = (run.source["resolved"]["collections"] for run in (now, was))
        assert said["rule"] == asdict(way.rule)
        assert (said["wears_out"], said["replaces"]) == (way.wears_out, way.replaces)
        assert old["rule"] == asdict(collection_rule(SEED, shop))
        assert "wears_out" not in old
        assert first_range(now) == first_range(was)
        assert bool(said["styles_added"]) is bool(way.rule.a_year)
        assert now.back_office.renews_its_range is bool(way.rule.a_year)
        another += said["styles_added"] != old["styles_added"]
    assert another > 5


def test_a_run_adds_up_and_the_new_shoes_sell() -> None:
    scenario = world_store(SEED, 0, MONDAY, YEAR, ON)
    assert collection_rule(SEED, "store-0").a_year == 0  # without it nothing new ever came
    assert scenario.source["resolved"]["collections"]["rule"]["a_year"] > 0
    ((observed, hidden),) = run_stores(run_id="up", scenarios=[scenario])
    assert reconcile(observed, hidden) == ()
    new = {row.variant_id for row in observed.catalog if row.launch_day > MONDAY}
    assert sum(row.units for row in observed.sales if row.variant_id in new) > 0
