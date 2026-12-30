"""A range drawn for each store. Every number is a stress-test assumption."""

from dataclasses import replace
from datetime import date
from hashlib import sha256
from math import sqrt
from random import Random

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import (
    MOST_STYLES,
    catalog,
    drawn_range,
    usual_range,
)
from jambo_ml.simulate.world.shopper import preferences

START = date(2026, 1, 5)


def digest(made: object) -> str:
    """A code for the values. Rows made before a variant could be announced did not say None."""
    return sha256(repr(made).replace(", announced=None)", ")").encode()).hexdigest()


def styles_of(rows: tuple) -> int:
    return len({row.style_id for row in rows})


def test_a_store_keeps_its_range_and_its_equals_in_traffic_have_others() -> None:
    draws = [drawn_range(42, business(42, i)) for i in range(20)]
    assert draws == [drawn_range(42, business(42, i)) for i in range(20)]
    base = business(42, 0)
    alike = [drawn_range(42, replace(base, store_id=f"store-{i}")) for i in range(20)]
    assert len({draw.factor for draw in alike}) == 20
    assert drawn_range(7, base).factor != drawn_range(42, base).factor
    # Now with exactly the same requests, which the store's own conversion would change.
    even = []
    for i in range(20):
        store = replace(base, store_id=f"store-{i}")
        visits = round(100 / preferences(42, store).conversion)
        even.append(drawn_range(42, replace(store, weekly_visits=visits)))
    assert all(draw.weekly_requests == pytest.approx(100, rel=0.02) for draw in even)
    assert len({draw.styles for draw in even}) > 5


@pytest.mark.parametrize("visits", [40, 267, 1000, 2400])
def test_the_range_follows_the_documented_rule(visits: int) -> None:
    store = replace(business(42, 0), weekly_visits=visits)
    weekly = visits * preferences(42, store).conversion
    factor = Random("range-v1/42/store-0").lognormvariate(0, 0.4)
    draw = drawn_range(42, store)
    assert draw.weekly_requests == weekly
    assert draw.factor == factor
    assert draw.wanted == round(1.2 * sqrt(weekly) * factor)


def test_the_limits_hold_and_moved_says_when_they_bite() -> None:
    base = business(42, 0)
    moved = set()
    for i in range(100):
        for visits in (1, 20, 300, 2400, 40_000):
            draw = drawn_range(42, replace(base, store_id=f"store-{i}", weekly_visits=visits))
            assert draw.styles == min(120, max(2, draw.wanted))
            assert draw.moved is not (2 <= draw.wanted <= 120)
            moved.add((draw.wanted < 2, draw.wanted > 120, draw.moved))
    assert moved == {(True, False, True), (False, True, True), (False, False, False)}


def test_the_usual_range_says_when_its_own_limits_bite() -> None:
    base = business(42, 0)
    conversion = preferences(42, base).conversion
    for weekly, wanted, styles in [(25, 3, 6), (100, 12, 12), (200, 24, 24), (350, 42, 24)]:
        store = replace(base, weekly_visits=round(weekly / conversion))
        draw = usual_range(42, store)
        assert draw.weekly_requests == store.weekly_visits * conversion
        assert (draw.factor, draw.wanted, draw.styles) == (1, wanted, styles)
        assert draw.moved is (wanted != styles)


def test_the_catalog_carries_the_drawn_range_and_is_otherwise_made_as_usual() -> None:
    for i in range(12):
        store = business(42, i)
        rows = catalog(42, store, START, None, own_range=True)
        drawn = drawn_range(42, store).styles
        assert styles_of(rows) == drawn
        # The same products as in any other range of the store, with an opening of their own.
        longest = catalog(42, store, START, MOST_STYLES)
        for new, old in zip(rows, longest[: len(rows)], strict=True):
            assert replace(new, opening_units=old.opening_units) == old
        assert rows == catalog(42, store, START, None, own_range=True, informed_opening=True)
        assert rows != catalog(42, store, START, None, own_range=True, informed_opening=False)


def test_a_wider_or_narrower_range_still_opens_with_weeks_of_stock() -> None:
    from statistics import median

    cover = []
    for index in range(128):
        store = business(42, index)
        rows = catalog(42, store, START, None, own_range=True)
        weekly = drawn_range(42, store).weekly_requests
        cover.append(sum(row.opening_units for row in rows) / weekly)
    assert 6 < median(cover) < 10


def test_without_it_every_catalog_is_the_one_it_was() -> None:
    stores = [business(42, i) for i in range(12)]
    adaptive = [catalog(42, store, START, None) for store in stores]
    fixed = [catalog(42, store, START) for store in stores]
    assert adaptive == [catalog(42, store, START, None, own_range=False) for store in stores]
    assert fixed == [catalog(42, store, START, own_range=False) for store in stores]
    # Written down before there was a range of a store's own.
    assert digest(adaptive) == "215526c34996510f0bba363468065da6706b75c686743902916fb28a158519ac"
    assert digest(fixed) == "434788e2b7638782f0434bc6c8d371726a5af1edd57eba22e14f056c451dca90"


@pytest.mark.parametrize("styles", [1, 24])
def test_a_range_of_its_own_cannot_go_with_a_given_number(styles: int) -> None:
    with pytest.raises(ValueError, match="own_range"):
        catalog(42, business(42, 0), START, styles, own_range=True)


@pytest.mark.parametrize("own_range", [1, 0, None, "yes"])
def test_only_a_yes_or_a_no_asks_for_a_range(own_range: object) -> None:
    with pytest.raises(ValueError, match="own_range must be a boolean"):
        catalog(42, business(42, 0), START, None, own_range=own_range)


def test_a_lower_floor_lifts_only_the_stores_under_it() -> None:
    lifted = 0
    for seed in (7, 42):
        for index in range(128):
            drawn = business(seed, index, traffic_floor=False)
            store = business(seed, index, floor_requests=(4, 6))
            conversion = preferences(seed, drawn).conversion
            minimum = Random(f"traffic-floor-v2/{seed}/store-{index}").uniform(4, 6)
            assert replace(store, weekly_visits=drawn.weekly_visits) == drawn
            if drawn.weekly_visits * conversion < minimum:
                lifted += 1
                assert minimum <= store.weekly_visits * conversion < minimum + conversion
            else:
                assert store == drawn
    assert 0 < lifted < 26


def test_the_usual_floor_is_the_one_it_was() -> None:
    stores = [business(seed, i) for seed in (42, 7) for i in range(12)] + [business(42, 14)]
    named = [business(seed, i, floor_requests=(30, 40)) for seed in (42, 7) for i in range(12)]
    assert stores[:-1] == named
    # Written down before the floor could be chosen.
    assert digest(stores) == "356de2dae8625bc8286868a40b35e120908a58a8ca83fb3438e59e06c47e2345"


def test_a_lower_floor_means_nothing_without_the_floor() -> None:
    sparse = business(42, 14, traffic_floor=False)
    assert business(42, 14, traffic_floor=False, floor_requests=(4, 6)) == sparse
    assert sparse.weekly_visits == 59


@pytest.mark.parametrize(
    "floor",
    [(0, 6), (-1, 6), (6, 4), (4,), (4, 5, 6), 4, None, ("4", "6"), (True, 6)]
    + [(float("nan"), 6), (4, float("inf"))],
)
@pytest.mark.parametrize("on", [True, False])
def test_an_impossible_floor_is_refused(floor: object, on: bool) -> None:
    with pytest.raises(ValueError, match="floor_requests"):
        business(42, 0, traffic_floor=on, floor_requests=floor)
