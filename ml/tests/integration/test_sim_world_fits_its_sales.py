"""An established shop has the stock and the range that it can sell, and a new one what it drew."""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.new_openings import is_new_opening

FIRST = date(2026, 1, 5)


@pytest.fixture(scope="module")
def pairs() -> list[tuple]:
    return [
        tuple(
            world_store(
                42,
                index,
                FIRST,
                7,
                replace(REBUILT, fits_its_sales=on, plans_by_sales=on, settled_mix=on),
            )
            for on in (False, True)
        )
        for index in range(12)
    ]


def test_established_shops_open_with_less(pairs: list[tuple]) -> None:
    less = []
    for before, now in pairs:
        if before.store.store_id != now.store.store_id:
            continue  # its size was near the line, and another shop was drawn
        if is_new_opening(42, now.store.store_id):
            continue
        old, new = (sum(shop.opening_units.values()) for shop in (before, now))
        less.append(new / old)
    assert len(less) >= 6
    assert max(less) <= 1.02
    assert sorted(less)[len(less) // 2] < 0.75


def test_nobody_draws_more_styles(pairs: list[tuple]) -> None:
    """Of those drawn a few more can be on the shelf, since fewer are left out for the money."""
    for before, now in pairs:
        if before.store.store_id == now.store.store_id:
            styles = [shop.source["resolved"]["styles_drawn"] for shop in (before, now)]
            assert styles[1] <= styles[0]
