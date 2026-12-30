"""Shoppers who stay away: who, how long, and what two owners still have in common."""

from dataclasses import replace
from itertools import pairwise
from math import log
from statistics import mean

import pytest

from jambo_ml.simulate.world.lost_shoppers import (
    LostShoppers,
    Memory,
    after_a_day,
    first_memory,
    lost_shoppers,
    stays_away,
)

RULE = LostShoppers(strength=0.6, half_life_days=30.0)
VISITS = [f"2026-03-0{day}/visit-{n:05d}" for day in range(1, 5) for n in range(1, 1001)]


def who(memory: Memory, rule: LostShoppers = RULE, store: str = "store-1") -> set[str]:
    return {visit for visit in VISITS if stays_away(42, store, visit, rule, memory)}


def test_a_store_has_one_answer_and_others_have_their_own() -> None:
    assert lost_shoppers(42, "store-1") == lost_shoppers(42, "store-1")
    rules = [lost_shoppers(seed, f"store-{n}") for seed in (42, 7) for n in range(300)]
    assert 0.27 < mean(rule.strength == 0 for rule in rules) < 0.4
    assert len({rule.half_life_days for rule in rules}) == 600
    assert all(0 <= rule.strength <= 1 and 14 <= rule.half_life_days <= 90 for rule in rules)
    long = [rule.half_life_days > 52 for rule in rules if rule.strength > 0.5]
    short = [rule.half_life_days > 52 for rule in rules if rule.strength <= 0.5]
    assert abs(mean(long) - mean(short)) < 0.15


def test_nobody_stays_away_from_a_store_that_lets_nobody_down() -> None:
    assert not who(Memory(100, 0))
    assert not who(Memory(0, 0))
    assert not who(Memory(100, 100), replace(RULE, strength=0))


def test_as_many_stay_away_as_the_rule_says() -> None:
    assert len(who(Memory(100, 50))) / len(VISITS) == pytest.approx(0.3, abs=0.03)


def test_a_better_name_loses_nobody_who_came_with_a_worse_one() -> None:
    """The same people face two owners, so what differs is what the owners did."""
    crowds = [who(Memory(100, bad)) for bad in (10, 30, 60, 100)]
    for better, worse in pairwise(crowds):
        assert better < worse


def test_two_stores_do_not_lose_the_same_visitors() -> None:
    memory = Memory(100, 50)
    one, other = who(memory), who(memory, store="store-2")
    assert len(one & other) / len(VISITS) == pytest.approx(0.09, abs=0.02)


def test_a_disappointment_is_half_forgotten_after_the_half_life() -> None:
    memory = Memory(1000, 400)
    for _ in range(30):
        memory = after_a_day(RULE, memory, asked=0, disappointed=0, stayed_away=0)
    assert memory.asked == pytest.approx(500)
    assert memory.disappointed == pytest.approx(200)
    assert memory.share == pytest.approx(0.4)


def test_a_bad_name_wears_off_with_good_days() -> None:
    memory, shares = Memory(1000, 400), []
    for _ in range(60):
        memory = after_a_day(RULE, memory, asked=20, disappointed=0, stayed_away=5)
        shares.append(memory.share)
    assert shares == sorted(shares, reverse=True)
    assert shares[-1] < 0.15


def test_who_stays_at_home_is_not_disappointed_again() -> None:
    """So even a store with nothing on its shelves keeps some of its visitors."""
    memory = first_memory(RULE, 700)
    for _ in range(1000):
        home = round(100 * RULE.strength * memory.share)
        came = 100 - home
        memory = after_a_day(RULE, memory, asked=came, disappointed=came, stayed_away=home)
    assert memory.share == pytest.approx(1 / (1 + RULE.strength), abs=0.01)


def test_the_first_memory_weighs_as_much_as_later_ones() -> None:
    memory = first_memory(RULE, 700)
    assert memory.share == 0
    assert memory.asked == pytest.approx(100 * 30 / log(2))
    later = memory
    for _ in range(300):
        later = after_a_day(RULE, later, asked=100, disappointed=0, stayed_away=0)
    assert later.asked == pytest.approx(memory.asked, rel=0.02)


@pytest.mark.parametrize(
    "wrong", [{"strength": -0.1}, {"strength": 1.1}, {"half_life_days": 0}, {"strength": "1"}]
)
def test_impossible_rules_are_refused(wrong: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="impossible lost shoppers"):
        replace(RULE, **wrong)


def test_impossible_days_are_refused() -> None:
    memory = Memory(10, 1)
    with pytest.raises(ValueError, match="impossible day"):
        after_a_day(RULE, memory, asked=1, disappointed=2, stayed_away=0)
    with pytest.raises(ValueError, match="impossible day"):
        after_a_day(RULE, memory, asked=1, disappointed=0, stayed_away=-1)
    with pytest.raises(ValueError, match="impossible memory"):
        Memory(1, 2)
    with pytest.raises(ValueError, match="impossible number"):
        first_memory(RULE, -1)
    with pytest.raises(ValueError, match="empty visit"):
        stays_away(42, "store-1", "", RULE, memory)
    with pytest.raises(ValueError, match="missing store"):
        lost_shoppers(42, " ")
