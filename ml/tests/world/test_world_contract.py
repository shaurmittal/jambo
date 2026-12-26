"""Handoff examples using explicit checkout outcomes. No runtime dependency."""

from dataclasses import replace
from datetime import date, timedelta

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.environment import environment
from jambo_ml.simulate.world.finance import Ledger, Posting
from jambo_ml.simulate.world.merchant import Snapshot, Terms, decide
from jambo_ml.simulate.world.scenarios import conditions
from jambo_ml.simulate.world.shopper import Preferences, shopper
from jambo_ml.simulate.world.supply import Order, supply


def test_calendar_stress() -> None:
    s = business(42, 0)
    start = date(2026, 1, 1)
    days = [start + timedelta(days=i) for i in range(730)]
    events = [conditions(42, s, d) for d in days]
    assert events == [conditions(42, s, d) for d in reversed(days)][::-1]
    assert any(e.closed for e in events)
    assert any(e.shock_factor > 1 for e in events)
    assert any(e.shock_factor < 1 for e in events)
    assert all(e.weather_factor > 0 for e in events)


def test_handoff() -> None:
    for index in (0, 1):
        s = business(42, index)
        d = date(2026, 1, 1)
        rows = catalog(42, s, d)
        assert sum(environment(42, s, d).expected_visits) > 0
        intent = shopper(42, s, d, "visit", rows, Preferences(1, 0, 1, 0))
        assert intent is not None
        v = next(v for v in rows if v.variant_id == intent.first)
        ledger = Ledger(s.store_id, s.currency, 1000000)
        # Fixture represents an already confirmed sale and a visible 28-day snapshot.
        sale = Posting(
            "sale-1",
            s.store_id,
            s.currency,
            d,
            "sale",
            v.variant_id + "/line-1",
            v.price_cents,
        )
        ledger.post(sale)
        terms = Terms(v.cost_cents, 6, 8, 7)
        snapshot = Snapshot(v.variant_id, d, 0, 0, 28, 0, ledger.cash_cents)
        decision = decide(42, snapshot, terms, review_days=1, skip_probability=0)
        order = Order(s.store_id + "/po", v.variant_id, d, decision.order_units, terms)
        assert (
            decide(
                42,
                replace(snapshot, on_order=order.units),
                terms,
                review_days=1,
                skip_probability=0,
            ).order_units
            == 0
        )
        events = supply(42, order, split_probability=1, cancel_probability=0)
        for e in events:
            invoice = Posting(
                e.event_id,
                s.store_id,
                s.currency,
                e.due,
                "invoice",
                e.event_id,
                e.received * v.cost_cents,
                e.due + timedelta(days=14),
            )
            ledger.post(invoice)
            ledger.post(
                replace(
                    invoice, event_id=e.event_id + "/payment", kind="payment", due=None
                )
            )
        assert ledger.cash_cents == 1000000 + v.price_cents - order.units * v.cost_cents
        assert ledger.due_through(date.max) == 0
