"""An owner may see the seasons coming. Off, every month is like the last one."""

from dataclasses import fields, replace
from datetime import date, timedelta
from functools import partial
from math import log
from random import Random

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Buyer, Line, plan
from jambo_ml.simulate.world.calendar import (
    USUAL_CALENDAR,
    StoreCalendar,
    season_factor,
    season_ranges,
    store_calendar,
)
from jambo_ml.simulate.world.habits import USUAL
from jambo_ml.simulate.world.merchant import Snapshot, Terms, decide
from jambo_ml.simulate.world.season_view import SIGHT, SeasonView, season_view

SEASONS = ("christmas", "black_friday", "boxing_week", "back_to_school", "quiet_winter")
CHRISTMAS = SeasonView("USD", StoreCalendar(christmas=3.0, christmas_days=35), 0.5)
OCTOBER, DECEMBER = date(2026, 10, 1), date(2026, 12, 1)
T = Terms(100, lead_days=14)


def seen(day: date, sold: int = 28, *, recorded: int = 0, days: int | None = 28) -> Snapshot:
    return Snapshot("s/style-0/blue/9", day, recorded, 0, sold, 0, 10**9, days)


def order(day: date, view: SeasonView | None, **given: int) -> int:
    # Every evening is a review, nothing is skipped and no safety margin is added.
    made = decide(1, seen(day, **given), T, review_days=1, skip_probability=0, seasons=view)
    return made.order_units


# --- What an owner expects ---


def test_it_is_the_mean_of_the_days_ahead_over_the_mean_of_the_days_seen() -> None:
    for day in (date(2026, 11, 20), DECEMBER, date(2026, 12, 20), date(2027, 1, 3)):
        factor = partial(season_factor, CHRISTMAS.believed, "USD")
        before = [factor(day - timedelta(days=n)) for n in range(28)]
        ahead = [factor(day + timedelta(days=n)) for n in range(1, 16)]
        expected = 100 * (sum(ahead) / 15) / (sum(before) / 28)
        assert CHRISTMAS.percent(day, 28, 15) == round(expected)


def test_it_rises_before_christmas_and_falls_before_january() -> None:
    assert CHRISTMAS.percent(OCTOBER, 28, 15) == 100
    assert CHRISTMAS.percent(DECEMBER, 28, 15) > 150
    assert CHRISTMAS.percent(date(2026, 12, 23), 28, 15) < 60


def test_the_days_ahead_can_begin_later() -> None:
    late = date(2026, 12, 10)
    factor = partial(season_factor, CHRISTMAS.believed, "USD")
    ahead = [factor(late + timedelta(days=n)) for n in range(1, 8)]
    assert CHRISTMAS.percent(OCTOBER, 28, 7, late) == round(100 * sum(ahead) / 7)
    # A launch that is late already is bought for the days from now on.
    assert CHRISTMAS.percent(DECEMBER, 28, 7, OCTOBER) == CHRISTMAS.percent(DECEMBER, 28, 7)


@pytest.mark.parametrize("days", [(0, 7), (7, 0), (True, 7), (7, 1.5)])
def test_impossible_windows_are_refused(days: tuple[int, int]) -> None:
    with pytest.raises(ValueError, match="days"):
        CHRISTMAS.percent(OCTOBER, *days)


# --- What an owner does with it ---


def test_off_it_is_todays_order_and_off_is_the_default() -> None:
    assert Buyer(1, 0, 1, 0).seasons is None
    for day in (OCTOBER, DECEMBER):
        assert order(day, None) == 15  # one a day for 15 days
        assert order(day, SeasonView("USD", StoreCalendar(), 0.5)) == 15
    with pytest.raises(ValueError, match="invalid buyer policy"):
        Buyer(1, 0, 1, 0, seasons="Christmas")
    with pytest.raises(ValueError, match="invalid policy"):
        decide(1, seen(OCTOBER), T, seasons="Christmas")


