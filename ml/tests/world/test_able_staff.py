"""Who serves you matters (docs/world/ABLE-STAFF.md)."""

from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.able_staff import (
    COULD_BE_WON,
    AbleStaff,
    ability,
    able_staff,
    is_told,
    is_won,
    learned,
    skill,
)

SEED, SHOP = 42, "store-7"
RULE = AbleStaff(spread=0.2, starts_at=0.6, half_learned_days=30)
VISITS = [f"visit-{n}" for n in range(4_000)]


def won(skill_now: float) -> float:
    return mean(is_won(SEED, SHOP, visit, skill_now) for visit in VISITS)


def test_the_usual_seller_wins_about_as_many_as_a_shop_without_this() -> None:
    assert won(1.0) * COULD_BE_WON == pytest.approx(1.0, abs=0.03)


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


def test_what_makes_no_sense_is_refused() -> None:
    with pytest.raises(ValueError, match="identity"):
        able_staff(SEED, "")
    with pytest.raises(ValueError, match="before they begin"):
        learned(RULE, -1)
    for wrong in ({"spread": -0.1}, {"starts_at": 0.0}, {"half_learned_days": 0}):
        with pytest.raises(ValueError, match="impossible staff"):
            replace(RULE, **wrong)
