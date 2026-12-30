"""Owners who ask for time: who says no, how much later a bill is, and who is asked again."""

import subprocess
import sys
from dataclasses import replace
from datetime import date, timedelta
from itertools import combinations
from random import Random
from statistics import mean

import pytest

from jambo_ml.simulate.world import asks_for_time as module
from jambo_ml.simulate.world.asks_for_time import (
    LANDLORD,
    AsksForTime,
    asks_for_time,
    due_now,
    more_days,
)

D = date(2026, 1, 5)
DAY = timedelta(days=1)
STORES = [f"store-{n}" for n in range(2000)]
RULE = AsksForTime(
    landlord_no=0.5,
    supplier_no=0.2,
    more_no=0.1,
    landlord_most_days=60,
    supplier_most_days=30,
    again_days=120,
)


def late(count: int, last: date = D) -> list[date]:
    """The due days of so many bills that were not paid on them, one a week up to last."""
    return [last - timedelta(days=7 * n) for n in range(count)]


def says(
    store: str,
    rule: AsksForTime = RULE,
    who: str = LANDLORD,
    day: date = D,
    *,
    bills: int = 0,
    last_asked: date | None = None,
) -> int | None:
    return more_days(42, store, rule, who, day, late=late(bills, day), last_asked=last_asked)


def share_of_no(who: str, bills: int) -> float:
    return mean(says(store, who=who, bills=bills) is None for store in STORES)


def test_a_store_has_one_draw_and_others_have_their_own() -> None:
    assert asks_for_time(42, "store-1") == asks_for_time(42, "store-1")
    assert asks_for_time(42, "store-1") != asks_for_time(7, "store-1")
    assert len({asks_for_time(42, store).landlord_no for store in STORES}) == 2000


def test_the_draws_fill_their_ranges_evenly() -> None:
    rules = [asks_for_time(42, store) for store in STORES]
    for name, low, high in (
        ("landlord_no", 0.3, 0.9),
        ("supplier_no", 0.1, 0.7),
        ("more_no", 0.02, 0.2),
        ("landlord_most_days", 14, 60),
        ("supplier_most_days", 14, 45),
        ("again_days", 120, 365),
    ):
        values = [getattr(rule, name) for rule in rules]
        near = (high - low) / 40
        assert low <= min(values) <= low + near
        assert high - near <= max(values) <= high
        assert mean(values) == pytest.approx((low + high) / 2, abs=near)


def test_no_part_of_the_draw_goes_with_another() -> None:
    rules = [asks_for_time(42, store) for store in STORES]
    middles = {name: mean(getattr(rule, name) for rule in rules) for name in RULE.__slots__}
    for one, other in combinations(middles, 2):
        high = [getattr(r, other) > middles[other] for r in rules if getattr(r, one) > middles[one]]
        assert mean(high) == pytest.approx(0.5, abs=0.07)


def test_a_draw_that_cannot_be_is_refused() -> None:
    for wrong in (
        {"landlord_no": 1.1},
        {"supplier_no": -0.1},
        {"more_no": float("nan")},
        {"more_no": "1"},
        {"landlord_most_days": 6},
        {"supplier_most_days": 6},
        {"supplier_most_days": 20.5},
        {"again_days": 60},  # no longer than the landlord may give: one bill put off twice
        {"again_days": 120.0},
    ):
        with pytest.raises(ValueError, match="impossible way to ask for time"):
            replace(RULE, **wrong)
    with pytest.raises(ValueError, match="store identity"):
        asks_for_time(42, " ")


def test_the_same_question_has_the_same_answer() -> None:
    asked = [(store, who) for store in STORES[:200] for who in (LANDLORD, "supplier-1")]
    first = [says(store, who=who) for store, who in asked]
    assert [says(store, who=who) for store, who in reversed(asked)] == first[::-1]


def test_every_party_day_store_and_seed_has_luck_of_its_own() -> None:
    """With one name for two of them, all the suppliers of a store would say yes together."""
    even = replace(RULE, landlord_no=0.5, supplier_no=0.5)
    usual = [says(store, even, "supplier-1") is None for store in STORES]
    others = (
        [says(store, even, "supplier-2") is None for store in STORES],
        [says(store, even, LANDLORD) is None for store in STORES],
        [says(store, even, "supplier-1", D + DAY) is None for store in STORES],
        [says(f"{store}/b", even, "supplier-1") is None for store in STORES],
        [
            more_days(7, store, even, "supplier-1", D, late=(), last_asked=None) is None
            for store in STORES
        ],
    )
    for other in others:
        same = mean(a == b for a, b in zip(usual, other, strict=True))
        assert same == pytest.approx(0.5, abs=0.05)


def test_as_many_say_no_as_the_rule_says_and_more_after_late_bills() -> None:
    for bills in (0, 1, 3):
        assert share_of_no(LANDLORD, bills) == pytest.approx(0.5 + 0.1 * bills, abs=0.04)
        assert share_of_no("supplier-1", bills) == pytest.approx(0.2 + 0.1 * bills, abs=0.04)
    # Whoever waited often enough always says no.
    assert share_of_no(LANDLORD, 5) == share_of_no("supplier-1", 40) == 1


