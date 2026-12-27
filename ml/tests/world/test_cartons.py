from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.cartons import (
    CartonOffer,
    carton_deliveries,
    carton_offer,
    compare_tiers,
)
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.commitments import PurchaseLedger
from jambo_ml.simulate.world.finance import Posting
from jambo_ml.simulate.world.network import Disruption
from jambo_ml.simulate.world.supply import supply

DAY = date(2026, 1, 5)
OFFER = CartonOffer(
    "s", "maker", (("s/a", 1), ("s/b", 2), ("s/c", 1)), 1005, 7, 30, 2, ((4, 500), (8, 1000))
)


def test_cover_and_tier_boundaries() -> None:
    assert OFFER.cover({}) is None
    assert OFFER.cover({"s/a": 0}) is None
    assert OFFER.cover({"s/b": 1}) == OFFER.quote(2)
    assert OFFER.cover({"s/b": 7, "s/c": 2}) == OFFER.quote(4)
    assert OFFER.quote(4).quantities == {"s/a": 4, "s/b": 8, "s/c": 4}
    assert OFFER.quote(3).total_cents == 12 * 1005
    assert OFFER.quote(4).total_cents == 16 * 955
    assert OFFER.quote(7).discount_bps == 500
    assert OFFER.quote(8).unit_cents == 905
    for n in (True, 0, 1, 2.5):
        with pytest.raises(ValueError):
            OFFER.quote(n)
    for needs in ({"s/a": -1}, {"s/z": 1}, {"s/a": True}):
        with pytest.raises(ValueError):
            OFFER.cover(needs)


def test_no_partial_reservation_on_late_conflict_or_short_budget() -> None:
    q = OFFER.quote(4)
    book = PurchaseLedger("s", "CAD", q.total_cents)
    with pytest.raises(ValueError):
        book.accept_cartons(q, DAY, free_cents=q.total_cents - 1)
    assert book.reserved_cents == 0
    last = q.orders(DAY)[-1]
    book.accept(last, "maker", net_days=30)
    with pytest.raises(ValueError):
        book.accept_cartons(q, DAY, free_cents=q.total_cents)
    assert book.reserved_cents == last.units * last.terms.unit_cents
    assert book.on_order("s/a") == book.on_order("s/b") == 0
    assert book.on_order("s/c") == 4


@pytest.mark.parametrize("cancel", [0, 1])
def test_partial_receipts_invoice_credits_and_cash(cancel: int) -> None:
    q = OFFER.quote(8)
    book = PurchaseLedger("s", "CAD", q.total_cents)
    lines = book.accept_cartons(q, DAY, free_cents=q.total_cents)
    assert book.reserved_cents == q.total_cents
    assert {k: book.on_order(k) for k in q.quantities} == q.quantities
    with pytest.raises(ValueError):
        book.accept_cartons(q, DAY, free_cents=q.total_cents)
    events = sorted(
        (e.due, line.order_id, e)
        for line in lines
        for e in supply(
            42, line, delay_probability=0, split_probability=1, cancel_probability=cancel
        )
    )
    invoices = []
    released = 0
    for day, oid, event in events:
        invoice = book.settle(oid, event, day=day)
        released += (event.received + event.cancelled) * q.unit_cents
        assert book.reserved_cents == q.total_cents - released
        if invoice:
            assert invoice.cents == event.received * q.unit_cents
            assert invoice.due == day + timedelta(days=30)
            invoices.append(invoice)
    assert not book.reserved_cents and not any(book.on_order(k) for k in q.quantities)
    total = sum(i.cents for i in invoices)
    assert 0 < total <= q.total_cents
    assert (total < q.total_cents) == bool(cancel)
    assert book.due_through(date.max) == total
    for i, bill in enumerate(invoices):
        assert bill.due
        book.post(Posting(f"c{i}", "s", "CAD", bill.due, "credit", bill.reference, 1))
        book.post(Posting(f"p{i}", "s", "CAD", bill.due, "payment", bill.reference, bill.cents - 1))
    assert book.due_through(date.max) == 0
    assert book.cash_cents == q.total_cents - total + len(invoices)


