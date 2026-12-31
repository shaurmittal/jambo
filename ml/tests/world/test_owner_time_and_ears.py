"""An owner who is not always there, and who hears of some of those they lost."""

from datetime import date, timedelta

from jambo_ml.simulate.world.hears import Ears, HearsRule, hears_rule
from jambo_ml.simulate.world.owner_time import (
    OwnerTime,
    has_time,
    is_away,
    owner_time,
    what_gets_counted,
)

FIRST = date(2026, 1, 1)
YEAR = [FIRST + timedelta(days=n) for n in range(365)]
RULE = OwnerTime(skips=0.1, busy_adds=0.4, away_a_year=2, counts=5)


def evenings(rule: OwnerTime, sold: int) -> int:
    return sum(has_time(rule, 42, "store-1", day, sold=sold, usual=10) for day in YEAR)


def test_after_a_busy_day_fewer_evenings_are_left() -> None:
    assert evenings(RULE, sold=30) < evenings(RULE, sold=10) < 365


def test_nobody_orders_while_the_owner_is_away() -> None:
    away = [day for day in YEAR if is_away(RULE, 42, "store-1", day)]
    assert 4 <= len(away) <= 28
    assert not any(has_time(RULE, 42, "store-1", day, sold=0, usual=10) for day in away)


def test_only_so_many_sizes_are_counted() -> None:
    assert what_gets_counted(RULE, [f"v{n}" for n in range(9)]) == ("v0", "v1", "v2", "v3", "v4")


def test_owners_differ() -> None:
    assert len({owner_time(42, f"store-{n}") for n in range(30)}) == 30


NEXT = {"9": ("8", "10")}


def heard(rule: HearsRule, asks_today: int) -> list[str]:
    ears = Ears(42, "store-1", rule, NEXT, usual_asks=20)
    told = (ears.heard_as(f"r{n}", "9", asks_today) for n in range(2000))
    return [one for one in told if one is not None]


def test_a_full_shop_passes_less_on_though_the_same_people_asked() -> None:
    rule = HearsRule(0.5, 0.8, 0.2, 0.1, 0.5, notebook=True)
    quiet, crowded = heard(rule, 10), heard(rule, 60)
    assert len(crowded) < 0.5 * len(quiet) < 0.5 * 2000


def test_now_and_then_it_is_the_size_beside() -> None:
    told = heard(HearsRule(1, 1, 1, 0.1, 0.5, notebook=True), 10)
    wrong = [one for one in told if one != "9"]
    assert len(told) == 2000 and set(wrong) == {"8", "10"} and 120 < len(wrong) < 280


def test_a_shop_where_nobody_speaks_hears_nothing() -> None:
    assert heard(HearsRule(0, 1, 1, 0, 1, notebook=True), 10) == []


def test_some_shops_keep_a_notebook() -> None:
    books = sum(hears_rule(42, f"store-{n}").notebook for n in range(400))
    assert 60 < books < 140
