"""The order events are processed in, which must not depend on the order they were given in."""

from datetime import UTC, datetime, timedelta

import pytest

from jambo_ml.simulate.core.ordering import EventKind, Scheduled, in_processing_order

NOON = datetime(2026, 3, 2, 17, tzinfo=UTC)


def keys(items: list[Scheduled]) -> list[str]:
    return [item.key for item in items]


def test_at_the_same_instant_the_kinds_go_in_a_fixed_order() -> None:
    given = [
        Scheduled(NOON, EventKind.CLOSE, "close"),
        Scheduled(NOON, EventKind.COUNT, "count"),
        Scheduled(NOON, EventKind.REQUEST, "request"),
        Scheduled(NOON, EventKind.PRICE_CHANGE, "price"),
        Scheduled(NOON, EventKind.RECEIPT, "receipt"),
    ]
    assert keys(in_processing_order(given)) == ["receipt", "price", "request", "count", "close"]


def test_a_return_goes_before_a_request_and_a_loss_between_a_request_and_a_count() -> None:
    # Back on the shelf in time for a shopper at that moment. Stolen only after that shopper
    # had the chance to buy it, and before someone counts.
    given = [
        Scheduled(NOON, EventKind.CLOSE, "close"),
        Scheduled(NOON, EventKind.COUNT, "count"),
        Scheduled(NOON, EventKind.LOSS, "loss"),
        Scheduled(NOON, EventKind.REQUEST, "request"),
        Scheduled(NOON, EventKind.RETURN, "return"),
        Scheduled(NOON, EventKind.PRICE_CHANGE, "price"),
        Scheduled(NOON, EventKind.RECEIPT, "receipt"),
    ]
    order = ["receipt", "price", "return", "request", "loss", "count", "close"]
    assert keys(in_processing_order(given)) == order
    assert [kind.name for kind in sorted(EventKind)] == [
        "LATE_ENTRY",
        *("RECEIPT", "PRICE_CHANGE", "RETURN", "REQUEST", "LOSS", "COUNT", "CLOSE"),
    ]


def test_yesterdays_late_sales_are_keyed_in_before_a_box_or_a_count_at_that_moment() -> None:
    given = [
        Scheduled(NOON, EventKind.COUNT, "count"),
        Scheduled(NOON, EventKind.RECEIPT, "receipt"),
        Scheduled(NOON, EventKind.LATE_ENTRY, "entry"),
    ]
    assert keys(in_processing_order(given)) == ["entry", "receipt", "count"]


def test_an_earlier_instant_goes_first_whatever_its_kind() -> None:
    given = [
        Scheduled(NOON, EventKind.RECEIPT, "late-receipt"),
        Scheduled(NOON - timedelta(seconds=1), EventKind.CLOSE, "early-close"),
    ]
    assert keys(in_processing_order(given)) == ["early-close", "late-receipt"]


def test_ties_within_a_kind_are_settled_by_id_not_by_the_order_given() -> None:
    a = Scheduled(NOON, EventKind.REQUEST, "a")
    b = Scheduled(NOON, EventKind.REQUEST, "b")
    assert in_processing_order([a, b]) == in_processing_order([b, a]) == [a, b]


def test_the_same_event_id_twice_is_refused() -> None:
    given = [
        Scheduled(NOON, EventKind.REQUEST, "r1"),
        Scheduled(NOON + timedelta(hours=1), EventKind.COUNT, "r1"),
    ]
    with pytest.raises(ValueError, match="r1"):
        in_processing_order(given)
