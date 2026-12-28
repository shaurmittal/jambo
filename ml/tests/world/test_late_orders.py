"""Owners who cancel an order that is late. Off, nothing changes."""

from datetime import date, timedelta
from functools import cache

import pytest

from jambo_ml.simulate.world.commitments import PurchaseLedger
from jambo_ml.simulate.world.late_orders import (
    WAITS_DAYS,
    LatePatience,
    cancel_late,
    late_patience,
)
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.network import deliveries
from jambo_ml.simulate.world.supplier_habits import supplier_habits
from jambo_ml.simulate.world.supply import Fulfillment, Order

D = date(2026, 6, 1)
ORDER = Order("s/1", "s/a/b/7", D, 6, Terms(1000, lead_days=14))
PROMISED = D + timedelta(days=14)


def after(days: int, received: int, cancelled: int = 0, *, last: bool = True) -> Fulfillment:
    end = "final" if last else "partial"
    return Fulfillment(f"s/1/{end}", PROMISED + timedelta(days=days), received, cancelled)


@cache
def drawn() -> tuple[int | None, ...]:
    return tuple(late_patience(seed, f"store-{n}").days for seed in (42, 7) for n in range(1500))


# --- What an owner draws ---


def test_some_never_cancel_and_the_others_differ() -> None:
    waits = [days for days in drawn() if days is not None]
    assert 1 - len(waits) / len(drawn()) == pytest.approx(1 / 3, abs=0.03)
    assert (min(waits), max(waits)) == WAITS_DAYS
    # Half as many is as likely as twice as many: the middle one is 25 and not 48.
    assert sorted(waits)[len(waits) // 2] == pytest.approx(25, abs=2)


def test_an_owner_keeps_the_draw_and_another_run_has_another() -> None:
    assert late_patience(42, "store-1") == late_patience(42, "store-1")
    assert [late_patience(42, f"s{n}") for n in range(9)] != [
        late_patience(7, f"s{n}") for n in range(9)
    ]
    with pytest.raises(ValueError, match="store identity"):
        late_patience(42, " ")
    for wrong in (-1, 7.5, True):
        with pytest.raises(ValueError, match="impossible"):
            LatePatience(wrong)  # type: ignore[arg-type]


# --- What happens to an order ---


@pytest.mark.parametrize("late", [-3, 0, 15])
def test_what_comes_in_time_comes_as_before(late: int) -> None:
    events = (after(late, 6),)
    assert cancel_late(LatePatience(15), ORDER, events) == events


def test_a_day_later_it_is_cancelled_on_the_last_day_of_waiting() -> None:
    assert cancel_late(LatePatience(15), ORDER, [after(16, 6)]) == (after(15, 0, 6),)


def test_an_owner_who_never_cancels_waits_for_ever() -> None:
    events = (after(400, 6),)
    assert cancel_late(LatePatience(None), ORDER, events) == events


def test_the_first_box_is_kept_and_the_rest_cancelled() -> None:
    first = after(2, 4, last=False)
    assert cancel_late(LatePatience(15), ORDER, [first, after(30, 2)]) == (first, after(15, 0, 2))
    # Both too late: one word for the whole order.
    late = after(20, 4, last=False)
    assert cancel_late(LatePatience(15), ORDER, [late, after(30, 2)]) == (after(15, 0, 6),)


def test_a_supplier_who_cancels_first_is_left_alone_and_a_later_one_is_too_late() -> None:
    assert cancel_late(LatePatience(15), ORDER, [after(3, 0, 6)]) == (after(3, 0, 6),)
    assert cancel_late(LatePatience(15), ORDER, [after(40, 0, 6)]) == (after(15, 0, 6),)


def test_half_an_order_is_refused() -> None:
    with pytest.raises(ValueError, match="whole order"):
        cancel_late(LatePatience(15), ORDER, [after(2, 4, last=False)])


def test_the_purchase_books_take_it_and_nothing_is_paid_for_what_was_cancelled() -> None:
    cancelled = 0
    for number in range(600):
        order = Order(f"s/{number}", "s/a/b/7", D, 6, Terms(1000, lead_days=14))
        supplier = f"supplier-{number % 8}"
        plan = deliveries(42, supplier, order, habits=supplier_habits(42, supplier))
        kept = cancel_late(LatePatience(10), order, plan)
        books = PurchaseLedger("s", "USD", 100_000)
        books.accept(order, supplier, net_days=30)
        for event in kept:
            books.settle(order.order_id, event, day=event.due)
        came = sum(event.received for event in kept)
        assert books.on_order("s/a/b/7") == books.reserved_cents == 0
        assert books.due_through(date.max) == came * 1000
        assert all(event.due <= order.promised + timedelta(days=10) for event in kept)
        assert (kept[-1] != plan[-1]) == (plan[-1].due > order.promised + timedelta(days=10))
        cancelled += kept[-1] != plan[-1]
    assert 20 < cancelled < 300
