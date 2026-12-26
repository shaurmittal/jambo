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
