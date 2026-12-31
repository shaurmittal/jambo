"""What a shop keeps of missed requests: the draws, and what an owner makes of them."""

from datetime import date

import pytest

from jambo_ml.simulate.world.hearing import (
    ACTS_FROM,
    BUSY_POWER,
    KEEPS_A_BOOK,
    REMEMBERS_DAYS,
    TELLS,
    WRITES,
    Hearing,
    heard,
    hearing,
)
from jambo_ml.simulate.world.merchant import Snapshot

SHOPS = [f"store-{n}" for n in range(400)]


def test_every_draw_is_inside_its_range_and_the_same_every_time() -> None:
    for name in SHOPS[:100]:
        way = hearing(42, name)
        assert way == hearing(42, name)
        assert TELLS[0] <= way.tells <= TELLS[1]
        assert way.writes == 0 or WRITES[0] <= way.writes <= WRITES[1]
        assert BUSY_POWER[0] <= way.busy_power <= BUSY_POWER[1]
        assert REMEMBERS_DAYS[0] <= way.remembers_days <= REMEMBERS_DAYS[1]
        assert ACTS_FROM[0] <= way.acts_from <= ACTS_FROM[1]


def test_few_shops_keep_a_book_and_shops_differ() -> None:
    ways = [hearing(42, name) for name in SHOPS]
    with_a_book = sum(way.writes > 0 for way in ways) / len(ways)
    assert abs(with_a_book - KEEPS_A_BOOK) < 0.06
    assert len({round(way.tells, 3) for way in ways}) > 200


def test_more_books_keeps_every_book_there_was() -> None:
    for name in SHOPS[:100]:
        few, many, all_of_them = (hearing(42, name, books=b) for b in (0.1, 0.5, 1.0))
        assert all_of_them.writes > 0
        if few.writes:
            assert many.writes == few.writes == all_of_them.writes
        assert hearing(42, name, books=0.0).writes == 0
        # Nothing else about the shop moves with the books.
        assert (few.tells, few.busy_power) == (all_of_them.tells, all_of_them.busy_power)


@pytest.mark.parametrize("books", [-0.1, 1.5, float("nan")])
def test_an_impossible_share_of_books_is_refused(books: float) -> None:
    with pytest.raises(ValueError):
        hearing(42, "store-0", books=books)


def test_a_busy_day_keeps_less_and_a_quiet_day_no_more() -> None:
    way = Hearing(tells=0.5, writes=0.2, busy_power=1.0, remembers_days=14)
    assert way.on_a_day(1.0) == way.on_a_day(0.3) == (0.2, 0.5)
    assert way.on_a_day(2.0) == (0.1, 0.25)
    with pytest.raises(ValueError):
        way.on_a_day(-1.0)


def test_the_same_request_meets_the_same_luck_and_the_shares_come_out() -> None:
    way = Hearing(tells=0.4, writes=0.2, busy_power=1.0, remembers_days=14)
    asks = [f"store-0/2026-03-02/{n:04d}" for n in range(4000)]
    first = [heard(way, 42, "store-0", ask, 1.0) for ask in asks]
    assert first == [heard(way, 42, "store-0", ask, 1.0) for ask in asks]
    written, told = first.count("written") / 4000, first.count("told") / 4000
    assert abs(written - 0.2) < 0.03
    assert abs(told - 0.8 * 0.4) < 0.03
    # A request that is kept on a busy day is also kept on a usual one, and in the same way or a
    # better one: the dice are the same and only the bars move.
    busy = [heard(way, 42, "store-0", ask, 3.0) for ask in asks]
    assert sum(how is not None for how in busy) < sum(how is not None for how in first)
    assert all(usual is not None for usual, rushed in zip(first, busy, strict=True) if rushed)


def test_nobody_hears_in_a_shop_that_does_neither() -> None:
    deaf = Hearing(tells=0.0, writes=0.0, busy_power=1.0, remembers_days=7)
    assert all(heard(deaf, 1, "s", f"ask-{n}", 1.0) is None for n in range(200))


def _seen(**given: int | None) -> Snapshot:
    usual = {
        "variant_id": "v",
        "as_of": date(2026, 3, 2),
        "recorded": 0,
        "on_order": 0,
        "sold_28d": 4,
        "days_since_sale": 1,
        "budget_cents": 0,
        "in_stock_days_28d": 28,
    }
    return Snapshot(**(usual | given))


def test_an_owner_adds_who_asked_in_vain_only_where_it_says_more() -> None:
    # In stock all month: the sales are the pace, and three who asked in vain add to it.
    assert _seen(heard_28d=3).with_what_was_heard().sold_28d == 7
    # Sold out after a week: 4 in 7 days is already a faster pace than 7 in 28.
    short = _seen(in_stock_days_28d=7, heard_28d=3)
    assert short.with_what_was_heard() is short
    # Never in stock and nothing sold: only who asked says that it would sell.
    gone = _seen(sold_28d=0, in_stock_days_28d=0, heard_28d=2).with_what_was_heard()
    assert (gone.sold_28d, gone.in_stock_days_28d, gone.exposure_days) == (2, 28, 28)
    # An owner without stock-aware buying has no days in stock, and still adds them.
    assert _seen(in_stock_days_28d=None, heard_28d=1).with_what_was_heard().sold_28d == 5


def test_an_owner_waits_for_the_same_request_to_come_up_again() -> None:
    once = _seen(heard_28d=1)
    assert once.with_what_was_heard(acts_from=2) is once
    assert _seen(heard_28d=2).with_what_was_heard(acts_from=2).sold_28d == 6
    nothing = _seen()
    assert nothing.with_what_was_heard() is nothing
