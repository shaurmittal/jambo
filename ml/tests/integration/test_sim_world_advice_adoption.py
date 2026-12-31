"""An owner who takes a rule's refills as advice, with advice_adoption (docs/world/ADOPTION.md)."""

from dataclasses import replace
from datetime import date
from functools import lru_cache
from itertools import pairwise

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
    STANDS_DAYS,
    Adoption,
    adoption,
    agreed_units,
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


def test_an_owners_answer_to_a_line_stands_and_is_not_asked_again_every_evening() -> None:
    """A rule repeats tomorrow what was not ordered today. New dice every evening made an owner
    who follows half the advice follow 98 lines of 100 within a week (independent audit)."""
    how = Adoption(looks=1.0, follows=0.5, own_weight=1.0)
    days = [date.fromordinal(MONDAY.toordinal() + n) for n in range(6 * STANDS_DAYS)]
    sizes = [f"v{n}" for n in range(300)]
    answers = {name: [taken(how, SEED, "s", day, name, 12, 4) for day in days] for name in sizes}
    # Within a week, half the sizes were ordered as advised on some evening, not nearly all.
    in_a_week = sum(12 in got[:7] for got in answers.values()) / len(sizes)
    assert 0.4 < in_a_week < 0.68
    # An answer changes only when a spell ends, and a spell is four weeks.
    changes = [sum(a != b for a, b in pairwise(got)) for got in answers.values()]
    assert max(changes) <= len(days) // STANDS_DAYS
    # The sizes do not all think again on the same day.
    turns = {n for got in answers.values() for n, (a, b) in enumerate(pairwise(got)) if a != b}
    assert len(turns) > STANDS_DAYS // 2
    # Over the whole time the share is still the owner's.
    share = sum(got.count(12) for got in answers.values()) / (len(sizes) * len(days))
    assert 0.45 < share < 0.55


def evenings(
    how: Adoption, advice_wants: int, owner_wants: int, position: int, *, remembers: bool
) -> list[int]:
    """The stock on ten evenings, when a rule and an owner each order what is missing to theirs."""
    memory: dict[str, tuple[int, int]] = {}
    seen = []
    for n in range(10):
        day = date.fromordinal(MONDAY.toordinal() + n)
        advised, own = max(0, advice_wants - position), max(0, owner_wants - position)
        if remembers:
            position += agreed_units(memory, how, "v", advised=advised, own=own, position=position)
        else:
            position += taken(how, SEED, "s", day, "v", advised, own)
        seen.append(position)
    return seen


def test_an_owner_who_meets_the_advice_half_way_does_not_get_all_the_way() -> None:
    how = Adoption(looks=1.0, follows=0.0, own_weight=0.5)
    # The rule wants 15 in the shop and the owner 3. Without the memory: all but one of them.
    assert evenings(how, 15, 3, 3, remembers=False)[-1] == 14
    assert evenings(how, 15, 3, 3, remembers=True) == [9] * 10
    # The other way round: the rule wants 3 and the owner 15. Without it: the owner's own number.
    assert evenings(how, 3, 15, 3, remembers=False)[-1] >= 14
    assert evenings(how, 3, 15, 3, remembers=True) == [9] * 10
    # Both want more than is there.
    assert evenings(how, 12, 8, 2, remembers=True) == [10] * 10


def test_the_owner_who_changed_the_advice_still_refills_and_still_hears_a_new_number() -> None:
    how = Adoption(looks=1.0, follows=0.0, own_weight=0.5)
    memory: dict[str, tuple[int, int]] = {}
    assert agreed_units(memory, how, "v", advised=12, own=0, position=3) == 6
    assert agreed_units(memory, how, "v", advised=6, own=0, position=9) == 0
    # Three sell. They refill to what they agreed to, no further.
    assert agreed_units(memory, how, "v", advised=9, own=0, position=6) == 3
    # The rule now wants 21 and the owner 13 where 9 are: half way is 17.
    assert agreed_units(memory, how, "v", advised=12, own=4, position=9) == 8
    assert memory["v"] == (21, 13)
    # An owner who goes all the way to their own number never takes the advice.
    stubborn = Adoption(looks=1.0, follows=0.0, own_weight=1.0)
    assert agreed_units({}, stubborn, "v", advised=12, own=0, position=3) == 0
    with pytest.raises(ValueError):
        agreed_units({}, how, "v", advised=-1, own=0, position=0)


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
