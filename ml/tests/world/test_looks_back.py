"""What an owner makes of advice they followed, by their own records and nothing else."""

from collections.abc import Mapping, Sequence
from datetime import date, timedelta

from jambo_ml.simulate.world.looks_back import AFTER_DAYS, Memory, Tonight, enough_of

FIRST = date(2026, 5, 1)  # the evening of the advice in every story here
SIZE = "shop/boot/black/9"


def day(number: int) -> date:
    return FIRST + timedelta(days=number)


class Shop:
    """One size in one shop, day by day. The record is right unless a story says otherwise."""

    def __init__(self, there: int) -> None:
        self.memory, self.there, self.sold, self.number = Memory(), there, 0, 0
        self.found: list[tuple[int, bool]] = []  # the day on which something became clear

    def advised(self, units: int, own: int = 0, order: str | None = None) -> None:
        name = order or f"advised-{self.number}"
        self.memory.ordered(
            SIZE, name, day(self.number), own=own, advised=units, recorded=self.there
        )

    def told_not_to(self, units: int, wait: int = 7) -> None:
        today = day(self.number)
        due = today + timedelta(days=wait)
        self.memory.left_out(SIZE, today, units=units, due=due, recorded=self.there)

    def next_day(
        self,
        wants: int = 0,
        came: Sequence[tuple[str, int, int]] = (),
        heard: int = 0,
        back: int = 0,
        given_up: bool = False,
    ) -> None:
        self.number += 1
        self.there += sum(units for _, units, _ in came) + back
        sells = min(wants, self.there)
        self.there -= sells
        self.sold += sells
        if SIZE in self.memory.watched():
            since = self.memory.watched()[SIZE]
            assert since == FIRST, "every story here is watched from its first evening"
            seen = Tonight(self.there, self.sold, tuple(came), heard, given_up)
            self.memory.evening(day(self.number), {SIZE: seen})
        self.found += [(self.number, good) for good in self.memory.verdicts()]

    def days(
        self,
        until: int,
        *,
        every: int = 0,
        came: Mapping[int, Sequence[tuple[str, int, int]]] | None = None,
        **more: int,
    ) -> list[tuple[int, bool]]:
        """Play on to the end of this day, with one shopper every so many days. 0: nobody."""
        for number in range(self.number + 1, until + 1):
            wants = int(every > 0 and number % every == 0)
            self.next_day(wants, (came or {}).get(number, ()), **more)
        return self.found


def test_a_refill_of_an_empty_size_is_judged_from_the_day_it_came() -> None:
    """It comes after 30 days and sells one every 5. In the 35 days from the order it sold one."""
    shop = Shop(there=0)
    shop.advised(6)
    came = {30: [("advised-0", 6, 0)]}
    assert shop.days(30 + AFTER_DAYS - 1, every=5, came=came) == []
    assert shop.days(30 + AFTER_DAYS, every=5) == [(65, True)]


def test_sales_that_the_shelf_could_serve_do_not_speak_for_the_order() -> None:
    """Forty are there, six more come and three sell. It was no good to order six more."""
    shop = Shop(there=40)
    shop.advised(6)
    assert shop.days(60, every=12, came={7: [("advised-0", 6, 0)]}) == [(7 + AFTER_DAYS, False)]
    # The sales are not few by themselves: beside an empty shelf the same three are half of six.
    empty = Shop(there=0)
    empty.advised(6)
    assert empty.days(60, every=12, came={7: [("advised-0", 6, 0)]}) == [(7 + AFTER_DAYS, True)]


def test_an_order_from_before_is_sold_before_the_advised_one() -> None:
    """Twenty were on their way when the adviser said six more, and they came later."""
    shop = Shop(there=0)
    shop.advised(6)
    came = {7: [("advised-0", 6, 0)], 8: [("from-before", 20, 0)]}
    # Two sell on day 7, when only the advised ones are there. From day 8 on the older order does.
    shop.days(6)
    shop.next_day(2, came[7])
    assert shop.days(60, every=2, came=came)[0] == (7 + AFTER_DAYS, False)
    alone = Shop(there=0)
    alone.advised(6)
    alone.days(6)
    alone.next_day(2, came[7])
    assert alone.days(60, every=2)[0] == (7 + AFTER_DAYS, True)


