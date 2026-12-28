"""With no habits given, every supplier function answers exactly as it did before they existed.

The hashes were taken from the code of commit 6797cdb, before supplier_habits.py was written. A
hash that changes means a store of an older run would no longer come out the same.
"""

from collections.abc import Callable, Iterator
from datetime import date, timedelta
from hashlib import sha256

import pytest

from jambo_ml.simulate.world.billing import (
    BillingRules,
    bill_for_receipt,
    billing_rules,
    match_invoice,
    scheduled_credit,
)
from jambo_ml.simulate.world.cartons import CartonOffer, carton_deliveries
from jambo_ml.simulate.world.finance import Posting
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.network import Disruption, deliveries, disruption
from jambo_ml.simulate.world.suppliers import supplier_terms
from jambo_ml.simulate.world.supply import Order, supply

DAY = date(2026, 1, 5)
SEEDS = (0, 7, 42, 2**70 + 1)
SUPPLIERS = [f"supplier-{n}" for n in range(12)]


def orders() -> Iterator[tuple[int, str, Order]]:
    for n in range(3000):
        placed = DAY + timedelta(days=n % 365)
        variant = f"store-{n % 9}/v{n}"
        terms = Terms(1 + n * 37 % 12_000, lead_days=(7, 14, 28)[n % 3])
        order = Order(f"{placed}/{variant}", variant, placed, 1 + n % 25, terms)
        yield SEEDS[n % len(SEEDS)], SUPPLIERS[n % 7], order


def supplied() -> Iterator[object]:
    for seed, _, order in orders():
        yield supply(seed, order)
        yield supply(
            seed, order, delay_probability=0.9, split_probability=0.9, cancel_probability=0.5
        )


def disrupted() -> Iterator[object]:
    for seed in SEEDS:
        for name in SUPPLIERS:
            for n in range(0, 400, 5):
                yield disruption(seed, name, DAY + timedelta(days=n))


def delivered() -> Iterator[object]:
    for seed, name, order in orders():
        yield deliveries(seed, name, order)
        yield deliveries(seed, name, order, override=Disruption(9, cancellation_risk=0.4))
        yield deliveries(seed, name, order, override=Disruption(3, True), split_probability=1)


def delivered_in_cartons() -> Iterator[object]:
    for seed, name, order in orders():
        offer = CartonOffer("s", name, (("s/a", 1), (f"s/{order.units}", 2)), 1005, 14, 30, 1)
        yield carton_deliveries(seed, offer.quote(order.units), order.placed)


def agreed() -> Iterator[object]:
    for seed in range(300):
        for name in SUPPLIERS:
            yield supplier_terms(seed, name)
            yield supplier_terms(seed, name, pack_limit=1 + seed % 13)


def billed() -> Iterator[object]:
    for seed in range(300):
        for name in SUPPLIERS:
            yield billing_rules(seed, name)


def bills_and_credits() -> Iterator[object]:
    often_wrong = BillingRules("mixed", 0.9, 0.7, 11)
    for seed, name, order in orders():
        for rules in (billing_rules(seed, name), often_wrong):
            for event in supply(seed, order):
                bill = bill_for_receipt(seed, name, order, event, rules=rules)
                yield bill
                if bill is None:
                    continue
                match = match_invoice(order, name, event, bill)
                reference = f"{name}/receipt/{event.event_id}"
                invoice = Posting(
                    f"receipt/{event.event_id}",
                    "s",
                    "USD",
                    event.due,
                    "invoice",
                    reference,
                    match.billed_cents,
                    event.due + timedelta(days=30),
                )
                yield scheduled_credit(seed, invoice, match, rules=rules)


@pytest.mark.parametrize(
    ("answers", "expected"),
    [
        (supplied, "daa4927e3d480b67813220a4b194b07d9c9c806787a6220d34db831ff5df6d12"),
        (disrupted, "d64ade1eace9389c942679a087cebaabedb81c4d1bb42c0743a52c4b2173f962"),
        (delivered, "e139bd5f1c89a0967bc162dc80abc82207631da63ba0850f63afb962a8d7e639"),
        (delivered_in_cartons, "3dbb322f2772ccced87623e3b08e2237a5bd19ec0d746fce2e1f9e2da3ae2645"),
        (agreed, "4b91dc2ea8a38022cbb8aef6f826188292a4e3549484d0b1cebdbd22bdb82037"),
        (billed, "d8487a09971fd03637298525a20e4e5e7cb8f9beabb846fc83c3cc9c605cb295"),
        (bills_and_credits, "f11c2bd264ced917ec622a182e44989e40b02e0b14c4dfe4349da41803b544b3"),
    ],
    ids=lambda value: getattr(value, "__name__", ""),
)
def test_without_habits_nothing_changed(
    answers: Callable[[], Iterator[object]], expected: str
) -> None:
    digest = sha256()
    for answer in answers():
        digest.update(repr(answer).encode() + b"\n")
    assert digest.hexdigest() == expected
