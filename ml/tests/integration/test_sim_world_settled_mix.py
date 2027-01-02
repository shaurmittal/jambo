"""The first day of an older shop, in the world (docs/world/SETTLED-MIX.md)."""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.new_openings import is_new_opening

SEED, FIRST = 3131, date(2026, 1, 5)


def test_it_is_off_and_needs_a_shop_that_fits_its_sales() -> None:
    assert not WorldOptions().settled_mix
    with pytest.raises(ValueError, match="settled_mix is about"):
        WorldOptions(settled_mix=True)


def test_it_moves_the_stock_of_an_older_shop_and_leaves_a_new_opening_alone() -> None:
    moved = 0
    for index in range(8):
        was, is_ = (
            world_store(SEED, index, FIRST, 7, replace(REBUILT, settled_mix=on))
            for on in (False, True)
        )
        if is_new_opening(SEED, was.store.store_id):
            assert was.opening_units == is_.opening_units
            continue
        cost = {name: terms.unit_cents for name, terms in was.back_office.terms.items()}
        money = [sum(u * cost[v] for v, u in x.opening_units.items()) for x in (was, is_)]
        assert money[1] == pytest.approx(money[0], rel=0.01)
        assert {v for v, u in was.opening_units.items() if u} == {
            v for v, u in is_.opening_units.items() if u
        }
        # A shop with one pair of everything has nothing to move.
        moved += was.opening_units != is_.opening_units
        assert was.store == is_.store
    assert moved >= 4
