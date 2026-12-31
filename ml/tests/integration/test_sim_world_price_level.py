"""A shop that asks more or less for everything, in a run: the tags and the shoppers both know it.

What a price does to one shopper is tested beside the rule (tests/world/test_goods_price.py). An
audit took the price level away from the shoppers in the assembly and no test noticed: the tags in
the records were still a quarter up, and as many people bought as before. These hold a whole run
to both halves.
"""

from dataclasses import replace
from datetime import date
from functools import lru_cache
from statistics import median

import pytest

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.observations.observed import ObservedLog

SEED = 42
MONDAY = date(2026, 1, 5)
DAYS = 60
# No offers and no markdowns, so that every price in the records is a tag.
PRICED = replace(EVERYTHING, goods=True, tag_price=True, campaigns=False, markdowns=False)


@lru_cache(maxsize=8)
def ran(index: int, level: float) -> ObservedLog:
    scenario = world_store(SEED, index, MONDAY, DAYS, replace(PRICED, price_level=level))
    ((observed, _),) = run_stores(run_id="price-level", scenarios=[scenario])
    return observed


def _units(log: ObservedLog) -> int:
    return sum(sale.units for sale in log.sales)


def _tags(log: ObservedLog) -> dict[str, float]:
    """What a pair of each size of each shoe went for, where one sold."""
    paid: dict[str, list[int]] = {}
    for sale in log.sales:
        paid.setdefault(sale.variant_id, []).append(sale.paid_cents // sale.units)
    return {variant: median(cents) for variant, cents in paid.items()}


def _times(usual: ObservedLog, other: ObservedLog) -> float:
    """How many times its usual price the middle shoe went for, of those sold in both runs."""
    before, after = _tags(usual), _tags(other)
    both = before.keys() & after.keys()
    assert len(both) > 20
    return median(after[variant] / before[variant] for variant in both)


@pytest.mark.parametrize("index", [0, 2])
def test_a_dearer_shop_has_dearer_tags_and_fewer_buyers(index: int) -> None:
    usual, dear = ran(index, 1.0), ran(index, 1.25)
    # The tags: the same shoe goes for a quarter more.
    assert _times(usual, dear) == pytest.approx(1.25, rel=0.01)
    # The shoppers: a quarter on every tag loses a shop more than a tenth of its pairs.
    assert _units(dear) < 0.9 * _units(usual)


@pytest.mark.parametrize("index", [0, 2])
def test_a_cheaper_shop_has_cheaper_tags_and_more_buyers(index: int) -> None:
    usual, cheap = ran(index, 1.0), ran(index, 0.8)
    assert _times(usual, cheap) == pytest.approx(0.8, rel=0.01)
    assert _units(cheap) > 1.05 * _units(usual)


def test_the_shoppers_are_told_what_a_shoe_costs_elsewhere(monkeypatch: pytest.MonkeyPatch) -> None:
    """The kink of the price rule is at the usual price only if the assembly hands that over."""
    told: list[dict[str, object]] = []
    theirs = assembly.prepare_kinds

    def spy(*args: object, **known: object) -> object:
        told.append(known)
        return theirs(*args, **known)

    monkeypatch.setattr(assembly, "prepare_kinds", spy)
    scenario = world_store(SEED, 0, MONDAY, 5, PRICED)
    list(run_stores(run_id="price-level", scenarios=[scenario]))
    assert told
    at_usual = scenario.demand.goods.at_usual
    assert at_usual > 0
    for known in told:
        assert known["at_usual"] == at_usual
        assert 0 < known["new_buyers"] <= 1 and known["plain"] is not None


def test_the_level_alone_moves_nobody_without_the_rule_for_a_tag() -> None:
    """With tag_price off a price is only a number in the records, as it always was."""
    plain = replace(EVERYTHING, campaigns=False, markdowns=False)

    def units(level: float) -> int:
        scenario = world_store(SEED, 0, MONDAY, 30, replace(plain, price_level=level))
        ((observed, _),) = run_stores(run_id="price-level", scenarios=[scenario])
        return _units(observed)

    assert units(1.25) == units(1.0)
