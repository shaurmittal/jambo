"""Call the pinned Python policy directly. Only the invoice ledger is stubbed."""

from collections import Counter
from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import Mock

from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.world.careful_refills import CarefulRefills, most_to_order
from jambo_ml.simulate.world.late_orders import LatePatience, cancel_late
from jambo_ml.simulate.world.merchant import Snapshot, Terms, decide
from jambo_ml.simulate.world.supply import Fulfillment, Order

D = date(2026, 1, 5)
DAY = timedelta(days=1)


def test_burst_crosses_the_week_boundary() -> None:
    variant = SimpleNamespace(launch=D, style_id="a", color="tan", variant_id="v")
    policy = CarefulRefills(14, 1.0, 1.5)
    office = SimpleNamespace(
        _careful=policy, _proof=policy, first_day=D, _known=lambda day: [variant], _dropped={}
    )
    visible = Mock()
    sales = [D + 6 * DAY, D + 7 * DAY]
    visible.units_sold.side_effect = lambda name, first, last: sum(
        first <= d <= last for d in sales
    )
    assert not WorldBackOffice._what_sells_fast(office, D + 12 * DAY, visible)
    assert WorldBackOffice._what_sells_fast(office, D + 13 * DAY, visible) == {("a", "tan")}
    sales[1] = D + 5 * DAY
    assert not WorldBackOffice._what_sells_fast(office, D + 13 * DAY, visible)


def test_packs_and_empty_shelf() -> None:
    view = Snapshot("v", D, 0, 0, 1, 0, 1000000)
    for size in (1, 6, 12):
        policy = Terms(100, size, size)
        for cap in (0, 1):
            decision = decide(42, view, policy, review_days=1, skip_probability=0.0, at_most=cap)
            assert decision.order_units == size * cap
    assert most_to_order(sold=0, refilled=0, there_or_coming=0) == 1
    assert most_to_order(sold=0, refilled=0, there_or_coming=1) == 0


def test_receipt_counter_and_launch_retries() -> None:
    for launches in (True, False):
        for qty in (1, 6, 12):
            for received in range(qty + 1):
                for first in range(received + 1):
                    office = SimpleNamespace(
                        _patience=None,
                        first_day=D,
                        _first_buy={},
                        _refilled=Counter(),
                        _coming={},
                        _row={
                            "v": SimpleNamespace(launch=D + DAY if launches else D, supplier_id="s")
                        },
                        supplier_bills=False,
                        book=Mock(),
                        _received=Counter(),
                        _orders_seen=Counter(),
                        _days_waited=Counter(),
                        _goods_unbilled=0,
                    )
                    office.book.settle.return_value = None

                    def place(
                        key: str,
                        early: int,
                        total: int,
                        qty: int = qty,
                        office: SimpleNamespace = office,
                    ) -> None:
                        order = Order(key, "v", D, qty, Terms(100))
                        plan = []
                        if early and early < qty:
                            plan.append(Fulfillment(key + "/partial", D + DAY, early, 0))
                        plan.append(
                            Fulfillment(
                                key + "/final",
                                D + 2 * DAY,
                                total - (early if plan else 0),
                                qty - total,
                            )
                        )
                        WorldBackOffice._expect(office, order, plan)
                        for event in plan:
                            WorldBackOffice._settle(office, order, event, event.due)

                    place("first", first, received)
                    expected = 0 if launches else received
                    assert office._refilled["v"] == expected
                    place("next", 0, qty)
                    if not launches or received > 0:
                        expected += qty
                    assert office._refilled["v"] == expected
                    place("cancel", 0, 0)
                    assert office._refilled["v"] == expected


def test_late_owner_cancels_only_unreceived_remainder() -> None:
    for qty in (1, 6, 12):
        for first in range(qty + 1):
            order = Order("o", "v", D, qty, Terms(100))
            plan = (
                [Fulfillment("o/partial", order.promised + 9 * DAY, first, 0)]
                if 0 < first < qty
                else []
            )
            plan.append(
                Fulfillment(
                    "o/final",
                    order.promised + (9 if first == qty else 11) * DAY,
                    qty - first if plan else qty,
                    0,
                )
            )
            for wait in range(8, 13):
                actual = cancel_late(LatePatience(wait), order, plan)
                expected = 0 if wait < 9 else first if wait < 11 else qty
                assert sum(e.received for e in actual) == expected
                assert sum(e.cancelled for e in actual) == qty - expected
