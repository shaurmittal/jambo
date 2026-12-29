"""Core and seasonal styles (ml/docs/world/CORE-STYLES.md)."""

from dataclasses import replace
from datetime import date, timedelta
from fractions import Fraction
from statistics import mean

import pytest

from jambo_ml.simulate.world.buying import Buyer, Line, Plan, how_a_season_went, plan
from jambo_ml.simulate.world.core_styles import (
    CoreRule,
    SeasonBuy,
    StyleSeasons,
    core_rule,
    core_styles,
    is_out_of_season,
    is_refilled,
    season_begins,
    season_buy,
    season_of,
    sells_all_year,
    style_seasons,
    wanted_now,
)
from jambo_ml.simulate.world.lifecycle import Lifecycle
from jambo_ml.simulate.world.merchant import Snapshot, Terms

RULE = CoreRule(
    core_share=0.4,
    mistaken=0.1,
    wanted_after=0.1,
    season_days=120,
    depth=1.0,
    refilled_share=0.1,
    remembers=0.9,
)
DAY = timedelta(days=1)
FIRST = date(2026, 1, 5)
ITEM = ("style-1", "black")
D = date(2026, 3, 1)


# --- What an owner draws ---


def test_owners_differ_around_four_in_ten() -> None:
    rules = [core_rule(42, f"store-{n}") for n in range(2000)]
    assert 0.38 < mean(rule.core_share for rule in rules) < 0.45
    assert all(0.1 <= rule.core_share <= 0.8 and 0 <= rule.mistaken <= 0.2 for rule in rules)
    assert all(90 <= rule.season_days <= 210 and 0.5 <= rule.depth <= 1.1 for rule in rules)
    assert all(0.03 <= rule.wanted_after <= 0.3 for rule in rules)
    assert 0.33 < mean(rule.refilled_share for rule in rules) < 0.40
    assert all(0.05 <= rule.refilled_share <= 0.75 for rule in rules)
    assert all(0.7 <= rule.remembers <= 0.97 for rule in rules)
    assert rules[:20] == [core_rule(42, f"store-{n}") for n in range(20)]
    assert rules[:20] != [core_rule(43, f"store-{n}") for n in range(20)]
    with pytest.raises(ValueError, match="identity"):
        core_rule(42, " ")


@pytest.mark.parametrize(
    "change",
    [
        {"core_share": 1.1},
        {"mistaken": 1.1},
        {"wanted_after": -0.1},
        {"season_days": 366},
        {"depth": 0},
        {"season_days": 9},
    ],
)
def test_impossible_rules_are_refused(change: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="impossible"):
        replace(RULE, **change)


# --- What the owner calls core ---


def called(rule: CoreRule, store: str = "store-1") -> frozenset[str]:
    shapes = {f"b{n}": ("basic",) for n in range(50)} | {f"s{n}": ("seasonal",) for n in range(50)}
    return core_styles(42, store, rule, shapes, frozenset(shapes))


@pytest.mark.parametrize("share", [0, 0.25, 0.4, 1])
def test_the_share_of_the_opening_range_is_kept(share: float) -> None:
    assert len(called(replace(RULE, core_share=share))) == round(100 * share)


def test_what_sells_steadily_is_more_often_core() -> None:
    found = [name for n in range(60) for name in called(RULE, f"store-{n}")]
    assert 0.6 < sum(name.startswith("b") for name in found) / len(found) < 0.85


def known(store: str) -> StyleSeasons:
    profiles = {
        (f"s{n}", color): Lifecycle("basic", 1.0, 30, 200)
        for n in range(200)
        for color in ("red", "blue")
    }
    launches = dict.fromkeys(profiles, FIRST)
    return style_seasons(42, store, profiles, launches, FIRST, FIRST + 60 * DAY)


def test_the_owner_is_sometimes_wrong_as_often_as_drawn() -> None:
    for store in ("store-1", "store-2", "store-3"):
        found = known(store)
        wrong = len(found.core ^ found.called_core) / 200
        assert abs(wrong - found.rule.mistaken) < 0.08
        assert len(found.core) == round(found.rule.core_share * 200)


