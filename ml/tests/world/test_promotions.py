from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare
from jambo_ml.simulate.world.promotions import Campaign, campaign, prices
from jambo_ml.simulate.world.shopper import Preferences

D = date(2026, 1, 1)
DAY = timedelta(days=1)
S = business(42, 0)
A = replace(catalog(42, S, D)[0], price_cents=1002, launch=D - DAY)
B = replace(A, color="other")
C = replace(A, style_id="other")
R = (A, B, C)
DEAL = Campaign(S.store_id, D, D, D + 3 * DAY, 2500, A.style_id, A.color)


def test_publication_expiry_and_future_products() -> None:
    late = replace(DEAL, published=D + DAY)
    future = replace(C, launch=D + DAY)
    assert prices(S.store_id, D, [A, B, future], [late]) == prices(
        S.store_id, D, [A, B]
    )
    assert prices(S.store_id, D + DAY, R, [late]).discounts == {A.variant_id: 2500}
    assert not prices(S.store_id, D + 3 * DAY, R, [late]).discounts
    assert not prices(S.store_id, D, R, [replace(DEAL, store_id="foreign")]).discounts


def test_better_price_wins_without_stacking() -> None:
    all_rows = replace(DEAL, bps=1500, style=None, color=None)
    style = replace(DEAL, bps=2000, color=None)
    deals = (all_rows, DEAL, style)
    cuts = {C.variant_id: 4000}
    p = prices(S.store_id, D, R, deals, accepted=cuts)
    assert p.discounts == {A.variant_id: 2500, B.variant_id: 2000, C.variant_id: 4000}
    assert p.cents == {A.variant_id: 752, B.variant_id: 802, C.variant_id: 601}
    assert p == prices(S.store_id, D, R, reversed(deals), accepted=cuts)
    assert prices(S.store_id, D + 3 * DAY, R, deals, accepted=cuts).discounts == cuts


def test_checkout_alternative() -> None:
    store = replace(
        S,
        size_weights=tuple(
            float(i == A.size_index) for i in range(len(S.size_weights))
        ),
    )
    p = prices(S.store_id, D, (A, B), [DEAL])
    menu = prepare(42, store, D, (A, B), Preferences(1, 2, 1, 0), discounts=p.discounts)
    intent = menu.choose("one")
    assert intent and len(intent.alternatives) == 1
    sold = intent.alternatives[0]
    assert p.cents[sold] != p.cents[intent.first]
    assert p.cents[sold] == (752 if sold == A.variant_id else 1002)


def test_randomized_campaign_independence() -> None:
    altered = [replace(v, opening_units=0) for v in reversed(R)] + [
        replace(B, style_id="future", launch=D + DAY)
    ]
    proposals = [campaign(i, S.store_id, D, R) for i in range(100)]
    assert proposals == [campaign(i, S.store_id, D, altered) for i in range(100)]
    assert None in proposals
    assert {p.bps for p in proposals if p} == {1500, 2500, 4000}
    assert {(p.style is None, p.color is None) for p in proposals if p} == {
        (True, True),
        (False, True),
        (False, False),
    }


def test_bad_offers() -> None:
    with pytest.raises(ValueError):
        replace(DEAL, stop=D)
    with pytest.raises(ValueError):
        replace(DEAL, style=None)
    for invalid in (True, -1, 10000):
        with pytest.raises(ValueError):
            replace(DEAL, bps=invalid)
    with pytest.raises(ValueError):
        prices(S.store_id, D, R, accepted={"other": 200})
    with pytest.raises(ValueError):
        prices(S.store_id, D, (A, A))


def test_paired_audit() -> None:
    from jambo_ml.simulate.world.promotion_audit import audit

    result = audit(stores=4, visits=50)
    assert result == audit(stores=4, visits=50)
    for case in result.values():
        assert case["probes"] == 200
        assert case["requests"] == case["other"] + case["target"]
        assert case["new"] == case["requests"] - result["0"]["requests"]
    assert result["0"]["switched_to_target"] == 0
