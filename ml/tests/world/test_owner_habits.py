"""Every owner has habits of their own, behind a switch that is off."""

import re
from collections.abc import Sequence
from dataclasses import asdict, replace
from datetime import date, timedelta
from math import isqrt
from pathlib import Path
from random import Random

import pytest

from jambo_ml.simulate.world.buying import Buyer, Line, Plan, buyer, plan
from jambo_ml.simulate.world.catalog import Variant
from jambo_ml.simulate.world.habits import (
    LIKED_NUMBERS,
    RANGES,
    USUAL,
    OwnerHabits,
    owner_habits,
)
from jambo_ml.simulate.world.merchant import Decision, Snapshot, Terms, decide
from jambo_ml.simulate.world.promotions import Campaign, campaign

D = date(2026, 1, 5)
S = Snapshot("s/a", D, 0, 0, 28, 0, 10_000_000)
T = Terms(100)
STORES = [f"store-{i}" for i in range(400)]
HABITS = {store: owner_habits(42, store) for store in STORES}
# The numbers that every store draws from a range, whatever else it does.
ALWAYS = (
    "markdown_after_days",
    "look_back_days",
    "cover_pct",
    "margin_pct",
    "quiet_days",
    "quiet_gaps_pct",
    "quiet_least_days",
    "recount_rest_days",
    "campaign_review_days",
    "full_price_share",
)


# --- The draws ---


@pytest.mark.parametrize("name", ALWAYS)
def test_a_habit_is_in_its_range_and_takes_many_values_on_both_sides_of_today(name: str) -> None:
    low, high = RANGES[name]
    drawn = [getattr(habits, name) for habits in HABITS.values()]
    today = getattr(USUAL, name)
    assert low < today < high
    assert all(low <= value <= high for value in drawn)
    assert len(set(drawn)) >= min(high - low, 30) if high > 1 else len(set(drawn)) > 100
    for side in (sum(value < today for value in drawn), sum(value > today for value in drawn)):
        assert side > len(drawn) / 5


def test_the_draws_reach_both_ends_of_a_range() -> None:
    drawn = [owner_habits(7, f"store-{i}") for i in range(4_000)]
    for name in ("quiet_least_days", "look_back_days", "quiet_days"):
        values = {getattr(habits, name) for habits in drawn}
        assert (min(values), max(values)) == RANGES[name]


@pytest.mark.parametrize("name", ["markdown_bps", "campaign_bps"])
def test_a_store_gives_whole_percents_off_between_two_limits_of_its_own(name: str) -> None:
    low, high = RANGES[name]
    drawn = [getattr(habits, name) for habits in HABITS.values()]
    assert all(low <= least <= most <= high for least, most in drawn)
    assert all(value % 100 == 0 for limits in drawn for value in limits)
    assert len(set(drawn)) > 200
    # Some stores can give each discount that every store gives today.
    for today in (1500, 2500, 4000):
        assert any(least <= today <= most for least, most in drawn)
    assert getattr(USUAL, name) is None


def test_some_owners_follow_the_rule_exactly_and_the_others_do_so_in_their_own_way() -> None:
    exact = [h for h in HABITS.values() if h.follows_the_rule]
    assert 0.15 < len(exact) / len(HABITS) < 0.4
    assert USUAL.follows_the_rule
    assert all((h.changes_share, h.round_to, h.doubt_share) == (0, 1, 0) for h in exact)
    others = [h for h in HABITS.values() if not h.follows_the_rule]
    for name in ("changes_share", "doubt_share"):
        low, high = RANGES[name]
        assert all(low <= getattr(h, name) <= high for h in others)
        assert len({getattr(h, name) for h in others}) > 50
    assert {h.round_to for h in others} == {1, *LIKED_NUMBERS}
    assert any(h.doubt_share == 0 for h in others)
    assert all(
        RANGES["doubt_days"][0] <= h.doubt_days <= RANGES["doubt_days"][1] for h in HABITS.values()
    )


def test_habits_follow_from_the_seed_and_the_store_alone() -> None:
    assert HABITS == {store: owner_habits(42, store) for store in reversed(STORES)}
    assert len(set(HABITS.values())) == len(STORES)
    assert owner_habits(43, "store-0") != HABITS["store-0"]
    with pytest.raises(ValueError, match="store"):
        owner_habits(42, "  ")


