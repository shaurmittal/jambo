"""What a shop sends back to a brand, and what comes off its later bills for it."""

from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.brand_deals import (
    CREDIT_DAYS,
    BrandAccounts,
    UnsoldShoe,
    half_of,
    reach_the_step,
)
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.supplier_offers import LADDER, DealHabits, OfferHabits
from jambo_ml.simulate.world.supply import Order

DAY = timedelta(days=1)
TODAY = date(2026, 6, 1)
SUMMER, WINTER = date(2026, 7, 1), date(2026, 11, 1)
BRAND = OfferHabits(
    closeouts_a_year=0,
    closeout_off=(20, 60),
    ladder=LADDER,
    swap_yes=1.0,
    swap_percent=120,
    swap_most_percent=20,
    return_days=60,
    return_fee_percent=15,
    return_fee_cents=0,
)
OWNER = DealHabits(takes_closeouts=True, weeks_of_closeout=10, stretch_percent=20, swap_after=26)
A_YEAR = {"nike": 10_000_000}
OLD = UnsoldShoe(
    "s-1/tan", "nike", (("v8", 4, 5000), ("v9", 6, 5000)), 26 * 7, ((date(2025, 9, 1), 10),)
)
NEW = UnsoldShoe("s-2/red", "nike", (("w8", 3, 4000),), 50, ((TODAY - 50 * DAY, 12),))


def accounts(brand: OfferHabits = BRAND, **options: bool) -> BrandAccounts:
    return BrandAccounts(42, "store-1", OWNER, {"nike": brand}, **options)


def ask(held: BrandAccounts, shoes: list[UnsoldShoe], today: date = TODAY, **options: object):  # noqa: ANN201
    given = {"bought_a_year": A_YEAR, "standing": {}} | options
    return held.ask(today, shoes, **given)


# --- What goes back ---


def test_a_shoe_that_nobody_buys_goes_back_whole() -> None:
    asked = ask(accounts(), [OLD])
    assert [(one.kind, one.variant_id, one.units, one.agreed) for one in asked] == [
        ("swap", "v8", 4, True),
        ("swap", "v9", 6, True),
    ]


def test_an_owner_waits_their_own_weeks_and_asks_for_no_few_pairs() -> None:
    assert not ask(accounts(), [replace(OLD, quiet_days=26 * 7 - 1)])
    assert not ask(accounts(), [replace(OLD, sizes=(("v8", 5, 5000),))])
    assert ask(accounts(), [replace(OLD, sizes=(("v8", 6, 5000),))])


def test_a_brand_is_asked_once_in_half_a_year_also_when_it_refused() -> None:
    held = accounts(replace(BRAND, swap_yes=0.0))
    first = ask(held, [OLD])
    assert first and not any(one.agreed for one in first)
    assert not ask(held, [OLD], TODAY + DAY)
    assert ask(held, [OLD], date(2026, 7, 1))


def test_a_brand_takes_whole_shoes_as_far_as_it_has_room() -> None:
    other = replace(OLD, item="s-3/blue", sizes=(("x8", 6, 1000),))
    # A fifth of 2,000 dollars is 400: the dear shoe costs 500, and the cheap one 60.
    asked = ask(accounts(), [other, OLD], bought_a_year={"nike": 200_000})
    assert {one.variant_id: one.agreed for one in asked} == {"v8": False, "v9": False, "x8": True}


def test_the_dearest_shoe_goes_first_and_takes_the_room() -> None:
    shoes = [replace(OLD, item=f"s-{n}", sizes=((f"{n}", 6, cents),)) for n, cents in SOME]
    # The room is 400 dollars: 360 fit, then not 300, not 60, and 30.
    asked = ask(accounts(), shoes, bought_a_year={"nike": 200_000})
    assert [(one.variant_id, one.agreed) for one in asked] == [
        ("c", True),
        ("b", False),
        ("a", False),
        ("d", True),
    ]
    held = accounts()
    ask(held, shoes, bought_a_year={"nike": 200_000})
    assert held.left(TODAY + DAY, "c", 6) and not held.left(TODAY + DAY, "b", 6)


SOME = (("a", 1000), ("b", 5000), ("c", 6000), ("d", 500))


def test_a_shoe_goes_back_one_way_and_not_two() -> None:
    both = replace(NEW, sizes=(("w8", 7, 4000),), quiet_days=50)
    eager = replace(OWNER, swap_after=5)
    held = BrandAccounts(42, "store-1", eager, {"nike": BRAND})
    assert [one.kind for one in ask(held, [both])] == ["return"]