@pytest.mark.parametrize("begins", [date(2024, 2, 29), date(2023, 2, 28), date(2025, 12, 31)])
def test_shoppers_and_the_owner_go_by_the_same_days_in_every_year(begins: date) -> None:
    day = date(2026, 1, 1)
    while day < date(2029, 1, 1):
        start, _ = season_of(begins, RULE.season_days, day)
        assert (wanted_now(RULE, begins, day) == 1) == (start <= day)
        day += timedelta(days=1)


def test_shoppers_want_a_seasonal_style_mostly_in_its_season() -> None:
    begins = date(2025, 4, 1)
    for year in (2026, 2027):
        start = date(year, 4, 1)
        end = start + 119 * DAY
        assert wanted_now(RULE, begins, start) == wanted_now(RULE, begins, end) == 1
        assert wanted_now(RULE, begins, date(year, 12, 1)) == pytest.approx(0.1)
        before = [wanted_now(RULE, begins, start - n * DAY) for n in range(22)]
        after = [wanted_now(RULE, begins, end + n * DAY) for n in range(22)]
        assert before == after == sorted(before, reverse=True)
        assert before[21] == pytest.approx(0.1)
    # A season over the end of the year, one on February 29, and one that never ends.
    assert wanted_now(RULE, date(2025, 11, 20), date(2026, 1, 5)) == 1
    assert wanted_now(RULE, date(2024, 2, 29), date(2026, 2, 28)) == 1
    always = replace(RULE, season_days=365)
    assert all(wanted_now(always, begins, FIRST + n * DAY) == 1 for n in range(366))


def test_the_wish_is_about_what_is_really_seasonal() -> None:
    found = known("store-1")
    wishes = found.wishes(FIRST)
    assert {style for style, _ in wishes}.isdisjoint(found.core)
    assert len(wishes) == 2 * (200 - len(found.core))
    assert min(wishes.values()) < 0.31 and max(wishes.values()) == 1


def test_a_later_style_does_not_change_what_the_opening_ones_are() -> None:
    shapes = {f"b{n}": ("basic", "fad") for n in range(30)}
    opening = frozenset(shapes)
    before = core_styles(42, "store-1", RULE, shapes, opening)
    later = shapes | {f"new{n}": ("basic",) for n in range(30)}
    after = core_styles(42, "store-1", RULE, later, opening)
    assert before == after & opening
    assert 0 < len(after - opening) < 30


def test_few_seasonal_items_are_refilled_and_always_the_same_ones() -> None:
    chosen = [is_refilled(42, "store-1", RULE, f"style-{n}", "red") for n in range(2000)]
    assert 0.07 < mean(chosen) < 0.13
    assert not any(
        is_refilled(42, "s", replace(RULE, refilled_share=0), str(n), "red") for n in range(99)
    )


# --- When a season is ---


def begins(launch: date, shape: str = "basic", peak: int = 200) -> date:
    profile = Lifecycle(shape, 1.0, 30, peak)
    return season_begins(42, "store-1", RULE, ITEM, launch, FIRST, profile)


def test_a_season_begins_on_the_day_an_item_went_on_sale() -> None:
    for launch in (FIRST - 50 * DAY, FIRST + 90 * DAY):
        assert begins(launch) == launch


def test_an_old_item_has_its_season_around_its_best_time() -> None:
    start = begins(FIRST, "seasonal", 200)
    assert start.timetuple().tm_yday == 140 and start < FIRST
    assert begins(FIRST, "seasonal", 10).timetuple().tm_yday == 315
    # Any other old item has one on some day of the year, always the same.
    assert begins(FIRST) == begins(FIRST) < FIRST


def test_the_season_that_is_on_or_the_next_one() -> None:
    start = date(2026, 4, 1)
    end = start + 119 * DAY
    assert season_of(start, 120, date(2026, 1, 5)) == (start, end)
    assert season_of(start, 120, end) == (start, end)
    assert season_of(start, 120, end + DAY)[0] == date(2027, 4, 1)
    # A season that began last year is still on, but no season is before an item's first.
    assert season_of(date(2025, 11, 1), 120, FIRST)[0] == date(2025, 11, 1)
    assert season_of(date(2026, 11, 1), 120, FIRST)[0] == date(2026, 11, 1)
    assert season_of(date(2024, 2, 29), 120, date(2026, 1, 5))[0] == date(2026, 2, 28)
    # The longest season there can be always has a next one.
    for n in range(800):
        assert season_of(start, 365, FIRST + n * DAY)[1] >= FIRST + n * DAY