def test_offer_ignores_availability_and_input_order() -> None:
    rows = catalog(42, business(42, 0), DAY)
    run = [v for v in rows if (v.style_id, v.color) == (rows[0].style_id, rows[0].color)]
    assert carton_offer(42, run) == carton_offer(
        42, [replace(v, opening_units=0) for v in reversed(run)]
    )
    for invalid in ([], rows, run + run, run + [replace(run[0], supplier_id="other")]):
        with pytest.raises(ValueError):
            carton_offer(42, invalid)


@pytest.mark.parametrize(
    "bad",
    [
        {"contents": ()},
        {"contents": (("other/a", 1),)},
        {"contents": (("s/a", 0),)},
        {"contents": (("s/a", 2), ("s/a", 1))},
        {"net_days": -1},
        {"unit_cents": True},
        {"tiers": ((1, 500),)},
        {"tiers": ((4, 500), (5, 250))},
        {"tiers": ((4, 10000),)},
        {"tiers": ((4, 100), (4, 200))},
        {"minimum_cartons": 0},
    ],
)
def test_invalid_contracts(bad: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        replace(OFFER, **bad)


def test_deal_exposes_trapped_stock_and_extra_cash() -> None:
    choices = compare_tiers(OFFER, {"s/b": 5}, free_cents=12060)
    assert [x.quote.cartons for x in choices] == [3, 4, 8]
    base, first, last = choices
    assert base.affordable and not first.affordable and not last.affordable
    assert base.excess == (("s/a", 3), ("s/b", 1), ("s/c", 3))
    assert base.excess_cents == 7 * 1005
    assert first.excess_cents == 11 * 955
    assert first.extra_cents == 3220
    assert last.extra_cents == 32 * 905 - 12060
    assert compare_tiers(OFFER, {}, free_cents=100000) == ()
    with pytest.raises(ValueError):
        compare_tiers(OFFER, {}, free_cents=-1)


def test_deeper_discount_can_lower_the_whole_bill() -> None:
    offer = replace(OFFER, tiers=((4, 5000),))
    base, deal = compare_tiers(offer, {"s/a": 3}, free_cents=8100)
    assert not base.affordable and deal.affordable
    assert deal.extra_cents < 0
    assert len(compare_tiers(offer, {"s/a": 4}, free_cents=8100)) == 1


@pytest.mark.parametrize("cancel", [0, 1])
def test_whole_cartons_travel_together(cancel: int) -> None:
    q = OFFER.quote(4)
    events = carton_deliveries(
        7,
        q,
        DAY,
        override=Disruption(),
        delay_probability=0,
        split_probability=1,
        cancel_probability=cancel,
    )
    assert len(events) == 6
    book = PurchaseLedger("s", "USD", q.total_cents)
    lines = book.accept_cartons(q, DAY, free_cents=q.total_cents)
    for batch in (events[:3], events[3:]):
        assert len({event.due for _, event in batch}) == 1
        assert [oid for oid, _ in batch] == [line.order_id for line in lines]
        _, first = batch[0]
        for line, (oid, event) in zip(lines, batch, strict=True):
            assert event.received == line.terms.pack * first.received
            assert event.cancelled == line.terms.pack * first.cancelled
            book.settle(oid, event, day=event.due)
    assert book.reserved_cents == 0
    assert book.due_through(date.max) == q.total_cents - events[-1][1].cancelled * 4 * q.unit_cents


def test_shutdown_holds_and_cancels_the_entire_size_run() -> None:
    q = OFFER.quote(8)
    events = carton_deliveries(42, q, DAY, override=Disruption(hold_days=11, shutdown=True))
    assert len(events) == 3
    book = PurchaseLedger("s", "USD", q.total_cents)
    book.accept_cartons(q, DAY, free_cents=q.total_cents)
    for oid, e in events:
        assert e.due == DAY + timedelta(days=18)
        assert e.received == 0
        assert book.settle(oid, e, day=e.due) is None
    assert book.reserved_cents == 0 and book.cash_cents == q.total_cents
    assert book.due_through(date.max) == 0
