"""An owner may size a first buy by what the store sells. Off, it is the usual packs."""

from collections.abc import Sequence
from dataclasses import replace
from datetime import date, timedelta
from fractions import Fraction
from functools import partial
from math import ceil
from random import Random
from statistics import mean

import pytest

from jambo_ml.simulate.world.buying import MOST_TIMES_USUAL, Buyer, Line, buyer, plan
from jambo_ml.simulate.world.catalog_habits import believed_appeal
from jambo_ml.simulate.world.habits import USUAL
from jambo_ml.simulate.world.merchant import Snapshot, Terms

D = date(2026, 6, 1)
T = Terms(100)  # a week's wait, and no packs
# Looks every four days and plans for 1.3 times the wait: ten days, so a first buy lasts 14.
OWNER = Buyer(4, 0, 2, 0, launch_buffer_days=14, first_buy_by_sales=True)


def item(
    size: str, sold: int, *, days: int | None = 28, style: int = 0, launch: date | None = None
) -> Line:
    """An item on sale, with plenty of stock, so that only first buys are ordered."""
    seen = Snapshot(f"s/style-{style}/blue/{size}", D, 500, 0, sold, 0, 10**9, days)
    return Line(seen, T, announced_launch=launch)


def new(size: str, terms: Terms = T, *, belief: float | None = None, style: int = 90) -> Line:
    seen = Snapshot(f"s/style-{style}/blue/{size}", D, 0, 0, 0, 0, 10**9, 0)
    return Line(seen, terms, announced_launch=D + timedelta(days=5), belief=belief)


def first_buy(line: Line, others: Sequence[Line], policy: Buyer = OWNER, cash: int = 10**9) -> int:
    made = plan(1, "s", D, [*others, line], policy, cash_cents=cash, due_cents=0, reserved_cents=0)
    units = {order.variant_id: order.units for order in made.orders}
    return units.get(line.visible.variant_id, 0)


def test_off_it_is_todays_buy_and_off_is_the_default() -> None:
    busy = [item("9", 280)]
    assert not Buyer(4, 0, 2, 0).first_buy_by_sales
    assert first_buy(new("9"), busy, replace(OWNER, first_buy_by_sales=False)) == 2
    with pytest.raises(ValueError, match="invalid buyer policy"):
        replace(OWNER, first_buy_by_sales=1)


def test_a_busy_store_buys_more_and_most_of_the_size_it_sells() -> None:
    quiet = [item("9", 4), item("12", 1)]
    busy = [item("9", 112), item("12", 8)]
    assert first_buy(new("9"), busy) == 56  # four a day for 14 days
    assert first_buy(new("12"), busy) == 4
    assert first_buy(new("9"), quiet) == 2
    assert first_buy(new("12"), quiet) == 1


def test_it_is_the_average_of_the_items_of_the_size_by_their_days_in_stock() -> None:
    others = [item("9", 56, style=1), item("9", 0, style=2), item("9", 7, days=7, style=3)]
    # 63 sold in 63 days in stock: one a day. Two of three sell less than the average, so the
    # middle one would say little of what the size sells.
    assert first_buy(new("9"), others) == 14
    # What had nothing on the shelf could not sell, and is left out.
    assert first_buy(new("9"), [*others, item("9", 0, days=0, style=4)]) == 14
    # What sold out within the day it came was there all the same, for at least a week as in
    # every other sum of this owner.
    assert first_buy(new("9"), [*others, item("9", 7, days=0, style=4)]) == 14


def test_a_first_buy_lasts_until_the_next_can_be_there() -> None:
    others = [item("9", 28)]
    longer = replace(OWNER, review_days=10)
    careful = replace(OWNER, habits=replace(USUAL, cover_pct=170))
    assert first_buy(new("9"), others) == 14
    assert first_buy(new("9"), others, longer) == 20
    assert first_buy(new("9"), others, careful) == 16
    assert first_buy(new("9", Terms(100, lead_days=14)), others) == 23  # 19 days and 4
    # A supplier known to take longer than that is reckoned with as it is.
    slow = new("9")
    for seen, units in ((None, 14), (8, 14), (20, 24)):
        visible = replace(slow.visible, observed_lead_days=seen)
        assert first_buy(replace(slow, visible=visible), others) == units


def test_an_item_not_known_to_sell_says_nothing() -> None:
    """A launch without a sale yet. Its owner cannot tell a slow item from an empty shelf."""
    waiting = Line(
        Snapshot("s/style-3/blue/9", D, 50, 0, 0, 20, 10**9, 20),
        T,
        announced_launch=D - timedelta(days=20),
        launch_ordered=True,
    )
    assert first_buy(new("9"), [item("9", 28), waiting]) == 14
    sold = replace(waiting, visible=replace(waiting.visible, sold_28d=20, days_since_sale=1))
    assert first_buy(new("9"), [item("9", 28), sold]) == 14  # 48 in 48 days