def test_the_buy_is_early_and_a_late_one_is_for_what_is_left() -> None:
    season = (date(2026, 4, 1), date(2026, 7, 29))
    assert season_buy(RULE, season, date(2026, 3, 10), 7, 14) is None
    assert season_buy(RULE, season, date(2026, 3, 11), 7, 14) == SeasonBuy(season[0], 120, 1.0)
    late = season_buy(RULE, season, date(2026, 6, 1), 7, 14)
    assert late == SeasonBuy(date(2026, 6, 8), 52, 1.0)
    assert season_buy(RULE, season, date(2026, 7, 20), 7, 14) is None


# --- What is ordered ---

OWNER = Buyer(1, 0, 1, 0, first_buy_by_sales=True)
OTHERS = [
    Line(Snapshot(f"s/o{n}/x/8", D, 9, 0, 7, 0, 10**7, in_stock_days_28d=28), Terms(100), at_most=0)
    for n in range(4)
]
HERE = Line(Snapshot("s/a/x/8", D, 2, 0, 7, 0, 10**7, in_stock_days_28d=28), Terms(100), at_most=0)
SEASON = SeasonBuy(D + 7 * DAY, 100, 1.0)


def planned(line: Line, owner: Buyer = OWNER) -> Plan:
    return plan(1, "s", D, [line, *OTHERS], owner, cash_cents=10**7, due_cents=0, reserved_cents=0)


def ordered(line: Line, owner: Buyer = OWNER) -> int:
    made = planned(line, owner).orders
    return sum(o.units for o in made if o.variant_id == line.visible.variant_id)


def test_one_buy_lasts_for_the_season() -> None:
    assert ordered(HERE) == 0
    # A quarter of a unit a day for 100 days, less the 2 that are there.
    assert ordered(replace(HERE, season=SEASON)) == 23
    half = replace(SEASON, depth=0.5)
    assert ordered(replace(HERE, season=half)) == 11
    there = replace(HERE.visible, on_order=30)
    assert ordered(replace(HERE, visible=there, season=SEASON)) == 0


def test_packs_count_and_a_dropped_item_is_not_bought_again() -> None:
    packs = Terms(100, pack=6, minimum=6)
    assert ordered(replace(HERE, terms=packs, season=SEASON)) % 6 == 0
    assert ordered(replace(HERE, season=SEASON, dropped=True)) == 0


def test_an_owner_who_cannot_tell_what_sells_waits() -> None:
    other = replace(HERE, visible=replace(HERE.visible, variant_id="s/a/x/9", sold_28d=0))
    assert ordered(replace(other, season=SEASON)) == 0


def test_sales_out_of_season_do_not_make_the_next_buy_small() -> None:
    # Nothing sold in 28 days counts, unless they were out of its season. Then the owner goes by
    # what the store sells of the size: a quarter of a unit a day for 100 days, less the 2 there.
    dull = replace(HERE, visible=replace(HERE.visible, sold_28d=0), season=SEASON)
    assert 0 < ordered(dull) < 23
    assert ordered(replace(dull, out_of_season=True)) == 23


def test_a_season_is_remembered_by_what_sold_while_it_was_there() -> None:
    def went(**change: float) -> float:
        usual = dict(sold=60, evenings=600, sizes=5, usual=0.1, before=1.0)
        return how_a_season_went(**(usual | change))

    assert went() == pytest.approx(1)
    assert went(sold=120) == pytest.approx((1200 + 70) / 670)
    # Sold out after a third of the season: as good an item, and a little less sure.
    assert 1.7 < went(sold=40, evenings=200) < went(sold=120)
    # With little to see the owner stays with what they thought.
    assert went(sold=0, evenings=1, before=3.0) > 2.9
    assert went(sold=0, evenings=600, before=3.0) < 0.4
    assert went(usual=0.0, sold=0, before=2.0) == 2.0
    for wrong in ({"sizes": 0}, {"sold": -1}, {"before": 0.0}, {"usual": float("nan")}):
        with pytest.raises(ValueError, match="impossible season"):
            went(**wrong)