@pytest.mark.parametrize(
    "wrong",
    [
        {"markdown_after_days": 0},
        {"look_back_days": 6},
        {"look_back_days": 28.0},
        {"cover_pct": 99},
        {"margin_pct": -1},
        {"quiet_days": True},
        {"quiet_gaps_pct": 0},
        {"campaign_review_days": 0},
        {"full_price_share": 1.1},
        {"changes_share": -0.1},
        {"changes_share": True},
        {"doubt_share": 2},
        {"doubt_days": 0},
        {"round_to": 0},
        {"markdown_bps": (0, 1000)},
        {"markdown_bps": (2000, 1000)},
        {"campaign_bps": (1000, 10_000)},
        {"campaign_bps": (1050, 2000)},
        {"campaign_bps": 1500},
    ],
)
def test_habits_that_make_no_sense_are_refused(wrong: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="owner habits"):
        replace(USUAL, **wrong)


def test_the_usual_habits_are_the_defaults() -> None:
    assert OwnerHabits() == USUAL
    assert set(RANGES) >= set(asdict(USUAL)) - {"round_to"}


# --- What each habit changes in the owner's decision ---


def ask(
    snapshot: Snapshot, habits: OwnerHabits = USUAL, terms: Terms = T, *, seed: int = 42
) -> Decision:
    """An owner who reviews every evening, skips none and knows about waits and margins."""
    return decide(
        seed, snapshot, terms, review_days=1, skip_probability=0, adaptive=True, habits=habits
    )


def test_a_snapshot_can_look_back_over_another_window() -> None:
    assert S.look_back_days == 28 and S.exposure_days == 28
    long = replace(S, look_back_days=50)
    assert long.exposure_days == 50
    assert replace(long, in_stock_days_28d=50).exposure_days == 50
    assert replace(long, in_stock_days_28d=2).exposure_days == 7
    with pytest.raises(ValueError):
        replace(S, look_back_days=20, in_stock_days_28d=21)
    for wrong in (6, 28.0, True):
        with pytest.raises(ValueError):
            replace(S, look_back_days=wrong)


def test_the_window_shown_has_to_be_the_one_the_owner_looks_at() -> None:
    with pytest.raises(ValueError, match="look back"):
        ask(S, replace(USUAL, look_back_days=40))
    with pytest.raises(ValueError, match="look back"):
        ask(replace(S, look_back_days=40))


def test_how_far_back_the_owner_looks_changes_the_order() -> None:
    """An item that sold one a day for two weeks and nothing in the six before that."""

    def units(days: int) -> int:
        seen = replace(S, sold_28d=14, look_back_days=days, in_stock_days_28d=days)
        return ask(seen, replace(USUAL, look_back_days=days)).order_units

    assert units(14) > units(28) > units(56)


def test_the_day_of_a_markdown_is_the_owners_own() -> None:
    def marks_down(after: int, silent: int) -> bool:
        habits = replace(USUAL, markdown_after_days=after, full_price_share=0)
        habits = replace(habits, markdown_bps=(1000, 3000))
        seen = replace(S, recorded=5, sold_28d=0, days_since_sale=silent)
        return ask(seen, habits).markdown_bps > 0

    assert [marks_down(30, silent) for silent in (29, 30, 31, 90)] == [False, True, True, True]
    assert [marks_down(90, silent) for silent in (30, 89, 90)] == [False, False, True]


def test_markdowns_stay_between_the_stores_limits_and_some_items_keep_their_price() -> None:
    habits = replace(USUAL, markdown_bps=(1000, 3000), full_price_share=0.4)
    depths = []
    for item in range(1_000):
        seen = replace(S, variant_id=f"s/{item}", recorded=5, sold_28d=0, days_since_sale=70)
        first = ask(seen, habits).markdown_bps
        # The owner does not change their mind about an item from one evening to the next.
        assert ask(replace(seen, as_of=D + timedelta(days=9)), habits).markdown_bps == first
        depths.append(first)
    assert 0.35 < depths.count(0) / len(depths) < 0.45
    given = {depth for depth in depths if depth}
    assert given == set(range(1000, 3001, 100))


