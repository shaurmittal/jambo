from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.network import Disruption, deliveries, disruption
from jambo_ml.simulate.world.supply import Order, supply

ORDER = Order("po1", "store-1/v", date(2026, 1, 1), 12, Terms(500))


def test_correlated_hold() -> None:
    for order in (ORDER, replace(ORDER, order_id="po2", variant_id="store-2/y")):
        baseline = supply(4, order)
        assert deliveries(4, "x", order, override=Disruption()) == baseline
        delayed = deliveries(4, "x", order, override=Disruption(12))
        assert delayed == tuple(replace(e, due=e.due + timedelta(days=12)) for e in baseline)


def test_shutdown() -> None:
    (only,) = deliveries(4, "x", ORDER, override=Disruption(7, True))
    assert (
        only.received == 0
        and only.cancelled == 12
        and only.due == ORDER.promised + timedelta(days=7)
    )
    with pytest.raises(ValueError):
        deliveries(4, "", ORDER)


def test_network_stress() -> None:
    seen = set()
    for i in range(500):
        placed = ORDER.placed + timedelta(days=14 * i)
        order = replace(ORDER, placed=placed, order_id=str(i))
        supplier = f"supplier-{i % 4}"
        shock = disruption(42, supplier, order.promised)
        events = deliveries(42, supplier, order)
        assert events == deliveries(42, supplier, order, override=shock)
        assert sum(e.received + e.cancelled for e in events) == order.units
        seen.add((shock.hold_days > 0, shock.shutdown))
    assert seen == {(False, False), (True, False), (True, True)}
