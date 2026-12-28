"""Stores that tell core styles from seasonal ones (ml/docs/world/CORE-STYLES.md)."""

from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta

import pytest
from test_sim_world_collections import PROPOSED

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.core_styles import CoreRule

SEED = 42
MONDAY = date(2026, 1, 5)
SMALL = 14  # few shoppers, so a year is quick
OFF = replace(
    PROPOSED, collections=True, catalog_habits=True, owner_habits=True, first_buys_by_sales=True
)
ON = replace(OFF, core_styles=True)
NO_EXCEPTIONS = CoreRule(0.4, 4.0, 120, 1.0, 0.0)


def lived(options: WorldOptions, days: int = 90) -> tuple:
    scenario = world_store(SEED, SMALL, MONDAY, days, options)
    ((observed, hidden),) = run_stores(run_id="synthetic-v1-test", scenarios=[scenario])
    return scenario, observed, hidden


def test_the_manifest_says_what_was_drawn_and_nothing_else_moves() -> None:
    off, on = (
        dict(world_store(SEED, SMALL, MONDAY, 1, options).source["resolved"])
        for options in (OFF, ON)
    )
    drawn = on.pop("core_styles")
    assert on == off
    assert set(drawn) == {
        *("core_share", "knows", "season_days", "depth", "refilled_share"),
        *("core", "seasonal"),
    }
    assert drawn["core"] and drawn["seasonal"]


def test_all_core_is_what_every_owner_did_before(monkeypatch: pytest.MonkeyPatch) -> None:
    all_core = replace(NO_EXCEPTIONS, core_share=1.0)
    monkeypatch.setattr(assembly_back_office, "core_rule", lambda *_: all_core)
    monkeypatch.setattr(assembly_back_office, "core_styles", lambda *a: frozenset(a[3]))
    (_, before, _), (_, after, _) = lived(OFF), lived(ON)
    assert before.purchase_orders == after.purchase_orders
    assert (before.sales, before.cash) == (after.sales, after.cash)


def test_a_seasonal_size_is_bought_once_a_season(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(assembly_back_office, "core_rule", lambda *_: NO_EXCEPTIONS)
    scenario, observed, hidden = lived(replace(ON, cartons=False), 365)
    office = scenario.back_office
    seasonal = {
        row.variant_id: office._seasons_begin[row.style_id, row.color]
        for row in office.rows
        if row.style_id not in office._core
    }
    days = defaultdict(list)
    for order in observed.purchase_orders:
        if order.variant_id in seasonal:
            days[order.variant_id].append(order.day)
    cancelled = {row.variant_id for row in observed.receipts if row.cancelled_units}
    assert len(days) > 10
    for name, evenings in days.items():
        if name not in cancelled:
            # At most the season on the first day, the next one and the one after the year.
            assert len(evenings) <= 3
            for early, late in zip(evenings, evenings[1:], strict=False):
                assert late - early > timedelta(days=30)
    core = [o for o in observed.purchase_orders if o.variant_id not in seasonal]
    assert len(core) > len(office._core)
    assert reconcile(observed, hidden) == ()


def test_a_simple_rule_knows_nothing_of_it() -> None:
    simple = replace(OFF, buying_rule="last_month")
    (_, before, _), (scenario, after, _) = (
        lived(options, 30) for options in (simple, replace(simple, core_styles=True))
    )
    assert scenario.source["resolved"]["core_styles"] is None
    assert before.purchase_orders == after.purchase_orders
