"""What an owner does with a shoe that is on sale already."""

from collections.abc import Collection, Mapping
from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.buying import Buyer, Line, Plan, plan
from jambo_ml.simulate.world.habits import USUAL
from jambo_ml.simulate.world.markdown_steps import MarkdownSteps, markdown_steps
from jambo_ml.simulate.world.merchant import Snapshot, Terms
from jambo_ml.simulate.world.style_markdowns import StyleMarkdowns

D = date(2026, 6, 1)
T = Terms(100)
# Every quiet shoe is marked down after 60 days, and the owner looks at each every evening.
ALWAYS = replace(USUAL, full_price_share=0.0, markdown_bps=(500, 7000))
RULE = MarkdownSteps(
    again_after_days=20, step_bps=1500, deepest_bps=5000, refills="tag stays", by_shoe=False
)
OFF = Buyer(1, 0, 0, 0, habits=ALWAYS, style_markdowns=StyleMarkdowns(0.5, 1.0))
OWNER = replace(OFF, markdown_steps=RULE)
RUNS_OUT = replace(OWNER, markdown_steps=replace(RULE, refills="runs out"))
FULL_PRICE = replace(OWNER, markdown_steps=replace(RULE, refills="full price"))
QUIET = dict.fromkeys(("7", "8", "9", "10"), 90)
ON_SALE = dict.fromkeys(QUIET, 2000)


def shoe(
    quiet: Mapping[str, int] = QUIET,
    marked: Mapping[str, int] = ON_SALE,
    tag_days: int | None = 30,
    came_in: Collection[str] = (),
    stock: Mapping[str, int] | None = None,
    sold: int = 0,
    style: int = 0,
) -> list[Line]:
    """One shoe with the days since each size last sold."""
    stock = stock or {}
    return [
        Line(
            Snapshot(f"s/style-{style}/blue/{n}", D, stock.get(n, 3), 0, sold, days, 10**9, 28),
            T,
            marked_bps=marked.get(n, 0),
            tag_days=tag_days,
            came_in=n in came_in,
        )
        for n, days in quiet.items()
    ]


def tonight(lines: list[Line], policy: Buyer = OWNER, day: date = D) -> Plan:
    lines = [replace(x, visible=replace(x.visible, as_of=day)) for x in lines]
    return plan(1, "s", day, lines, policy, cash_cents=10**9, due_cents=0, reserved_cents=0)


def marks(lines: list[Line], policy: Buyer = OWNER, day: date = D) -> dict[str, int]:
    return {vid.rpartition("/")[2]: bps for vid, bps in tonight(lines, policy, day).discounts}


def test_off_a_shoe_is_marked_down_once_and_off_is_the_default() -> None:
    assert Buyer(1, 0, 0, 0).markdown_steps is None
    assert not marks(shoe(), OFF)
    # What the tag did before means nothing then.
    assert tonight(shoe(marked={}, tag_days=3, came_in=("7",)), OFF) == tonight(
        shoe(marked={}, tag_days=None), OFF
    )


def test_a_shoe_that_still_does_not_sell_gets_cheaper_in_every_size() -> None:
    assert marks(shoe()) == dict.fromkeys(QUIET, 3500)


def test_it_never_gets_cheaper_than_the_deepest() -> None:
    assert marks(shoe(marked=dict.fromkeys(QUIET, 4500))) == dict.fromkeys(QUIET, 5000)
    for marked in (5000, 6000):  # a first markdown can be deeper than that
        assert not marks(shoe(marked=dict.fromkeys(QUIET, marked)))


def test_the_lower_price_gets_its_time_to_work() -> None:
    assert not marks(shoe(tag_days=19))
    assert marks(shoe(tag_days=20))
    # And what sold at the lower price is not reduced again so soon.
    assert not marks(shoe(dict.fromkeys(QUIET, 19), tag_days=60))
    assert marks(shoe(dict.fromkeys(QUIET, 20), tag_days=60))


