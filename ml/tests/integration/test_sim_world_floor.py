"""The founders' smallest shop is told in sales, so the line goes by what shops really sell."""

from dataclasses import replace
from datetime import date

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.settled_stock import SOLD_OF_ASKED
from jambo_ml.simulate.world.shop_limits import (
    largest_year_cents,
    made_to_sell_cents,
    smallest_year_cents,
)
from jambo_ml.simulate.world.shopper import preferences

SEED, MONDAY = 3401, date(2026, 1, 5)


def test_a_rebuilt_shop_is_made_to_sell_enough_to_reach_the_line() -> None:
    """It used to go by 0.7, and the smallest shops were made for a third less than the line."""
    old = replace(REBUILT, fits_its_sales=False, plans_by_sales=False, settled_mix=False)
    others = 0
    for index in range(6):
        shop = world_store(SEED, index, MONDAY, 7, REBUILT)
        rows = [row for row in shop.back_office.rows if row.opening_units]
        made = made_to_sell_cents(shop.store, preferences(SEED, shop.store).conversion, rows)
        # These rows leave out what the range has and the shop had none of: a tenth either way.
        sells = made * SOLD_OF_ASKED
        assert sells > 0.9 * smallest_year_cents(SEED)
        assert sells < 1.1 * largest_year_cents(SEED)
        others += shop.store.store_id != world_store(SEED, index, MONDAY, 7, old).store.store_id
    assert others >= 1