def rounded_up_root(numerator: int, denominator: int) -> int:
    """The least whole number whose square is not less than the fraction."""
    root = isqrt(numerator // denominator)
    while root * root * denominator < numerator:
        root += 1
    return root


def test_the_wait_and_the_margin_are_reckoned_exactly() -> None:
    for case in range(3_000):
        rng = Random(f"cover/{case}")
        cover, margin = rng.randint(100, 170), rng.randint(0, 260)
        terms = Terms(1, lead_days=rng.randint(1, 40))
        seen = replace(S, sold_28d=rng.randint(3, 13))
        wait = -(-cover * terms.lead_days // 100)
        base = -(-seen.sold_28d * (wait + 1) // 28)
        expected = base + rounded_up_root(margin * margin * base, 10_000)
        habits = replace(USUAL, cover_pct=cover, margin_pct=margin)
        assert ask(seen, habits, terms).order_units == expected


def test_more_cover_and_more_margin_order_more() -> None:
    terms = Terms(100, lead_days=20)
    for name in ("cover_pct", "margin_pct"):
        low, high = (int(end) for end in RANGES[name])
        little, much = (ask(S, replace(USUAL, **{name: x}), terms).order_units for x in (low, high))
        assert little < ask(S, terms=terms).order_units < much


def test_when_an_item_is_quiet_is_the_owners_own_view() -> None:
    def counts(silent: int, sold: int = 0, **habits: int) -> bool:
        seen = replace(S, recorded=5, sold_28d=sold, days_since_sale=silent)
        return ask(seen, replace(USUAL, **habits)).recount

    assert [counts(silent, quiet_days=20) for silent in (19, 20)] == [False, True]
    assert [counts(silent, quiet_days=45) for silent in (28, 44, 45)] == [False, False, True]
    # Seven sales in 28 days are one in four days.
    assert [counts(silent, 7) for silent in (7, 8)] == [False, True]
    assert [counts(silent, 7, quiet_gaps_pct=125) for silent in (4, 5)] == [False, True]
    assert [counts(silent, 7, quiet_gaps_pct=325) for silent in (12, 13)] == [False, True]
    assert [counts(silent, 28, quiet_least_days=6) for silent in (5, 6)] == [False, True]


# --- The owner's hand ---

HAND = replace(USUAL, changes_share=0.4)


def orders(habits: OwnerHabits, terms: Terms, *, sold: int = 60) -> list[tuple[int, int]]:
    """What the rule says and what the owner orders, for 1,500 items."""
    shown = [replace(S, variant_id=f"s/{i}", sold_28d=sold + i % 40) for i in range(1_500)]
    return [
        (ask(seen, terms=terms).order_units, ask(seen, habits, terms).order_units) for seen in shown
    ]


def test_an_owner_with_a_hand_changes_about_as_many_orders_as_their_habit_says() -> None:
    for terms in (T, Terms(100, 6, 8, 7)):
        pairs = orders(HAND, terms)
        changed = [(rule, made) for rule, made in pairs if rule != made]
        assert 0.36 < len(changed) / len(pairs) < 0.44
        assert {made - rule for rule, made in changed} == {-terms.pack, terms.pack}
        assert all(terms.valid(made) for _, made in pairs)
        # The owner is not a person who always buys more, or always less.
        assert 0.4 < sum(made > rule for rule, made in changed) / len(changed) < 0.6
        assert all(rule == made for rule, made in orders(replace(HAND, changes_share=0.0), terms))


def test_some_owners_round_to_a_number_they_like() -> None:
    changed = [(rule, made) for rule, made in orders(replace(HAND, round_to=10), T) if rule != made]
    round_ones = [(rule, made) for rule, made in changed if made % 10 == 0]
    assert len(round_ones) > 0.8 * len(changed)
    assert all(abs(made - rule) <= 5 for rule, made in round_ones)
    # Twelve is no whole number of packs of 5, so the nearest legal order is taken.
    packs = Terms(100, 5, 5, 7)
    assert all(packs.valid(made) for _, made in orders(replace(HAND, round_to=12), packs))


def test_a_small_order_is_never_rounded_to_nothing_or_up_to_the_liked_number() -> None:
    always = replace(USUAL, changes_share=1.0, round_to=12)
    for i in range(300):
        seen = replace(S, variant_id=f"s/{i}", sold_28d=2)
        rule = ask(seen).order_units
        assert 1 <= rule < 12
        assert ask(seen, always).order_units in (rule - 1, rule + 1)


def test_one_pack_less_than_the_smallest_order_is_no_order_tonight() -> None:
    always = replace(USUAL, changes_share=1.0)
    terms = Terms(100, 6, 8, 7)  # the smallest order is 12
    made = {
        ask(replace(S, variant_id=f"s/{i}", sold_28d=0), always, terms).order_units
        for i in range(100)
    }
    assert made == {0, 18}


def test_the_hand_stays_inside_the_budget_of_the_line() -> None:
    always = replace(USUAL, changes_share=1.0)
    for i in range(200):
        seen = replace(S, variant_id=f"s/{i}")
        rule = ask(seen).order_units
        made = ask(replace(seen, budget_cents=rule * 100), always)
        # One more cannot be paid, so then it is what the rule says.
        assert made.order_units in (rule, rule - 1) and not made.over_budget


def test_an_owner_leaves_a_slow_item_they_doubt_for_a_while_and_no_seller() -> None:
    habits = replace(USUAL, doubt_share=0.3, doubt_days=20)
    evenings = [D + timedelta(days=i) for i in range(400)]
    doubted = 0
    for item in range(60):
        slow = replace(S, variant_id=f"s/{item}", sold_28d=1)
        made = [ask(replace(slow, as_of=day), habits).order_units > 0 for day in evenings]
        doubted += made.count(False)
        # A doubt lasts 20 days, or several times that when the next one follows at once.
        spells = "".join("x" if ordered else "." for ordered in made).strip(".").split("x")
        assert all(len(spell) % 20 == 0 for spell in spells)
    assert 0.24 < doubted / (60 * len(evenings)) < 0.36
    for item in range(200):
        seller = replace(S, variant_id=f"s/{item}", sold_28d=3)
        assert ask(seller, habits) == ask(seller)


def test_a_doubt_stops_the_order_and_not_the_count_or_the_markdown() -> None:
    sure = replace(USUAL, markdown_after_days=20, doubt_share=1.0)
    for item in range(100):
        seen = replace(S, variant_id=f"s/{item}", recorded=1, sold_28d=2, days_since_sale=30)
        there = ask(seen, sure)
        assert there.recount and not there.order_units
        assert there.markdown_bps == ask(seen, replace(sure, doubt_share=0.0)).markdown_bps


# --- The buyer and the evening's plan ---


def test_a_generated_buyer_has_the_usual_habits_unless_asked() -> None:
    assert buyer(42, "store-0").habits == USUAL
    assert Buyer(1, 0, 1, 0).habits == USUAL
    assert buyer(42, "store-0", own_habits=False) == buyer(42, "store-0")
    own = buyer(42, "store-0", own_habits=True, allowance_floor=True)
    assert own.habits == HABITS["store-0"]
    assert (own.allowance_floor, own.adaptive, own.launch_buffer_days) == (True, True, 14)
    with pytest.raises(ValueError):
        replace(own, habits=None)


@pytest.mark.parametrize(
    ("name", "today"),
    [
        ("review_days", (1, 3, 7, 14)),
        ("skip_probability", (0, 0.1, 0.35)),
        ("launch_packs", (1, 2, 4)),
        ("cash_buffer_bps", (0, 1000, 3000)),
    ],
)
def test_the_buying_routine_is_drawn_from_ranges_that_hold_todays_lists(
    name: str, today: Sequence[float]
) -> None:
    low, high = RANGES[name]
    drawn = [getattr(buyer(42, store, own_habits=True), name) for store in STORES]
    assert all(low <= value <= high for value in (*drawn, *today))
    assert len(set(drawn)) >= (6 if name == "launch_packs" else 15)


def drawn_evening(rng: Random, habits: OwnerHabits) -> tuple[date, list[Line]]:
    """A store's lines on one evening, seen over the window this owner looks at."""
    day, window, lines = D + timedelta(days=rng.randrange(365)), habits.look_back_days, []
    for i in range(rng.randint(1, 14)):
        sold = rng.choice((0, 0, rng.randint(1, 4), rng.randint(3, 200)))
        seen = Snapshot(
            f"s/{i}",
            day,
            recorded=rng.choice((0, 0, rng.randint(-2, 30))),
            on_order=rng.choice((0, 0, rng.randint(1, 20))),
            sold_28d=sold,
            days_since_sale=rng.randint(0, window - 1) if sold else rng.randint(0, 250),
            budget_cents=rng.choice((rng.randint(0, 30_000), 5_000_000)),
            in_stock_days_28d=rng.choice((None, rng.randint(0, window))),
            observed_lead_days=rng.choice((None, rng.randint(1, 45))),
            look_back_days=window,
        )
        terms = Terms(
            rng.randint(100, 9_000),
            rng.choice((1, 2, 3, 6, 12)),
            rng.choice((1, 1, 8, 12)),
            rng.choice((7, 14, 28)),
        )
        launch = None
        if rng.random() < 0.4:
            launch = day + timedelta(days=rng.randint(-40, 40))
            seen = replace(seen, recorded=0, on_order=0, sold_28d=0)
        lines.append(Line(seen, terms, launch, launch_ordered=rng.random() < 0.3))
    return day, lines


def buy(day: date, lines: Sequence[Line], policy: Buyer, cash: int) -> Plan:
    return plan(42, "s", day, lines, policy, cash_cents=cash, due_cents=900, reserved_cents=700)


def test_with_own_habits_the_plan_keeps_every_rule_about_money_and_packs() -> None:
    placed = differs = marked = 0
    for case in range(3_000):
        rng = Random(f"evening/{case}")
        policy = replace(
            buyer(case, "s", own_habits=True, allowance_floor=True),
            review_days=1,
            flexible_launch=rng.random() < 0.5,
            partial_refills=rng.random() < 0.5,
        )
        day, lines = drawn_evening(rng, policy.habits)
        cash = rng.choice((rng.randint(-1_000, 60_000), 3_000_000))
        made = buy(day, lines, policy, cash)
        assert made == buy(day, lines, policy, cash)
        shuffled = rng.sample(lines, len(lines))
        assert made == buy(day, shuffled, policy, cash)

        costs = {order.variant_id: order.units * order.terms.unit_cents for order in made.orders}
        assert len(costs) == len(made.orders)
        assert made.available_cents <= max(0, cash - 1_600)
        assert made.remaining_cents == made.available_cents - sum(costs.values()) >= 0
        caps = {line.visible.variant_id: line.visible.budget_cents for line in lines}
        assert all(cost <= caps[variant] for variant, cost in costs.items())
        assert all(order.terms.valid(order.units) for order in made.orders)
        discounts = dict(made.discounts)
        assert not discounts.keys() & costs.keys()
        limits = policy.habits.markdown_bps
        assert limits and all(limits[0] <= bps <= limits[1] for bps in discounts.values())
        assert not set(made.deferred) & costs.keys()
        by_rule = replace(policy.habits, changes_share=0.0, doubt_share=0.0)
        exact = buy(day, lines, replace(policy, habits=by_rule), cash)
        if policy.habits.follows_the_rule:
            assert made == exact
        # A hand only touches orders.
        assert (made.recounts, made.discounts) == (exact.recounts, exact.discounts)
        placed, marked = placed + len(costs), marked + len(discounts)
        differs += made.orders != exact.orders
    assert placed > 3_000 and marked > 300 and differs > 300


def test_first_buys_are_changed_by_hand_too_but_never_called_off() -> None:
    terms = Terms(100, 6, 8, 7)
    policy = Buyer(1, 0, 3, 0, habits=replace(USUAL, changes_share=0.5, doubt_share=1.0))
    launches = [
        Line(replace(S, variant_id=f"s/{i}", sold_28d=0), terms, D + timedelta(days=7))
        for i in range(400)
    ]
    units = [order.units for order in buy(D, launches, policy, 10_000_000).orders]
    assert len(units) == 400 and set(units) == {12, 18, 24}
    assert 0.4 < sum(x != 18 for x in units) / 400 < 0.6
    smallest = [
        order.units
        for order in buy(D, launches, replace(policy, launch_packs=1), 10_000_000).orders
    ]
    assert len(smallest) == 400 and set(smallest) == {12, 18}


# --- Campaigns ---


def rows() -> list[Variant]:
    from jambo_ml.simulate.world.business import business
    from jambo_ml.simulate.world.catalog import catalog

    return catalog(42, business(42, 0), D)


def test_a_campaigns_discount_is_the_owners_and_nothing_else_about_it_changes() -> None:
    shown = rows()
    store_id = shown[0].store_id
    own = replace(USUAL, campaign_bps=(1000, 4500))
    given = set()
    for week in range(600):
        day = D + timedelta(weeks=week)
        usual = campaign(42, store_id, day, shown)
        offer = campaign(42, store_id, day, shown, habits=own)
        assert campaign(42, store_id, day, shown, habits=USUAL) == usual
        if usual is None:
            assert offer is None
            continue
        assert isinstance(offer, Campaign) and replace(offer, bps=usual.bps) == usual
        given.add(offer.bps)
    assert given == set(range(1000, 4501, 100))


# --- The guide ---


def test_the_guide_has_every_range_as_the_code_has_it() -> None:
    guide = (Path(__file__).parents[2] / "docs/world/OWNER-HABITS.md").read_text()
    written = {
        name: (float(low), float(high))
        for name, low, high in re.findall(
            r"^\| `(\w+)` \|.*\| ([\d.]+) to ([\d.]+) \|", guide, re.M
        )
    }
    assert written == dict(RANGES)
