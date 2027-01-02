"""Owners who retire or fall ill: a shop that has the money closes too (OWNER-LEAVES.md)."""

from dataclasses import replace
from datetime import date, timedelta
from functools import cache
from pathlib import Path

import pytest

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.run import run_batch, run_stores
from jambo_ml.simulate.storage.parquet import write_run
from jambo_ml.simulate.truth import closed_on_purpose, closing_days
from jambo_ml.simulate.world.owner_leaves import Leaving, leaves

SEED, SHOP, FIRST, DAYS = 42, 0, date(2026, 1, 5), 90
LEAVES = replace(REBUILT, owner_leaves=True)
TELLS = FIRST + timedelta(days=30)
RETIRES = Leaving("retires", TELLS, TELLS + timedelta(days=45), 3000)
ILL = Leaving("illness", TELLS, TELLS, 0)


@cache
def lived(leaving: Leaving | None) -> tuple:
    """One shop that has the money, with an owner who leaves like this. None: who stays."""
    with pytest.MonkeyPatch.context() as patch:
        if leaving is not None:
            patch.setattr(assembly, "leaves", lambda *_: leaving)
        scenario = world_store(SEED, SHOP, FIRST, DAYS, REBUILT if leaving is None else LEAVES)
    ((observed, hidden),) = run_stores(run_id="run-1", scenarios=[scenario])
    return observed, hidden


def test_it_is_off_and_needs_owners_who_can_close_a_shop() -> None:
    assert not WorldOptions().owner_leaves
    with pytest.raises(ValueError, match="owner_leaves is about"):
        WorldOptions(owner_leaves=True, fixed_costs=True)


def test_the_manifest_says_when_and_why_and_a_new_shop_has_nobody_who_leaves() -> None:
    kinds = set()
    for index in range(6):
        source = world_store(SEED, index, FIRST, 7, LEAVES).source
        drawn = source["resolved"]["owner_leaves"]
        is_new = source["resolved"]["costs_of_sales"]["new_opening"]
        kinds.add(is_new)
        if is_new:
            assert drawn is None
            continue
        row = leaves(SEED, f"store-{source['index']}", FIRST)
        assert drawn["tells"] == row.tells.isoformat() and drawn["why"] == row.why
    assert kinds == {True, False}


def test_a_shop_whose_owner_leaves_long_after_the_run_is_as_before() -> None:
    later = replace(RETIRES, tells=date(2040, 1, 1), closes=date(2040, 3, 1))
    assert lived(later)[0].sales == lived(None)[0].sales
    assert lived(later)[1].closings == ()


@pytest.mark.parametrize("leaving", [RETIRES, ILL])
def test_the_shop_closes_on_that_day_with_money_in_the_bank(leaving: Leaving) -> None:
    observed, hidden = lived(leaving)
    (closing,) = hidden.closings
    assert closing.day == leaving.closes
    assert max(row.day for row in observed.store_days) == leaving.closes
    assert [row.cash_cents for row in observed.cash if row.day == leaving.closes][0] > 0
    steps = [(row.day, row.effort, row.step) for row in hidden.rescue_steps]
    assert (leaving.tells, leaving.why, "begins") in steps
    assert (leaving.closes, leaving.why, "ends") in steps
    assert not any(effort == "close" for _, effort, _ in steps)


def test_nothing_is_ordered_once_it_is_settled_and_all_is_cheaper() -> None:
    observed, _ = lived(RETIRES)
    before, _ = lived(None)
    assert any(row.day > TELLS for row in before.purchase_orders)
    assert not any(row.day > TELLS for row in observed.purchase_orders)
    off = [row.discount_bps for row in observed.sales if TELLS < row.day <= RETIRES.closes]
    assert off and min(off) >= 3000
    # Until that evening it is the same shop.
    for one, other in ((observed.sales, before.sales), (observed.cash, before.cash)):
        assert [r for r in one if r.day < TELLS] == [r for r in other if r.day < TELLS]


def test_who_already_closes_for_want_of_money_goes_on_with_that() -> None:
    office = world_store(SEED, SHOP, FIRST, DAYS, LEAVES).back_office
    office.leaving = RETIRES
    soon = replace(office._trouble, closes=TELLS + timedelta(days=5))
    office._trouble = soon
    office._see_whether_the_owner_leaves(TELLS)
    assert office._trouble == soon and not office._leaves and not office._campaigns


def test_a_saved_run_says_that_it_was_on_purpose(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(assembly, "leaves", lambda *_: ILL)
    scenario = world_store(SEED, SHOP, FIRST, 40, LEAVES)
    result = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    saved = write_run(result, tmp_path)
    assert closing_days(saved) == {scenario.store.store_id: ILL.closes}
    assert closed_on_purpose(saved) == {scenario.store.store_id}
