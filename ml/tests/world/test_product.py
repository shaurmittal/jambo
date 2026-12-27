from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import Offers, prepare
from jambo_ml.simulate.world.lifecycle import Market, lifecycle, product_lifecycle
from jambo_ml.simulate.world.product import ProductRules, product_rules
from jambo_ml.simulate.world.shopper import Preferences

DAY = date(2026, 1, 5)
STORE = business(42, 0)
ROWS = catalog(42, STORE, DAY, None)
BASE = ProductRules(True, None, "linear", 2000)
P = Preferences(0.3, 2, 1, 0.25)


def test_product_profiles_are_repeatable_and_varied() -> None:
    rules = [product_rules(17, f"store-{i}") for i in range(128)]
    assert rules == list(reversed([product_rules(17, f"store-{i}") for i in reversed(range(128))]))
    assert len({r.mix for r in rules}) == 5
    assert {r.response for r in rules} == {"none", "threshold", "linear", "saturating"}
    assert {r.threshold_bps for r in rules} == {1000, 2000, 3000}
    assert {r.trends for r in rules} == {False, True}
    with pytest.raises(ValueError):
        product_rules(42, " ")


def test_mix_only_changes_lifecycle_shape() -> None:
    for v in ROWS:
        key = 42, v.store_id, v.style_id, v.color
        old = lifecycle(*key)
        assert product_lifecycle(*key, None) == old
        assert product_lifecycle(*key, (0, 1, 0, 0)) == replace(old, shape="fad")
        assert product_lifecycle(*key, (0, 0, 0, 1)) == replace(old, shape="seasonal")


def test_either_switch_can_disable_trends_including_supplied_market() -> None:
    active = Market(0.6, 0, 5)
    off = replace(active, trend_factor=1)
    args = 42, STORE, DAY, ROWS, P
    flat = prepare(*args, state=off)
    assert prepare(*args, state=active, products=BASE) != flat
    assert prepare(*args, state=active, products=replace(BASE, trends=False)) == flat
    assert prepare(*args, state=active, products=BASE, trends=False) == flat
    assert prepare(*args, products=BASE) == prepare(*args, trends=True)


def test_response_at_threshold_and_saturation() -> None:
    threshold = replace(BASE, response="threshold")
    assert threshold.multiplier(2, 1999) == 1
    assert threshold.multiplier(2, 2000) == 1.4
    assert replace(BASE, response="saturating").multiplier(2, 2500) == 1.25
    for name in ("linear", "none", "saturating", "threshold"):
        rules = replace(BASE, response=name)
        curve = [rules.multiplier(4, d) for d in range(10001)]
        assert curve == sorted(curve) and curve[0] == 1 and curve[-1] <= 5
        assert rules.multiplier(0, 10000) == 1


def test_response_shapes_feed_both_conversion_and_choice() -> None:
    deals = {v.variant_id: 2500 for v in ROWS[::2]}
    args = 42, STORE, DAY, ROWS, P
    base = prepare(*args, trends=True, price_replay=True)
    linear = prepare(*args, trends=True, price_replay=True, discounts=deals)

    def trial(rules: ProductRules) -> Offers:
        return prepare(*args, products=rules, discounts=deals, price_replay=True)

    assert trial(BASE) == linear
    assert trial(replace(BASE, response="none")) == base
    assert trial(replace(BASE, response="threshold", threshold_bps=2501)) == base
    mid = trial(replace(BASE, response="saturating"))
    assert mid != linear and mid != base
    for a, b, c in zip(base.menus, mid.menus, linear.menus, strict=True):
        assert a.conversion <= b.conversion <= c.conversion
        for vid, x, y, z in zip(
            a.ids, a.replay_weights, b.replay_weights, c.replay_weights, strict=True
        ):
            if vid in deals:
                assert x < y < z
            else:
                assert x == y == z


@pytest.mark.parametrize(
    "bad",
    [
        {"trends": 1},
        {"mix": (0, 0, 0, 0)},
        {"mix": (1, -1, 1, 1)},
        {"mix": (1, 2)},
        {"mix": (1, True, 1, 1)},
        {"threshold_bps": 0},
        {"threshold_bps": True},
        {"threshold_bps": 10001},
        {"response": "unknown"},
    ],
)
def test_invalid_product_rules(bad: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        replace(BASE, **bad)
