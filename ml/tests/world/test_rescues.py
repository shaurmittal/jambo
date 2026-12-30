"""Owners who try to save a shop that is running out of money (ml/docs/world/RESCUES.md)."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from math import inf
from statistics import mean

import pytest

from jambo_ml.simulate.world.buying import Line
from jambo_ml.simulate.world.core_styles import SeasonBuy
from jambo_ml.simulate.world.fixed_costs import FixedCosts
from jambo_ml.simulate.world.markdown_steps import Tagged
from jambo_ml.simulate.world.merchant import Snapshot, Terms
from jambo_ml.simulate.world.owner_types import OwnerType
from jambo_ml.simulate.world.range_drops import KEEPS, NEW_DAYS, RangeItem
from jambo_ml.simulate.world.rescues import (
    HARD,
    LASTING,
    QUICK,
    WAYS,
    Rescues,
    Trouble,
    bank_says_yes,
    cleared,
    closing_sale,
    loan,
    look,
    looks_at_the_bank,
    narrowed,
    rescues,
    sale_on_everything,
    shares,
    weekly_cents,
    weeks_left,
    what_to_buy,
)

D = date(2026, 6, 1)
RULE = Rescues(
    temper="when they must",
    look_every_days=28,
    short_weeks=3.0,
    bad_looks=4,
    at_once=1,
    waits_days=56,
    efforts=("sale", "loan", "freeze"),
    own_pay=0.5,
    loan_months=2.0,
    loan_payments=24,
    loan_interest=0.1,
    sale_bps=2500,
    sale_days=7,
    clears_after_days=30,
    clearing_bps=5000,
    narrows_by=0.2,
    season_cut=0.5,
    closes_on_purpose=True,
    closing_bps=4000,
    closing_days=35,
)
OWNERS = [rescues(seed, f"store-{n}") for seed in range(20) for n in range(200)]


def looks(
    rule: Rescues, seen: list[tuple[float, int]], was: Trouble | None = None, every: int = 28
) -> tuple[list[tuple[str, ...]], Trouble]:
    """What begins at each look, for what the owner sees at it: weeks of cash and what was left."""
    trouble, begun = was or Trouble(), []
    for n, (weeks, left) in enumerate(seen):
        trouble, begins = look(
            rule, trouble, D + timedelta(n * every), weeks=weeks, left_cents=left
        )
        begun.append(begins)
    return begun, trouble


# --- Who the owners are ---


def test_every_owner_has_a_few_efforts_and_nobody_has_all() -> None:
    for owner in OWNERS:
        quick = [effort for effort in owner.efforts if effort in QUICK]
        hard = [effort for effort in owner.efforts if effort in HARD]
        assert 1 <= len(quick) <= 2 and 1 <= len(hard) <= 3
        # The quick ones come first, for they need no hard talk.
        assert owner.efforts == (*quick, *hard)
    # No effort is anybody's favourite, and the order is each owner's own.
    counts = Counter(effort for owner in OWNERS for effort in owner.efforts)
    assert all(counts[effort] / len(OWNERS) == pytest.approx(3 / 6, abs=0.04) for effort in QUICK)
    assert all(counts[effort] / len(OWNERS) == pytest.approx(2 / 6, abs=0.04) for effort in HARD)
    assert mean(owner.efforts[0] == "sale" for owner in OWNERS) == pytest.approx(1 / 3, abs=0.04)


def test_each_temper_acts_as_it_says() -> None:
    for temper, way in WAYS.items():
        some = [owner for owner in OWNERS if owner.temper == temper]
        assert len(some) / len(OWNERS) == pytest.approx(way.share, abs=0.05)
        for owner in some:
            assert way.look_every_days[0] <= owner.look_every_days <= way.look_every_days[1]
            assert way.short_weeks[0] <= owner.short_weeks <= way.short_weeks[1]
            assert way.at_once[0] <= owner.at_once <= way.at_once[1]
            assert way.waits_days[0] <= owner.waits_days <= way.waits_days[1]
            if way.bad_months is None:
                assert owner.bad_looks is None
                continue
            # Never sooner than their months say, and at most one look later.
            days = owner.bad_looks * owner.look_every_days
            assert way.bad_months[0] * 30.4 <= days
            assert days <= way.bad_months[1] * 30.5 + owner.look_every_days
    assert {owner.bad_looks for owner in OWNERS if owner.temper == "paranoid"} == {1}


def test_an_owner_is_the_same_all_run_and_no_run_has_the_same_shares() -> None:
    assert rescues(42, "store-1") == rescues(42, "store-1") != rescues(7, "store-1")
    runs = [shares(seed) for seed in range(500)]
    assert all(sum(run.values()) == pytest.approx(1) for run in runs)
    for temper, way in WAYS.items():
        found = [run[temper] for run in runs]
        assert mean(found) == pytest.approx(way.share, abs=0.02)
        assert max(found) > 1.2 * min(found)
    with pytest.raises(ValueError, match="missing store"):
        rescues(42, " ")


def test_a_careful_owner_is_more_often_early_and_a_careless_one_late() -> None:
    names = [f"store-{n}" for n in range(1500)]
    careful, careless = (
        Counter(rescues(42, name, OwnerType(size)).temper for name in names) for size in (1.5, -1.5)
    )
    assert careful["early"] > 1.5 * careless["early"]
    assert careless["late"] > 1.5 * careful["late"]
    # Nothing else of them leans.
    one, two = (rescues(42, "store-1", OwnerType(size)) for size in (3.0, -3.0))
    assert one.efforts == two.efforts and one.loan_months == two.loan_months


# --- What they see ---


def test_an_owner_looks_every_so_many_days_and_not_on_the_first() -> None:
    days = [n for n in range(100) if looks_at_the_bank(RULE, D, D + timedelta(n))]
    assert days == [28, 56, 84]


def test_the_bills_of_a_usual_week() -> None:
    costs = FixedCosts(365_000, 1, 20_000, 14, 0, 0.0, 0.0, 0.0, 30)
    assert weekly_cents(costs) == pytest.approx(365_000 * 12 / 365 * 7 + 10_000)
    assert weekly_cents(costs, 36_500) == pytest.approx(401_500 * 12 / 365 * 7 + 10_000)


def test_what_is_late_goes_off_the_cash_first() -> None:
    assert weeks_left(cash_cents=1000, late_cents=0, a_week_cents=250) == 4
    assert weeks_left(cash_cents=1000, late_cents=500, a_week_cents=250) == 2
    assert weeks_left(cash_cents=100, late_cents=600, a_week_cents=250) == -2
    # Without rent and wages there is no end to it, unless something is late.
    assert weeks_left(cash_cents=0, late_cents=0, a_week_cents=0) == inf
    assert weeks_left(cash_cents=0, late_cents=1, a_week_cents=0) == -inf
    with pytest.raises(ValueError, match="impossible bills"):
        weeks_left(cash_cents=0, late_cents=-1, a_week_cents=1)


# --- When they act ---


def test_little_cash_is_enough_to_act_on() -> None:
    assert looks(RULE, [(3.0, 1)])[0] == [()]
    assert looks(RULE, [(2.9, 1)])[0] == [("sale",)]


def test_so_are_the_books_when_they_are_bad_often_enough_in_a_row() -> None:
    assert looks(RULE, [(50, -1)] * 4)[0] == [(), (), (), ("sale",)]
    # One good look in between, and the count begins again.
    assert looks(RULE, [(50, -1)] * 3 + [(50, 0)] + [(50, -1)] * 3)[0] == [()] * 7


def test_who_does_not_go_by_the_books_waits_until_a_bill_is_late() -> None:
    late = replace(RULE, temper="late", bad_looks=None, short_weeks=0.0)
    assert looks(late, [(0.0, -1)] * 20)[0] == [()] * 20
    assert looks(late, [(-0.1, 1)])[0] == [("sale",)]


def test_one_thing_after_the_other_in_the_owners_own_order() -> None:
    begun, trouble = looks(RULE, [(1, -1)] * 7)
    # They look every 28 days, and wait 56 for the last thing to work.
    assert begun == [("sale",), (), ("loan",), (), ("freeze",), (), ("sale",)]
    assert trouble.on == {"freeze"} and trouble.acting and trouble.closes is None


def test_who_panics_does_several_things_at_once_and_then_one_by_one() -> None:
    panics = replace(RULE, at_once=2, waits_days=28)
    assert looks(panics, [(1, -1)] * 3)[0] == [("sale", "loan"), ("freeze",), ("sale",)]


def test_a_sale_comes_three_times_at_most_and_then_some_give_up() -> None:
    begun, trouble = looks(RULE, [(1, -1)] * 15)
    assert [effort for one in begun for effort in one] == [
        "sale", "loan", "freeze", "sale", "close",
    ]  # fmt: skip
    # The list is spent after the fourth, but nobody closes a shop before half a year is over.
    assert begun[8] == ("close",) and begun[9:] == [()] * 6
    assert trouble.closes == D + timedelta(8 * 28 + 35)
    # Most go on until the landlord has waited too long.
    goes_on = replace(RULE, closes_on_purpose=False)
    begun, trouble = looks(goes_on, [(1, -1)] * 15)
    # A year after the first sale there may be one again.
    assert begun[10:] == [(), (), (), (), ("sale",)] and trouble.closes is None
    # Without a sale on the list there is none at the end either.
    without = replace(RULE, efforts=("loan", "freeze"))
    begun, _ = looks(without, [(1, -1)] * 8)
    # And nobody gives up before they have tried for half a year: 6 looks are 168 days, 7 are 196.
    assert begun == [("loan",), (), ("freeze",), (), (), (), (), ("close",)]


def test_two_good_looks_end_it() -> None:
    order = replace(RULE, efforts=("loan", "freeze", "clear"), waits_days=28)
    _, trouble = looks(order, [(1, -1)] * 3)
    assert trouble.on == {"freeze", "clear"}
    _, once = looks(order, [(9, 5)], trouble)
    assert once.on == {"freeze", "clear"} and once.acting
    _, half = looks(order, [(9, 5), (9, -5), (9, 5)], trouble)
    assert half.on == {"freeze", "clear"}
    _, over = looks(order, [(9, 5), (9, 5)], trouble)
    assert over == Trouble(calm_looks=2, begun=trouble.begun, stopped=D + timedelta(28))


def test_the_days_an_effort_begins_and_ends_are_the_mornings_after() -> None:
    order = replace(RULE, efforts=("narrow", "win back"), waits_days=28)
    _, trouble = looks(order, [(1, -1)] * 2)
    second = D + timedelta(28)
    assert trouble.since("win back") == (second + timedelta(1), None)
    assert trouble.since("freeze") == (None, None)
    for days, left in ((56, 5), (84, 5), (112, 5), (140, 5)):
        trouble, _ = look(order, trouble, D + timedelta(days), weeks=9.0, left_cents=left)
    # It ended on the second good look, and the later ones change nothing.
    assert trouble.since("win back") == (second + timedelta(1), D + timedelta(85))
    # A smaller range is made in one evening and does not end.
    assert trouble.since("narrow") == (D + timedelta(1), None)
    # The second time is a time of its own.
    for days in (250, 278):
        trouble, _ = look(order, trouble, D + timedelta(days), weeks=1.0, left_cents=-1)
    assert trouble.since("win back") == (D + timedelta(279), None)
    assert trouble.stopped == D + timedelta(84)


def test_nobody_closes_a_shop_that_has_money_or_that_was_doing_well_until_now() -> None:
    tried = Trouble(bad_looks=9, acting=True, acting_since=D - timedelta(182))
    nothing_left = replace(RULE, efforts=())
    assert look(nothing_left, tried, D, weeks=1.0, left_cents=-1)[1] == ("close",)
    # The books are bad, but there is money for more weeks than this owner worries about.
    rich, begins = look(nothing_left, tried, D, weeks=RULE.short_weeks, left_cents=-1)
    assert begins == () and rich.closes is None and rich.acting
    # So they begin the list again, which who is short of money does not.
    again = replace(tried, begun=(("freeze", D - timedelta(182)),))
    freezes = replace(RULE, efforts=("freeze",))
    assert look(freezes, again, D, weeks=99.0, left_cents=-1)[1] == ("freeze",)
    assert look(freezes, again, D, weeks=1.0, left_cents=-1)[1] == ("close",)
    # What they never tried comes first, unless it would do nothing.
    more = replace(RULE, efforts=("freeze", "narrow"))
    assert look(more, again, D, weeks=1.0, left_cents=-1)[1] == ("narrow",)
    assert look(more, again, D, weeks=1.0, left_cents=-1, cannot={"narrow"})[1] == ("close",)
    late = replace(tried, acting_since=D - timedelta(181))
    assert look(nothing_left, late, D, weeks=1.0, left_cents=-1)[1] == ()
    # After good months the count begins anew.
    calm, _ = look(RULE, replace(tried, calm_looks=1), D, weeks=99.0, left_cents=5)
    assert calm.acting_since is None and not calm.acting
    again, begins = look(RULE, calm, D + timedelta(400), weeks=1.0, left_cents=-1)
    assert begins and again.acting_since == D + timedelta(400)
    later, _ = look(RULE, again, D + timedelta(456), weeks=1.0, left_cents=-1)
    assert later.acting_since == D + timedelta(400)


def test_what_would_do_nothing_tonight_is_passed_over_and_comes_later() -> None:
    order = replace(RULE, efforts=("narrow", "loan"), waits_days=28, at_once=1)
    trouble, begins = look(order, Trouble(), D, weeks=1.0, left_cents=-1, cannot={"narrow"})
    assert begins == ("loan",)
    _, begins = look(order, trouble, D + timedelta(28), weeks=1.0, left_cents=-1)
    assert begins == ("narrow",)
    # Who can do nothing at all has not begun to save the shop.
    idle, begins = look(order, Trouble(), D, weeks=1.0, left_cents=-1, cannot={"narrow", "loan"})
    assert begins == () and idle.acting_since is None and not idle.acting
    # The sale at the end of the list too.
    sales = Trouble(acting=True, acting_since=D, begun=(("sale", D - timedelta(60)),))
    empty = replace(RULE, efforts=(), closes_on_purpose=False)
    assert look(empty, sales, D, weeks=1.0, left_cents=-1)[1] == ("sale",)
    assert look(empty, sales, D, weeks=1.0, left_cents=-1, cannot={"sale"})[1] == ()


def test_nobody_tries_the_same_again_for_half_a_year_and_no_bank_is_asked_twice() -> None:
    order = replace(RULE, efforts=("loan", "narrow", "clear"), waits_days=7, at_once=2)

    def begins(days: int, *begun: tuple[str, int], acting: bool = False) -> tuple[str, ...]:
        was = Trouble(acting=acting, begun=tuple((name, D + timedelta(n)) for name, n in begun))
        return look(order, was, D + timedelta(days), weeks=1.0, left_cents=-1)[1]

    # Two at once whenever it begins, and one at a time after that.
    assert begins(0) == ("loan", "narrow")
    assert begins(100, ("loan", 0), ("narrow", 0)) == ("clear",)
    assert begins(181, ("loan", 0), ("narrow", 0), ("clear", 100)) == ()
    assert begins(182, ("loan", 0), ("narrow", 0), ("clear", 100)) == ("narrow",)
    assert begins(400, ("loan", 0), ("narrow", 0), ("clear", 100)) == ("narrow", "clear")
    assert begins(400, ("loan", 0), ("narrow", 0), ("clear", 100), acting=True) == ("narrow",)
    # The days between two efforts count from the last trouble too.
    assert begins(106, ("narrow", 100)) == ()


def test_three_sales_a_year_and_no_more() -> None:
    order = replace(RULE, efforts=("sale",), waits_days=28, closes_on_purpose=False)
    begun, _ = looks(order, [(1, -1)] * 30)
    days = [28 * n for n, one in enumerate(begun) if one]
    assert days[:3] == [0, 28, 56] and days[3] >= 365
    assert all(sum(day - 365 < other <= day for other in days) <= 3 for day in days)


def test_nothing_begins_and_nothing_ends_while_the_shop_is_closing() -> None:
    closing = Trouble(bad_looks=9, on=frozenset({"freeze"}), closes=D + timedelta(30))
    assert looks(RULE, [(99, 99)] * 3, closing) == ([()] * 3, closing)


# --- What each effort does ---


def test_a_bank_says_no_more_often_to_a_shop_with_late_bills() -> None:
    names = [f"store-{n}" for n in range(4000)]
    usual = [bank_says_yes(42, name, D, late=False) for name in names]
    late = [bank_says_yes(42, name, D, late=True) for name in names]
    assert mean(usual) == pytest.approx(0.55, abs=0.03)
    assert mean(late) == pytest.approx(0.2, abs=0.03)
    # A late bill never turns a no into a yes.
    assert not any(b and not a for a, b in zip(usual, late, strict=True))


def test_a_loan_has_to_be_paid_back_with_more_than_was_lent() -> None:
    lent, due = loan(RULE, 100_000)
    assert (lent, due) == (200_000, 10_000)  # 2 months, and a tenth a year for two years on top
    assert loan(RULE, 0) == (0, 0)


def test_the_sales_begin_tomorrow_and_are_for_everything() -> None:
    sale, last = sale_on_everything(RULE, "s", D), closing_sale(RULE, "s", D)
    assert (sale.start, sale.stop, sale.bps) == (D + timedelta(1), D + timedelta(8), 2500)
    assert (last.start, last.stop, last.bps) == (D + timedelta(1), D + timedelta(36), 4000)
    assert sale.style is None and last.style is None
    # The last day of it is the evening on which the shop closes.
    closes = looks(
        replace(RULE, efforts=()), [(1, -1)], Trouble(acting=True, acting_since=D - timedelta(182))
    )[1].closes
    assert last.stop - timedelta(1) == closes


SEASON = SeasonBuy(D + timedelta(40), 90, 0.8)
SELLS = Line(Snapshot("s/a", D, 2, 0, 8, 0, 10**6), Terms(100))
QUIET = replace(SELLS, visible=replace(SELLS.visible, sold_28d=0, days_since_sale=60))
NEW = replace(QUIET, announced_launch=D + timedelta(40), season=SEASON)
COMES_BACK = replace(SELLS, season=SEASON)


def bought(on: set[str], line: Line, closing: bool = False) -> Line:
    return what_to_buy(RULE, frozenset(on), line, closing=closing)


def test_who_freezes_the_buying_refills_only_what_sells() -> None:
    assert bought({"freeze"}, SELLS) == SELLS
    assert bought({"freeze"}, QUIET).dropped and bought({"freeze"}, NEW).dropped
    assert bought({"freeze"}, COMES_BACK) == SELLS
    # What the owner had dropped stays so, also when it sells.
    assert bought({"freeze"}, replace(SELLS, dropped=True)).dropped
    # A shoe that was new once and sells is like any other.
    was_new = replace(SELLS, announced_launch=D - timedelta(90), launch_ordered=True)
    assert bought({"freeze"}, was_new) == was_new


def test_a_light_season_is_half_a_buy_and_no_other_change() -> None:
    assert bought({"light season"}, NEW).season.depth == pytest.approx(0.4)
    assert replace(bought({"light season"}, NEW), season=SEASON) == NEW
    assert bought({"light season"}, SELLS) == SELLS
    # Frozen is frozen.
    assert bought({"light season", "freeze"}, NEW).season is None


def test_who_closes_buys_nothing_and_who_does_neither_buys_as_before() -> None:
    for line in (SELLS, QUIET, NEW, COMES_BACK):
        closing = bought(set(), line, closing=True)
        assert closing.dropped and closing.season is None
        assert bought({"clear", "win back"}, line) == line


def ranged(name: str, sold: int, days: int = 91) -> RangeItem:
    return RangeItem(name, "blue", days, sold)


def test_a_smaller_range_loses_what_sells_least() -> None:
    items = [ranged(f"shoe-{n}", n) for n in range(20)]
    assert narrowed(RULE, items) == tuple((f"shoe-{n}", "blue") for n in range(4))
    # It goes by the pace and not by the pairs. Four in 13 weeks are slower than 3 in 8.
    other = [*items[:3], *items[5:], ranged("long-there", 4), ranged("short-there", 3, NEW_DAYS)]
    assert ("long-there", "blue") in narrowed(RULE, other)
    assert ("short-there", "blue") not in narrowed(RULE, other)
    # What is new stays.
    items[0] = ranged("shoe-0", 0, NEW_DAYS - 1)
    items[5] = ranged("shoe-5", 1, 91)
    assert ("shoe-0", "blue") not in narrowed(RULE, items)
    assert ("shoe-5", "blue") in narrowed(RULE, items)


def test_the_last_few_shoes_stay() -> None:
    all_of_it = replace(RULE, narrows_by=1.0)
    for there in (0, KEEPS - 1, KEEPS, KEEPS + 2):
        items = [ranged(f"shoe-{n}", n) for n in range(there)]
        assert len(narrowed(all_of_it, items)) == max(0, there - KEEPS)


def tagged(name: str, quiet: int, bps: int = 0, recorded: int = 3) -> Tagged:
    return Tagged(Snapshot(name, D, recorded, 0, 0, quiet, 10**6), bps, None, False)


def test_old_stock_is_marked_down_by_the_shoe() -> None:
    sizes = [
        tagged("s/old/8", 30),
        tagged("s/old/9", 90),
        tagged("s/old/10", 90, recorded=0),
        tagged("s/sells/8", 90),
        tagged("s/sells/9", 29),
    ]
    assert cleared(RULE, sizes) == {"s/old/8": 5000, "s/old/9": 5000}


def test_nothing_gets_dearer_for_it() -> None:
    sizes = [tagged("s/a/8", 90, bps) for bps in (4999,)] + [tagged("s/b/8", 90, 5000)]
    assert cleared(RULE, [*sizes, tagged("s/c/8", 90, 7000)]) == {"s/a/8": 5000}


def test_what_can_be_stopped_is_stopped_and_the_rest_ends_by_itself() -> None:
    assert LASTING == {"own pay", "freeze", "clear", "light season", "win back"}


@pytest.mark.parametrize(
    "wrong",
    [
        {"look_every_days": 0},
        {"bad_looks": 0},
        {"bad_looks": 1.5},
        {"short_weeks": -1.0},
        {"short_weeks": inf},
        {"season_cut": 1.1},
        {"own_pay": -0.1},
        {"sale_bps": 0},
        {"clearing_bps": 10_000},
        {"closing_bps": 0.5},
        {"efforts": ("sale", "sale")},
        {"efforts": ("close",)},
        {"temper": "brave"},
        {"closes_on_purpose": 1},
        {"waits_days": 0},
    ],
)
def test_what_cannot_be_is_refused(wrong: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="impossible rescues"):
        replace(RULE, **wrong)
