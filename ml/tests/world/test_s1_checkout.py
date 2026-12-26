"""Run with Shaurya's S1 package present. The standalone world branch lacks core."""

from dataclasses import replace
from datetime import date, timedelta
from importlib.util import find_spec

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare
from jambo_ml.simulate.world.promotions import Campaign, prices
from jambo_ml.simulate.world.shopper import Preferences

pytestmark = pytest.mark.skipif(
    find_spec("jambo_ml.simulate.core") is None, reason="requires S1 core"
)


@pytest.mark.parametrize("index", [0, 1, 2, 3])
def test_s1_checkout_replay(index: int) -> None:
    from jambo_ml.simulate.core.clock import business_days
    from jambo_ml.simulate.core.interfaces import Request, StoreScenario
    from jambo_ml.simulate.core.run import run_batch

    day = date(2026, 3, 8)
    profile = business(42, index)
    item = catalog(42, profile, day)[0]
    # Force one size with two colours and a different published price on each.
    store = replace(
        profile,
        size_weights=tuple(float(i == item.size_index) for i in range(len(profile.size_weights))),
    )
    rows = (item, replace(item, color="alternate"))
    campaign = Campaign(
        store.store_id, day, day, day + timedelta(days=1), 2500, item.style_id, item.color
    )
    published = prices(store.store_id, day, rows, [campaign])
    policy = Preferences(1, 2, 1, 0)
    offers = prepare(42, store, day, rows, policy, discounts=published.discounts)
    intent = offers.choose("visit-0")
    assert intent is not None
    first = intent.first
    (substitute,) = intent.alternatives
    assert published.cents[first] != published.cents[substitute]
    at = business_days(store, day, 1)[0].opens_at
    request = Request("visit-0", at, first, intent.alternatives)
    for opening, expected in [
        ({first: 1, substitute: 1}, first),
        ({first: 0, substitute: 1}, substitute),
        ({first: 0, substitute: 0}, None),
    ]:
        stocked = tuple(replace(v, opening_units=opening[v.variant_id]) for v in rows)
        replay = prepare(42, store, day, stocked, policy, discounts=published.discounts)
        assert replay.choose("visit-0") == intent
        scenario = StoreScenario(store, day, 1, opening, published.cents, (request,))
        result = run_batch(
            run_id="synthetic-checkout", seed=42, scenarios=[scenario], code_revision="test"
        )
        (outcome,) = result.hidden.outcomes
        assert outcome.first_choice == first and outcome.fulfilled_variant == expected
        assert outcome.walked_away == (expected is None)
        assert outcome.substituted == (expected == substitute)
        if expected is None:
            assert not result.observed.sales
        else:
            (sale,) = result.observed.sales
            assert sale.event_id == outcome.sale_event_id
            assert sale.variant_id == expected and sale.paid_cents == published.cents[expected]
            assert sale.currency == store.currency and sale.day == day
        balances = {b.variant_id: b.physical_units for b in result.hidden.balances}
        assert balances == {key: units - int(key == expected) for key, units in opening.items()}
