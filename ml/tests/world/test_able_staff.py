"""Who serves you matters (docs/world/ABLE-STAFF.md)."""

from dataclasses import replace
from datetime import date, timedelta
from math import exp
from statistics import mean

import pytest

from jambo_ml.simulate.world.able_staff import (
    COULD_BE_WON,
    AbleStaff,
    ability,
    able_staff,
    could_be,
    is_told,
    is_won,
    learned,
    skill,
    usual_skill,
)

SEED, SHOP = 42, "store-7"
RULE = AbleStaff(spread=0.2, starts_at=0.6, half_learned_days=30)
VISITS = [f"visit-{n}" for n in range(4_000)]


def won(skill_now: float) -> float:
    return mean(is_won(SEED, SHOP, visit, skill_now) for visit in VISITS)


def test_the_usual_seller_wins_about_as_many_as_a_shop_without_this() -> None:
    assert won(1.0) * COULD_BE_WON == pytest.approx(1.0, abs=0.03)


def test_the_pool_is_as_much_larger_as_a_usual_seller_leaves() -> None:
    assert could_be(0.2) == pytest.approx(0.2 * COULD_BE_WON)
    assert (could_be(0.0), could_be(0.9)) == (0.0, 1.0)


def test_a_better_seller_wins_the_same_shoppers_and_more() -> None:
    for asked in (is_won, is_told):
        poor = {visit for visit in VISITS if asked(SEED, SHOP, visit, 0.7)}
        good = {visit for visit in VISITS if asked(SEED, SHOP, visit, 1.1)}
        assert poor < good
        assert len(good) / len(poor) == pytest.approx(1.1 / 0.7, rel=0.05)


def test_the_staff_of_a_shop_are_the_usual_seller_on_average() -> None:
    crew = [ability(RULE, SEED, SHOP, f"p{n}") for n in range(4_000)]
    assert mean(crew) == pytest.approx(1.0, abs=0.01)
    assert min(crew) < 0.75 and max(crew) > 1.35
    alike = replace(RULE, spread=0.0)
    assert {ability(alike, SEED, SHOP, f"p{n}") for n in range(20)} == {1.0}


def test_somebody_new_learns_and_never_forgets() -> None:
    assert learned(RULE, 0) == RULE.starts_at
    assert learned(RULE, 30) == pytest.approx(0.8)
    assert learned(RULE, 3_000) == pytest.approx(1.0)
    parts = [learned(RULE, days) for days in range(200)]
    assert parts == sorted(parts)
    began = date(2026, 3, 2)
    later = began + timedelta(days=30)
    whole = ability(RULE, SEED, SHOP, "p1")
    assert skill(RULE, SEED, SHOP, "p1", began, later) == pytest.approx(0.8 * whole)
    assert skill(RULE, SEED, SHOP, "p1", None, later) == whole


def test_each_shop_learns_at_its_own_pace_and_nobody_is_a_wonder() -> None:
    slow = replace(RULE, half_learned_days=90)
    assert learned(slow, 90) == pytest.approx(0.8) and learned(slow, 30) < 0.72
    crew = [ability(RULE, SEED, SHOP, f"p{n}") for n in range(4_000)]
    assert max(crew) / min(crew) <= exp(4 * RULE.spread) + 1e-9


def test_who_buys_says_nothing_of_who_hears_of_something_else() -> None:
    buys = {visit for visit in VISITS if is_won(SEED, SHOP, visit, 0.7)}
    hears = {visit for visit in VISITS if is_told(SEED, SHOP, visit, 0.7)}
    both = len(buys & hears) / len(VISITS)
    assert both == pytest.approx(len(buys) * len(hears) / len(VISITS) ** 2, abs=0.03)


def test_a_team_is_held_against_itself() -> None:
    crew = {f"p{n}": 20.0 for n in range(6)}
    alike = replace(RULE, spread=0.0)
    assert usual_skill(alike, SEED, SHOP, crew, 0.0) == 1.0
    # A place free once a year, and half of 40% learned in 30 days: 0.4 / (1 + 8.4) is missing.
    assert usual_skill(alike, SEED, SHOP, crew, 1.0) == pytest.approx(0.9576, abs=1e-3)
    best = max(crew, key=lambda name: ability(RULE, SEED, SHOP, name))
    more = usual_skill(RULE, SEED, SHOP, crew | {best: 200.0}, 0.0)
    assert usual_skill(RULE, SEED, SHOP, crew, 0.0) < more < ability(RULE, SEED, SHOP, best)
    assert usual_skill(RULE, SEED, SHOP, {}, 1.0) == 1.0


def test_what_makes_no_sense_is_refused() -> None:
    with pytest.raises(ValueError, match="identity"):
        able_staff(SEED, "")
    with pytest.raises(ValueError, match="before they begin"):
        learned(RULE, -1)
    for wrong in ({"spread": -0.1}, {"starts_at": 0.0}, {"half_learned_days": 0}):
        with pytest.raises(ValueError, match="impossible staff"):
            replace(RULE, **wrong)
