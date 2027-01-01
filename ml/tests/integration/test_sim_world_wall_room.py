"""What does not fit on the wall waits in the back, in a run (world/wall_room.py)."""

from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.markdown_steps import shoe_of
from jambo_ml.simulate.world.wall_room import WallRoom

FIRST, DAYS = date(2026, 1, 5), 40
ON = WorldOptions(core_styles=True, on_the_wall=True, wall_room=True)


@lru_cache
def lived(places: int | None):  # noqa: ANN201
    scenario = world_store(42, 1, FIRST, DAYS, ON)
    if places is not None:
        few = replace(scenario.wall_places, rule=WallRoom(places, chooses=True))
        scenario = replace(scenario, wall_places=few)
    ((observed, hidden),) = run_stores(run_id="wall", scenarios=[scenario])
    return scenario, observed, hidden


def test_with_few_places_shoppers_do_not_see_what_is_there() -> None:
    scenario, _, hidden = lived(5)
    there = {
        (row.day, shoe_of(row.variant_id)) for row in hidden.balances if row.physical_units > 0
    }
    unseen = [
        row
        for row in hidden.not_on_the_wall
        if (row.at.date() - timedelta(days=1), shoe_of(row.wanted)) in there
    ]
    assert unseen
    assert len(hidden.not_on_the_wall) > len(lived(None)[2].not_on_the_wall)
    assert sum(r.units for r in lived(5)[1].sales) < sum(r.units for r in lived(None)[1].sales)


def test_who_asks_by_name_gets_a_shoe_from_the_back() -> None:
    scenario, observed, _ = lived(5)
    a_day = {}
    for sale in observed.sales:
        a_day.setdefault(sale.day, set()).add(shoe_of(sale.variant_id))
    assert max(map(len, a_day.values())) > 5


def test_a_shoe_hangs_whole_or_not_at_all() -> None:
    scenario, _, _ = lived(5)

    class Half:
        def in_the_back(self, day, there, visible):  # noqa: ANN001, ANN202
            return frozenset(sorted(there)[:1])

    with pytest.raises(ValueError, match="half a shoe"):
        list(run_stores(run_id="wall", scenarios=[replace(scenario, wall_places=Half())]))
