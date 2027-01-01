"""An owner who knows that more shoes share the same shoppers, in a run (shared_shoppers.py)."""

from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.core_styles import season_of
from jambo_ml.simulate.world.shared_shoppers import SharedShoppers

MONDAY = date(2026, 1, 5)
DAYS = 75
ON = replace(EVERYTHING, shared_shoppers=True)
OFF = replace(EVERYTHING, shared_shoppers=False)
BusyShop = (42, 3)


def lived(
    options: WorldOptions, owner: SharedShoppers | None = None, asked: list | None = None
) -> tuple:
    """One shop. owner: what this one allows for. asked: gets what the owner counted, by season."""
    with pytest.MonkeyPatch.context() as patch:
        if owner is not None:
            patch.setattr(assembly_back_office, "shared_shoppers", lambda *_: owner)
        if asked is not None:
            usual = SharedShoppers.part

            def noted(self: SharedShoppers, *, now: float, then: float) -> float:
                asked.append((now, then))
                return usual(self, now=now, then=then)

            patch.setattr(SharedShoppers, "part", noted)
        scenario = world_store(*BusyShop, MONDAY, DAYS, options)
        (told,) = run_stores(run_id="shared", scenarios=[scenario])
    return scenario, *told


def bought(observed: object) -> list[tuple]:
    return [(row.day, row.variant_id, row.units) for row in observed.purchase_orders]


def test_it_is_off_and_needs_seasons() -> None:
    assert not WorldOptions().shared_shoppers
    with pytest.raises(ValueError, match="needs core_styles"):
        WorldOptions(shared_shoppers=True)


def test_an_owner_who_never_thinks_of_it_is_the_owner_of_before() -> None:
    _, before, _ = lived(OFF)
    _, after, _ = lived(ON, SharedShoppers(0.0))
    assert bought(before) == bought(after)
    assert [row.paid_cents for row in before.sales] == [row.paid_cents for row in after.sales]


def test_who_allows_for_all_of_it_buys_less_for_a_fuller_season() -> None:
    asked: list[tuple[float, float]] = []
    _, never, _ = lived(ON, SharedShoppers(0.0))
    _, all_of_it, _ = lived(ON, SharedShoppers(1.0), asked)
    fuller = sum(then > now for now, then in asked)
    assert asked
    assert fuller > len(asked) / 2, "this shop has no fuller season ahead, so it proves nothing"
    assert sum(units for *_, units in bought(all_of_it)) < sum(u for *_, u in bought(never))


def test_what_was_drawn_is_in_the_manifest_and_nowhere_else() -> None:
    scenario, observed, _ = lived(ON, SharedShoppers(0.625))
    assert scenario.source["resolved"]["shared_shoppers"] == {"allows_for": 0.625}
    assert "shared_shoppers" not in world_store(*BusyShop, MONDAY, 1, OFF).source["resolved"]
    assert "0.625" not in repr(observed)


def test_the_count_of_sizes_is_by_what_the_owner_can_see() -> None:
    """Counted again from the catalogue and the owner's own seasons, on the first evening."""
    asked: list[tuple[float, float]] = []
    scenario, observed, _ = lived(ON, SharedShoppers(1.0), asked)
    office = scenario.back_office
    seasons = office.style_seasons
    length = seasons.rule.season_days

    def wanted(row: object, day: date) -> bool:
        if row.style_id in seasons.called_core:
            return True
        return season_of(seasons.begins[row.style_id, row.color], length, day)[0] <= day

    units: dict[str, int] = defaultdict(int)
    for row in observed.opening_stock:
        units[row.variant_id] += row.recorded_units
    now = {
        sum(units[row.variant_id] > 0 and wanted(row, MONDAY) for row in office.rows) + shift
        for shift in range(-15, 16)  # what was sold, and came in, on the first day
    }
    first = asked[0][0]
    assert first in now
    most = sum(row.launch <= MONDAY + timedelta(days=400) for row in office.rows)
    assert all(0 < then <= most for _, then in asked)