def test_it_takes_as_many_quiet_sizes_as_the_first_markdown() -> None:
    assert marks(shoe({"7": 90, "8": 90, "9": 1, "10": 1}))
    assert not marks(shoe({"7": 90, "8": 1, "9": 1, "10": 1}))
    # A size that is gone has no say.
    assert marks(shoe({"7": 90, "8": 1, "9": 1, "10": 1}, stock={"8": 0, "9": 0}))


def test_some_owners_never_take_more_off() -> None:
    once = replace(OWNER, markdown_steps=replace(RULE, again_after_days=None))
    assert not marks(shoe(tag_days=300), once)


def test_the_owner_looks_again_as_often_as_at_everything_else() -> None:
    weekly = replace(OWNER, review_days=7)
    evenings = [n for n in range(28) if marks(shoe(), weekly, D + timedelta(n))]
    assert len(evenings) == 4
    assert len({n % 7 for n in evenings}) == 1
    never = replace(OWNER, skip_probability=1.0)
    assert not marks(shoe(), never)


def test_the_first_markdown_is_what_it_was() -> None:
    fresh = shoe(marked={}, tag_days=None)
    assert marks(fresh) == marks(fresh, OFF)
    assert len(marks(fresh)) == 4


def test_a_size_that_comes_back_gets_the_tag_of_the_others() -> None:
    marked = {"8": 2000, "9": 2000, "10": 2000}
    lines = shoe(marked=marked, tag_days=5, came_in=("7",))
    assert marks(lines) == {"7": 2000} == marks(lines, OFF)
    assert not tonight(lines).full_price


def test_with_new_pairs_the_shoe_goes_back_to_the_full_price() -> None:
    marked = {"8": 2000, "9": 2000, "10": 2000}
    other = shoe(style=1, tag_days=5)
    result = tonight(shoe(marked=marked, came_in=("7", "8")) + other, FULL_PRICE)
    assert result.full_price == tuple(sorted(f"s/style-0/blue/{n}" for n in marked))
    # Nothing is marked down in the same evening, neither the new size nor deeper.
    assert not result.discounts
    assert not tonight(shoe(), FULL_PRICE).full_price
    assert marks(shoe(), FULL_PRICE) == marks(shoe())


def test_a_refill_of_one_size_changes_no_tag() -> None:
    """At least half of the sizes that are there have to be new, or tags go up and down for ever."""
    one = shoe(tag_days=5, came_in=("7",))
    assert not tonight(one, FULL_PRICE).full_price
    # Of two sizes that are left one is half, and what is gone does not count, new or not.
    left = shoe(tag_days=5, came_in=("7",), stock={"8": 0, "9": 0})
    assert tonight(left, FULL_PRICE).full_price
    assert not tonight(shoe(tag_days=5, came_in=("7",), stock={"7": 0}), FULL_PRICE).full_price
    # The new pairs of another shoe do not help.
    both = one + shoe(tag_days=5, came_in=("7", "8"), style=1)
    assert {vid.split("/")[1] for vid in tonight(both, FULL_PRICE).full_price} == {"style-1"}


def test_new_pairs_of_a_shoe_that_is_not_on_sale_change_nothing() -> None:
    lines = shoe(marked={}, tag_days=None, came_in=("7", "8", "9"))
    assert marks(lines, FULL_PRICE) == marks(lines, OFF)
    assert len(marks(lines, FULL_PRICE)) == 4


def test_back_at_the_full_price_it_gets_the_time_that_a_new_shoe_gets() -> None:
    """The sizes have not sold for 90 days, but at the full price they had a chance for 59."""
    assert not marks(shoe(marked={}, tag_days=59), FULL_PRICE)
    assert marks(shoe(marked={}, tag_days=60), FULL_PRICE)


