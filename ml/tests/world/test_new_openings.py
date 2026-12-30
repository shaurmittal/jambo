"""How a new shop begins, and what an owner knows who has had one for years."""

from dataclasses import replace
from datetime import date, timedelta
from itertools import pairwise
from statistics import mean

import pytest

from jambo_ml.simulate.world.catalog_habits import USUAL, catalog_habits
from jambo_ml.simulate.world.costs_of_sales import is_new_opening
from jambo_ml.simulate.world.new_openings import (
    COME_AT_FIRST,
    KNOWN_AFTER_DAYS,
    NEW_EYE,
    NO_PAY_DAYS,
    PAID_AT_ONCE,
    STILL_WRONG,
    NewOpening,
    new_opening,
    share_that_knows,
    takes_a_pay,
    takes_home,
    what_the_owner_knows,
)

D = date(2026, 1, 5)
SHOPS = [(seed, f"s{n}") for seed in range(20) for n in range(400)]
NEW = [rule for shop in SHOPS if (rule := new_opening(*shop)) is not None]
RULE = NewOpening(come_at_first=0.4, known_after_days=200, no_pay_days=90)


def test_only_a_new_opening_begins_anew() -> None:
    for shop in SHOPS[:2000]:
        assert (new_opening(*shop) is not None) == is_new_opening(*shop)
        assert new_opening(*shop) == new_opening(*shop)


def test_each_new_shop_begins_in_its_own_way() -> None:
    first = [rule.come_at_first for rule in NEW]
    low, high = COME_AT_FIRST
    assert low <= min(first) < low + 0.02 and high - 0.02 < max(first) <= high
    known = [rule.known_after_days for rule in NEW]
    assert KNOWN_AFTER_DAYS[0] <= min(known) < 100 and 530 < max(known) <= KNOWN_AFTER_DAYS[1]
    waits = [rule.no_pay_days for rule in NEW if rule.no_pay_days]
    assert 1 - len(waits) / len(NEW) == pytest.approx(PAID_AT_ONCE, abs=0.04)
    assert NO_PAY_DAYS[0] <= min(waits) < 70 and 355 < max(waits) <= NO_PAY_DAYS[1]
    # Nothing of it leans on the rest.
    slow = [rule.known_after_days > 315 for rule in NEW if rule.come_at_first < 0.65]
    fast = [rule.known_after_days > 315 for rule in NEW if rule.come_at_first >= 0.65]
    assert abs(mean(slow) - mean(fast)) < 0.08
    late = [rule.no_pay_days > 150 for rule in NEW if rule.come_at_first < 0.65]
    soon = [rule.no_pay_days > 150 for rule in NEW if rule.come_at_first >= 0.65]
    assert abs(mean(late) - mean(soon)) < 0.08


def test_more_come_every_day_until_the_shop_is_known() -> None:
    shares = [share_that_knows(RULE, D, D + timedelta(n)) for n in range(400)]
    assert shares[0] == 0.4 and shares[100] == pytest.approx(0.7)
    assert all(b > a for a, b in pairwise(shares[:201]))
    assert set(shares[200:]) == {1.0}
    assert share_that_knows(None, D, D) == 1.0
    with pytest.raises(ValueError, match="not open yet"):
        share_that_knows(RULE, D, D - timedelta(1))


def test_an_owner_who_has_a_shop_knows_how_many_come() -> None:
    for guess in (0.5, 0.8, 1.0, 1.5, 2.0):
        habits = replace(USUAL, traffic_guess=guess, eye=0.6)
        has_one = what_the_owner_knows(None, habits)
        assert has_one.traffic_guess == pytest.approx(guess**STILL_WRONG)
        assert abs(has_one.traffic_guess - 1) <= abs(guess - 1)
        # They still err to the same side, and nothing else of them changes.
        assert (has_one.traffic_guess > 1) == (guess > 1)
        assert replace(has_one, traffic_guess=guess) == habits
        opens_one = what_the_owner_knows(RULE, habits)
        assert opens_one == replace(habits, eye=0.6 * NEW_EYE)
    assert what_the_owner_knows(RULE, USUAL).eye is None
    drawn = [
        what_the_owner_knows(None, catalog_habits(1, f"s{n}")).traffic_guess for n in range(500)
    ]
    assert 0.75 < min(drawn) and max(drawn) < 1.3


def test_a_new_owner_takes_nothing_for_a_while() -> None:
    assert [takes_a_pay(RULE, D, D + timedelta(n)) for n in (0, 89, 90, 400)] == [0, 0, 1, 1]
    assert [takes_home(RULE, D, D + timedelta(n)) for n in (0, 364, 365, 400)] == [0, 0, 1, 1]
    at_once = replace(RULE, no_pay_days=0)
    assert takes_a_pay(at_once, D, D) and not takes_home(at_once, D, D)
    assert takes_a_pay(None, D, D) and takes_home(None, D, D)


@pytest.mark.parametrize(
    "wrong",
    [
        {"come_at_first": -0.1},
        {"come_at_first": 1.1},
        {"come_at_first": "a"},
        {"known_after_days": 0},
        {"known_after_days": 1.5},
        {"no_pay_days": -1},
        {"no_pay_days": 1.5},
    ],
)
def test_what_cannot_be_is_refused(wrong: dict[str, object]) -> None:
    with pytest.raises(ValueError, match="impossible new opening"):
        replace(RULE, **wrong)
