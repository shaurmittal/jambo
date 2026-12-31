"""An owner who takes a rule's refills as advice, with advice_adoption (docs/world/ADOPTION.md)."""

from dataclasses import replace
from datetime import date
from functools import lru_cache

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_buying_rules import Refills, adopted
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.world.adoption import (
    FOLLOWS,
    LOOKS,
    OBEDIENT,
    OWN_WEIGHT,
    Adoption,
    adoption,
    looks_tonight,
    taken,
)

SEED = 42
MONDAY = date(2026, 1, 5)
DAYS = 60
RULE = replace(EVERYTHING, buying_rule="weeks_of_stock")


@lru_cache(maxsize=16)
def lived(index: int, options: WorldOptions) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, DAYS, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def ordered(result: RunResult) -> list[tuple[str, str, int]]:
    return [(row.event_id, row.variant_id, row.units) for row in result.observed.purchase_orders]


def test_it_is_off_by_default_and_means_nothing_under_the_owners_rule() -> None:
    assert WorldOptions().advice_adoption is False
    assert EVERYTHING.advice_adoption is False
    owner = world_store(SEED, 0, MONDAY, 30, replace(EVERYTHING, advice_adoption=True))
    assert owner.back_office.adoption is None
    assert "advice_adoption" not in owner.source["resolved"]
    advised = world_store(SEED, 0, MONDAY, 30, replace(RULE, advice_adoption=True))
    assert advised.source["resolved"]["advice_adoption"] == {
        "looks": advised.back_office.adoption.looks,
        "follows": advised.back_office.adoption.follows,
        "own_weight": advised.back_office.adoption.own_weight,
    }


def test_every_owner_draws_inside_the_ranges_and_owners_differ() -> None:
    owners = [adoption(SEED, f"store-{n}") for n in range(200)]
    assert owners[0] == adoption(SEED, "store-0")
    assert all(LOOKS[0] <= one.looks <= LOOKS[1] for one in owners)
    assert all(FOLLOWS[0] <= one.follows <= FOLLOWS[1] for one in owners)
    assert all(OWN_WEIGHT[0] <= one.own_weight <= OWN_WEIGHT[1] for one in owners)
    assert len({round(one.follows, 3) for one in owners}) > 100
    with pytest.raises(ValueError):
        Adoption(looks=1.2, follows=0.5, own_weight=0.5)


def test_a_line_is_the_advice_or_something_between_it_and_the_owners_number() -> None:
    how = Adoption(looks=1.0, follows=0.5, own_weight=0.5)
    got = [taken(how, SEED, "store-0", MONDAY, f"v{n}", 12, 4) for n in range(400)]
    assert set(got) == {12, 8}
    assert 0.4 < got.count(12) / 400 < 0.6
    assert taken(OBEDIENT, SEED, "s", MONDAY, "v", 12, 4) == 12
    stubborn = Adoption(looks=1.0, follows=0.0, own_weight=1.0)
    assert taken(stubborn, SEED, "s", MONDAY, "v", 12, 4) == 4
    assert taken(stubborn, SEED, "s", MONDAY, "v", 12, 0) == 0
    with pytest.raises(ValueError):
        taken(how, SEED, "s", MONDAY, "v", -1, 0)
    days = [date.fromordinal(MONDAY.toordinal() + n) for n in range(400)]
    looked = sum(looks_tonight(Adoption(0.7, 1.0, 0.0), SEED, "s", day) for day in days)
    assert 0.6 < looked / 400 < 0.8


def test_an_owner_who_always_obeys_orders_what_the_rule_alone_orders() -> None:
    assert adopted(
        Refills((), ()), [], [], OBEDIENT, SEED, "s", day=MONDAY, free_cents=0
    ) == Refills((), ())


@pytest.mark.parametrize("index", [0, 4])
def test_the_same_shop_orders_differently_once_the_owner_has_a_say(index: int) -> None:
    alone, advised = lived(index, RULE), lived(index, replace(RULE, advice_adoption=True))
    assert ordered(alone) != ordered(advised)
    assert ordered(advised)
    # The first day is the same for both: nothing was ordered before it.
    assert alone.observed.opening_stock == advised.observed.opening_stock
