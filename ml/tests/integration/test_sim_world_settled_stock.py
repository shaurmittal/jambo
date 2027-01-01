"""An established shop begins with the shelves of one, and a new opening as it did."""

from dataclasses import replace
from datetime import date

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.world.new_openings import is_new_opening

FIRST = date(2026, 1, 5)
OFF = WorldOptions(
    catalog_habits=True, fixed_costs=True, costs_of_sales=True, new_openings=True, buying=True
)


def test_it_changes_the_opening_stock_of_who_was_there_before() -> None:
    fuller = kept = 0
    for index in range(24):
        before, now = (
            world_store(42, index, FIRST, 1, replace(OFF, settled_stock=on)) for on in (False, True)
        )
        old, new = (sum(shop.opening_units.values()) for shop in (before, now))
        if is_new_opening(42, now.store.store_id):
            assert now.opening_units == before.opening_units
            kept += 1
        else:
            assert new >= old
            fuller += new > old
    assert kept >= 1
    assert fuller >= 8
