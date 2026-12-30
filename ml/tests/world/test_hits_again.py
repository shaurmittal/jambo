"""Seasonal hits: who orders one again, and what the brand still has (docs/world/HITS-AGAIN.md)."""

from datetime import date
from statistics import mean

import pytest

from jambo_ml.simulate.world.core_styles import CoreRule, core_rule
from jambo_ml.simulate.world.hits_again import (
    WORTH_DAYS,
    asks_again,
    brand_has,
    chance_to_ask,
    gone_early,
    is_core_size,
    pace,
)

START = date(2026, 9, 1)
SHOE = "style-7", "black"
OWNERS = [core_rule(42, f"store-{n}") for n in range(3_000)]
LONG = 140  # days left


def test_the_pace_is_one_by_plan_and_goes_by_what_this_owner_meant() -> None:
    whole = {"season_days": 168, "depth": 1.0}
    assert pace(sold=50, meant=100, days=84, **whole) == pytest.approx(1)
    # Gone in 4 weeks with 20 to go.
    assert pace(sold=100, meant=100, days=28, **whole) == pytest.approx(6)
    # Who bought for half the season meant to be out after half of it.
    half = {"season_days": 168, "depth": 0.5}
    assert pace(sold=100, meant=100, days=84, **half) == pytest.approx(1)
    # Who bought more than a season takes meant it for the season and no longer.
    more = {"season_days": 168, "depth": 1.1}
    assert pace(sold=50, meant=100, days=84, **more) == pytest.approx(1)
    assert pace(sold=0, meant=0, days=5, **whole) == 0


@pytest.mark.parametrize(
    "wrong",
    [
        {"sold": -1},
        {"sold": 11},
        {"days": 0},
        {"season_days": 0},
        {"depth": 0.0},
        {"depth": float("nan")},
    ],
)
def test_an_impossible_season_is_refused(wrong: dict[str, float]) -> None:
    fine = {"sold": 5, "meant": 10, "days": 7, "season_days": 100, "depth": 0.8}
    pace(**fine)
    with pytest.raises(ValueError):
        pace(**fine | wrong)


def chances(times: float, *, of_plan: bool = True) -> float:
    """Of all owners, for a shoe that sells so many times as fast as planned."""
    return mean(
        chance_to_ask(
            rule.refilled_share, times * (1 if of_plan else min(1, rule.depth)), days_left=LONG
        )
        for rule in OWNERS
    )


def test_the_two_shoes_of_the_founders_answer() -> None:
    # 9 to 10 of 10 owners when it is gone in 4 weeks with 20 to go, however much they bought.
    assert 0.9 <= chances(6, of_plan=False) <= 1
    # 2 to 4 of 10 when it sells 10 to 25 of 100 faster than planned.
    assert 0.2 <= chances(1.10) < chances(1.25) <= 0.4


def test_nobody_orders_again_what_sells_by_plan_or_slower() -> None:
    assert [chance_to_ask(0.7, times, days_left=LONG) for times in (0, 0.5, 1)] == [0, 0, 0]


def test_the_chance_grows_with_the_pace_and_with_the_days_left() -> None:
    rising = [chance_to_ask(0.3, times, days_left=LONG) for times in (1.01, 1.2, 1.7, 3, 6, 50)]
    assert rising == sorted(rising) and 0 < rising[0] and rising[-1] < 1
    left = [chance_to_ask(0.3, 3, days_left=days) for days in (0, 14, 28, WORTH_DAYS, 200)]
    assert left[0] == 0 and left == sorted(left)
    assert left[2] == pytest.approx(left[3] / 2) and left[3] == left[4]
    # Who refills more hits refills more of each kind.
    assert chance_to_ask(0.1, 2, days_left=LONG) < chance_to_ask(0.6, 2, days_left=LONG)
    # The ends of the scale do not break it.
    assert chance_to_ask(0, 6, days_left=LONG) == 0 and chance_to_ask(1, 1.1, days_left=LONG) == 1


def asked(times: float, start: date = START, seed: int = 42, days_left: int = LONG) -> list[bool]:
    return [
        asks_again(seed, f"store-{n}", SHOE, start, 0.35, times, days_left=days_left)
        for n in range(2_000)
    ]


