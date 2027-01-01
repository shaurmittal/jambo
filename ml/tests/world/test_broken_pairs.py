"""Who writes off a broken pair, and which one."""

from statistics import mean

import pytest

from jambo_ml.simulate.world.broken_pairs import (
    BROKEN,
    NEVER,
    SHARE,
    WritesOff,
    is_written_off,
    writes_off,
)

SHOPS = [f"store-{n}" for n in range(3000)]


def test_some_shops_never_do_and_the_others_differ() -> None:
    shares = [writes_off(42, shop).share for shop in SHOPS]
    often = [share for share in shares if share]
    assert 1 - len(often) / len(shares) == pytest.approx(NEVER, abs=0.03)
    assert SHARE[0] <= min(often) < SHARE[0] + 0.02
    assert SHARE[1] - 0.02 < max(often) <= SHARE[1]
    assert mean(often) == pytest.approx(mean(SHARE), abs=0.02)


def test_a_shop_keeps_its_way_and_each_has_its_own() -> None:
    assert writes_off(42, "store-1") == writes_off(42, "store-1")
    assert writes_off(7, "store-1") != writes_off(42, "store-1")
    with pytest.raises(ValueError, match="store"):
        writes_off(42, " ")


def test_as_many_broken_pairs_are_written_off_as_the_shop_s_share() -> None:
    rule = WritesOff(0.6)
    said = [is_written_off(rule, 42, "store-1", f"loss/{n}", BROKEN) for n in range(4000)]
    assert mean(said) == pytest.approx(0.6, abs=0.03)
    # One loss more or fewer moves no other, and neither shop nor seed shares a throw.
    assert said[7] == is_written_off(rule, 42, "store-1", "loss/7", BROKEN)
    for seed, shop in ((42, "store-2"), (7, "store-1")):
        assert said != [is_written_off(rule, seed, shop, f"loss/{n}", BROKEN) for n in range(4000)]


def test_the_ends_and_a_stolen_pair() -> None:
    names = [f"loss/{n}" for n in range(300)]
    assert not any(is_written_off(WritesOff(0.0), 42, "store-1", n, BROKEN) for n in names)
    assert all(is_written_off(WritesOff(1.0), 42, "store-1", n, BROKEN) for n in names)
    # Nobody sees a theft.
    assert not any(is_written_off(WritesOff(1.0), 42, "store-1", n, "theft") for n in names)


@pytest.mark.parametrize("share", [-0.1, 1.1, True, "0.5", float("nan")])
def test_an_impossible_share_is_refused(share: object) -> None:
    with pytest.raises(ValueError, match="write off"):
        WritesOff(share)
