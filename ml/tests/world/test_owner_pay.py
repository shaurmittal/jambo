"""What an owner takes out of the shop to live on (ml/docs/world/OWNER-PAY.md)."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from statistics import mean, median

import pytest

from jambo_ml.simulate.world.buying import Line
from jambo_ml.simulate.world.core_styles import SeasonBuy
from jambo_ml.simulate.world.merchant import Snapshot, Terms
from jambo_ml.simulate.world.owner_pay import (
    JUDGES_AFTER_DAYS,
    KINDS,
    STOPS_IN_A_LOSS,
    OwnerPay,
    goes_home,
    more_for_a_season,
    opening_cents,
    over_cents,
    owner_pay,
    pay_tonight,
    shelves_short_cents,
    takes_nothing,
    weekly_spending,
)

D = date(2026, 1, 5)
STEADY = OwnerPay(
    kind="steady",
    pay_cents=300_000,
    pay_day=10,
    home_on=((1, 20), (5, 1)),
    cushion_weeks=4.0,
    more_stock=1.0,
)
AS_IT_COMES = replace(STEADY, kind="as it comes")
INTO_STOCK = replace(STEADY, kind="into stock", home_on=(), more_stock=1.5)
OWNERS = [owner_pay(seed, f"store-{n}", 1_000_000) for seed in range(20) for n in range(200)]
YEARS = [D + timedelta(n) for n in range(3650)]


# --- Who the owners are ---


def test_an_owner_takes_what_a_person_lives_on() -> None:
    rich = [owner_pay(seed, f"store-{n}", 1e9) for seed in range(20) for n in range(200)]
    pays = [owner.pay_cents for owner in rich if owner.pay_cents]
    assert 1 - len(pays) / len(rich) == pytest.approx(0.1, abs=0.02)
    assert 99_000 <= min(pays) < 101_000 and 1_490_000 < max(pays) <= 1_500_000
    # Half take less than 3,900 dollars a month.
    assert median(pays) == pytest.approx(387_000, rel=0.05)
    assert all(cents % 1000 == 0 for cents in pays)
    # It does not grow with the shop, and never is more than the plan leaves.
    assert [owner.pay_cents for owner in rich[:200]] == [
        owner_pay(0, f"store-{n}", 5e9).pay_cents for n in range(200)
    ]
    for owner, small in zip(rich, OWNERS, strict=True):
        assert small.pay_cents == min(owner.pay_cents, 1_000_000)
    assert owner_pay(42, "store-1", 0).pay_cents == owner_pay(42, "store-1", -5e6).pay_cents == 0


def test_there_are_three_kinds_and_each_does_as_it_says() -> None:
    kinds = Counter(owner.kind for owner in OWNERS)
    for kind, share in KINDS.items():
        assert kinds[kind] / len(OWNERS) == pytest.approx(share, abs=0.03)
    for owner in OWNERS:
        stock = owner.kind == "into stock"
        assert (owner.home_on == ()) == stock
        assert 1.1 <= owner.more_stock <= 1.6 if stock else owner.more_stock == 1


def test_what_is_over_goes_home_once_or_twice_a_year() -> None:
    homes = [owner.home_on for owner in OWNERS if owner.home_on]
    assert mean(len(days) == 2 for days in homes) == pytest.approx(0.25, abs=0.03)
    days = [day for one in homes for day in one]
    holidays = [day for day in days if day <= (2, 28)]
    taxes = [day for day in days if day > (2, 28)]
    assert (min(holidays), max(holidays)) == ((1, 10), (2, 28))
    assert (min(taxes), max(taxes)) == ((4, 16), (5, 31))
    assert len(holidays) / len(homes) == pytest.approx(0.75, abs=0.03)


def test_half_of_the_owners_keep_less_than_four_weeks() -> None:
    cushions = [owner.cushion_weeks for owner in OWNERS]
    assert 1 <= min(cushions) < 1.05 and 15.5 < max(cushions) <= 16
    assert median(cushions) == pytest.approx(4, abs=0.3)
    assert {owner.pay_day for owner in OWNERS} == set(range(1, 29))


def test_an_owner_is_the_same_all_run() -> None:
    assert owner_pay(42, "store-1", 1e6) == owner_pay(42, "store-1", 1e6)
    assert owner_pay(42, "store-1", 1e6) != owner_pay(7, "store-1", 1e6)
    with pytest.raises(ValueError, match="missing store"):
        owner_pay(42, " ", 1e6)
    with pytest.raises(ValueError, match="a sum in cents"):
        owner_pay(42, "store-1", float("nan"))


# --- The first day ---


def test_the_first_day_has_the_cushion_and_what_the_shelves_are_short_of() -> None:
    def opens(stock: int, day: date = date(2026, 7, 1)) -> int:
        return opening_cents(STEADY, day, goods_cents=100, bills_cents=50, stock_cents=stock)

    # Four weeks of 150. Twenty weeks of goods are 2,000.
    assert opens(2000) == opens(9999) == 600
    assert opens(500) == 600 + 1500
    # After the holidays the bank is fuller, and only the bank.
    assert opens(500, D) == 1020 + 1500
    fuller = [day for day in YEARS[:365] if opens(2000, day) == 1020]
    assert min(fuller) == D and date(2026, 2, 15) in fuller and date(2026, 12, 26) in fuller
    assert date(2026, 2, 16) not in fuller and date(2026, 12, 25) not in fuller
    # Who takes money as it comes has none lying there for the shelves.
    has_taken = replace(AS_IT_COMES, cushion_weeks=STEADY.cushion_weeks)
    week = {"goods_cents": 100, "bills_cents": 50}
    assert opening_cents(has_taken, date(2026, 7, 1), stock_cents=500, **week) == 600
    # A new opening has spent it on the opening stock, and had no holidays before.
    assert opening_cents(STEADY, D, stock_cents=500, is_new=True, **week) == 600
    with pytest.raises(ValueError, match="a week costs"):
        opening_cents(STEADY, D, goods_cents=-1, bills_cents=0, stock_cents=0)


# --- The pay ---


def paid(day: date, cash: int, rule: OwnerPay = STEADY, share: float = 1.0, name: str = "s") -> int:
    """600 dollars are owed, 200 of them late, and a month of rent and wages is 400."""
    return pay_tonight(
        rule,
        42,
        name,
        day,
        cash_cents=cash,
        late_cents=20_000,
        owed_cents=60_000,
        a_month_cents=40_000,
        share=share,
    )


@pytest.mark.parametrize("rule", [STEADY, INTO_STOCK])
def test_a_steady_pay_comes_once_a_month_and_comes_last(rule: OwnerPay) -> None:
    on = [day for day in YEARS[:365] if paid(day, 10**9, rule)]
    assert len(on) == 12 and {day.day for day in on} == {10}
    day = date(2026, 3, 10)
    assert paid(day, 400_000, rule) == paid(day, 400_001, rule) == 300_000
    assert paid(day, 101_234, rule) == 1_234
    assert paid(day, 100_000, rule) == paid(day, -1, rule) == 0


def test_who_takes_it_as_it_comes_takes_more_and_forgets_the_bills() -> None:
    taken = {day: cents for day in YEARS if (cents := paid(day, 10**9, AS_IT_COMES))}
    assert len(taken) / len(YEARS) == pytest.approx(1 / 30, abs=0.01)
    assert 90_000 <= min(taken.values()) and max(taken.values()) <= 750_000
    assert mean(taken.values()) == pytest.approx(300_000 * 1.4, rel=0.1)
    assert len({day.day for day in taken}) > 20
    day = max(taken, key=taken.__getitem__)
    assert paid(day, 100_000, AS_IT_COMES) == 80_000
    assert paid(day, 20_000, AS_IT_COMES) == 0
    # Another shop has other days.
    assert taken.keys() != {day for day in YEARS if paid(day, 10**9, AS_IT_COMES, name="t")}


def test_who_cuts_their_pay_gets_that_much_less() -> None:
    day = date(2026, 3, 10)
    assert paid(day, 10**9, share=0.4) == 120_000
    assert paid(day, 10**9, share=0) == 0
    whole, half = (
        sum(paid(day, 10**9, AS_IT_COMES, share) for day in YEARS) for share in (1.0, 0.5)
    )
    assert half == pytest.approx(whole / 2, rel=0.001)
    with pytest.raises(ValueError, match="impossible pay or bills"):
        paid(day, 1, share=1.1)
    with pytest.raises(ValueError, match="impossible pay or bills"):
        pay_tonight(STEADY, 1, "s", day, cash_cents=1, late_cents=2, owed_cents=1, a_month_cents=0)


# --- What is over ---


def test_a_week_is_what_was_paid_and_before_that_what_was_planned() -> None:
    assert weekly_spending(1300, 91, planned_cents=999) == pytest.approx(100)
    assert weekly_spending(0, 0, planned_cents=70) == pytest.approx(70)
    # 13 days of 20 a day, and 78 of the planned 10.
    assert weekly_spending(260, 13, planned_cents=70) == pytest.approx((260 + 780) / 13)
    with pytest.raises(ValueError, match="impossible spending"):
        weekly_spending(1, 92, planned_cents=1)


def over(rule: OwnerPay, cash: int, shelves: int = 0) -> int:
    return over_cents(
        rule,
        cash_cents=cash,
        late_cents=50,
        owed_cents=200,
        on_order_cents=300,
        a_week_cents=100,
        shelves_cents=shelves,
    )


def test_the_cushion_and_all_that_is_promised_stay_in_the_bank() -> None:
    assert over(STEADY, 1000) == over(INTO_STOCK, 1000) == 100
    assert over(STEADY, 900) == over(STEADY, -900) == 0
    assert over(AS_IT_COMES, 1000) == 550
    with pytest.raises(ValueError, match="impossible bills"):
        over_cents(
            STEADY, cash_cents=1, late_cents=2, owed_cents=1, on_order_cents=0, a_week_cents=1
        )


def test_what_the_shelves_are_short_of_is_not_over() -> None:
    assert shelves_short_cents(goods_cents=100, stock_cents=1500) == 500
    assert shelves_short_cents(goods_cents=100, stock_cents=2500) == 0
    assert over(STEADY, 1000, 60) == over(INTO_STOCK, 1000, 60) == 40
    assert over(AS_IT_COMES, 1000, 60) == 550
    with pytest.raises(ValueError, match="impossible bills"):
        over(STEADY, 1000, -1)
    with pytest.raises(ValueError, match="a week costs"):
        shelves_short_cents(goods_cents=-1, stock_cents=0)


@pytest.mark.parametrize("stock", [0, 100_000, 900_000])
def test_of_the_opening_money_only_what_christmas_left_is_over(stock: int) -> None:
    def over_on(first_day: date) -> int:
        a_week = {"goods_cents": 20_000, "stock_cents": stock}
        return over_cents(
            STEADY,
            cash_cents=opening_cents(STEADY, first_day, bills_cents=5_000, **a_week),
            late_cents=0,
            owed_cents=0,
            on_order_cents=0,
            a_week_cents=25_000,
            shelves_cents=shelves_short_cents(**a_week),
        )

    assert over_on(date(2026, 6, 1)) == 0
    assert over_on(date(2026, 1, 5)) == round(STEADY.cushion_weeks * 0.7 * 25_000)


def test_it_goes_home_on_the_owners_own_days_of_every_year() -> None:
    days = [day for day in YEARS[:730] if goes_home(STEADY, day)]
    assert days == [date(year, *day) for year in (2026, 2027) for day in ((1, 20), (5, 1))]
    assert not any(goes_home(INTO_STOCK, day) for day in YEARS[:365])


def test_or_into_a_deeper_buy_for_a_season() -> None:
    line = Line(Snapshot("s/a", D, 2, 0, 8, 0, 10**6), Terms(100))
    seasonal = replace(line, season=SeasonBuy(D + timedelta(40), 90, 0.8))
    more = more_for_a_season(INTO_STOCK, seasonal, 1)
    assert more.season.depth == pytest.approx(1.2)
    assert replace(more, season=seasonal.season) == seasonal
    # Not without money, not by others, and not for a refill.
    assert more_for_a_season(INTO_STOCK, seasonal, 0) == seasonal
    assert more_for_a_season(STEADY, seasonal, 1) == seasonal
    assert more_for_a_season(INTO_STOCK, line, 1) == line


def test_most_owners_take_nothing_after_months_at_a_loss() -> None:
    drawn = [owner_pay(seed, f"s{n}", 1e9) for seed in range(20) for n in range(200)]
    looks = [rule.stops_in_a_loss for rule in drawn if rule.kind != "as it comes"]
    assert mean(looks) == pytest.approx(STOPS_IN_A_LOSS, abs=0.03)
    # Who takes it as it comes looks at no books.
    assert not any(rule.stops_in_a_loss for rule in drawn if rule.kind == "as it comes")
    # It leans on nothing else that is drawn.
    paid = [rule.pay_cents > 390_000 for rule in drawn if rule.stops_in_a_loss]
    others = [
        rule.pay_cents > 390_000
        for rule in drawn
        if rule.kind != "as it comes" and not rule.stops_in_a_loss
    ]
    assert mean(paid) == pytest.approx(mean(others), abs=0.06)

    stops = next(rule for rule in drawn if rule.stops_in_a_loss)
    assert takes_nothing(stops, 91, -1) and takes_nothing(stops, JUDGES_AFTER_DAYS, -1)
    assert not takes_nothing(stops, 91, 0)
    # A slow start of the year is not a shop that loses money.
    assert not takes_nothing(stops, JUDGES_AFTER_DAYS - 1, -1_000_000)
    goes_on = replace(stops, stops_in_a_loss=False)
    assert not takes_nothing(goes_on, 91, -1_000_000)
    for days, left in ((92, 1), (-1, 1), (91, 1.5)):
        with pytest.raises(ValueError, match="impossible books"):
            takes_nothing(stops, days, left)


@pytest.mark.parametrize(
    "wrong",
    [
        {"kind": "rich"},
        {"pay_cents": -1},
        {"pay_cents": 1.5},
        {"pay_day": 0},
        {"pay_day": 29},
        {"home_on": ((13, 1),)},
        {"home_on": ((1, 0),)},
        {"cushion_weeks": -1.0},
        {"cushion_weeks": float("inf")},
        {"more_stock": 0.9},
        {"more_stock": True},
    ],
)
def test_what_cannot_be_is_refused(wrong: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="impossible pay"):
        replace(STEADY, **wrong)
