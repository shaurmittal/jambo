"""Owners who try to win people back: what it costs, and how many more come."""

import subprocess
import sys
from dataclasses import replace
from datetime import date, timedelta
from itertools import combinations
from random import Random
from statistics import mean

import pytest

from jambo_ml.simulate.world import wins_back as module
from jambo_ml.simulate.world.wins_back import (
    WinsBack,
    visits_factor,
    win_back_bills,
    wins_back,
)

D = date(2026, 1, 5)
DAY = timedelta(days=1)
STORES = [f"store-{n}" for n in range(2000)]
MARGIN = 300_000.0  # cents a week
RULE = WinsBack(cost_cents=20_000, most_more=0.08, builds_days=20, fades_days=40)
IN_VAIN = replace(RULE, most_more=0.0)
END = D + 100 * DAY


def more(day: int, ended: date | None = None, rule: WinsBack = RULE) -> float:
    """What is added to the visits so many days after the beginning."""
    return visits_factor(rule, D + day * DAY, D, ended) - 1


def test_a_store_has_one_draw_and_others_have_their_own() -> None:
    assert wins_back(42, "store-1", MARGIN) == wins_back(42, "store-1", MARGIN)
    assert wins_back(42, "store-1", MARGIN) != wins_back(7, "store-1", MARGIN)
    assert len({wins_back(42, store, 1e9).cost_cents for store in STORES}) > 1900


def test_in_half_of_the_stores_nobody_comes_and_in_no_store_more_than_a_tenth() -> None:
    more = [wins_back(42, store, MARGIN).most_more for store in STORES]
    assert mean(n == 0 for n in more) == pytest.approx(0.5, abs=0.04)
    some = [n for n in more if n]
    assert 0 < min(some) < 0.003
    assert 0.097 < max(some) <= 0.1
    assert mean(some) == pytest.approx(0.05, abs=0.003)


def test_the_effort_costs_a_part_of_what_the_owner_expects_to_earn() -> None:
    a_month = MARGIN * 52 / 12
    costs = [wins_back(42, store, MARGIN).cost_cents for store in STORES]
    assert all(type(cents) is int and cents % 1000 == 0 for cents in costs)
    assert 0.01 * a_month - 500 <= min(costs) < 0.012 * a_month
    assert 0.058 * a_month < max(costs) <= 0.06 * a_month + 500
    assert mean(costs) == pytest.approx(0.035 * a_month, rel=0.03)
    # Nobody has messages and an event for nothing, however small the shop.
    for margin in (0.0, -5000.0, 1.0):
        assert {wins_back(42, store, margin).cost_cents for store in STORES[:50]} == {5000}


def test_the_size_of_the_store_moves_the_cost_and_nothing_else() -> None:
    for store in STORES[:50]:
        small, large = wins_back(42, store, MARGIN), wins_back(42, store, 10 * MARGIN)
        assert replace(small, cost_cents=large.cost_cents) == large


def test_the_days_fill_their_ranges_evenly() -> None:
    rules = [wins_back(42, store, MARGIN) for store in STORES]
    for name, low, high in (("builds_days", 14, 60), ("fades_days", 14, 90)):
        values = [getattr(rule, name) for rule in rules]
        assert (min(values), max(values)) == (low, high)
        assert mean(values) == pytest.approx((low + high) / 2, abs=2)


def test_no_part_of_the_draw_goes_with_another() -> None:
    """Above all, who pays more does not get more people for it."""
    rules = [rule for store in STORES if (rule := wins_back(42, store, MARGIN)).most_more]
    middles = {name: mean(getattr(rule, name) for rule in rules) for name in RULE.__slots__}
    for one, other in combinations(middles, 2):
        high = [getattr(r, other) > middles[other] for r in rules if getattr(r, one) > middles[one]]
        assert mean(high) == pytest.approx(0.5, abs=0.09)
    cheap = [wins_back(42, s, MARGIN) for s in STORES]
    middle = mean(rule.cost_cents for rule in cheap)
    in_vain = [rule.most_more == 0 for rule in cheap if rule.cost_cents > middle]
    assert mean(in_vain) == pytest.approx(0.5, abs=0.06)


def test_a_draw_that_cannot_be_is_refused() -> None:
    for wrong in (
        {"cost_cents": -1},
        {"cost_cents": 0},
        {"cost_cents": 100.0},
        {"most_more": -0.01},
        {"most_more": 0.11},
        {"most_more": float("nan")},
        {"most_more": "0"},
        {"builds_days": 0},
        {"fades_days": 0},
        {"fades_days": 3.5},
    ):
        with pytest.raises(ValueError, match="impossible way to win people back"):
            replace(RULE, **wrong)
    with pytest.raises(ValueError, match="store identity"):
        wins_back(42, "", MARGIN)
    with pytest.raises(ValueError, match="margin"):
        wins_back(42, "store-1", float("inf"))


