from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.near_enough import (
    ASKS_AFTER,
    FILLS_ANYWAY,
    NEAR,
    YES,
    YES_LATE,
    NearEnough,
    is_near,
    near_enough,
    rep_says_yes,
    what_they_do,
)

D = date(2026, 3, 2)
OWNER = NearEnough(from_share=0.75, asks_after=30)


def does(cents: int, since: date | None = None) -> str:
    return what_they_do(OWNER, D, wanted_cents=cents, least_cents=50_000, since=since)


def test_an_order_is_filled_up_only_when_little_is_missing() -> None:
    assert does(50_000) == does(90_000) == "send"
    assert does(49_999) == does(37_500) == "fill"
    assert does(37_499) == does(1) == "wait"
    # A brand without a smallest sum sends anything.
    assert what_they_do(OWNER, D, wanted_cents=100, least_cents=0, since=None) == "send"


def test_the_rep_is_asked_after_some_weeks() -> None:
    assert does(10_000, D - timedelta(days=29)) == "wait"
    assert does(10_000, D - timedelta(days=30)) == "ask"
    # Nobody asks for a favour that they do not need. One that is near and still waits is one that
    # the owner would not fill up, for want of money or of anything to add.
    assert does(40_000, D - timedelta(days=29)) == "fill"
    assert does(40_000, D - timedelta(days=30)) == "ask"
    assert does(60_000, D - timedelta(days=90)) == "send"
    assert is_near(OWNER, 37_500, 50_000)
    assert not is_near(OWNER, 37_499, 50_000)
    with pytest.raises(ValueError, match="impossible order"):
        does(-1)


def test_a_rep_says_yes_to_who_pays_on_time() -> None:
    def share(seed: int, *, late: bool, brand: str = "b") -> list[bool]:
        return [
            rep_says_yes(seed, brand, f"s{n}", D + timedelta(days=n % 50), pays_late=late)
            for n in range(4_000)
        ]

    assert mean(share(1, late=False)) == pytest.approx(YES, abs=0.03)
    assert mean(share(1, late=True)) == pytest.approx(YES_LATE, abs=0.03)
    assert share(1, late=False) == share(1, late=False) != share(2, late=False)
    assert share(1, late=False) != share(1, late=False, brand="c")
    one_shop = {
        rep_says_yes(1, "b", "s", D + timedelta(days=n), pays_late=False) for n in range(40)
    }
    assert one_shop == {True, False}
    with pytest.raises(ValueError, match="missing identity"):
        rep_says_yes(1, "b", " ", D, pays_late=False)


def test_every_owner_has_a_line_of_their_own() -> None:
    found = [near_enough(seed, f"s{n}") for seed in range(5) for n in range(600)]
    assert found == [near_enough(seed, f"s{n}") for seed in range(5) for n in range(600)]
    assert mean(one is None for one in found) == pytest.approx(FILLS_ANYWAY, abs=0.025)
    near = [one.from_share for one in found if one]
    asks = [one.asks_after for one in found if one]
    assert mean(near) == pytest.approx(sum(NEAR) / 2, abs=0.01)
    assert NEAR[0] <= min(near) and max(near) <= NEAR[1]
    assert (min(asks), max(asks)) == ASKS_AFTER
    with pytest.raises(ValueError, match="missing store"):
        near_enough(1, "")
    for wrong in ((1.1, 30), (0.7, 0), (float("nan"), 3)):
        with pytest.raises(ValueError, match="impossible owner"):
            NearEnough(*wrong)
