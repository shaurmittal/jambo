"""An owner may size a first buy by what they believe of a style. Off, it is the usual packs."""

from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta
from functools import cache, partial
from math import log
from random import Random
from statistics import correlation, median

import pytest

from jambo_ml.simulate.world.buying import MOST_TIMES_USUAL, Buyer, Line, buyer, plan
from jambo_ml.simulate.world.catalog_habits import believed_appeal, catalog_habits
from jambo_ml.simulate.world.lifecycle import lifecycle
from jambo_ml.simulate.world.merchant import Snapshot, Terms

D = date(2026, 1, 5)
LAUNCH = D + timedelta(days=5)
# Looks every evening, buys two packs of each size, and follows its belief in full.
OWNER = Buyer(1, 0, 2, 0, belief_pull=1.0)


def launch_line(
    belief: float | None, terms: Terms, name: str = "s/a", launch: date = LAUNCH
) -> Line:
    seen = Snapshot(name, D, 0, 0, 0, 0, 10_000_000)
    return Line(seen, terms, announced_launch=launch, belief=belief)


def bought(line: Line, policy: Buyer = OWNER, cash: int = 10_000_000) -> int:
    made = plan(42, "s", D, [line], policy, cash_cents=cash, due_cents=0, reserved_cents=0)
    return sum(order.units for order in made.orders)


@pytest.mark.parametrize("flexible", [False, True])
def test_more_packs_of_what_the_owner_believes_in_and_fewer_of_what_they_doubt(
    flexible: bool,
) -> None:
    policy = replace(OWNER, launch_packs=4, flexible_launch=flexible)
    six = Terms(100, pack=6, minimum=6)
    buys = {b: bought(launch_line(b, six), policy) for b in (0.01, 0.25, 0.5, 1.0, 1.5, 2.0, 3.0)}
    assert buys == {0.01: 6, 0.25: 6, 0.5: 12, 1.0: 24, 1.5: 36, 2.0: 48, 3.0: 72}


def test_an_owner_who_is_less_sure_goes_less_far() -> None:
    line = launch_line(4.0, Terms(100))
    pulls = [bought(line, replace(OWNER, launch_packs=4, belief_pull=p)) for p in (0, 0.25, 0.5, 1)]
    assert pulls == [4, 6, 8, 16]


def test_no_owner_goes_further_than_a_few_times_the_usual_buy() -> None:
    assert MOST_TIMES_USUAL == 6
    for belief in (6, 7, 80, 1e6):
        assert bought(launch_line(belief, Terms(100, pack=3, minimum=3))) == 6 * 2 * 3


def test_a_first_buy_is_never_under_the_least_the_supplier_sells() -> None:
    assert bought(launch_line(0.001, Terms(100, pack=6, minimum=18))) == 18


def test_without_a_belief_or_without_the_habit_it_is_the_usual_buy() -> None:
    line = launch_line(5.0, Terms(100, pack=6, minimum=6))
    assert Buyer(1, 0, 2, 0).belief_pull == 0
    assert bought(line, replace(OWNER, belief_pull=0.0)) == 12
    assert bought(replace(line, belief=None)) == 12
    # An owner who makes no first buys makes none of what they believe in either.
    assert bought(line, replace(OWNER, launch_packs=0)) == 0


def test_a_belief_is_about_first_buys_only() -> None:
    seller = Snapshot("s/a", D, 1, 0, 28, 0, 10_000_000)
    refill = bought(Line(seller, Terms(100)))
    assert refill > 0
    for belief in (0.1, 10.0):
        assert bought(Line(seller, Terms(100), belief=belief)) == refill


@pytest.mark.parametrize("belief", [0, -1, float("nan"), float("inf"), "2", True])
def test_a_belief_that_makes_no_sense_is_refused(belief: object) -> None:
    with pytest.raises(ValueError, match="belief"):
        launch_line(belief, Terms(100))


@pytest.mark.parametrize("pull", [-0.1, 1.1, float("nan"), True, None])
def test_a_pull_that_makes_no_sense_is_refused(pull: object) -> None:
    with pytest.raises(ValueError, match="invalid buyer policy"):
        replace(OWNER, belief_pull=pull)


