from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare
from jambo_ml.simulate.world.markdown import markdown_profile
from jambo_ml.simulate.world.product import product_rules
from jambo_ml.simulate.world.shopper import preferences


@pytest.mark.parametrize("products", [True, False])
def test_paired_profiles_only_change_price_response(products: bool) -> None:
    for seed in (42, 7, 11, 23):
        for i in range(64):
            store = business(seed, i)
            policy = preferences(seed, store)
            rules = product_rules(seed, store.store_id) if products else None
            assert markdown_profile(seed, store, store_product_rules=products) == (policy, rules)
            previous = False
            for share in (0, 0.15, 0.375, 0.5, 0.8, 1):
                pair = markdown_profile(
                    seed, store, store_product_rules=products, markdown_response_share=share
                )
                p, r = pair
                if share == (0.375 if products else 0.5):
                    assert pair == (policy, rules)
                assert replace(p, markdown_response=policy.markdown_response) == policy
                if rules is None:
                    assert r is None
                else:
                    assert r and replace(r, response=rules.response) == rules
                active = p.markdown_response > 0 and (r is None or r.response != "none")
                assert not previous or active
                if share in (0, 1):
                    assert active == bool(share)
                previous = active


@pytest.mark.parametrize("share", [-0.1, 1.01, float("nan"), float("inf"), True, "0.5"])
def test_invalid_share(share: object) -> None:
    with pytest.raises(ValueError, match="markdown_response_share"):
        markdown_profile(
            42, business(42, 0), store_product_rules=True, markdown_response_share=share
        )  # type: ignore[arg-type]


def test_price_replay_respects_disabled_and_threshold_responses() -> None:
    day = date(2026, 1, 5)
    shapes = set()
    for i in range(30):
        store = business(42, i)
        rows = [v for v in catalog(42, store, day) if v.launch <= day]
        if not rows:
            continue
        for share in (0, 1):
            policy, rules = markdown_profile(
                42, store, store_product_rules=True, markdown_response_share=share
            )
            assert rules is not None

            full, sale, below = [
                prepare(
                    42,
                    store,
                    day,
                    rows,
                    policy,
                    products=rules,
                    price_replay=True,
                    discounts={v.variant_id: bps for v in rows},
                )
                for bps in (0, 3000, rules.threshold_bps - 1)
            ]
            if not share:
                assert all(full.choose(str(j)) == sale.choose(str(j)) for j in range(10))
            else:
                shapes.add(rules.response)
                assert any(
                    a.conversion < b.conversion for a, b in zip(full.menus, sale.menus, strict=True)
                )
                if rules.response == "threshold":
                    assert all(full.choose(str(j)) == below.choose(str(j)) for j in range(10))
    assert shapes == {"threshold", "linear", "saturating"}


def test_combined_share_is_not_filtered_twice() -> None:
    counts = []
    for seed in (42, 7, 11, 23):
        count = 0
        for i in range(1000):
            policy, rules = markdown_profile(
                seed, business(seed, i), store_product_rules=True, markdown_response_share=0.5
            )
            assert rules is not None
            count += rules.multiplier(policy.markdown_response, 3000) > 1
        counts.append(count)
    assert counts == [474, 515, 502, 503]
