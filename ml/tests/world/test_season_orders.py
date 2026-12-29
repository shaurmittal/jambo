"""Season orders that go out before a brand closes its book (ml/docs/world/SEASON-ORDERS.md)."""

from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.season_orders import (
    AT_MOST_WEEKS,
    CLOSES_DAYS,
    COUNTS_DAYS,
    FROM_STOCK,
    SENT_DAYS,
    SHOWS_DAYS,
    Book,
    OrdersAhead,
    ahead_terms,
    as_many_as_they_dare,
    book_of,
    not_counted_yet,
    orders_ahead,
    shown_on,
)
from jambo_ml.simulate.world.supply import Order

STARTS = date(2026, 9, 1)
BOOK, AT_ONCE = Book(150, 30), Book(None, 30)
RULE = OrdersAhead(sent_days=10, counts_days=40, at_most_weeks=5)
TERMS = Terms(5_000, 6, 12, 21)
BOOKS = [book_of(seed, f"supplier-{n}") for seed in range(20) for n in range(200)]
OWNERS = [orders_ahead(seed, f"store-{n}") for seed in range(20) for n in range(200)]


def before(days: int) -> date:
    return STARTS - timedelta(days)


def test_most_books_close_four_to_eight_months_ahead() -> None:
    closes = [book.closes_days for book in BOOKS if book.closes_days is not None]
    assert 1 - len(closes) / len(BOOKS) == pytest.approx(FROM_STOCK, abs=0.02)
    assert (min(closes), max(closes)) == CLOSES_DAYS == (120, 240)
    assert mean(closes) == pytest.approx(180, abs=2)
    shows = [book.shows_days for book in BOOKS]
    assert (min(shows), max(shows)) == SHOWS_DAYS


def test_owners_send_theirs_in_the_last_days() -> None:
    for days, (least, most) in (
        ([owner.sent_days for owner in OWNERS], SENT_DAYS),
        ([owner.counts_days for owner in OWNERS], COUNTS_DAYS),
        ([owner.at_most_weeks for owner in OWNERS], AT_MOST_WEEKS),
    ):
        assert (min(days), max(days)) == (least, most)
        assert mean(days) == pytest.approx((least + most) / 2, rel=0.03)


def test_a_book_and_an_owner_stay_the_same_and_others_differ() -> None:
    assert book_of(7, "a") == book_of(7, "a") and orders_ahead(7, "s") == orders_ahead(7, "s")
    assert len({book_of(seed, name) for seed in (7, 8) for name in "abcd"}) == 8
    assert len({orders_ahead(seed, name) for seed in (7, 8) for name in "abcd"}) == 8


def test_an_order_goes_out_ahead_only_in_the_days_before_the_book_closes() -> None:
    def goes(book: Book, rule: OrdersAhead = RULE) -> list[int]:
        return [
            days
            for days in range(400)
            if ahead_terms(book, rule, TERMS, STARTS, before(days), early_days=7)
        ]

    assert goes(BOOK) == list(range(150, 161))
    assert goes(BOOK, replace(RULE, sent_days=0)) == [150]
    assert goes(AT_ONCE) == []


def test_its_box_is_promised_for_shortly_before_the_season() -> None:
    for days in (150, 155, 160):
        terms = ahead_terms(BOOK, RULE, TERMS, STARTS, before(days), early_days=7)
        assert terms == replace(TERMS, lead_days=days - 7)
        order = Order("o", "s/a", before(days), 12, terms)
        assert order.promised == before(7)
    # A supplier that takes that long anyway needs no other terms.
    slow = replace(TERMS, lead_days=143)
    assert ahead_terms(BOOK, RULE, slow, STARTS, before(150), early_days=7) is None
    assert ahead_terms(BOOK, RULE, slow, STARTS, before(151), early_days=7) is not None


def test_a_run_begins_with_the_orders_that_are_out_already() -> None:
    def lead(days: int, book: Book = BOOK) -> int | None:
        terms = ahead_terms(
            book, RULE, TERMS, STARTS, before(days), early_days=7, first_evening=True
        )
        assert terms is None or replace(terms, lead_days=21) == TERMS
        return None if terms is None else terms.lead_days

    assert [lead(days) for days in (160, 150, 90, 20, 8, 7, 1)] == [153, 143, 83, 13, 1, 1, 1]
    assert lead(161) is lead(0) is lead(-5) is None
    assert lead(90, AT_ONCE) is None


def test_new_styles_are_shown_before_the_book_closes() -> None:
    assert shown_on(BOOK, STARTS, before(60)) == before(180)
    assert shown_on(BOOK, STARTS, before(200)) == before(200)
    assert shown_on(AT_ONCE, STARTS, before(60)) == before(60)
    # What was known before the run stays so.
    assert shown_on(BOOK, STARTS, None) is None


def test_an_order_counts_only_once_its_box_is_near() -> None:
    today = date(2026, 3, 1)

    def order(name: str, days: int, units: int = 12) -> Order:
        return Order(name, "s/a", today, units, replace(TERMS, lead_days=days))

    coming = [(order("near", 40), 12), (order("far", 41), 12), (order("farther", 200, 24), 7)]
    assert not_counted_yet(RULE, coming, today) == (12 + 7) * 5_000
    assert not_counted_yet(RULE, coming, today + timedelta(1)) == 7 * 5_000
    assert not_counted_yet(RULE, coming, today + timedelta(160)) == 0
    assert not_counted_yet(RULE, [], today) == 0
    for units in (-1, 13):
        with pytest.raises(ValueError, match="units to come"):
            not_counted_yet(RULE, [(order("x", 90), units)], today)


def test_nobody_orders_more_ahead_than_they_sell_in_some_weeks() -> None:
    a, b, c = (
        Order(name, "s/a", STARTS, units, TERMS)
        for name, units in (("a", 24), ("b", 36), ("c", 12))
    )  # 120,000, 180,000 and 60,000 cents

    def sent(out: int, a_week: float) -> str:
        return "".join(
            order.order_id for order in as_many_as_they_dare(RULE, (a, b, c), out, a_week)
        )

    assert sent(0, 72_000) == sent(0, 10**9) == "abc"
    assert sent(0, 71_999) == sent(1, 72_000) == "ab"
    assert sent(0, 40_000) == sent(160_000, 72_000) == "ac"
    assert sent(0, 23_999) == "c"
    assert sent(0, 0) == sent(10**9, 72_000) == ""


def test_what_cannot_be_is_refused() -> None:
    for closes, shows in ((0, 1), (1.5, 1), (True, 1), (150, -1), (150, 1.0)):
        with pytest.raises(ValueError, match="impossible book"):
            Book(closes, shows)
    for wrong in ((-1, 1, 1), (1, -1, 1), (1, 1, -1), (1.0, 1, 1), (1, True, 1)):
        with pytest.raises(ValueError, match="impossible orders ahead"):
            OrdersAhead(*wrong)
    for out, a_week in ((-1, 1.0), (0, -1.0), (0, float("nan"))):
        with pytest.raises(ValueError, match="impossible orders or sales"):
            as_many_as_they_dare(RULE, [], out, a_week)
    with pytest.raises(ValueError, match="days before a season"):
        ahead_terms(BOOK, RULE, TERMS, STARTS, before(150), early_days=-1)
    with pytest.raises(ValueError, match="supplier identity"):
        book_of(1, " ")
    with pytest.raises(ValueError, match="store identity"):
        orders_ahead(1, "")
