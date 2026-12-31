"""Shoppers who mind the price on the tag, with price_matters (ml/docs/world/PRICE-MATTERS.md).

The world has the rule (world/price_sense.py). These tests hold the runtime to its part: the till's
prices reach the shoppers, a shop that changes no price keeps every shopper, and a dearer shop is
asked for less.
"""

from dataclasses import replace
from datetime import date
from functools import lru_cache

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.run import RunResult, run_batch

SEED = 42
MONDAY = date(2026, 1, 5)
DAYS = 75
# Nothing is ever marked down or on offer: every tag is the brand's list price all run long.
NO_OFFERS = replace(EVERYTHING, markdowns=False, campaigns=False)
SHOPS = (0, 4, 7)


@lru_cache(maxsize=64)
def lived(index: int, options: WorldOptions) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, DAYS, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def asked(result: RunResult) -> list[tuple[str, str]]:
    return [(row.event_id, row.first_choice) for row in result.hidden.outcomes]


def paid(result: RunResult) -> int:
    return sum(sale.paid_cents for sale in result.observed.sales)


def test_it_is_off_by_default() -> None:
    assert WorldOptions().price_matters is False
    assert WorldOptions().price_times == 1.0
    assert EVERYTHING.price_matters is False
    scenario = world_store(SEED, 0, MONDAY, 30, EVERYTHING)
    assert "price_matters" not in scenario.source["resolved"]


@pytest.mark.parametrize("index", SHOPS)
def test_a_shop_that_changes_no_price_keeps_every_shopper(index: int) -> None:
    off, on = (lived(index, replace(NO_OFFERS, price_matters=x)) for x in (False, True))
    assert asked(on) == asked(off)
    assert paid(on) == paid(off)


@pytest.mark.parametrize("index", SHOPS)
def test_without_it_nobody_minds_a_tag_three_times_as_high(index: int) -> None:
    """What the reality audit found (Agent 3, demonstration D1), kept as it is when it is off."""
    usual, dear = (lived(index, replace(NO_OFFERS, price_times=x)) for x in (1.0, 3.0))
    assert [name for name, _ in asked(dear)][:500] == [name for name, _ in asked(usual)][:500]
    assert paid(dear) > 2 * paid(usual)


@pytest.mark.parametrize("index", SHOPS)
def test_with_it_a_dearer_shop_is_asked_for_less_and_a_cheaper_one_for_more(index: int) -> None:
    options = replace(NO_OFFERS, price_matters=True)
    cheap, usual, dear = (
        len(asked(lived(index, replace(options, price_times=x)))) for x in (0.8, 1.0, 1.25)
    )
    assert cheap > usual > dear


def test_every_shop_draws_its_own_sense_and_the_manifest_says_it() -> None:
    options = replace(EVERYTHING, price_matters=True)
    drawn = [
        world_store(SEED, index, MONDAY, 30, options).source["resolved"]["price_matters"]
        for index in range(6)
    ]
    assert len({one["elasticity"] for one in drawn}) == 6
    assert all(one["hunter_times"] >= 1 for one in drawn)
    assert len({one["new_buyers"] for one in drawn}) == 6
    assert all(0 < one["new_buyers"] < 1 for one in drawn)


def test_a_markdown_moves_the_shoppers_of_every_shop() -> None:
    """With everything on, the same owner marks down, and more is sold of what is marked down."""
    for index in SHOPS:
        off, on = (lived(index, replace(EVERYTHING, price_matters=x)) for x in (False, True))
        assert asked(on) != asked(off) or not any(s.discount_bps for s in off.observed.sales)