def test_the_wish_comes_as_often_as_its_chance_and_only_grows_with_the_pace() -> None:
    small, big = asked(1.2), asked(4)
    assert mean(small) == pytest.approx(chance_to_ask(0.35, 1.2, days_left=LONG), abs=0.03)
    assert mean(big) == pytest.approx(chance_to_ask(0.35, 4, days_left=LONG), abs=0.03)
    # Who wants more of a small hit wants more of a big one: asking every evening is one throw.
    assert all(later for first, later in zip(small, big, strict=True) if first)
    assert asked(1.2) == small


def test_another_season_and_another_seed_are_other_throws() -> None:
    assert asked(1.6) != asked(1.6, start=date(2027, 9, 1))
    assert asked(1.6) != asked(1.6, seed=7)


def test_a_shoe_that_is_gone_at_once_needs_no_proof() -> None:
    assert gone_early(sold=5, left=0)
    assert not gone_early(sold=5, left=1)
    # One pair that is sold is no hit.
    assert not gone_early(sold=2, left=0)


SIZES = 9


def runs(appeal: float, shoes: int = 2_000, start: date = START) -> list[list[bool]]:
    """Which sizes the brand has, for many shoes."""
    return [
        [
            brand_has(42, f"brand/store/style-{n}/black", start, place, SIZES, appeal=appeal)
            for place in range(SIZES)
        ]
        for n in range(shoes)
    ]


def test_the_more_a_shoe_is_wanted_the_less_often_the_brand_has_the_full_run() -> None:
    full = [mean(all(run) for run in runs(appeal)) for appeal in (0.5, 1, 2, 4, 15)]
    assert full == sorted(full, reverse=True)
    assert full[1] == pytest.approx(0.6, abs=0.04)
    # A shoe wanted 2 to 4 times as much as a usual one: 2 to 5 of 10, the founders' answer.
    assert 0.5 >= full[2] > full[3] >= 0.2


def test_what_is_left_is_mostly_the_odd_sizes() -> None:
    broken = [run for run in runs(4) if any(run) and not all(run)]
    core = [place for place in range(SIZES) if is_core_size(place, SIZES)]
    assert core == [2, 3, 4, 5, 6]
    there = [mean(run[place] for run in broken) for place in range(SIZES)]
    assert max(there[p] for p in core) < 0.4 < 0.6 < min(there[p] for p in (0, 1, 7, 8))
    # And some shoes are gone in every size.
    assert 0.15 < mean(not any(run) for run in runs(4)) < 0.45


def test_the_core_of_a_short_run_is_its_middle() -> None:
    middles = [[p for p in range(n) if is_core_size(p, n)] for n in (1, 2, 3, 4, 5)]
    assert middles == [[0], [0, 1], [1], [1, 2], [1, 2, 3]]


def test_what_the_brand_has_holds_for_a_season_and_goes_by_the_shoe() -> None:
    assert runs(2, 200) == runs(2, 200)
    # Next year another shoe has the full run, and not only another size is left.
    this, other = (runs(2, 200, start=date(year, 9, 1)) for year in (2026, 2027))
    assert [all(run) for run in this] != [all(run) for run in other]


@pytest.mark.parametrize(
    "wrong", [{"place": -1}, {"place": 9}, {"appeal": 0.0}, {"appeal": float("inf")}]
)
def test_an_impossible_size_or_shoe_is_refused(wrong: dict[str, float]) -> None:
    fine = {"place": 3, "sizes": 9, "appeal": 1.0}
    brand_has(1, "a/b/c/d", START, **fine)
    with pytest.raises(ValueError):
        brand_has(1, "a/b/c/d", START, **fine | wrong)


def test_an_impossible_chance_is_refused() -> None:
    for share, times, left in ((-0.1, 2, 9), (1.1, 2, 9), (0.3, -1, 9), (0.3, float("nan"), 9)):
        with pytest.raises(ValueError):
            chance_to_ask(share, times, days_left=left)
    with pytest.raises(ValueError):
        gone_early(sold=-1, left=0)


def test_the_share_of_an_owner_is_that_of_core_styles() -> None:
    # The draw stays where it was, so the setting moves no other number of an owner.
    assert all(
        isinstance(rule, CoreRule) and 0.05 <= rule.refilled_share <= 0.75 for rule in OWNERS
    )