def test_a_late_bill_never_turns_a_no_into_a_yes() -> None:
    """In each store by itself, and a yes that stays one is for as many days."""
    for store in STORES[:500]:
        rule = asks_for_time(42, store)
        for who in (LANDLORD, "supplier-1"):
            answers = [says(store, rule, who, bills=bills) for bills in range(12)]
            yes = [answer for answer in answers if answer is not None]
            assert answers == yes + [None] * (12 - len(yes))
            assert len(set(yes)) <= 1


def test_a_bill_that_was_late_long_ago_is_forgotten() -> None:
    def no(days_ago: int) -> float:
        old = [D - timedelta(days=days_ago)] * 5
        return mean(
            more_days(42, store, RULE, LANDLORD, D, late=old, last_asked=None) is None
            for store in STORES
        )

    # What fell due today and was not paid counts tonight.
    assert no(0) == no(365) == 1
    assert no(366) == share_of_no(LANDLORD, 0)


def test_a_yes_is_for_a_week_up_to_the_most_of_this_store() -> None:
    for who, most in ((LANDLORD, 60), ("supplier-1", 30)):
        days = [n for store in STORES if (n := says(store, who=who)) is not None]
        assert (min(days), max(days)) == (7, most)
        assert mean(days) == pytest.approx((7 + most) / 2, abs=1.5)


def test_whoever_was_asked_says_no_for_a_while() -> None:
    kind = replace(RULE, landlord_no=0.0)
    for store in STORES[:200]:
        assert says(store, kind) is not None
        for days in (1, 60, 119):
            assert says(store, kind, last_asked=D - timedelta(days=days)) is None
        # After that it is a question like the first one.
        assert says(store, kind, last_asked=D - timedelta(days=120)) == says(store, kind)


def test_a_bill_falls_due_later_and_never_earlier() -> None:
    # Not due yet: so many days after it would have been.
    assert due_now(D + 10 * DAY, D, 14) == D + 24 * DAY
    assert due_now(D, D, 14) == D + 14 * DAY
    # Late already: so many days from the day of asking, or the time could be over when it is given.
    assert due_now(D - 20 * DAY, D, 14) == D + 14 * DAY
    # A no changes nothing.
    for days in (-20, 0, 10):
        assert due_now(D + days * DAY, D, None) == D + days * DAY
    for store in STORES[:300]:
        for days in range(-90, 91, 30):
            due = D + days * DAY
            answer = says(store)
            now = due_now(due, D, answer)
            assert now == due if answer is None else now >= max(due, D) + 7 * DAY


def test_no_bill_is_put_off_twice_by_the_same_party() -> None:
    """The longest time that can be given is over before that party would say yes again.

    A supplier gives 60 days to pay at most (supplier_habits), and a rent is a month away at most.
    """
    for store in STORES:
        rule = asks_for_time(42, store)
        assert 60 + rule.supplier_most_days < rule.again_days
        assert 31 + rule.landlord_most_days < rule.again_days


def test_every_throw_has_a_name_of_its_own(monkeypatch: pytest.MonkeyPatch) -> None:
    """The seed and the store are in each name, and no name is used for two things."""
    names = []

    def noted(name: str) -> Random:
        names.append(name)
        return Random(name)

    monkeypatch.setattr(module, "Random", noted)
    asks_for_time(42, "store-1")
    kind = replace(RULE, landlord_no=0.0, supplier_no=0.0)
    for who in (LANDLORD, "supplier-1"):
        for day in (D, D + DAY):
            assert says("store-1", kind, who, day) is not None
    assert len(names) == len(set(names)) == 6 + 2 * 4
    assert all(name.startswith("asks-for-time-") and "/42/store-1/" in name for name in names)


def test_a_question_that_cannot_be_is_refused() -> None:
    # Nobody asks the staff, the bank or the carrier. Their bills cannot wait (fixed_costs).
    for who in ("", " ", "staff", "bank", "carrier", "landlord/rent", "staff/wages"):
        with pytest.raises(ValueError, match="nobody to ask"):
            says("store-1", who=who)
    with pytest.raises(ValueError, match="store identity"):
        says("")
    # Nothing from the future, and today is not "before".
    with pytest.raises(ValueError, match="future"):
        more_days(42, "store-1", RULE, LANDLORD, D, late=[D + DAY], last_asked=None)
    for last_asked in (D, D + DAY):
        with pytest.raises(ValueError, match="before today"):
            says("store-1", last_asked=last_asked)
    for days in (0, -5, 7.5):
        with pytest.raises(ValueError, match="impossible time"):
            due_now(D, D, days)


def test_it_never_loads_the_runtime() -> None:
    """In a Python of its own, because other tests have loaded the runtime into this one."""
    look = (
        "import sys, jambo_ml.simulate.world.asks_for_time; "
        "print(*(m for m in sys.modules if m.startswith('jambo_ml.simulate.')))"
    )
    done = subprocess.run([sys.executable, "-c", look], capture_output=True, text=True, check=True)
    loaded = done.stdout.split()
    assert "jambo_ml.simulate.world.asks_for_time" in loaded
    assert [name for name in loaded if not name.startswith("jambo_ml.simulate.world")] == []
