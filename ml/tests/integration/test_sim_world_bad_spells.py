"""A brand whose trouble begins and ends on days of its own, in a run (world/network.py)."""

from collections import defaultdict
from dataclasses import replace
from datetime import date
from functools import lru_cache

import pytest

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.generate import parse
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world import network
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.network import SPELL_DAYS, deliveries
from jambo_ml.simulate.world.supplier_habits import supplier_habits
from jambo_ml.simulate.world.supplier_kinds import supplier_kind
from jambo_ml.simulate.world.supply import Order

SEED, MONDAY = 42, date(2026, 1, 5)
OFF = WorldOptions(supplier_habits=True, one_shipment=True, supplier_kinds=True, owner_habits=True)
ON = replace(OFF, bad_spells=True)


@lru_cache(maxsize=8)
def lived(index: int, options: WorldOptions, days: int = 200) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def test_it_is_refused_without_the_habits() -> None:
    assert WorldOptions().bad_spells is False
    with pytest.raises(ValueError, match="bad_spells is about .* It needs supplier_habits"):
        WorldOptions(bad_spells=True)
    office = world_store(SEED, 1, MONDAY, 5, OFF).back_office
    with pytest.raises(ValueError, match="bad spells"):
        replace(office, supplier_habits=False, supplier_kinds=False, bad_spells=True)


def test_switched_off_nobody_asks_for_a_spell(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked when a spell began")

    monkeypatch.setattr(network, "spell", never)
    lived.__wrapped__(3, OFF, 40)
    with pytest.raises(AssertionError, match="spell"):
        lived.__wrapped__(3, ON, 40)


def test_the_manifest_says_how_long_and_never_when() -> None:
    was, now = (
        dict(world_store(SEED, 3, MONDAY, 1, options).source["resolved"]) for options in (OFF, ON)
    )
    assert now.pop("bad_spells") == {"days": list(SPELL_DAYS)}
    assert now == was


@pytest.mark.parametrize("index", [1, 3])
def test_every_box_of_a_run_comes_as_its_brand_s_own_spell_says(index: int) -> None:
    result = lived(index, ON)
    plans = defaultdict(list)
    for plan in result.hidden.delivery_plans:
        plans[plan.order_id].append((plan.arrives_day, plan.units_to_receive, plan.units_to_cancel))
    another = 0
    for row in result.observed.purchase_orders:
        kind = supplier_kind(SEED, row.supplier_id, supplier_habits(SEED, row.supplier_id))
        terms = Terms(row.unit_cost_cents, 1, 1, (row.promised_day - row.day).days)
        order = Order(row.order_id, row.variant_id, row.day, row.units, terms)
        own, calendar = (
            [
                (event.due, event.received, event.cancelled)
                for event in deliveries(
                    SEED,
                    row.supplier_id,
                    order,
                    habits=kind.habits,
                    one_shipment=True,
                    short_boxes=kind.short_boxes,
                    own_spells=spells,
                )
            ]
            for spells in (True, False)
        )
        assert plans[row.order_id] == own, row
        another += own != calendar
    assert another > 0
    assert not reconcile(result.observed, result.hidden)


def test_a_carton_goes_by_them_too(monkeypatch: pytest.MonkeyPatch) -> None:
    asked = []
    sends = assembly_back_office.carton_deliveries_by_habit

    def watched(*given: object, **named: object) -> object:
        asked.append(named["own_spells"])
        return sends(*given, **named)

    monkeypatch.setattr(assembly_back_office, "carton_deliveries_by_habit", watched)
    for index in (0, 6, 10):  # their owners take cartons
        lived.__wrapped__(index, replace(ON, cartons=True, owner_habits=False), 91)
    assert asked
    assert all(asked)


def test_the_command_takes_it() -> None:
    small = ["--seed", "42", "--stores", "1", "--days", "7", "--first-day", "2026-01-05"]
    on = parse([*small, "--supplier-habits", "--bad-spells"])
    assert on.settings.options == WorldOptions(supplier_habits=True, bad_spells=True)