@pytest.mark.parametrize(
    "others",
    [
        [],
        [item("8", 100)],  # another size
        [item("9", 0)],  # nothing sold
        [item("9", 0, days=0)],  # and nothing to sell
        [item("9", 5, days=3), item("9", 4, days=3, style=1)],  # a store that has just opened
    ],
)
def test_without_sales_to_go_by_it_is_the_usual_buy(others: list[Line]) -> None:
    assert first_buy(new("9", Terms(100, 3, 3)), others) == 2 * 3


def test_it_is_a_whole_number_of_packs_and_never_under_the_least() -> None:
    others = [item("9", 28)]
    assert first_buy(new("9", Terms(100, pack=6, minimum=6)), others) == 18
    assert first_buy(new("9", Terms(100, pack=6, minimum=24)), others) == 24
    assert first_buy(new("9", Terms(100, pack=6, minimum=6)), [item("9", 1)]) == 6


def test_a_belief_works_on_top_of_what_the_store_sells() -> None:
    others = [item("9", 28)]
    owner = replace(OWNER, belief_pull=1.0)
    buys = {b: first_buy(new("9", belief=b), others, owner) for b in (0.01, 0.5, 1.0, 2.0, 80.0)}
    assert buys == {0.01: 1, 0.5: 7, 1.0: 14, 2.0: 28, 80.0: MOST_TIMES_USUAL * 14}
    assert first_buy(new("9", belief=2.0), others) == 14  # an owner without a pull


def test_what_a_belief_does_on_average_is_taken_off_a_buy_by_sales() -> None:
    """Sales are those of the average style, and a belief of 1 is the middle one."""
    others = [item("9", 28)]
    owner = replace(OWNER, belief_pull=1.0, average_belief=2.0)
    buys = {b: first_buy(new("9", belief=b), others, owner) for b in (0.01, 1.0, 2.0, 4.0, 80.0)}
    assert buys == {0.01: 1, 1.0: 7, 2.0: 14, 4.0: 28, 80.0: MOST_TIMES_USUAL * 7}
    # A style the owner has no opinion of is taken for the average one.
    assert first_buy(new("9"), others, owner) == 14
    # Where no sale tells, the usual packs are for the middle style, and nothing is taken off.
    assert first_buy(new("9", belief=2.0), [], owner) == 4


def test_a_store_with_hits_buys_for_all_its_new_styles_what_they_will_sell() -> None:
    beliefs = [0.25, 0.5, 1.0, 1.0, 2.0, 4.0]
    owner = replace(OWNER, belief_pull=1.0)
    average = owner.average_times(beliefs)
    assert average == pytest.approx(8.75 / 6)
    others = [item("9", 2800)]  # so many that whole pairs do not matter
    fair = replace(owner, average_belief=average)
    bought = [first_buy(new("9", belief=b), others, fair) for b in beliefs]
    assert mean(bought) == pytest.approx(1400, abs=1)
    assert mean(first_buy(new("9", belief=b), others, owner) for b in beliefs) > 2000


def test_the_average_belief_follows_the_pull_and_the_guard_rail() -> None:
    beliefs = [0.25, 1.0, 400.0]
    assert OWNER.average_times(beliefs) == 1  # no pull
    half = replace(OWNER, belief_pull=0.5)
    assert half.average_times(beliefs) == pytest.approx((0.5 + 1 + MOST_TIMES_USUAL) / 3)
    assert half.average_times([]) == 1
    assert OWNER.average_belief == 1
    for wrong in (0, -1.0, float("nan"), float("inf"), "1", True):
        with pytest.raises(ValueError, match="invalid buyer policy"):
            replace(OWNER, average_belief=wrong)


def test_an_owner_who_makes_no_first_buys_still_makes_none() -> None:
    assert first_buy(new("9"), [item("9", 28)], replace(OWNER, launch_packs=0)) == 0


def test_the_sales_can_be_those_of_other_lines_than_the_ones_to_decide_on() -> None:
    """The runtime asks for the first buys alone when a simple rule decides about refills."""
    ask = partial(plan, 1, "s", D, [new("9")], OWNER, cash_cents=10**9, due_cents=0)
    assert ask(reserved_cents=0).orders[0].units == 2
    known = [item("9", 28), new("9")]
    (order,) = ask(reserved_cents=0, sales_from=known).orders
    assert order.units == 14


