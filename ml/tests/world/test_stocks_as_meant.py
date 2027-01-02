"""One person decides about all of a shop's stock (docs/world/STOCKS-AS-MEANT.md)."""

from dataclasses import replace
from statistics import mean

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import sized_range
from jambo_ml.simulate.world.catalog_habits import catalog_habits
from jambo_ml.simulate.world.habits import owner_habits
from jambo_ml.simulate.world.stocks_as_meant import place_among_owners, spare_pct

SHOPS = range(600)


def test_the_places_go_from_the_leanest_to_the_fullest() -> None:
    assert place_among_owners(3.0) == 0
    assert place_among_owners(40.0) == pytest.approx(1)
    assert place_among_owners(120**0.5) == pytest.approx(0.5)
    assert (spare_pct(0), spare_pct(0.5), spare_pct(1)) == (0, 130, 260)


def test_what_nobody_draws_is_refused() -> None:
    for weeks in (2.9, 41.0, 0.0):
        with pytest.raises(ValueError):
            place_among_owners(weeks)
    for place in (-0.01, 1.01):
        with pytest.raises(ValueError):
            spare_pct(place)


def test_over_many_owners_there_is_as_much_spare_as_before() -> None:
    meant = [spare_pct(place_among_owners(catalog_habits(1, f"s{i}").cover_weeks)) for i in SHOPS]
    drawn = [owner_habits(1, f"s{i}").margin_pct for i in SHOPS]
    assert mean(meant) == pytest.approx(mean(drawn), rel=0.08)
    for share in (0.1, 0.25, 0.75, 0.9):
        at = int(share * len(SHOPS))
        assert sorted(meant)[at] == pytest.approx(sorted(drawn)[at], abs=20)


def test_over_many_shops_there_are_as_many_shoes_as_before() -> None:
    was, now = [], []
    for index in SHOPS:
        store = business(1, index)
        habits = catalog_habits(1, store.store_id)
        place = place_among_owners(habits.cover_weeks)
        # The same weeks for everybody, or the range would follow them already.
        habits = replace(habits, cover_weeks=40.0)
        was.append(sized_range(1, store, habits=habits, fits_sales=True).styles)
        now.append(sized_range(1, store, habits=habits, fits_sales=True, place=place).styles)
    assert mean(now) == pytest.approx(mean(was), rel=0.08)


def test_who_means_to_hold_more_has_more_shoes_and_never_leaves_their_kind() -> None:
    wider = 0
    for index in range(60):
        store = business(1, index)
        lean, full = (sized_range(1, store, fits_sales=True, place=p) for p in (0.0, 1.0))
        drawn = sized_range(1, store, fits_sales=True)
        assert lean.shop == full.shop == drawn.shop
        assert lean.styles <= drawn.styles <= full.styles
        wider += lean.styles < full.styles
    assert wider >= 30