def test_who_has_not_paid_sends_nothing_back() -> None:
    assert not ask(accounts(), [OLD, NEW], standing={"nike": "cash"})


def test_a_new_shoe_that_does_not_sell_goes_back_before_the_last_day() -> None:
    def kinds(days: int, **changes: object) -> set[str]:
        shoe = replace(NEW, quiet_days=days, boxes=((TODAY - days * DAY, 12),), **changes)
        return {one.kind for one in ask(accounts(), [shoe])}

    assert kinds(46) == kinds(60) == {"return"}
    assert kinds(45) == kinds(61) == set()
    assert {one.kind for one in ask(accounts(), [replace(NEW, quiet_days=27)])} == set()
    assert not ask(accounts(replace(BRAND, return_days=None)), [NEW])


def test_pairs_that_came_too_long_ago_do_not_go_back_with_the_new_ones() -> None:
    came = ((TODAY - 300 * DAY, 5), (TODAY - 50 * DAY, 2))
    assert not ask(accounts(), [replace(NEW, boxes=came)]), "3 are there, and only 2 are new"
    assert not ask(accounts(), [replace(NEW, boxes=())]), "the shop opened with them"
    assert ask(accounts(), [replace(NEW, boxes=((TODAY - 300 * DAY, 5), (TODAY - 50 * DAY, 3)))])


def test_without_the_setting_nothing_goes_back() -> None:
    assert not ask(accounts(sends_back=False), [OLD, NEW])


# --- What comes off later bills ---


def after_a_swap() -> BrandAccounts:
    held = accounts()
    ask(held, [OLD])
    # What counts is what was really there: one pair fewer than the record said.
    assert held.left(TODAY + DAY, "v8", 4) and held.left(TODAY + DAY, "v9", 5)
    return held


def test_the_credit_of_a_swap_needs_a_larger_order() -> None:
    held, later = after_a_swap(), TODAY + 30 * DAY
    # 9 pairs at 50 dollars are 450, and every 120 of a later order takes 100 of it.
    held.bill("b-1", "nike", "o-1", TODAY + 2 * DAY, 24_000)
    assert held.credit("b-1", 24_000, later) == 20_000
    assert held.credit("b-1", 4_000, later + DAY) == 0, "once for each bill"
    held.bill("b-2", "nike", "o-2", TODAY + 2 * DAY, 100_000)
    assert held.credit("b-2", 100_000, later) == 25_000
    held.bill("b-3", "nike", "o-3", TODAY + 2 * DAY, 100_000)
    assert held.credit("b-3", 100_000, later) == 0


def test_what_was_ordered_before_the_swap_does_not_count_and_the_credit_ends() -> None:
    held = after_a_swap()
    held.bill("b-1", "nike", "o-1", TODAY, 100_000)
    assert held.credit("b-1", 100_000, TODAY + 9 * DAY) == 0
    last = TODAY + DAY + CREDIT_DAYS * DAY
    held.bill("b-2", "nike", "o-2", last, 12_000)
    held.bill("b-3", "nike", "o-3", last + DAY, 12_000)
    assert held.credit("b-2", 12_000, last) == 10_000
    assert held.credit("b-3", 12_000, last + DAY) == 0


def test_two_credits_share_one_bill() -> None:
    held = BrandAccounts(42, "store-1", OWNER, {"nike": BRAND})
    ask(held, [OLD, NEW])
    for variant, units in (("v8", 4), ("v9", 6), ("w8", 3)):
        assert held.left(TODAY + DAY, variant, units)
    held.book("o-1", "nike", SUMMER, 350_000)
    held.bill("b-1", "nike", "o-1", TODAY + 2 * DAY, 30_000)
    # 600 off for booking, 10,200 from the return, and of the 19,200 left a swap pays 100 of 120.
    assert held.credit("b-1", 30_000, TODAY + 9 * DAY) == 600 + 10_200 + 16_000


def test_a_swap_does_not_count_an_order_of_the_same_evening() -> None:
    held = after_a_swap()
    held.bill("b-1", "nike", "o-1", TODAY + DAY, 12_000)
    assert held.credit("b-1", 12_000, TODAY + 9 * DAY) == 0