def test_the_old_answers_do_not_move_when_there_is_nothing_new_to_buy() -> None:
    lines = [item("9", 28, style=n) for n in range(5)]
    lines = [replace(x, visible=replace(x.visible, recorded=3)) for x in lines]
    ask = partial(plan, 1, "s", D, lines, cash_cents=10**6, due_cents=0, reserved_cents=0)
    daily = replace(OWNER, review_days=1)
    made = ask(daily)
    assert made.orders and made == ask(replace(daily, first_buy_by_sales=False))


def test_whatever_a_store_sold_the_orders_are_legal_and_paid_for() -> None:
    larger = smaller = split = 0
    for case in range(3_000):
        rng = Random(f"by-sales/{case}")
        store_id = f"store-{case % 60}"
        policy = replace(
            buyer(case % 5, store_id, allowance_floor=True, own_habits=case % 2 == 1),
            first_buy_by_sales=True,
            belief_pull=rng.choice((0.0, rng.random())),
            flexible_launch=rng.random() < 0.5,
            partial_refills=rng.random() < 0.5,
        )
        back = policy.habits.look_back_days
        lines = []
        for i in range(rng.randint(2, 25)):
            pack = rng.choice((1, 2, 6, 12))
            terms = Terms(rng.randint(300, 15_000), pack, pack * rng.choice((1, 2)), 14)
            style, size = f"style-{i}", rng.choice("SML")
            vid = f"{store_id}/{style}/blue/{size}"
            money = rng.randint(0, 3_000_000)
            if rng.random() < 0.4:
                launch = D + timedelta(days=rng.randint(-20, 25))
                seen = Snapshot(vid, D, 0, 0, 0, 0, money, 0, look_back_days=back)
                belief = believed_appeal(1, store_id, style, "blue", 0.5)
                lines.append(Line(seen, terms, announced_launch=launch, belief=belief))
            else:
                sold = rng.choice((0, rng.randint(1, 5), rng.randint(5, 300)))
                stocked = rng.choice((None, rng.randint(0, back)))
                seen = Snapshot(
                    *(vid, D, rng.randint(-2, 60), 0, sold, rng.randint(0, 13), money, stocked),
                    look_back_days=back,
                )
                lines.append(Line(seen, terms))
        ask = partial(
            *(plan, 1, store_id, D),
            cash_cents=rng.randint(0, 4_000_000),
            due_cents=rng.randint(0, 100_000),
            reserved_cents=rng.randint(0, 100_000),
        )
        made, usual = ask(lines, policy), ask(lines, replace(policy, first_buy_by_sales=False))
        terms_of = {line.visible.variant_id: line.terms for line in lines}
        budget = {line.visible.variant_id: line.visible.budget_cents for line in lines}
        spent = 0
        for order in made.orders:
            cents = order.units * order.terms.unit_cents
            assert order.terms == terms_of[order.variant_id] and order.terms.valid(order.units)
            assert cents <= budget[order.variant_id]
            spent += cents
        assert made.remaining_cents == made.available_cents - spent >= 0
        for _ in range(2):
            rng.shuffle(lines)
            assert ask(lines, policy) == made
        before = {o.variant_id: o.units for o in usual.orders}
        launches = {x.visible.variant_id for x in lines if x.announced_launch}
        for order in made.orders:
            if order.variant_id in launches and order.variant_id in before:
                larger += order.units > before[order.variant_id]
                smaller += order.units < before[order.variant_id]
        split += policy.flexible_launch and bool(launches & before.keys())
        # What sells is refilled before any first buy, so refills of sellers never change.
        sells = {x.visible.variant_id for x in lines if x.visible.sold_28d}
        assert [o for o in made.orders if o.variant_id in sells] == [
            o for o in usual.orders if o.variant_id in sells
        ]
    assert min(larger, smaller, split) > 300


def test_money_goes_to_one_lot_of_each_first_buy_before_more_of_any() -> None:
    lines = [item("9", 280), *(new("9", style=n) for n in range(80, 84))]
    policy = replace(OWNER, flexible_launch=True)
    made = plan(1, "s", D, lines, policy, cash_cents=1_000, due_cents=0, reserved_cents=0)
    assert sorted(o.units for o in made.orders) == [1, 1, 1, 7]


def test_the_sum_is_exact() -> None:
    for case in range(300):
        rng = Random(f"by-sales-sum/{case}")
        others = [item("9", rng.randint(0, 90), days=rng.randint(7, 28), style=n) for n in range(6)]
        sold = sum(x.visible.sold_28d for x in others)
        days = sum(x.visible.exposure_days for x in others)
        pack = rng.choice((1, 3, 6))
        packs = ceil(Fraction(sold * 14, days * pack))
        if sold:
            assert first_buy(new("9", Terms(100, pack, pack)), others) == max(1, packs) * pack
