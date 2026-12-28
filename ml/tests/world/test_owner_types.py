"""A careful or careless owner as a type: the owner's own habits lean together. Off is today."""

from collections import Counter
from collections.abc import Callable
from functools import cache
from random import Random
from statistics import correlation, fmean, pstdev

import pytest

from jambo_ml.simulate.world.owner_types import STRENGTH, OwnerType, owner_type, stream

STORES = tuple((seed, f"store-{n}") for seed in (42, 7) for n in range(2000))


@cache
def owners() -> tuple[OwnerType, ...]:
    return tuple(owner_type(seed, store_id) for seed, store_id in STORES)


def drawn(name: str, lean: int, draw: Callable[[Random], float]) -> list[float]:
    """One draw per store from a stream of that store's own, leaning with its owner."""
    return [
        draw(stream(f"test/{seed}/{store_id}/{name}", owner, lean))
        for (seed, store_id), owner in zip(STORES, owners(), strict=True)
    ]


def careful() -> list[float]:
    return [owner.careful for owner in owners()]


# --- The hidden number ---


def test_an_owner_keeps_their_type_and_owners_differ() -> None:
    assert owner_type(42, "store-1") == owner_type(42, "store-1")
    assert owner_type(42, "store-1") != owner_type(42, "store-2")
    assert owner_type(42, "store-1") != owner_type(7, "store-1")


def test_as_many_owners_are_careless_as_careful() -> None:
    assert fmean(careful()) == pytest.approx(0, abs=0.06)
    assert pstdev(careful()) == pytest.approx(1, abs=0.06)


def test_the_type_has_dice_of_its_own() -> None:
    # It is drawn from a key that no habit uses, so it moves no draw that exists.
    assert owner_type(42, "store-1").careful == Random("owner-types-v1/42/store-1/careful").gauss(
        0.0, 1.0
    )


@pytest.mark.parametrize("store_id", ["", "  ", None, 7])
def test_a_type_needs_a_store(store_id: object) -> None:
    with pytest.raises(ValueError, match="store"):
        owner_type(42, store_id)  # type: ignore[arg-type]


@pytest.mark.parametrize("value", [float("nan"), float("inf"), 1, "0.5", None])
def test_a_type_is_a_finite_number(value: object) -> None:
    with pytest.raises(ValueError, match="owner"):
        OwnerType(value)  # type: ignore[arg-type]


# --- Off ---


@pytest.mark.parametrize(("owner", "lean"), [(None, 1), (None, -1), (None, 0), (OwnerType(2.0), 0)])
def test_without_an_owner_or_a_lean_it_is_todays_stream(owner: OwnerType | None, lean: int) -> None:
    rng, usual = stream("any/key", owner, lean), Random("any/key")
    assert type(rng) is Random
    assert [rng.random() for _ in range(5)] == [usual.random() for _ in range(5)]
    assert rng.randint(1, 600) == usual.randint(1, 600)


@pytest.mark.parametrize("lean", [2, -2, 0.5, None, "1"])
def test_a_lean_is_one_way_the_other_or_none(lean: object) -> None:
    with pytest.raises(ValueError, match="lean"):
        stream("any/key", OwnerType(0.0), lean)  # type: ignore[arg-type]


def test_an_average_owner_is_in_the_middle_of_every_habit() -> None:
    # The owner's type is half of a leaning draw. Who is average in type is nearer the middle of
    # each habit than the habit's own dice say, and on the same side of it.
    rng, usual = stream("any/key", OwnerType(0.0), 1), Random("any/key")
    for _ in range(50):
        drawn_now, before = rng.random() - 0.5, usual.random() - 0.5
        assert abs(drawn_now) < abs(before)
        assert (drawn_now > 0) == (before > 0)


# --- On: every habit keeps its spread ---


@pytest.mark.parametrize("lean", [1, -1])
def test_a_leaning_number_is_as_likely_anywhere_as_before(lean: int) -> None:
    numbers = drawn("even", lean, lambda rng: rng.random())
    assert all(0 <= number < 1 for number in numbers)
    tenths = Counter(int(number * 10) for number in numbers)
    for tenth in range(10):
        assert tenths[tenth] / len(numbers) == pytest.approx(0.1, abs=0.02)


@pytest.mark.parametrize("lean", [1, -1])
def test_whole_numbers_and_picks_keep_their_shares(lean: int) -> None:
    dice = Counter(drawn("dice", lean, lambda rng: rng.randint(1, 6)))
    assert sorted(dice) == [1, 2, 3, 4, 5, 6]
    picks = Counter(drawn("pick", lean, lambda rng: rng.choice(("a", "b", "c"))))
    steps = Counter(drawn("step", lean, lambda rng: rng.randrange(4)))
    for counted, values in ((dice, 6), (picks, 3), (steps, 4)):
        for value in counted:
            assert counted[value] / len(STORES) == pytest.approx(1 / values, abs=0.025)


@pytest.mark.parametrize("lean", [1, -1])
def test_weighted_picks_keep_their_weights(lean: int) -> None:
    picks = Counter(drawn("weighted", lean, lambda rng: rng.choices((0.0, 0.5, 1.0), (1, 3, 6))[0]))
    for value, share in ((0.0, 0.1), (0.5, 0.3), (1.0, 0.6)):
        assert picks[value] / len(STORES) == pytest.approx(share, abs=0.025)


# --- On: and they lean with the owner ---


DRAWS = {
    "random": lambda rng: rng.random(),
    "uniform": lambda rng: rng.uniform(14, 56),
    "randint": lambda rng: rng.randint(100, 170),
    "randrange": lambda rng: rng.randrange(91),
    "choice": lambda rng: rng.choice((1, 3, 7, 14)),
    "choices": lambda rng: rng.choices((0.0, 0.5, 1.0), (1, 3, 6))[0],
}


@pytest.mark.parametrize("how", sorted(DRAWS))
def test_every_kind_of_draw_leans_with_the_owner(how: str) -> None:
    up = correlation(careful(), drawn(how, 1, DRAWS[how]))
    down = correlation(careful(), drawn(how, -1, DRAWS[how]))
    none = correlation(careful(), drawn(how, 0, DRAWS[how]))
    # A pick out of three or four values shows less of the lean than a number does.
    assert 0.3 < up < STRENGTH + 0.05
    assert -STRENGTH - 0.05 < down < -0.3
    assert abs(none) < 0.05


def test_a_second_number_of_the_same_stream_leans_as_well() -> None:
    def second(rng: Random) -> float:
        rng.random()
        return rng.random()

    assert correlation(careful(), drawn("second", 1, second)) > 0.4


def test_two_leaning_habits_go_together_and_a_third_does_not() -> None:
    first = drawn("first", 1, DRAWS["random"])
    other = drawn("other", 1, DRAWS["random"])
    against = drawn("against", -1, DRAWS["random"])
    alone = drawn("alone", 0, DRAWS["random"])
    assert correlation(first, other) == pytest.approx(STRENGTH**2, abs=0.06)
    assert correlation(first, against) == pytest.approx(-(STRENGTH**2), abs=0.06)
    assert abs(correlation(first, alone)) < 0.05


def test_a_store_stays_close_to_what_it_drew_before() -> None:
    # The owner pulls on the store's own number. They do not replace it.
    before = drawn("same", 0, DRAWS["random"])
    after = drawn("same", 1, DRAWS["random"])
    assert correlation(before, after) > 0.8
