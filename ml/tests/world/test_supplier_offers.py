"""What a brand offers its shops: closeouts, a price for booking early, swaps and returns."""

import ast
import inspect
from dataclasses import replace
from datetime import date, timedelta
from statistics import mean, median

import pytest

from jambo_ml.simulate.world import supplier_offers
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.supplier_offers import (
    CLOSEOUT_OFF,
    LADDER,
    NOTHING_OFF,
    RETURNS,
    SWAP_YES,
    BookingOffer,
    Closeout,
    Deal,
    DealHabits,
    OfferHabits,
    booked_step,
    booking_offer,
    closeout_orders,
    closeout_sizes,
    closeout_style,
    closeouts_open,
    deal_habits,
    fill_up_to,
    offer_habits,
    return_credit,
    still_discounted,
    swap_answer,
    swap_deal,
    with_percent_off,
)

DAY = timedelta(days=1)
TODAY = date(2026, 6, 1)
BRAND = OfferHabits(
    closeouts_a_year=6,
    closeout_off=(20, 60),
    ladder=LADDER,
    swap_yes=0.25,
    swap_percent=120,
    swap_most_percent=20,
    return_days=60,
    return_fee_percent=15,
    return_fee_cents=0,
)
OFFER = Closeout("supplier-1/2026-06", "supplier-1", TODAY, TODAY + 7 * DAY, 40, 10)
OWNER = DealHabits(takes_closeouts=True, weeks_of_closeout=10, stretch_percent=20, swap_after=26)
MANY = [offer_habits(42, f"supplier-{n}") for n in range(3000)]


def seen(first: date, days: int, seed: int = 42, supplier: str = "supplier-1") -> list[Closeout]:
    habits = replace(BRAND, closeouts_a_year=12)
    return [
        offer
        for n in range(days)
        for offer in closeouts_open(seed, supplier, habits, first + n * DAY)
    ]


# --- Who offers what ---


def test_a_brand_draws_once_and_in_the_ranges_of_the_evidence() -> None:
    assert MANY == [offer_habits(42, f"supplier-{n}") for n in range(3000)]
    assert offer_habits(42, "supplier-1") != offer_habits(43, "supplier-1")
    low, usual, high = SWAP_YES
    chances = [brand.swap_yes for brand in MANY]
    assert low <= min(chances) and max(chances) <= high
    assert mean(chances) == pytest.approx((low + usual + high) / 3, abs=0.01)
    assert 0.1 < mean(brand.return_days is not None for brand in MANY) < 0.3
    assert mean(brand.return_days is not None for brand in MANY) == pytest.approx(RETURNS, abs=0.03)
    ladders = [brand.ladder for brand in MANY if brand.ladder]
    firsts = [ladder[0].from_cents for ladder in ladders]
    assert 175_000 <= min(firsts) < 200_000 and 500_000 < max(firsts) <= 525_000
    assert all(ladder[3].from_cents > 8 * ladder[0].from_cents for ladder in ladders)
    assert any(not brand.ladder for brand in MANY) and any(brand.ladder for brand in MANY)
    assert any(brand.closeouts_a_year == 0 for brand in MANY)


def test_a_brand_with_returns_takes_one_kind_of_fee() -> None:
    fees = {(b.return_fee_percent, b.return_fee_cents) for b in MANY if b.return_days is not None}
    assert fees == {(15, 0), (0, 400)}