def test_well_out_of_its_season_is_three_weeks_from_both() -> None:
    start, end = season_of(date(2026, 4, 1), 120, date(2026, 5, 1))
    begins, last = date(2025, 4, 1), end
    for day, out in (
        (last, False),
        (last + 21 * DAY, False),
        (last + 22 * DAY, True),
        (date(2027, 4, 1) - 22 * DAY, True),
        (date(2027, 4, 1) - 21 * DAY, False),
        (start, False),
    ):
        assert is_out_of_season(begins, 120, day) is out


def test_half_of_what_it_sold_in_its_season_is_all_year() -> None:
    assert sells_all_year(9, 7.9) is None
    assert sells_all_year(4, 8.0) is True
    assert sells_all_year(3, 8.0) is False
    for wrong in ((-1, 8.0), (1, -1.0), (1, float("nan"))):
        with pytest.raises(ValueError, match="impossible sales"):
            sells_all_year(*wrong)


def test_a_belief_in_what_is_bought_again_is_told_against_the_average() -> None:
    line = replace(HERE, season=SEASON, out_of_season=True, belief=2.0)
    sure = replace(OWNER, belief_pull=1.0)
    assert ordered(line, sure) == 48
    assert ordered(line, replace(sure, average_belief=2.0)) == 23
    # What the owner remembers of its last season is told against the average already.
    known = replace(line, last_season=1.0)
    assert ordered(known, replace(sure, average_belief=2.0)) == 23


def test_an_owner_buys_more_of_what_sold_well_last_season() -> None:
    line = replace(HERE, season=SEASON, out_of_season=True)
    assert ordered(replace(line, last_season=1.0)) == ordered(line) == 23
    assert ordered(replace(line, last_season=3.0)) == 73
    assert ordered(replace(line, last_season=0.5)) == 11
    # The memory goes before the opinion, and nobody buys more than the guard rail lets them.
    assert ordered(replace(line, last_season=3.0, belief=0.1)) == 73
    assert ordered(replace(line, last_season=50.0)) == 148
    with pytest.raises(ValueError, match="remembers"):
        replace(line, last_season=0.0)


def test_items_out_of_season_do_not_lower_what_is_expected_of_others() -> None:
    new = Line(Snapshot("s/n/x/8", D, 0, 0, 0, 0, 10**7), Terms(100), D + 7 * DAY, season=SEASON)
    dull = replace(HERE, visible=replace(HERE.visible, sold_28d=0, variant_id="s/d/x/8"))

    def bought(*others: Line) -> int:
        made = plan(
            *(1, "s", D, [new, *others], OWNER),
            **{"cash_cents": 10**7, "due_cents": 0, "reserved_cents": 0},
        )
        return sum(o.units for o in made.orders if o.variant_id == "s/n/x/8")

    assert bought(*OTHERS) == bought(*OTHERS, replace(dull, out_of_season=True)) == 25
    assert bought(*OTHERS, dull) < 25
    # When no item in season can tell, those out of it are better than nothing.
    assert bought(*(replace(line, out_of_season=True) for line in OTHERS)) == 25


def test_a_launch_of_a_seasonal_item_is_bought_for_its_season() -> None:
    new = Line(Snapshot("s/n/x/8", D, 0, 0, 0, 0, 10**7), Terms(100), D + 7 * DAY)
    assert 0 < ordered(new) < ordered(replace(new, season=SEASON)) == 25


def test_nobody_gets_more_than_one_order_for_an_item_in_an_evening() -> None:
    both = replace(HERE, at_most=None, season=SEASON, visible=replace(HERE.visible, recorded=0))
    orders = [o for o in planned(both).orders if o.variant_id == "s/a/x/8"]
    assert len(orders) == 1 and orders[0].units == 25


def test_a_buy_for_no_days_is_impossible() -> None:
    with pytest.raises(ValueError, match="impossible"):
        SeasonBuy(D, 0, 1.0)
    assert Fraction(SEASON.depth) == 1
