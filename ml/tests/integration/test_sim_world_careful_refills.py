"""Stores whose owner refills carefully (ml/docs/world/CAREFUL-REFILLS.md)."""

from collections import Counter
from dataclasses import replace
from datetime import date

import pytest
from test_sim_world_collections import PROPOSED

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.careful_refills import CarefulRefills, careful_refills

SEED = 42
MONDAY = date(2026, 1, 5)
OFF = replace(PROPOSED, collections=True, catalog_habits=True, owner_habits=True)
ON = replace(OFF, careful_refills=True)
SMALL = 14  # few shoppers, so a run is quick
NEVER = CarefulRefills(proof_days=14, fast_is=1e9, times_usual=1e9)


def lived(options: WorldOptions, index: int = SMALL, days: int = 90) -> tuple:
    scenario = world_store(SEED, index, MONDAY, days, options)
    ((observed, hidden),) = run_stores(run_id="synthetic-v1-test", scenarios=[scenario])
    return scenario.source["resolved"], observed, hidden


def rows(observed: object) -> list:
    return [observed.purchase_orders, observed.postings, observed.cash, observed.sales]


def refilled(observed: object) -> tuple[Counter[str], Counter[str]]:
    sold, bought = Counter(), Counter()
    for sale in observed.sales:
        sold[sale.variant_id] += sale.units
    for order in observed.purchase_orders:
        bought[order.variant_id] += order.units
    return sold, bought


def test_an_owner_who_is_never_careful_does_what_they_always_did() -> None:
    index = next(n for n in range(100) if careful_refills(SEED, f"store-{n}") is None)
    (_, before, _), (resolved, after, _) = lived(OFF, index, 30), lived(ON, index, 30)
    assert resolved["careful_refills"] is None
    assert rows(before) == rows(after)


def test_the_manifest_says_what_was_drawn() -> None:
    off, on = (
        dict(world_store(SEED, SMALL, MONDAY, 1, options).source["resolved"])
        for options in (OFF, ON)
    )
    drawn = on.pop("careful_refills")
    assert on == off
    assert set(drawn) == {"proof_days", "fast_is", "times_usual"}


def test_a_careful_owner_buys_less(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(assembly_back_office, "careful_refills", lambda *_: NEVER)
    (_, before, _), (_, after, _) = lived(OFF), lived(ON)
    assert sum(refilled(after)[1].values()) < sum(refilled(before)[1].values())


def test_with_nothing_ever_fast_no_size_is_bought_far_beyond_its_sales(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(assembly_back_office, "careful_refills", lambda *_: NEVER)
    # No cartons and no hand of the owner's own: only the supplier's packs come on top.
    plain = replace(ON, owner_habits=False, cartons=False)
    scenario = world_store(SEED, SMALL, MONDAY, 90, plain)
    ((observed, _),) = run_stores(run_id="synthetic-v1-test", scenarios=[scenario])
    opening = {row.variant_id for row in scenario.back_office.rows if row.launch <= MONDAY}
    sold, bought = refilled(observed)
    gone = Counter()
    for change in observed.adjustments:
        gone[change.variant_id] += abs(change.delta_units)
    for receipt in observed.receipts:
        gone[receipt.variant_id] += receipt.cancelled_units
    checked = 0
    for name in opening:
        if bought[name] and not gone[name]:
            checked += 1
            assert bought[name] <= sold[name] + scenario.back_office.terms[name].pack
    assert checked > 5


def test_a_shoe_that_sells_out_counts_as_empty(monkeypatch: pytest.MonkeyPatch) -> None:
    seen, look = [], assembly_back_office.fast_items

    def watched(rule: CarefulRefills, items: list) -> frozenset:
        found = look(rule, items)
        seen.extend((item, (item.style_id, item.color) in found) for item in items)
        return found

    monkeypatch.setattr(assembly_back_office, "fast_items", watched)
    lived(ON)
    assert any(item.empty == 0 for item, _ in seen)
    # Some item sold nothing in the second half, because it was sold out, and is still fast.
    assert any(fast and item.later == 0 for item, fast in seen)


def test_a_pair_that_comes_back_to_the_shelf_is_put_back(monkeypatch: pytest.MonkeyPatch) -> None:
    ran, evening = [], assembly_back_office.WorldBackOffice.evening

    def watched(office: assembly_back_office.WorldBackOffice, *args: object) -> object:
        ran[:] = [office]  # the run works on a copy of its own
        return evening(office, *args)

    monkeypatch.setattr(assembly_back_office.WorldBackOffice, "evening", watched)
    _, observed, _ = lived(ON)
    put_back, shelved = Counter(), 0
    for order in observed.purchase_orders:
        put_back[order.variant_id] += order.units
    for receipt in observed.receipts:
        put_back[receipt.variant_id] -= receipt.cancelled_units
    for back in observed.returns:
        put_back[back.variant_id] += back.restocked
        shelved += back.restocked
    assert 0 < shelved < len(observed.returns)
    opening = [row.variant_id for row in ran[0].rows if row.launch <= MONDAY]
    assert len(opening) > 10
    assert all(ran[0]._refilled[name] == put_back[name] for name in opening)


def test_a_simple_rule_knows_nothing_of_it() -> None:
    simple = replace(OFF, buying_rule="last_month")
    (_, before, _), (resolved, after, _) = (
        lived(simple, days=30),
        lived(replace(simple, careful_refills=True), days=30),
    )
    assert resolved["careful_refills"] is None
    assert rows(before) == rows(after)
