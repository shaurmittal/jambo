from datetime import date

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog


def test_assortment() -> None:
    start = date(2026, 1, 1)
    for i in range(12):
        s = business(42, i)
        rows = catalog(42, s, start)
        assert rows == catalog(42, s, start, 30)[: len(rows)]
        assert len({v.variant_id for v in rows}) == len(rows)
        assert all(v.cost_cents < v.price_cents and v.opening_units >= 0 for v in rows)
        assert all(not v.opening_units for v in rows if v.launch > start)
        assert all(v.size_index < len(s.size_weights) for v in rows)


def test_missing_vs_empty() -> None:
    start = date(2026, 1, 1)
    s = business(42, 0)
    rows = catalog(42, s, start)
    assert any(v.opening_units == 0 and v.launch <= start for v in rows)
    assert any(v.launch > start for v in rows)
    assert len(rows) < len({(v.style_id, v.color) for v in rows}) * len(s.size_weights)
    with pytest.raises(ValueError):
        catalog(42, s, start, 0)


def test_opening_mix_is_informative_but_imperfect_across_stores() -> None:
    from statistics import correlation

    start = date(2026, 1, 5)
    demand = []
    opening = []
    for index in range(128):
        store = business(42, index)
        totals = [0] * len(store.size_weights)
        for row in catalog(42, store, start):
            totals[row.size_index] += row.opening_units
        demand.extend(store.size_weights)
        opening.extend(qty / sum(totals) for qty in totals)
    # A stress-test guard, not a target estimated from real buyers.
    assert 0.3 < correlation(demand, opening) < 0.9
