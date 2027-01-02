"""The first day of an older shop, in the world (docs/world/SETTLED-MIX.md)."""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.new_openings import is_new_opening
from jambo_ml.simulate.world.settled_stock import SOLD_OF_ASKED
from jambo_ml.simulate.world.shopper import preferences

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


def test_it_goes_by_a_year_of_sales_and_by_what_is_in_season(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    sold, shown = [], []
    as_seen, mix = assembly.seen_to_sell, assembly.settled_mix

    def seen(seed: int, store: str, appeal: dict, a_year: float) -> dict:
        found = as_seen(seed, store, appeal, a_year)
        sold.append((a_year, found))
        return found

    def laid(rows: tuple, now: dict, sizes: tuple) -> tuple:
        shown.append(now)
        return mix(rows, now, sizes)

    monkeypatch.setattr(assembly, "seen_to_sell", seen)
    monkeypatch.setattr(assembly, "settled_mix", laid)
    shop = world_store(SEED, 1, FIRST, 7, replace(REBUILT, settled_mix=True))
    ((a_year, found),), (now,) = sold, shown
    conversion = preferences(SEED, shop.store).conversion
    assert a_year == pytest.approx(52 * shop.store.weekly_visits * conversion * SOLD_OF_ASKED)
    # In January what is for the summer counts for less, and what sells all year in full.
    parts = {round(now[item] / units, 3) for item, units in found.items() if units}
    assert max(parts) == 1.0 and min(parts) < 0.5
