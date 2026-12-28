from dataclasses import replace
from datetime import date
from math import sqrt

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import (
    RANGE_BASE,
    _limit_opening,
    catalog,
    drawn_range,
    usual_range,
)
from jambo_ml.simulate.world.catalog_habits import USUAL, catalog_habits

START = date(2026, 1, 5)


def test_guess_affects_width_once_and_preserves_the_true_manifest_rate() -> None:
    for index in range(32):
        store = business(7, index)
        for draw in (drawn_range, usual_range):
            before = draw(7, store)
            assert draw(7, store, habits=USUAL) == before
            for guess in (0.5, 2.0):
                habits = replace(USUAL, traffic_guess=guess)
                after = draw(7, store, habits=habits)
                assert after.weekly_requests == before.weekly_requests
                assert after.factor == before.factor
                expected = before.weekly_requests * guess
                assert after.wanted == (
                    round(RANGE_BASE * sqrt(expected) * before.factor)
                    if draw is drawn_range
                    else round(24 * expected / 200)
                )
                rows = catalog(7, store, START, None, own_range=draw is drawn_range, habits=habits)
                assert len({r.style_id for r in rows}) == after.styles


def test_realized_cap_is_private_repeatable_and_independent_of_row_order() -> None:
    store = business(42, 0)
    rows = list(catalog(42, store, START, 3))
    large = [replace(row, opening_units=10000 if i % 3 else 0) for i, row in enumerate(rows)]
    budgets = set()
    for seed in range(12):
        clipped = _limit_opening(seed, store, 10, large)
        assert clipped == _limit_opening(seed, store, 10, large[::-1])[::-1]
        total = sum(r.opening_units for r in clipped)
        assert 400 <= total <= 520
        budgets.add(total)
        for x, y in zip(large, clipped, strict=True):
            assert 0 <= y.opening_units <= x.opening_units
            assert replace(y, opening_units=x.opening_units) == x
        assert _limit_opening(seed, store, 10, clipped) == clipped
    assert len(budgets) > 1


def test_depth_limit_preserves_explicit_style_count_and_future_launches() -> None:
    for i in range(20):
        store = business(11, i)
        habits = replace(catalog_habits(11, store.store_id), cover_weeks=100, traffic_guess=2)
        weekly = usual_range(11, store).weekly_requests
        for informed in (False, True):
            rows = catalog(11, store, START, 24, habits=habits, informed_opening=informed)
            assert len({r.style_id for r in rows}) == 24
            assert sum(r.opening_units for r in rows) <= 52 * weekly
            assert all(not r.opening_units for r in rows if r.launch > START)