def test_with_beliefs_a_plan_keeps_every_rule_about_money_and_packs() -> None:
    more = less = 0
    for case in range(3_000):
        rng = Random(f"believed-plan/{case}")
        store_id = f"store-{case % 60}"
        policy = replace(
            buyer(case % 5, store_id, allowance_floor=True, own_habits=False),
            belief_pull=rng.random(),
            flexible_launch=rng.random() < 0.5,
        )
        cash, due, reserved = (rng.randint(0, 2_000_000 // n) for n in (1, 20, 20))
        lines = []
        for i in range(rng.randint(1, 12)):
            pack = rng.choice((1, 2, 6, 12))
            terms = Terms(rng.randint(300, 15_000), pack, pack * rng.choice((1, 2)), 14)
            seen = Snapshot(f"{store_id}/style-{i}/blue/M", D, 0, 0, 0, 0, cash)
            launch = D + timedelta(days=rng.randint(-20, 25))
            belief = believed_appeal(case % 5, store_id, f"style-{i}", "blue", rng.random())
            lines.append(Line(seen, terms, announced_launch=launch, belief=belief))

        ask = partial(
            *(plan, 1, store_id, D),
            policy=policy,
            cash_cents=cash,
            due_cents=due,
            reserved_cents=reserved,
        )
        made = ask(lines)
        terms_of = {line.visible.variant_id: line.terms for line in lines}
        spent = sum(o.units * o.terms.unit_cents for o in made.orders)
        assert made.remaining_cents == made.available_cents - spent >= 0
        for order in made.orders:
            assert order.terms == terms_of[order.variant_id] and order.terms.valid(order.units)
        assert made == ask(lines[::-1])
        usual = {
            o.variant_id: o.units for o in ask([replace(x, belief=None) for x in lines]).orders
        }
        for order in made.orders:
            more += order.units > usual.get(order.variant_id, order.units)
            less += order.units < usual.get(order.variant_id, order.units)
    assert more > 1_000 and less > 1_000


# --- What a good eye is worth, from the hidden truth and not from a run ---


@cache
def wanted_in_90_days(store_id: str, style_id: str) -> float:
    """How much a style's shoppers want it over its first 90 days, against the store's others."""
    profile = lifecycle(42, store_id, style_id, "blue")
    return sum(profile.weight(D, D + timedelta(days=n)) for n in range(90))


def first_buys_and_later_sales(eye: float) -> tuple[float, float]:
    """The correlation of the two, and how much more is bought of the upper half of the styles."""
    units, wanted = [], []
    for n in range(1_500):
        store_id, style_id = f"store-{n % 50}", f"style-{n}"
        belief = believed_appeal(42, store_id, style_id, "blue", eye)
        policy = replace(OWNER, launch_packs=3, belief_pull=eye)
        units.append(bought(launch_line(belief, Terms(100)), policy))
        wanted.append(wanted_in_90_days(store_id, style_id))
    half = median(wanted)
    upper = sum(u for u, w in zip(units, wanted, strict=True) if w > half)
    lower = sum(u for u, w in zip(units, wanted, strict=True) if w <= half)
    if len(set(units)) == 1:
        return 0.0, upper / lower
    return correlation([log(u) for u in units], [log(w) for w in wanted]), upper / lower


def test_a_good_eye_buys_more_of_what_later_sells_more() -> None:
    blind, fair, good = (first_buys_and_later_sales(eye) for eye in (0.0, 0.5, 0.9))
    assert blind == (0, pytest.approx(1))
    assert 0.2 < fair[0] < good[0] - 0.1
    assert 1.2 < fair[1] < good[1]
    assert good[1] > 2


def test_the_eye_that_sized_the_opening_can_size_the_first_buys() -> None:
    """The two uses of an eye agree: what an owner believes in is one number for both."""
    sizes = defaultdict(list)
    for i in range(200):
        store_id = f"store-{i}"
        habits = catalog_habits(42, store_id)
        belief = believed_appeal(42, store_id, "style-9", "blue", habits.eye)
        policy = replace(OWNER, launch_packs=4, belief_pull=habits.eye)
        sizes[habits.eye > 0.45].append(bought(launch_line(belief, Terms(100)), policy))
    # An owner without much of an eye stays close to the usual four packs.
    strays = {sure: sum(abs(n - 4) for n in units) / len(units) for sure, units in sizes.items()}
    assert strays[False] < strays[True] / 2