def test_a_return_comes_off_any_bill_of_that_brand_less_its_fee() -> None:
    held = BrandAccounts(42, "store-1", OWNER, {"nike": BRAND, "puma": BRAND})
    ask(held, [NEW])
    assert held.left(TODAY + DAY, "w8", 3)
    held.bill("p-1", "puma", "o-1", TODAY, 50_000)
    assert held.credit("p-1", 50_000, TODAY + DAY) == 0
    held.bill("b-1", "nike", "o-2", TODAY - DAY, 4_000)
    assert held.credit("b-1", 4_000, TODAY + DAY) == 4_000
    held.bill("b-2", "nike", "o-3", TODAY - DAY, 50_000)
    assert held.credit("b-2", 50_000, TODAY + DAY) == 3 * 3400 - 4_000


def test_what_leaves_for_another_reason_is_not_the_brands() -> None:
    held = accounts()
    ask(held, [OLD])
    assert not held.left(TODAY + DAY, "somebody", 4)
    assert held.left(TODAY + DAY, "v8", 4)
    assert not held.left(TODAY + 2 * DAY, "v8", 4), "it went back once"


def test_a_credit_is_never_more_than_what_is_still_to_pay() -> None:
    held = accounts()
    held.book("o-1", "nike", SUMMER, 4_000_000)
    held.bill("b-1", "nike", "o-1", TODAY, 4_000_000)
    assert held.credit("b-1", 1_000, TODAY) == 1_000
    assert held.credit("unknown", 1_000, TODAY) == 0


# --- Booking early ---


def test_all_orders_of_half_a_year_with_one_brand_are_one_booking() -> None:
    assert half_of(date(2026, 6, 30)) != half_of(SUMMER) == half_of(WINTER)
    held = accounts()
    held.book("o-1", "nike", SUMMER, 600_000)
    held.book("o-2", "nike", WINTER, 450_000)
    held.book("o-3", "nike", date(2027, 2, 1), 9_000_000)
    assert held.bill("b-1", "nike", "o-1", TODAY, 300_000) == 30
    assert held.credit("b-1", 300_000, TODAY) == 12_000, "4 of 100 from 10,000 dollars"


def test_an_order_near_the_season_earns_nothing() -> None:
    held = accounts()
    held.book("o-1", "nike", SUMMER, 5_000_000)
    assert held.bill("b-1", "nike", "refill", TODAY, 300_000) is None
    assert held.credit("b-1", 300_000, TODAY) == 0


def test_a_booking_needs_the_setting_the_ladder_and_a_good_name() -> None:
    for held, standing in (
        (accounts(books_early=False), "credit"),
        (accounts(replace(BRAND, ladder=())), "credit"),
        (accounts(), "cash"),
    ):
        held.book("o-1", "nike", SUMMER, 5_000_000)
        assert held.bill("b-1", "nike", "o-1", TODAY, 300_000, standing=standing) is None
        assert held.credit("b-1", 300_000, TODAY) == 0


def orders(*units: int, pack: int = 1) -> list[Order]:
    terms = Terms(5000, pack=pack, minimum=pack, lead_days=150)
    return [Order(f"o-{n}", f"v-{n}", TODAY, u, terms) for n, u in enumerate(units)]


def test_an_owner_adds_pairs_to_reach_a_step_the_largest_orders_first() -> None:
    # 60 pairs are 3,000 dollars, and 10 more are the first step.
    more = reach_the_step(OWNER, LADDER, 0, orders(40, 20))
    assert [order.units for order in more] == [45, 25]
    assert [order.units for order in reach_the_step(OWNER, LADDER, 0, orders(40, 17))] == [40, 17]
    assert [o.units for o in reach_the_step(OWNER, LADDER, 50_000, orders(40, 20))] == [40, 20]


def test_pairs_are_added_in_whole_packs() -> None:
    more = reach_the_step(OWNER, LADDER, 0, orders(36, 24, pack=12))
    assert [order.units for order in more] == [48, 24]
    assert reach_the_step(OWNER, LADDER, 0, []) == ()


def test_what_was_booked_before_counts_for_the_next_step() -> None:
    held = accounts()
    held.book("old", "nike", SUMMER, 50_000)

    def units(held: BrandAccounts, starts: date = WINTER, standing: str = "credit") -> int:
        sent = held.fill_up("nike", starts, orders(40, 10), standing=standing)
        return sum(order.units for order in sent)

    assert units(held) == 60, "500 and 2,500 dollars are 500 short of the first step"
    assert units(held, date(2027, 1, 1)) == 50
    assert units(held, standing="cash") == units(accounts(books_early=False)) == 50


def test_an_impossible_shoe_is_refused() -> None:
    with pytest.raises(ValueError):
        replace(OLD, sizes=(("v8", 0, 5000),))