def test_a_month_is_paid_when_it_begins() -> None:
    def days(ended: date | None) -> list[int]:
        found = []
        for n in range(-40, 200):
            bills = win_back_bills(RULE, D + n * DAY, D, ended)
            assert bills in ([], [("events/win-back", 20_000)])
            found += [n] * len(bills)
        return found

    assert days(None) == [0, 30, 60, 90, 120, 150, 180]
    # Nothing is owed from the end on, and nothing comes back of a month that was begun.
    assert days(D + 60 * DAY) == [0, 30]
    assert days(D + 61 * DAY) == [0, 30, 60]
    assert days(D) == []
    assert win_back_bills(RULE, D, None, None) == []


def test_an_effort_in_vain_costs_as_much() -> None:
    assert win_back_bills(IN_VAIN, D, D, None) == win_back_bills(RULE, D, D, None) != []


def test_people_come_little_by_little_and_stay_while_it_lasts() -> None:
    assert more(0) == pytest.approx(0.08 / 20)
    assert more(9) == pytest.approx(0.04)
    for n in (19, 20, 100, 2000):
        assert more(n) == pytest.approx(0.08)


def test_after_the_end_they_stay_away_again_little_by_little() -> None:
    assert more(99, END) == pytest.approx(0.08)
    assert more(100, END) == pytest.approx(0.08 * 39 / 40)
    assert more(119, END) == pytest.approx(0.04)
    assert more(138, END) == pytest.approx(0.08 / 40)
    # Who stops halfway loses what they had got to, and gets no more.
    halfway = D + 10 * DAY
    assert more(9, halfway) == pytest.approx(0.04)
    assert more(10, halfway) == pytest.approx(0.04 * 39 / 40)
    assert more(29, halfway) == pytest.approx(0.02)


def test_outside_of_the_effort_nothing_changes_at_all() -> None:
    """Exactly 1, so a run in which it never begins is the same to the last bit."""
    for n in (-400, -1, 139, 140, 5000):
        assert visits_factor(RULE, D + n * DAY, D, END) == 1.0
    assert visits_factor(RULE, D - DAY, D, None) == 1.0
    assert visits_factor(RULE, D, None, None) == 1.0
    # Called off before the first day.
    assert all(visits_factor(RULE, D + n * DAY, D, D) == 1.0 for n in range(100))


def test_where_nobody_comes_nobody_ever_does() -> None:
    for ended in (None, END):
        assert all(visits_factor(IN_VAIN, D + n * DAY, D, ended) == 1.0 for n in range(-5, 300))


def test_no_store_gets_more_than_its_own_most_and_it_only_falls_after_the_end() -> None:
    for store in STORES[:200]:
        rule = wins_back(42, store, MARGIN)
        seen = [visits_factor(rule, D + n * DAY, D, END) for n in range(250)]
        assert all(1 <= factor <= 1 + rule.most_more for factor in seen)
        assert max(seen) == pytest.approx(1 + rule.most_more)
        assert seen[:100] == sorted(seen[:100])
        assert seen[99:] == sorted(seen[99:], reverse=True)
        assert set(seen[190:]) == {1.0}


def test_nobody_knows_beforehand_when_it_will_end() -> None:
    """Up to the end it is the same as an effort that never does."""
    for n in range(100):
        assert more(n, END) == more(n)
        assert win_back_bills(RULE, D + n * DAY, D, END) == win_back_bills(
            RULE, D + n * DAY, D, None
        )


def test_every_throw_has_a_name_of_its_own(monkeypatch: pytest.MonkeyPatch) -> None:
    """The seed and the store are in each name. What comes after the draw throws nothing."""
    names = []

    def noted(name: str) -> Random:
        names.append(name)
        return Random(name)

    monkeypatch.setattr(module, "Random", noted)
    rule = wins_back(42, "store-1", MARGIN)
    assert len(names) == len(set(names)) == 4
    assert all(name.startswith("wins-back-v1/42/store-1/") for name in names)
    visits_factor(rule, D, D, None)
    win_back_bills(rule, D, D, None)
    assert len(names) == 4


def test_days_that_cannot_be_are_refused() -> None:
    for began, ended in ((D, D - DAY), (None, D)):
        for ask in (win_back_bills, visits_factor):
            with pytest.raises(ValueError, match="ends before it begins"):
                ask(RULE, D, began, ended)


def test_it_never_loads_the_runtime() -> None:
    """In a Python of its own, because other tests have loaded the runtime into this one."""
    look = (
        "import sys, jambo_ml.simulate.world.wins_back; "
        "print(*(m for m in sys.modules if m.startswith('jambo_ml.simulate.')))"
    )
    done = subprocess.run([sys.executable, "-c", look], capture_output=True, text=True, check=True)
    loaded = done.stdout.split()
    assert "jambo_ml.simulate.world.wins_back" in loaded
    assert [name for name in loaded if not name.startswith("jambo_ml.simulate.world")] == []
