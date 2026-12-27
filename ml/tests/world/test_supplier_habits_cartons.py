"""Mixed-size cartons delivered by a supplier's own habits (carton_habits.py)."""

from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta

from jambo_ml.simulate.world.carton_habits import carton_deliveries_by_habit
from jambo_ml.simulate.world.cartons import CartonOffer, CartonQuote, carton_deliveries
from jambo_ml.simulate.world.commitments import PurchaseLedger
from jambo_ml.simulate.world.network import Disruption
from jambo_ml.simulate.world.supplier_habits import supplier_habits

MONDAY = date(2026, 1, 5)
OFFER = CartonOffer("s", "maker", (("s/a", 1), ("s/b", 2), ("s/c", 1)), 1005, 9, 30, 1)


def quotes() -> list[tuple[int, CartonQuote, date]]:
    return [
        (n % 60, replace(OFFER, supplier_id=f"supplier-{n % 5}").quote(1 + n % 9), day)
        for n in range(3000)
        for day in [MONDAY + timedelta(days=n % 365)]
    ]


def test_without_habits_it_is_the_function_there_was() -> None:
    for seed, quote, day in quotes():
        assert carton_deliveries_by_habit(seed, quote, day) == carton_deliveries(seed, quote, day)
    held = Disruption(5, cancellation_risk=0.5)
    assert carton_deliveries_by_habit(
        1, OFFER.quote(3), MONDAY, override=held
    ) == carton_deliveries(1, OFFER.quote(3), MONDAY, override=held)


def test_whole_cartons_come_together_and_the_books_can_settle_them() -> None:
    boxes, cancelled, other = set(), 0, 0
    for seed, quote, day in quotes():
        habits = supplier_habits(seed, quote.offer.supplier_id)
        events = carton_deliveries_by_habit(seed, quote, day, habits=habits)
        assert events == carton_deliveries_by_habit(seed, quote, day, habits=habits)
        other += events != carton_deliveries(seed, quote, day)
        book = PurchaseLedger("s", "USD")
        lines = book.accept_cartons(quote, day, free_cents=quote.total_cents)
        cartons = defaultdict(set)  # by day: how many came and how many did not, for each size
        pack = {line.order_id: line.terms.pack for line in lines}
        for order_id, event in sorted(events, key=lambda row: row[1].due):
            assert event.due > day
            book.settle(order_id, event, day=event.due)
            assert event.received % pack[order_id] == event.cancelled % pack[order_id] == 0
            came = event.received // pack[order_id], event.cancelled // pack[order_id]
            cartons[event.due].add(came)
            cancelled += event.cancelled
        assert all(len(sizes) == 1 for sizes in cartons.values())
        assert book.reserved_cents == 0
        assert not any(book.on_order(line.variant_id) for line in lines)
        boxes.add(len(cartons))
    assert boxes == {1, 2} and cancelled and other > 1000