def test_some_owners_order_no_more_of_what_is_on_sale() -> None:
    lines = shoe(dict.fromkeys(QUIET, 2), stock=dict.fromkeys(QUIET, 1), sold=9)
    free = shoe(dict.fromkeys(QUIET, 2), {}, stock=dict.fromkeys(QUIET, 1), sold=9, style=1)
    ordered = {x.variant_id for x in tonight(lines + free, OWNER).orders}
    assert len(ordered) == 8
    assert {x.variant_id for x in tonight(lines + free, RUNS_OUT).orders} == {
        line.visible.variant_id for line in free
    }


def test_what_is_left_to_run_out_is_not_short_of_money() -> None:
    lines = shoe(dict.fromkeys(QUIET, 2), stock=dict.fromkeys(QUIET, 1), sold=9)
    poor = [replace(x, visible=replace(x.visible, budget_cents=0)) for x in lines]
    assert tonight(poor, OWNER).capped_refills
    assert not tonight(poor, RUNS_OUT).capped_refills


def test_most_owners_ask_when_the_shoe_last_sold_and_not_each_size() -> None:
    by_shoe = replace(OWNER, markdown_steps=replace(RULE, by_shoe=True))
    one_sold = QUIET | {"7": 3}
    fresh = shoe(one_sold, {}, tag_days=None)
    assert marks(fresh, OWNER) and marks(fresh, OFF)
    assert not marks(fresh, by_shoe)
    assert marks(shoe(marked={}, tag_days=None), by_shoe) == marks(fresh, OFF)
    # Also when the pair that sold was the last of its size.
    assert not marks(shoe(one_sold, {}, tag_days=None, stock={"7": 0}), by_shoe)
    # And before they take more off.
    assert marks(shoe(one_sold), OWNER)
    assert not marks(shoe(one_sold), by_shoe)
    assert marks(shoe(QUIET | {"7": 20}), by_shoe)
    # Another shoe has nothing to do with it.
    both = fresh + shoe(marked={}, tag_days=None, style=1)
    assert {vid.split("/")[1] for vid, _ in tonight(both, by_shoe).discounts} == {"style-1"}


def test_a_store_has_one_answer_and_others_have_their_own() -> None:
    assert markdown_steps(42, "store-1") == markdown_steps(42, "store-1")
    rules = [markdown_steps(seed, f"store-{n}") for seed in (42, 7) for n in range(500)]
    assert mean(rule.again_after_days is None for rule in rules) == pytest.approx(0.25, abs=0.04)
    days = {rule.again_after_days for rule in rules} - {None}
    assert (min(days), max(days)) == (14, 60)
    assert mean(rule.by_shoe for rule in rules) == pytest.approx(0.8, abs=0.04)
    once = [rule.by_shoe for rule in rules if rule.again_after_days is None]
    assert mean(once) == pytest.approx(0.8, abs=0.08)
    assert all(1000 <= rule.step_bps <= 3000 for rule in rules)
    assert all(4000 <= rule.deepest_bps <= 8000 for rule in rules)
    for name, odds in (("tag stays", 0.3), ("runs out", 0.5), ("full price", 0.2)):
        assert mean(rule.refills == name for rule in rules) == pytest.approx(odds, abs=0.05)
        # Whoever does that is as likely to take more off as anybody.
        never = mean(rule.again_after_days is None for rule in rules if rule.refills == name)
        assert never == pytest.approx(0.25, abs=0.09)


@pytest.mark.parametrize(
    "wrong",
    [
        {"again_after_days": 0},
        {"again_after_days": 2.5},
        {"step_bps": 0},
        {"deepest_bps": 10_000},
        {"deepest_bps": 0.5},
        {"refills": "burnt"},
        {"by_shoe": 1},
    ],
)
def test_impossible_steps_are_refused(wrong: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="impossible"):
        replace(RULE, **wrong)


def test_steps_need_one_markdown_for_the_shoe() -> None:
    with pytest.raises(ValueError):
        replace(OWNER, style_markdowns=None)
    with pytest.raises(ValueError, match="price tag"):
        replace(shoe()[0], tag_days=-1)
    with pytest.raises(ValueError, match="store identity"):
        markdown_steps(42, " ")
