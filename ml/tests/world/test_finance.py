from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.finance import Ledger, Posting

D = date(2026, 1, 1)
INVOICE = Posting("i1", "s", "CAD", D, "invoice", "inv1", 12000, D + timedelta(days=14))
PAY = Posting("p1", "s", "CAD", D, "payment", "inv1", 5000)


def test_settlement() -> None:
    ledger = Ledger("s", "CAD", 15000)
    ledger.post(INVOICE)
    assert ledger.due_through(D) == 0
    assert ledger.due_through(D + timedelta(days=14)) == 12000
    ledger.post(PAY)
    ledger.post(replace(PAY, event_id="c1", kind="credit", cents=2000))
    assert ledger.balance("inv1") == 5000 and ledger.cash_cents == 10000
    ledger.post(replace(PAY, event_id="p2"))
    assert ledger.balance("inv1") == 0 and ledger.cash_cents == 5000


def test_atomic_rejection() -> None:
    ledger = Ledger("s", "CAD")
    ledger.post(INVOICE)
    ledger.post(PAY)
    for bad in [
        PAY,
        replace(INVOICE, event_id="i2"),
        replace(PAY, currency="USD", event_id="p2"),
        replace(PAY, store_id="other", event_id="p2"),
        replace(PAY, cents=7001, event_id="p2"),
        replace(PAY, cents=-5, event_id="p2"),
    ]:
        with pytest.raises(ValueError):
            ledger.post(bad)
        assert ledger.cash_cents == -5000 and ledger.balance("inv1") == 7000
    ledger.post(replace(PAY, event_id="p2", cents=7000))


def test_refunds() -> None:
    ledger = Ledger("s", "CAD")
    ledger.post(replace(PAY, kind="sale"))
    refund = replace(
        PAY, event_id="r1", kind="refund", cents=3000, day=D + timedelta(days=2)
    )
    ledger.post(refund)
    with pytest.raises(ValueError):
        ledger.post(replace(refund, event_id="r2"))
    with pytest.raises(ValueError):
        ledger.post(replace(refund, event_id="r2", day=D, cents=2000))
    assert ledger.cash_cents == 2000