def test_an_owner_buys_more_before_the_season_and_less_before_its_end() -> None:
    assert order(OCTOBER, CHRISTMAS) == 15
    percent = CHRISTMAS.percent(DECEMBER, 28, 15)
    assert order(DECEMBER, CHRISTMAS) == -(-15 * percent // 100) > 22
    assert 0 < order(date(2026, 12, 23), CHRISTMAS) < 9


def test_what_is_there_still_counts() -> None:
    wanted = order(DECEMBER, CHRISTMAS)
    assert order(DECEMBER, CHRISTMAS, recorded=20) == wanted - 20
    assert order(DECEMBER, CHRISTMAS, recorded=wanted) == 0


def test_the_days_seen_are_those_the_sales_come_from() -> None:
    """An item back in stock for a week sold in that week, which was already in the season."""
    day = date(2026, 12, 12)
    assert CHRISTMAS.percent(day, 7, 15) < CHRISTMAS.percent(day, 28, 15)
    assert order(day, CHRISTMAS, sold=7, days=7) == -(-15 * CHRISTMAS.percent(day, 7, 15) // 100)


def test_an_item_that_does_not_sell_gets_no_season() -> None:
    # The one unit every item is kept at.
    assert order(DECEMBER, CHRISTMAS, sold=0) == order(DECEMBER, None, sold=0) == 1


def test_a_first_buy_by_sales_is_for_the_season_it_launches_in() -> None:
    owner = Buyer(1, 0, 2, 0, launch_buffer_days=14, first_buy_by_sales=True, seasons=CHRISTMAS)

    def first_buy(launch: date, policy: Buyer) -> int:
        day = launch - timedelta(days=20)
        known = Line(Snapshot("s/style-1/blue/9", day, 500, 0, 28, 0, 10**9, 28), T)
        new = Line(Snapshot("s/style-2/blue/9", day, 0, 0, 0, 0, 10**9, 0), T, launch)
        made = plan(
            *(1, "s", day, [known, new], policy),
            cash_cents=10**9,
            due_cents=0,
            reserved_cents=0,
        )
        return {o.variant_id: o.units for o in made.orders}["s/style-2/blue/9"]

    without = replace(owner, seasons=None)
    # 1.3 times the wait, and a day until the next review.
    assert first_buy(OCTOBER, without) == first_buy(DECEMBER, without) == 20
    assert first_buy(OCTOBER, owner) == 20
    assert first_buy(DECEMBER, owner) > 35
    # The usual packs are a habit and follow no season.
    usual = replace(owner, first_buy_by_sales=False)
    assert first_buy(DECEMBER, usual) == first_buy(DECEMBER, replace(usual, seasons=None)) == 2


# --- What is drawn ---


def views(seed: int = 42, stores: int = 600) -> list[tuple[StoreCalendar, SeasonView | None]]:
    drawn = []
    for index in range(stores):
        store = business(seed, index)
        calendar = store_calendar(seed, store)
        drawn.append((calendar, season_view(seed, store, calendar)))
    return drawn


def test_some_owners_see_nothing_coming_and_nobody_sees_it_exactly() -> None:
    drawn = views()
    seeing = [view for _, view in drawn if view is not None]
    assert 0.24 < 1 - len(seeing) / len(drawn) < 0.36
    assert all(SIGHT[0] <= view.sight <= SIGHT[1] < 1 for view in seeing)
    assert min(v.sight for v in seeing) < 0.05 and max(v.sight for v in seeing) > 0.85
    exact = sum(
        abs(getattr(view.believed, name) - getattr(calendar, name)) < 1e-6
        for calendar, view in drawn
        if view is not None
        for name in SEASONS
    )
    assert exact == 0


def test_a_view_holds_only_what_an_owner_can_have_an_opinion_on() -> None:
    """The dates and five guesses. Not the week, the good months or the year's level."""
    untouched = {f.name for f in fields(StoreCalendar)} - {*SEASONS, "christmas_days"}
    for index in range(100):
        store = business(7, index)
        view = season_view(7, store, store_calendar(7, store))
        if view is None:
            continue
        assert view.currency == store.currency
        assert all(getattr(view.believed, x) == getattr(USUAL_CALENDAR, x) for x in untouched)
        for name, (low, high) in season_ranges(store).items():
            assert low <= getattr(view.believed, name) <= high


def test_a_better_sight_is_nearer_the_truth() -> None:
    far: dict[bool, list[float]] = {True: [], False: []}
    for seed in (42, 7, 11, 23):
        for calendar, view in views(seed, 400):
            if view is not None and (view.sight < 0.3 or view.sight > 0.6):
                gap = abs(log(view.believed.christmas) - log(calendar.christmas))
                far[view.sight > 0.6].append(gap)
    assert sum(far[True]) / len(far[True]) < 0.5 * sum(far[False]) / len(far[False])


def test_a_store_without_seasons_has_no_view_of_them() -> None:
    assert season_view(42, business(42, 0), USUAL_CALENDAR) is None


def test_the_draw_is_the_stores_own_and_moves_no_other() -> None:
    store = business(42, 3)
    calendar = store_calendar(42, store)
    assert season_view(42, store, calendar) == season_view(42, store, calendar)
    assert len({repr(season_view(42, business(42, n), calendar)) for n in range(40)}) > 20
    assert len({repr(season_view(seed, store, calendar)) for seed in range(40)}) > 20


def test_plans_with_a_view_stay_legal_and_paid_for() -> None:
    more = less = 0
    for case in range(1_500):
        rng = Random(f"season-plan/{case}")
        store = business(case % 5, case % 40)
        view = season_view(case % 5, store, store_calendar(case % 5, store))
        day = date(2026, 1, 5) + timedelta(days=rng.randrange(730))
        lines = []
        for style in range(rng.randint(1, 12)):
            pack = rng.choice((1, 2, 6))
            terms = Terms(rng.randint(300, 9_000), pack, pack, rng.choice((7, 14, 28)))
            vid = f"{store.store_id}/style-{style}/blue/M"
            sold = rng.choice((0, rng.randint(1, 5), rng.randint(5, 200)))
            snap = Snapshot(vid, day, rng.randint(-2, 40), 0, sold, 0, 10**7, rng.randint(0, 28))
            lines.append(Line(snap, terms))
        ask = partial(
            *(plan, 1, store.store_id, day, lines),
            cash_cents=rng.randint(0, 3_000_000),
            due_cents=0,
            reserved_cents=0,
        )
        owner = Buyer(1, 0, 1, 1000, partial_refills=True, adaptive=True, habits=USUAL)
        made, usual = ask(replace(owner, seasons=view)), ask(owner)
        spent = sum(o.units * o.terms.unit_cents for o in made.orders)
        assert made.remaining_cents == made.available_cents - spent >= 0
        assert all(o.terms.valid(o.units) for o in made.orders)
        units = sum(o.units for o in made.orders) - sum(o.units for o in usual.orders)
        more, less = more + (units > 0), less + (units < 0)
    assert min(more, less) > 100
