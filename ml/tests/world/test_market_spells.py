"""Trends and moods of a region that begin and end on days of their own.

market(..., drawn_spells=True). Without it the answers are held in test_demand_habits_off.py.
"""

from collections import Counter
from collections.abc import Callable
from datetime import date, timedelta
from itertools import groupby
from statistics import mean, median

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare
from jambo_ml.simulate.world.lifecycle import (
    ECONOMY_DAYS,
    TREND_DAYS,
    Market,
    market,
    spell_start,
)
from jambo_ml.simulate.world.shopper import preferences

DAY = date(2026, 1, 5)
ZONES = ("America/Los_Angeles", "America/New_York", "America/Toronto", "America/Vancouver")


def spells(kind: str, seed: int, zone: str, days: int, start: date = DAY) -> list[int]:
    """The first day of every spell that begins in this many days, as day numbers."""
    first = start.toordinal()
    begins = [spell_start(kind, seed, zone, first + n) for n in range(days)]
    return [day for day, _ in groupby(begins) if day >= first]


def share_on_a_grid(changes: list[int], step: int) -> float:
    return mean(day % step == 0 for day in changes)


def test_the_old_trends_all_change_on_one_grid() -> None:
    # What this is about. The same count as below, on the code as it was.
    changes = []
    for seed in range(20):
        states = [market(seed, "UTC", DAY + timedelta(days=n)) for n in range(400)]
        changes += [
            DAY.toordinal() + n
            for n in range(1, 400)
            if (states[n].trend_group, states[n].trend_factor)
            != (states[n - 1].trend_group, states[n - 1].trend_factor)
        ]
    assert share_on_a_grid(changes, 14) == 1


@pytest.mark.parametrize(
    ("step", "seen"),
    [
        (14, lambda m: (m.trend_group, m.trend_factor)),
        (91, lambda m: m.price_pressure),
    ],
)
def test_drawn_spells_begin_on_no_grid(step: int, seen: Callable[[Market], object]) -> None:
    changes = []
    for seed in range(60):
        for zone in ZONES:
            states = [
                seen(market(seed, zone, DAY + timedelta(days=n), drawn_spells=True))
                for n in range(730)
            ]
            changes += [DAY.toordinal() + n for n in range(1, 730) if states[n] != states[n - 1]]
    assert len(changes) > 1000
    # Chance is one in `step`. Every phase of the old grid is about as common.
    assert share_on_a_grid(changes, step) == pytest.approx(1 / step, abs=0.02)
    phases = Counter(day % step for day in changes)
    assert len(phases) == step
    assert max(phases.values()) < 3 * len(changes) / step


@pytest.mark.parametrize(("kind", "limits"), [("trend", TREND_DAYS), ("economy", ECONOMY_DAYS)])
def test_a_spell_lasts_a_drawn_number_of_days(kind: str, limits: tuple[int, int]) -> None:
    low, high = limits
    lengths = []
    for seed in range(12):
        # Long enough to cross from one stretch of drawn spells into the next, twice.
        begins = spells(kind, seed, "UTC", 9000)
        lengths += [b - a for a, b in zip(begins, begins[1:], strict=False)]
    assert low <= min(lengths) and max(lengths) <= high
    assert set(range(low, high + 1)) <= set(lengths) or kind == "economy"
    assert len(set(lengths)) >= 36
    today = {"trend": 14, "economy": 91}[kind]
    assert low < today < high
    assert today * 0.7 < median(lengths) < today * 1.4


def test_the_beat_differs_by_seed_and_by_region() -> None:
    begins = {
        (seed, zone): tuple(spells("trend", seed, zone, 365))
        for seed in range(50)
        for zone in ZONES
    }
    assert len(set(begins.values())) == len(begins)
    first = Counter(days[0] - DAY.toordinal() for days in begins.values())
    assert len(first) > 20 and max(first.values()) < 25


def test_a_day_s_market_does_not_depend_on_the_days_asked_before() -> None:
    from jambo_ml.simulate.world import lifecycle as code

    days = [DAY + timedelta(days=n * 97 % 5000 - 1000) for n in range(400)]

    def ask(asked: list[date]) -> dict[date, Market]:
        market.cache_clear()
        code._spell_starts.cache_clear()
        return {day: market(42, "UTC", day, drawn_spells=True) for day in asked}

    everything = ask(days)
    assert ask(sorted(days)) == ask(sorted(days, reverse=True)) == everything
    for day in days[::40]:  # the very first question
        assert ask([day])[day] == everything[day]


def test_all_stores_of_a_region_share_the_trend_and_the_mood() -> None:
    region: dict[tuple[str, date], set[Market]] = {}
    for index in range(12):
        store = business(42, index)
        rows = catalog(42, store, DAY)
        policy = preferences(42, store)
        for n in range(0, 200, 25):
            day = DAY + timedelta(days=n)
            state = market(42, store.timezone, day, drawn_spells=True)
            region.setdefault((store.timezone, day), set()).add(state)
            given = prepare(42, store, day, rows, policy, state=state)
            assert prepare(42, store, day, rows, policy, trends=True, drawn_spells=True) == given
    assert all(len(states) == 1 for states in region.values())


def test_the_size_of_a_trend_and_a_mood_is_a_number_and_no_list() -> None:
    states = {
        (seed, spell_start("trend", seed, "UTC", (DAY + timedelta(days=n)).toordinal())): market(
            seed, "UTC", DAY + timedelta(days=n), drawn_spells=True
        )
        for seed in range(150)
        for n in range(0, 365, 7)
    }
    factors = [state.trend_factor for state in states.values()]
    up, down = [f for f in factors if f > 1], [f for f in factors if f < 1]
    # As today: half of the trends are none, a third is up and a sixth is down.
    assert mean(f == 1 for f in factors) == pytest.approx(1 / 2, abs=0.03)
    assert len(up) / len(factors) == pytest.approx(1 / 3, abs=0.03)
    assert len(set(up)) == len(up) and len(set(down)) == len(down)
    assert min(up) < 1.7 and 7 < max(up) <= 8
    assert 0.125 <= min(down) < 0.14 and max(down) > 0.6
    assert {state.trend_group for state in states.values()} == set(range(8))

    moods = {market(s, "UTC", DAY, drawn_spells=True).price_pressure for s in range(1000)}
    assert min(moods) < -0.45 and max(moods) > 0.95 and len(moods) > 500


def test_trends_can_still_be_switched_off_and_bad_switches_are_refused() -> None:
    for n in range(0, 365, 10):
        day = DAY + timedelta(days=n)
        on = market(42, "UTC", day, drawn_spells=True)
        off = market(42, "UTC", day, drawn_spells=True, trends=False)
        assert off == Market(on.price_pressure, on.trend_group, 1.0)
    store = business(42, 0)
    rest = store, DAY, catalog(42, store, DAY), preferences(42, store)
    with pytest.raises(ValueError):
        market(42, "UTC", DAY, drawn_spells=1)  # type: ignore[arg-type]
    with pytest.raises(ValueError):  # the old 12-fold trends belong to the old grid
        market(42, "UTC", DAY, drawn_spells=True, legacy_spikes=True)
    with pytest.raises(ValueError):
        prepare(42, *rest, drawn_spells=1)  # type: ignore[arg-type]
    with pytest.raises(ValueError):  # the market is given, so there is nothing to draw
        prepare(42, *rest, state=Market(0, 0, 1), drawn_spells=True)
