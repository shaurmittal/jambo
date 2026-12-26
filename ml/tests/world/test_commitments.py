from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.buying import Buyer, Line, plan
from jambo_ml.simulate.world.commitments import PurchaseLedger
from jambo_ml.simulate.world.finance import Posting
from jambo_ml.simulate.world.merchant import Snapshot, Terms
from jambo_ml.simulate.world.network import Disruption, deliveries
from jambo_ml.simulate.world.supply import Fulfillment, Order

D = date(2026, 1, 1)
O = Order("po1", "s/a", D, 12, Terms(500, 6, 12, 7))
PART = Fulfillment("po1/partial", O.promised, 4, 0)
END = Fulfillment("po1/final", O.promised + timedelta(days=1), 0, 8)


def book() -> PurchaseLedger:
    ledger = PurchaseLedger("s", "CAD", 10000)
    ledger.accept(O, "supplier", net_days=14)
    return ledger


def test_partial_cancel_and_pay() -> None:
    ledger = book()
    assert ledger.reserved_cents == 6000 and ledger.on_order("s/a") == 12
    invoice = ledger.settle("po1", PART, day=PART.due)
    assert invoice is not None and invoice.due == PART.due + timedelta(days=14)
    assert ledger.due_through(invoice.due - timedelta(days=1)) == 0
    assert ledger.due_through(invoice.due) == 2000
    assert ledger.reserved_cents == 4000 and ledger.on_order("s/a") == 8
    assert ledger.settle("po1", END, day=END.due) is None
    assert (
        ledger.cash_cents == 10000
        and ledger.reserved_cents == ledger.on_order("s/a") == 0
    )
    ledger.post(
        Posting("paid", "s", "CAD", invoice.due, "payment", invoice.reference, 2000)
    )
    assert ledger.cash_cents == 8000 and ledger.due_through(date.max) == 0
    with pytest.raises(ValueError):
        ledger.accept(replace(O, placed=invoice.due), "supplier", net_days=0)


def test_rejections_keep_balances() -> None:
    ledger = book()
    for event in (
        END,
        replace(PART, received=-1),
        replace(PART, received=13),
        replace(PART, event_id="po2/partial"),
    ):
        with pytest.raises(ValueError):
            ledger.settle("po1", event, day=event.due)
    with pytest.raises(ValueError):
        ledger.settle("po1", PART, day=D)
    with pytest.raises(ValueError):
        ledger.accept(
            replace(O, variant_id="other/a", order_id="po2"), "supplier", net_days=0
        )
    assert ledger.reserved_cents == 6000 and ledger.on_order("s/a") == 12
    ledger.settle("po1", PART, day=PART.due)
    with pytest.raises(ValueError):
        ledger.settle("po1", PART, day=PART.due)
    assert ledger.reserved_cents == 4000 and ledger.due_through(date.max) == 2000


def test_invoice_conflict_is_atomic() -> None:
    ledger = book()
    ledger.post(Posting("receipt/po1/partial", "s", "CAD", D, "sale", "sale", 100))
    with pytest.raises(ValueError):
        ledger.settle("po1", PART, day=PART.due)
    assert ledger.reserved_cents == 6000 and ledger.on_order("s/a") == 12
    assert ledger.due_through(date.max) == 0


def test_cancel_frees_budget() -> None:
    ledger = book()
    item = Line(Snapshot("s/b", D, 0, 0, 28, 0, 10000), O.terms)

    def budget(day: date) -> int:
        line = replace(item, visible=replace(item.visible, as_of=day))
        result = plan(
            42,
            "s",
            day,
            [line],
            Buyer(1, 0, 1, 0),
            cash_cents=ledger.cash_cents,
            due_cents=ledger.due_through(date.max),
            reserved_cents=ledger.reserved_cents,
        )
        return len(result.orders)

    assert budget(D) == 0
    (event,) = deliveries(42, "supplier", O, override=Disruption(5, True))
    ledger.settle(O.order_id, event, day=event.due)
    assert budget(event.due) == 1


def test_many_open_orders_conserve_funds() -> None:
    ledger = PurchaseLedger("s", "CAD", 5000000)
    events = []
    for i in range(500):
        order = replace(O, order_id=f"po-{i}")
        supplier = f"supplier-{i % 4}"
        ledger.accept(order, supplier, net_days=i % 30)
        events.extend(
            (event, order.order_id) for event in deliveries(42, supplier, order)
        )
    received = cancelled = 0
    for event, key in sorted(events, key=lambda x: x[0].due):
        ledger.settle(key, event, day=event.due)
        received += event.received
        cancelled += event.cancelled
        assert ledger.on_order("s/a") == 6000 - received - cancelled
        assert ledger.reserved_cents == ledger.on_order("s/a") * 500
        assert ledger.due_through(date.max) == received * 500
    assert ledger.reserved_cents == 0 and ledger.cash_cents == 5000000