def test_what_the_owner_wanted_anyway_is_sold_before_what_was_added() -> None:
    """They wanted 6 and the adviser made it 12. Six sold: they would have without the adviser."""
    shop = Shop(there=0)
    shop.advised(6, own=6)
    assert shop.days(60, every=6, came={7: [("advised-0", 12, 0)]}) == [(42, False)]


def test_what_only_fills_the_order_up_for_the_brand_is_sold_last() -> None:
    """The adviser said 2 and the brand sends no fewer than 12. Two sold, and they are its two."""
    shop = Shop(there=0)
    shop.advised(2)
    assert shop.days(60, every=20, came={7: [("advised-0", 12, 0)]}) == [(42, True)]


def test_no_sale_counts_for_two_orders() -> None:
    """Two orders of four overlap, and four are sold. The first one was right and no other."""
    shop = Shop(there=0)
    shop.advised(4)
    shop.days(3)
    shop.advised(4)
    came = {7: [("advised-0", 4, 0)], 10: [("advised-3", 4, 0)]}
    assert shop.days(60, every=9, came=came) == [(42, True), (45, False)]


def test_what_never_came_teaches_nothing_and_what_came_is_judged_by_itself() -> None:
    called_off = Shop(there=0)
    called_off.advised(6)
    assert called_off.days(90, every=5, came={7: [("advised-0", 0, 6)]}) == []
    assert called_off.memory.watched() == {}
    # Two of six came and both sold. The other four could not.
    short = Shop(there=0)
    short.advised(6)
    assert short.days(90, every=5, came={7: [("advised-0", 2, 4)]}) == [(42, True)]


def test_a_size_that_did_not_run_out_did_not_need_what_was_left_out() -> None:
    shop = Shop(there=40)
    shop.told_not_to(6)
    assert shop.days(7 + AFTER_DAYS - 1, every=5) == []
    assert shop.days(7 + AFTER_DAYS, every=5) == [(42, True)]


def test_a_size_that_ran_out_and_was_missed_should_have_been_ordered() -> None:
    """It sold one every second day, and was gone after ten days with the box left out."""
    shop = Shop(there=5)
    shop.told_not_to(6)
    assert shop.days(60, every=2) == [(42, False)]
    # One that hardly sells was asked for by three whom the owner was told of.
    slow = Shop(there=1)
    slow.told_not_to(6)
    slow.days(20, every=20)
    slow.next_day(heard=2)
    slow.next_day(heard=1)
    assert slow.days(60) == [(42, False)]


def test_a_size_that_ran_out_with_no_sign_that_it_was_missed_says_nothing() -> None:
    shop = Shop(there=1)
    shop.told_not_to(6)
    assert shop.days(60, every=30) == []
    assert shop.memory.watched() == {}


def test_a_size_without_stock_before_the_box_would_have_come_says_nothing_yet() -> None:
    """Nothing the adviser kept them from could have been there on those days."""
    shop = Shop(there=2)
    shop.told_not_to(4, wait=20)
    found = shop.days(20 + AFTER_DAYS, every=1, came={20: [("by-the-owner", 60, 0)]})
    assert found == [(55, True)]


def test_a_shoe_the_owner_gave_up_on_is_empty_because_they_want_it_to_be() -> None:
    shop = Shop(there=5)
    shop.told_not_to(6)
    shop.days(12, every=2)
    assert shop.days(60, given_up=True) == []


def test_one_thing_left_out_is_not_counted_every_evening_anew() -> None:
    shop = Shop(there=40)
    for _ in range(20):
        shop.told_not_to(6)
        shop.next_day()
    assert shop.days(60, every=5) == [(42, True)]


def test_a_pair_that_came_back_is_sold_again_before_the_advised_ones() -> None:
    shop = Shop(there=0)
    shop.advised(2)
    shop.next_day(0, [("advised-0", 2, 0)])
    shop.next_day(back=3)
    assert shop.days(60, every=10) == [(1 + AFTER_DAYS, False)]


def test_half_is_enough_and_one_is_the_least() -> None:
    assert [enough_of(units) for units in (1, 2, 3, 6, 7)] == [1, 1, 2, 3, 4]


def test_only_what_is_waited_for_is_watched() -> None:
    memory = Memory()
    memory.also_ordered(SIZE, "own", FIRST)
    assert memory.watched() == {}
