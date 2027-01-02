"""The runtime lets one person decide about the stock (STOCKS-AS-MEANT.md)."""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.world.catalog_habits import catalog_habits
from jambo_ml.simulate.world.stocks_as_meant import place_among_owners, spare_pct

SEED, FIRST = 42, date(2026, 1, 5)
OFF, ON = replace(REBUILT, stocks_as_meant=False), replace(REBUILT, stocks_as_meant=True)


@pytest.fixture(scope="module")
def pairs() -> list[tuple]:
    made = [
        tuple(world_store(SEED, i, FIRST, 7, options) for options in (OFF, ON)) for i in range(10)
    ]
    return [(was, now) for was, now in made if was.store == now.store]


def place(scenario: object) -> float:
    drawn = catalog_habits(SEED, scenario.store.store_id, many_suppliers=ON.many_suppliers)
    return place_among_owners(drawn.cover_weeks)


def test_it_is_off_and_needs_a_shop_that_fits_its_sales() -> None:
    assert not WorldOptions().stocks_as_meant
    with pytest.raises(ValueError, match="stocks_as_meant is about"):
        WorldOptions(stocks_as_meant=True)


def test_the_spare_is_the_owners_own_and_every_other_habit_stays(pairs: list[tuple]) -> None:
    assert len(pairs) >= 7
    for was, now in pairs:
        before, after = was.back_office.policy.habits, now.back_office.policy.habits
        assert after.margin_pct == spare_pct(place(now))
        assert replace(after, margin_pct=before.margin_pct) == before
        assert now.source["resolved"]["stocks_as_meant"] == {"place": place(now)}


def test_who_means_to_hold_more_than_most_has_no_fewer_shoes(pairs: list[tuple]) -> None:
    """Against the same shop with a place that was drawn, over the leaner and the fuller half."""
    moved = []
    for was, now in pairs:
        shoes = [
            len({row.style_id for row in each.back_office.rows if row.launch <= FIRST})
            for each in (was, now)
        ]
        moved.append((place(now), shoes[1] / shoes[0]))
        # What the manifest says was wanted moves with it. A shop passes on a few shoes of those.
        wanted = [each.source["resolved"]["range"]["wanted"] for each in (was, now)]
        assert wanted[0] >= shoes[0] and wanted[1] >= shoes[1]
        assert wanted[1] / wanted[0] == pytest.approx(shoes[1] / shoes[0], rel=0.1)
    moved.sort()
    half = len(moved) // 2
    assert sum(times for _, times in moved[-half:]) > sum(times for _, times in moved[:half])


def test_the_money_in_the_shelves_stays_about_what_the_owner_means(pairs: list[tuple]) -> None:
    for was, now in pairs:
        cost = []
        for scenario in (was, now):
            of = {row.variant_id: row.cost_cents for row in scenario.back_office.rows}
            cost.append(sum(units * of[v] for v, units in scenario.opening_units.items()))
        assert cost[1] == pytest.approx(cost[0], rel=0.6)
