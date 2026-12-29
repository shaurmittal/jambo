"""Shoppers who bring a pair back because it does not fit, and want another size."""

from dataclasses import replace
from statistics import mean

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.exchanges import Exchanges, asks_instead, exchanges
from jambo_ml.simulate.world.next_size import Beside

BESIDE = {"9": Beside("8", "10"), "8": Beside(None, "9"), "10": Beside("9", None)}
ALL = Exchanges(for_the_size=1.0, too_small=1.0, takes_another=1.0)
IDS = [f"2026-01-05/visit-{n}" for n in range(4000)]


def asked(rule: Exchanges, bought: str = "9", came_for: str = "9", seed: int = 42) -> list:
    return [asks_instead(seed, "store-0", rule, one, came_for, bought, BESIDE) for one in IDS]


def test_too_small_wants_a_size_up_and_too_large_a_size_down() -> None:
    assert set(asked(ALL)) == {"10"}
    assert set(asked(replace(ALL, too_small=0.0))) == {"8"}
    assert asked(replace(ALL, too_small=0.7)).count("10") / len(IDS) == pytest.approx(0.7, abs=0.03)


def test_only_some_come_for_the_size_and_only_some_of_those_take_another() -> None:
    assert set(asked(replace(ALL, for_the_size=0.0))) == {None}
    assert set(asked(replace(ALL, takes_another=0.0))) == {None}
    some = asked(Exchanges(for_the_size=0.6, too_small=0.8, takes_another=0.5))
    assert mean(one is not None for one in some) == pytest.approx(0.3, abs=0.03)
    # The two are separate throws: neither says anything about up or down.
    assert mean(one == "10" for one in some if one) == pytest.approx(0.8, abs=0.04)


def test_where_the_sizes_end_they_only_get_their_money() -> None:
    assert set(asked(ALL, bought="10", came_for="10")) == {None}
    assert set(asked(replace(ALL, too_small=0.0), bought="8", came_for="8")) == {None}


def test_who_left_with_the_size_beside_theirs_wants_the_one_they_came_for() -> None:
    assert set(asked(ALL, bought="10", came_for="9")) == {"9"}
    assert set(asked(ALL, bought="8", came_for="9")) == {"9"}
    # Also against the way that most go.
    assert set(asked(ALL, bought="9", came_for="8")) == {"8"}
    assert set(asked(replace(ALL, too_small=0.0), bought="9", came_for="10")) == {"10"}
    # Who took another shoe goes by the shoe they took.
    assert set(asked(ALL, bought="9", came_for="another shoe")) == {"10"}


def test_a_shopper_has_throws_of_their_own() -> None:
    rule = Exchanges(for_the_size=0.5, too_small=0.6, takes_another=0.8)
    assert asked(rule) == asked(rule) != asked(rule, seed=7)
    one = [asks_instead(42, "store-1", rule, name, "9", "9", BESIDE) for name in IDS]
    assert one != asked(rule)
    # Who does it in one store does it in another that has more of them.
    more = asked(replace(rule, for_the_size=0.7))
    assert all(then for now, then in zip(asked(rule), more, strict=True) if now)


def test_a_store_has_one_answer_and_others_have_their_own() -> None:
    stores = [business(seed, n) for seed in (42, 7) for n in range(600)]
    seeds = [42] * 600 + [7] * 600
    rules = [exchanges(seed, store) for seed, store in zip(seeds, stores, strict=True)]
    assert exchanges(42, stores[0]) == rules[0]
    for segment, low, high in (("footwear", 0.2, 0.8), ("apparel", 0.1, 0.6)):
        shares = [
            rule.for_the_size
            for rule, store in zip(rules, stores, strict=True)
            if store.segment == segment
        ]
        assert low <= min(shares) < low + 0.03
        assert high - 0.03 < max(shares) <= high
        assert mean(shares) == pytest.approx((low + high) / 2, abs=0.03)
    for name, low, high in (("too_small", 0.5, 0.9), ("takes_another", 0.3, 1.0)):
        values = [getattr(rule, name) for rule in rules]
        assert low <= min(values) < low + 0.03
        assert high - 0.03 < max(values) <= high
        assert mean(values) == pytest.approx((low + high) / 2, abs=0.02)
    # No part goes with another.
    for one, two, low in (
        ("for_the_size", "too_small", 0.7),
        ("for_the_size", "takes_another", 0.65),
        ("too_small", "takes_another", 0.65),
    ):
        middle = sorted(getattr(rule, one) for rule in rules)[600]
        often = [getattr(rule, two) > low for rule in rules if getattr(rule, one) > middle]
        assert mean(often) == pytest.approx(0.5, abs=0.07)


def test_what_cannot_be_is_refused() -> None:
    for name in ("for_the_size", "too_small", "takes_another"):
        for wrong in (-0.1, 1.1, "1", True):
            with pytest.raises(ValueError, match="impossible exchanges"):
                replace(ALL, **{name: wrong})
