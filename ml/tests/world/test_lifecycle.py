from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.lifecycle import Lifecycle, Market, market, weight

D = date(2026, 1, 1)


def test_shapes() -> None:
    profile = Lifecycle("basic", 1, 15, 1)
    for p in (
        profile,
        replace(profile, shape="fad"),
        replace(profile, shape="slow_start"),
        replace(profile, shape="seasonal"),
    ):
        assert p.weight(D, D - timedelta(days=1)) == 0
        start = p.weight(D, D)
        later = p.weight(D, D + timedelta(days=180))
        if p.shape == "basic":
            assert start == later
        elif p.shape == "slow_start":
            assert start < later
        else:
            assert start > later > 0
    with pytest.raises(ValueError):
        replace(profile, scale_days=0)


def test_market_and_appeal() -> None:
    s = business(42, 0)
    v = catalog(42, s, D)[0]
    state = market(42, s.timezone, D)
    assert weight(42, v, D, state) == weight(
        42, replace(v, size="other", opening_units=245), D, state
    )
    assert market(42, s.timezone, D) == state
    downturn = Market(1, 0, 1)
    assert weight(42, replace(v, price_cents=v.price_cents * 2), D, downturn) == pytest.approx(
        weight(42, v, D, downturn) / 2
    )


def test_cached_trends_match_seeded_reference() -> None:
    from random import Random

    from jambo_ml.simulate.world.lifecycle import lifecycle

    store = business(42, 0)
    rows = catalog(42, store, D, styles=10)
    day = D + timedelta(days=90)
    for seed in (4, 42, 7, 4):
        state = Market(0.6, seed % 8, 12)
        for v in reversed(rows):
            group = Random(f"group-local-v2/{seed}/{v.store_id}/{v.style_id}").randrange(8)
            base = lifecycle(seed, v.store_id, v.style_id, v.color).weight(v.launch, day)
            expected = (
                base * (12 if group == state.trend_group else 1) * (v.price_cents / 10000) ** (-0.6)
            )
            assert weight(seed, v, day, state) == expected


def test_regional_shock_hits_local_groups_instead_of_matching_style_numbers() -> None:
    from jambo_ml.simulate.world.lifecycle import _trend_group

    matches = sum(
        _trend_group(42, f"store-{i}", f"style-{j}")
        == _trend_group(42, f"store-{i + 1}", f"style-{j}")
        for i in range(0, 128, 2)
        for j in range(24)
    )
    assert 0.08 < matches / (64 * 24) < 0.18
    v = catalog(42, business(42, 0), D)[0]
    group = _trend_group(42, v.store_id, v.style_id)
    for row in (v, replace(v, color="other"), replace(v, size="other")):
        assert weight(42, row, D, Market(0, group, 5)) == pytest.approx(
            5 * weight(42, row, D, Market(0, group, 1))
        )
