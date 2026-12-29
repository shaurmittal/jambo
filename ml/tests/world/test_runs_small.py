"""Shoes that run small or large."""

from dataclasses import replace
from statistics import mean

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.next_size import Beside
from jambo_ml.simulate.world.runs_small import (
    COME_BACK,
    FIND_OUT,
    NEED_THE_OTHER,
    OFF_SIZE,
    SMALL,
    WITHIN_DAYS,
    Asks,
    Fit,
    Fitting,
    asks_for,
    fits,
    fitting,
)

BESIDE = {"9": Beside("8", "10"), "8": Beside(None, "9"), "10": Beside("9", None)}
IDS = [f"2026-01-05/visit-{n}" for n in range(4000)]
STYLES = [f"style-{n}" for n in range(4000)]
ALWAYS = Fitting(find_out=1.0, come_back=1.0)
NEVER = Fitting(find_out=0.0, come_back=1.0)


def asked(rule: Fitting, fit: Fit, wanted: str = "9", seed: int = 42, store: str = "s") -> list:
    return [asks_for(seed, store, rule, fit, one, wanted, BESIDE) for one in IDS]


@pytest.mark.parametrize("segment", ["footwear", "apparel"])
def test_some_styles_run_small_and_fewer_large(segment: str) -> None:
    store = replace(business(42, 0), segment=segment)
    found = fits(42, store, STYLES)
    assert list(found) == STYLES
    off = [fit for fit in found.values() if fit.needs]
    assert len(off) / 4000 == pytest.approx(OFF_SIZE[segment], abs=0.025)
    assert mean(fit.larger for fit in off) == pytest.approx(SMALL, abs=0.04)
    low, high = NEED_THE_OTHER
    assert low <= min(fit.needs for fit in off) < low + 0.01
    assert high - 0.01 < max(fit.needs for fit in off) <= high
    assert mean(fit.needs for fit in off) == pytest.approx((low + high) / 2, abs=0.02)


def test_a_style_fits_as_it_does_whatever_else_the_shop_has() -> None:
    store = business(42, 0)
    found = fits(42, store, STYLES)
    assert fits(42, store, STYLES[50:60]) == {name: found[name] for name in STYLES[50:60]}
    assert found != fits(7, store, STYLES)
    assert found != fits(42, replace(store, store_id="another"), STYLES)


def test_shops_differ_in_who_finds_out_and_who_comes_back() -> None:
    found = [fitting(seed, f"s{n}") for seed in range(4) for n in range(500)]
    for (low, high), drawn in (
        (FIND_OUT, [rule.find_out for rule in found]),
        (COME_BACK, [rule.come_back for rule in found]),
    ):
        assert low <= min(drawn) < low + 0.01 and high - 0.01 < max(drawn) <= high
        assert mean(drawn) == pytest.approx((low + high) / 2, abs=0.02)
    # The one says nothing about the other.
    careful = [rule.come_back for rule in found if rule.find_out > sum(FIND_OUT) / 2]
    assert mean(careful) == pytest.approx(sum(COME_BACK) / 2, abs=0.02)
    assert fitting(1, "s") == fitting(1, "s") != fitting(2, "s")
    with pytest.raises(ValueError, match="missing store"):
        fitting(1, " ")


def test_who_finds_out_asks_for_the_size_that_fits() -> None:
    assert set(asked(ALWAYS, Fit(1.0, larger=True))) == {Asks("10")}
    assert set(asked(ALWAYS, Fit(1.0, larger=False))) == {Asks("8")}
    assert set(asked(ALWAYS, Fit(0.0))) == {Asks("9")}
    some = asked(ALWAYS, Fit(0.4))
    assert mean(one.size == "10" for one in some) == pytest.approx(0.4, abs=0.03)
    # Where the sizes end they take their own, and it is no worse than that.
    assert set(asked(ALWAYS, Fit(1.0, larger=True), wanted="10")) == {Asks("10")}
    assert set(asked(NEVER, Fit(1.0, larger=False), wanted="8")) == {Asks("8")}


def test_who_does_not_find_out_is_back_for_the_other_size() -> None:
    found = asked(NEVER, Fit(1.0))
    assert {(one.size, one.back_for) for one in found} == {("9", "10")}
    first, last = WITHIN_DAYS
    assert {one.back_after_days for one in found} == set(range(first, last + 1))
    assert {one.back_for for one in asked(NEVER, Fit(1.0, larger=False))} == {"8"}
    # Some keep what does not fit.
    some = asked(Fitting(0.6, 0.5), Fit(0.5))
    assert mean(one.size == "10" for one in some) == pytest.approx(0.3, abs=0.03)
    assert mean(one.back_for == "10" for one in some) == pytest.approx(0.1, abs=0.02)
    assert all(one.size == "9" for one in some if one.back_for)


def test_every_shopper_has_throws_of_their_own() -> None:
    rule, fit = Fitting(0.5, 0.5), Fit(0.5)
    assert asked(rule, fit) == asked(rule, fit)
    assert asked(rule, fit) != asked(rule, fit, seed=7)
    assert asked(rule, fit) != asked(rule, fit, store="t")


def test_impossible_shares_are_refused() -> None:
    for wrong in (-0.1, 1.1, float("nan"), True):
        with pytest.raises(ValueError, match="impossible fit"):
            Fit(wrong)
        with pytest.raises(ValueError, match="impossible fitting"):
            Fitting(wrong, 0.5)
        with pytest.raises(ValueError, match="impossible fitting"):
            Fitting(0.5, wrong)