@pytest.mark.parametrize(
    "wrong",
    [
        {"closeouts_a_year": -1},
        {"closeouts_a_year": 13},
        {"closeout_off": (60, 20)},
        {"closeout_off": (0, 100)},
        {"swap_yes": 1.1},
        {"swap_percent": 90},
        {"swap_most_percent": 101},
        {"return_days": 0},
        {"return_fee_percent": 101},
        {"return_fee_cents": -1},
        {"ladder": (LADDER[1], LADDER[0])},
    ],
)
def test_impossible_brands_are_refused(wrong: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        replace(BRAND, **wrong)


def test_a_missing_name_is_refused() -> None:
    for draw in (offer_habits, deal_habits):
        with pytest.raises(ValueError):
            draw(42, " ")


# --- Closeouts and their deadline ---


def test_a_closeout_is_open_from_the_day_it_is_shown_until_its_deadline() -> None:
    offers = {offer.offer_id: offer for offer in seen(date(2026, 1, 1), 365)}
    assert len(offers) == 12
    for offer in offers.values():
        days = [
            day
            for n in range(-3, 40)
            if offer
            in closeouts_open(
                42,
                offer.supplier_id,
                replace(BRAND, closeouts_a_year=12),
                day := offer.shown + n * DAY,
            )
        ]
        assert days == [offer.shown + n * DAY for n in range((offer.until - offer.shown).days + 1)]


def test_what_is_open_today_does_not_depend_on_when_one_began_to_look() -> None:
    late = [offer for offer in seen(date(2026, 3, 1), 30)]
    whole = [offer for offer in seen(date(2026, 1, 1), 89) if offer.until >= date(2026, 3, 1)]
    assert set(late) == set(whole)


def test_brands_have_as_many_closeouts_as_they_draw_and_the_cut_is_as_deep() -> None:
    offers = {
        offer
        for n in range(60)
        for day in range(0, 365, 3)
        for offer in closeouts_open(1, f"s-{n}", BRAND, date(2026, 1, 1) + day * DAY)
    }
    assert 5 < len(offers) / 60 < 7
    low, _, high = CLOSEOUT_OFF
    cuts = [offer.percent_off for offer in offers]
    assert low <= min(cuts) < 30 and 50 < max(cuts) <= high
    assert mean(cuts) == pytest.approx(40, abs=2)
    assert not closeouts_open(1, "s-1", replace(BRAND, closeouts_a_year=0), TODAY)


def test_the_run_of_sizes_is_broken_and_the_ends_are_left() -> None:
    sizes = [f"size-{n}" for n in range(9)]
    offers = [replace(OFFER, offer_id=f"offer-{n}") for n in range(600)]
    left = [closeout_sizes(1, "store-1", offer, sizes) for offer in offers]
    share = [mean(size in found for found in left) for size in sizes]
    assert share[0] > 0.8 and share[-1] > 0.8 and share[4] < 0.45
    assert all(0 < units <= 6 for found in left for units in found.values())
    assert mean(len(found) == 9 for found in left) < 0.05, "a whole run is rare"
    assert left[0] == closeout_sizes(1, "store-1", offers[0], sizes)
    assert left != [closeout_sizes(1, "store-2", offer, sizes) for offer in offers]


def test_a_single_size_can_be_in_a_closeout() -> None:
    offers = [replace(OFFER, offer_id=f"offer-{n}") for n in range(50)]
    assert any(closeout_sizes(1, "store-1", offer, ["one size"]) for offer in offers)
    assert closeout_sizes(1, "store-1", OFFER, []) == {}


def test_another_shoe_on_the_list_does_not_change_which_one_is_on_offer() -> None:
    styles = [f"style-{n}" for n in range(20)]
    offers = [replace(OFFER, offer_id=f"offer-{n}") for n in range(400)]
    before = [closeout_style(1, offer, styles) for offer in offers]
    after = [closeout_style(1, offer, [*reversed(styles), "new"]) for offer in offers]
    changed = [(b, a) for b, a in zip(before, after, strict=True) if a != b]
    assert all(a == "new" for _, a in changed)
    assert 0 < len(changed) < 50 and len(set(before)) == 20
    assert closeout_style(1, OFFER, []) is None


def test_an_owner_buys_what_they_think_they_can_sell_and_can_pay() -> None:
    left = {"8": 6, "9": 2, "10": 4}
    a_week = {"8": 0.3, "9": 1.0, "10": 0.0}
    cost = dict.fromkeys(left, 5000)
    have = {"8": 1}
    orders = closeout_orders(OWNER, OFFER, TODAY, left, a_week, have, cost, 1_000_000)
    # 0.3 a week for 10 weeks is 3, and 1 is there. Of the 9 only 2 are left, and nobody wants 10.
    assert orders == {"8": Deal(2, Terms(3000, lead_days=10)), "9": Deal(2, Terms(3000, 1, 1, 10))}
    exact = {"8": 0.29}
    many = closeout_orders(
        replace(OWNER, weeks_of_closeout=100), OFFER, TODAY, {"8": 40}, exact, {}, cost, 9**9
    )
    assert many["8"].units == 29, "0.29 times 100 is a hair less than 29 for a computer"
    tight = closeout_orders(OWNER, OFFER, TODAY, left, a_week, have, cost, 9_500)
    assert {size: deal.units for size, deal in tight.items()} == {"9": 2, "8": 1}


def test_a_closeout_is_not_for_everybody_and_not_after_its_deadline() -> None:
    arguments = {"8": 6}, {"8": 1.0}, {}, {"8": 5000}, 1_000_000
    assert closeout_orders(OWNER, OFFER, OFFER.until, *arguments)
    assert not closeout_orders(OWNER, OFFER, OFFER.until + DAY, *arguments)
    assert not closeout_orders(OWNER, OFFER, OFFER.shown - DAY, *arguments)
    not_so = replace(OWNER, takes_closeouts=False)
    assert not closeout_orders(not_so, OFFER, TODAY, *arguments)
    assert not closeout_orders(OWNER, OFFER, TODAY, *arguments, standing="cash")


# --- A better price for booking early ---


def booked(cents: int, placed: date = TODAY, standing: str = "credit"):  # noqa: ANN201
    offer = booking_offer(BRAND, TODAY + 200 * DAY, 180)
    assert offer == BookingOffer(until=TODAY + 20 * DAY, ladder=LADDER)
    return booked_step(offer, cents, placed, standing=standing)


def test_the_discount_goes_by_the_size_of_the_booking() -> None:
    found = [booked(cents * 100) for cents in (3499, 3500, 9999, 10_000, 15_000, 29_999, 99_999)]
    assert [step.percent_off for step in found] == [0, 2, 2, 4, 6, 6, 8]
    assert [step.net_days for step in found] == [None, 30, 30, 30, 45, 45, 60]


def test_after_the_deadline_or_with_a_late_bill_there_is_no_discount() -> None:
    assert booked(5_000_000, TODAY + 20 * DAY).percent_off == 8
    assert booked(5_000_000, TODAY + 21 * DAY) == NOTHING_OFF
    assert booked(5_000_000, standing="cash") == NOTHING_OFF
    assert booked(5_000_000, standing="stopped") == NOTHING_OFF


def test_a_brand_without_a_book_or_a_ladder_offers_nothing() -> None:
    assert booking_offer(BRAND, TODAY, None) is None
    assert booking_offer(replace(BRAND, ladder=()), TODAY, 180) is None
    assert booked_step(None, 5_000_000, TODAY) == NOTHING_OFF


def test_a_booking_that_is_changed_late_and_by_much_loses_its_discount() -> None:
    def holds(changed: int, days: int) -> bool:
        return still_discounted(booked=100, changed=changed, days_to_ship=days)

    assert holds(10, 45) and holds(10, 1) and holds(100, 46)
    assert not holds(11, 45) and not holds(11, 0)
    for wrong in ((0, 0, 1), (10, -1, 1)):
        with pytest.raises(ValueError):
            still_discounted(booked=wrong[0], changed=wrong[1], days_to_ship=wrong[2])


def test_some_owners_buy_more_to_reach_the_next_step() -> None:
    def goal(dollars: int) -> int:
        return fill_up_to(OWNER, LADDER, dollars * 100) // 100

    assert goal(3_000) == 3_500, "500 is less than a fifth of 3,000"
    assert goal(2_900) == 2_900, "600 is more"
    assert goal(8_500) == 10_000 and goal(30_000) == 30_000 and goal(3_500) == 3_500
    assert fill_up_to(replace(OWNER, stretch_percent=0), LADDER, 349_999) == 349_999
    assert fill_up_to(OWNER, (), 300_000) == 300_000


def test_a_price_is_whole_cents_and_never_nothing() -> None:
    assert with_percent_off(5000, 8) == 4600
    assert with_percent_off(5001, 8) == 4601, "rounded for the brand"
    assert with_percent_off(1, 60) == 1
    with pytest.raises(ValueError):
        with_percent_off(5000, 100)


# --- Swaps and returns ---


def test_a_brand_answers_once_in_half_a_year() -> None:
    def ask(day: date, store: str = "store-1", supplier: str = "supplier-1") -> bool:
        return swap_answer(42, supplier, store, replace(BRAND, swap_yes=0.5), day)

    for n in range(40):
        spring = {ask(date(2026, month, 5), f"store-{n}") for month in range(1, 7)}
        assert len(spring) == 1, "whoever asks every evening gets no other answer"
    answers = [ask(TODAY, f"store-{n}", f"supplier-{m}") for n in range(60) for m in range(30)]
    assert mean(answers) == pytest.approx(0.5, abs=0.04)
    autumn = [ask(date(2026, 9, 1), f"store-{n}") for n in range(60)]
    assert autumn != [ask(TODAY, f"store-{n}") for n in range(60)]
    always = replace(BRAND, swap_yes=1.0)
    assert swap_answer(42, "supplier-1", "store-1", always, TODAY)
    assert not swap_answer(42, "supplier-1", "store-1", always, TODAY, standing="cash")


def test_a_swap_needs_a_larger_order_than_what_goes_back() -> None:
    # Ten pairs at 50 dollars go back, and twelve have to be bought.
    deal = swap_deal(BRAND, wanted=[(10, 5000)], bought_a_year_cents=1_000_000)
    assert (deal.units, deal.credit_cents, deal.must_order_cents) == ((10,), 50_000, 60_000)
    # A brand takes back at most a fifth of what it sold the shop in a year.
    little = swap_deal(BRAND, wanted=[(10, 5000), (4, 1000)], bought_a_year_cents=100_000)
    assert (little.units, little.credit_cents, little.must_order_cents) == ((4, 0), 20_000, 24_000)
    assert swap_deal(BRAND, wanted=[(3, 5000)], bought_a_year_cents=0).units == (0,)


def test_a_return_costs_a_fee_and_has_a_deadline() -> None:
    came = TODAY - 60 * DAY
    assert return_credit(BRAND, 5000, came, TODAY) == 4250
    assert return_credit(BRAND, 5000, came, TODAY + DAY) is None
    each = replace(BRAND, return_fee_percent=0, return_fee_cents=400)
    assert return_credit(each, 5000, came, TODAY) == 4600
    assert return_credit(each, 300, came, TODAY) == 0
    assert return_credit(replace(BRAND, return_days=None), 5000, TODAY, TODAY) is None
    assert return_credit(BRAND, 5000, came, TODAY, standing="cash") is None
    with pytest.raises(ValueError):
        return_credit(BRAND, 5000, TODAY + DAY, TODAY)


# --- Owners, and the rules of the house ---


def test_every_owner_draws_once_and_they_differ() -> None:
    owners = [deal_habits(42, f"store-{n}") for n in range(1000)]
    assert owners == [deal_habits(42, f"store-{n}") for n in range(1000)]
    assert 0.6 < mean(owner.takes_closeouts for owner in owners) < 0.8
    assert min(o.stretch_percent for o in owners) == 0 < median(o.stretch_percent for o in owners)
    with pytest.raises(ValueError):
        replace(OWNER, weeks_of_closeout=0)


def test_the_rules_know_nothing_of_the_runtime_or_of_what_shoppers_will_want() -> None:
    tree = ast.parse(inspect.getsource(supplier_offers))
    imported = {node.module for node in ast.walk(tree) if isinstance(node, ast.ImportFrom)}
    assert {name for name in imported if name not in _PLAIN} == {"merchant", "supplier_credit"}


_PLAIN = {"collections.abc", "dataclasses", "datetime", "functools", "math", "random", "typing"}
