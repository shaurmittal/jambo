"""The end of a supplier's patience (world/ends_it.py)."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from statistics import median

import pytest

from jambo_ml.simulate.world.ends_it import (
    AFTER_DAYS,
    COURT_DAYS,
    DOES,
    WORTH_CENTS,
    Ended,
    EndsIt,
    ends_it,
    ends_tonight,
)

TODAY = date(2026, 6, 1)
SUES = EndsIt(after_days=90, does="court", worth_cents=100_000, court_days=60)
MANY = [f"S{n}" for n in range(4000)]


def ago(days: int) -> date:
    return TODAY - timedelta(days=days)


@pytest.mark.parametrize("kind", ["established", "small"])
def test_what_is_drawn(kind: str) -> None:
    rules = [ends_it(42, name, kind) for name in MANY]
    for values, (low, high) in (
        ([rule.after_days for rule in rules], AFTER_DAYS[kind]),
        ([rule.court_days for rule in rules], COURT_DAYS),
    ):
        assert (min(values), max(values)) == (low, high)
        assert median(values) == pytest.approx((low + high) / 2, rel=0.05)
    worth = [rule.worth_cents for rule in rules]
    low, high = WORTH_CENTS
    assert low <= min(worth) < 1.02 * low
    assert 0.98 * high < max(worth) <= high
    assert median(worth) == pytest.approx((low * high) ** 0.5, rel=0.1)  # by ratio
    seen = Counter(rule.does for rule in rules)
    for what, percent in DOES[kind]:
        assert seen[what] / len(MANY) == pytest.approx(percent / 100, abs=0.025)


def test_a_large_brand_ends_it_sooner_and_lets_less_go() -> None:
    large, small = ([ends_it(42, name, kind) for name in MANY] for kind in ("established", "small"))
    assert median(r.after_days for r in large) < 0.7 * median(r.after_days for r in small)
    assert sum(r.does == "lets go" for r in large) < 0.5 * sum(r.does == "lets go" for r in small)


def test_any_other_brand_is_like_a_small_one() -> None:
    assert ends_it(42, "S1", "badly run") == ends_it(42, "S1", "small")


def test_each_supplier_has_its_own_and_keeps_it() -> None:
    assert ends_it(42, "S1", "small") == ends_it(42, "S1", "small")
    assert len({ends_it(42, name, "small") for name in MANY[:50]}) == 50
    assert ends_it(42, "S1", "small") != ends_it(7, "S1", "small")


@pytest.mark.parametrize("kind", ["established", "small"])
def test_no_part_goes_with_another(kind: str) -> None:
    rules = [ends_it(42, name, kind) for name in MANY]
    for does in ("lets go", "collector"):
        some = [rule for rule in rules if rule.does == does]
        for part in ("after_days", "court_days"):
            whole = median(getattr(rule, part) for rule in rules)
            assert median(getattr(rule, part) for rule in some) == pytest.approx(whole, rel=0.06)
    middle = median(rule.after_days for rule in rules)
    slow = [rule.court_days for rule in rules if rule.after_days > middle]
    assert median(slow) == pytest.approx(median(rule.court_days for rule in rules), rel=0.06)


def test_nobody_ends_it_before_their_time() -> None:
    def says(days: int) -> Ended | None:
        return ends_tonight(SUES, TODAY, oldest_due=ago(days), late_cents=200_000)

    assert says(89) is None
    assert says(90) == Ended(TODAY, "court", TODAY + timedelta(days=60))
    assert says(400) is not None


def test_whoever_is_owed_nothing_ends_nothing() -> None:
    assert ends_tonight(SUES, TODAY, oldest_due=None, late_cents=0) is None
    assert ends_tonight(SUES, TODAY, oldest_due=ago(200), late_cents=0) is None


def test_little_money_goes_to_a_collector() -> None:
    def says(cents: int) -> Ended | None:
        return ends_tonight(SUES, TODAY, oldest_due=ago(100), late_cents=cents)

    assert says(99_999) == Ended(TODAY, "collector")
    assert says(100_000).does == "court"


@pytest.mark.parametrize("does", ["lets go", "collector"])
def test_only_who_sues_has_a_day_in_court(does: str) -> None:
    rule = replace(SUES, does=does)
    for cents in (1, 10_000_000):
        said = ends_tonight(rule, TODAY, oldest_due=ago(100), late_cents=cents)
        assert said == Ended(TODAY, does)


def test_who_lets_it_go_chases_nobody() -> None:
    assert not Ended(TODAY, "lets go").chases
    assert Ended(TODAY, "collector").chases
    assert Ended(TODAY, "court", TODAY).chases


@pytest.mark.parametrize(
    "wrong",
    [
        {"after_days": 0},
        {"after_days": 1.5},
        {"court_days": 0},
        {"worth_cents": -1},
        {"worth_cents": 1.0},
        {"does": "waits"},
    ],
)
def test_an_impossible_habit_is_refused(wrong: dict) -> None:
    with pytest.raises(ValueError, match="impossible end"):
        replace(SUES, **wrong)


def test_an_impossible_debt_is_refused() -> None:
    with pytest.raises(ValueError, match="impossible debt"):
        ends_tonight(SUES, TODAY, oldest_due=TODAY, late_cents=-1)
