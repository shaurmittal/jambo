from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare
from jambo_ml.simulate.world.shopper import Preferences

S = business(42, 0)
D = date(2026, 1, 1)
ROWS = catalog(42, S, D)
P = Preferences(0.4, 2, 1, 1)


def test_availability_order_and_future() -> None:
    base = prepare(42, S, D, ROWS, P)
    others = tuple(replace(v, opening_units=0) for v in reversed(ROWS) if v.launch <= D)
    assert prepare(42, S, D, others, P) == base
    assert (
        prepare(
            42,
            S,
            D,
            ROWS,
            replace(P, markdown_response=0),
            discounts={ROWS[0].variant_id: 2500},
        ).menus
        == base.menus
    )
    assert (
        prepare(
            42,
            S,
            D,
            ROWS,
            P,
            discounts={v.variant_id: 4000 for v in ROWS if v.launch > D},
        )
        == base
    )


def test_offer_math_and_returns() -> None:
    v = ROWS[0]
    s = replace(
        S,
        size_weights=tuple(float(i == v.size_index) for i in range(len(S.size_weights))),
    )
    one = prepare(42, s, D, [v], P, discounts={v.variant_id: 2500})
    assert one.menus[v.size_index].conversion == pytest.approx(0.6)
    two = prepare(42, s, D, ROWS, replace(P, conversion=1))
    ids = {x.variant_id for x in ROWS if x.size_index == v.size_index and x.launch <= D}
    for i in range(100):
        intent = two.choose(str(i))
        assert intent and intent.return_after_days and intent.alternatives
        options = (intent.first, *intent.alternatives)
        assert set(options) <= ids and len(set(options)) == len(options)


def test_mixed_prices() -> None:
    v = ROWS[0]
    second = replace(v, color="green")
    rows = [v, second]
    plain = prepare(42, S, D, rows, P).menus[v.size_index]
    sale = prepare(42, S, D, rows, P, discounts={v.variant_id: 2500}).menus[v.size_index]
    assert sale.conversion > plain.conversion
    assert sale.cumulative[0] / sale.cumulative[-1] > plain.cumulative[0] / plain.cumulative[-1]
    assert prepare(42, S, D, [replace(v, launch=D + timedelta(days=1))], P).choose("x") is None


def test_reject_bad_input() -> None:
    v = ROWS[0]
    for bad in [[v, v], [replace(v, store_id="other")], [replace(v, size_index=-1)]]:
        with pytest.raises(ValueError):
            prepare(42, S, D, bad, P)
    for deal in [{"no": 500}, {v.variant_id: 10001}]:
        with pytest.raises(ValueError):
            prepare(42, S, D, [v], P, discounts=deal)


def test_trend_switch_preserves_market_pressure_and_explicit_state() -> None:
    from jambo_ml.simulate.world.lifecycle import Market, market

    for block in range(12):
        day = D + timedelta(days=14 * block)
        state = market(42, S.timezone, day, trends=False)
        expected = prepare(42, S, day, ROWS, P, state=state)
        assert prepare(42, S, day, ROWS, P, trends=False) == expected
        capped = market(42, S.timezone, day)
        assert prepare(42, S, day, ROWS, P, trends=True) == prepare(
            42, S, day, ROWS, P, state=capped
        )
        old = market(42, S.timezone, day, legacy_spikes=True)
        assert prepare(42, S, day, ROWS, P) == prepare(42, S, day, ROWS, P, state=old)
    override = Market(0.6, 1, 5)
    actual = prepare(42, S, D, ROWS, P, state=override, trends=False)
    assert actual == prepare(42, S, D, ROWS, P, state=replace(override, trend_factor=1.0))
    with pytest.raises(ValueError):
        prepare(42, S, D, ROWS, P, trends=0)
