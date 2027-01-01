"""No two stores and no two effects may share dice, unless they are meant to."""

import random
from dataclasses import replace
from datetime import date
from random import Random
from types import ModuleType

import pytest

from jambo_ml.simulate.audit import dice
from jambo_ml.simulate.world import owner_types

MONDAY = date(2026, 1, 5)


def module_with(**things: object) -> ModuleType:
    module = ModuleType("small")
    vars(module).update(things)
    return module


def test_every_name_is_written_down_and_the_numbers_stay_the_same() -> None:
    module = module_with(Random=Random)
    with dice.written_down([module]) as names:
        assert module.Random("losses/42/store-0").random() == Random("losses/42/store-0").random()
    assert set(names) == {"losses/42/store-0"}
    assert module.Random is random.Random


def test_two_stores_with_one_name_are_found() -> None:
    first = {"busy-day/42/2026-01-05": {"traffic"}, "losses/42/store-0": {"troubles"}}
    second = {"busy-day/42/2026-01-05": {"traffic"}, "losses/42/store-1": {"troubles"}}
    assert dice.shared_by_stores([first, second], 42) == {"busy-day": "busy-day/42/2026-01-05"}


def test_what_stores_share_on_purpose_is_left_out() -> None:
    weather = {"weather-v1/42/America/Toronto/1": {"scenarios"}}
    terms = {"runtime-v1/42/interim-supplier-terms/supplier-1": {"suppliers"}}
    assert dice.shared_by_stores([weather | terms, weather | terms], 42) == {}


def test_two_effects_with_one_name_are_found() -> None:
    one = {"chance/42/store-0": {"loss_chance", "late_chance"}, "other/42/store-0": {"loss_chance"}}
    assert dice.used_in_two_places([one]) == {("late_chance", "loss_chance"): "chance/42/store-0"}


def test_two_habits_that_lean_with_the_owner_are_told_apart() -> None:
    owner = owner_types.OwnerType(1.0)

    def waits() -> None:
        owner_types.stream("habit/42/store-0", owner, 1)

    def counts() -> None:
        owner_types.stream("habit/42/store-0", owner, -1)

    with dice.written_down([owner_types]) as names:
        waits()
        counts()
    (places,) = names.values()
    assert {place.rsplit(".", 1)[-1] for place in places} == {"waits", "counts"}


@pytest.fixture(scope="module")
def stores() -> list[dice.Dice]:
    return dice.dice_of_stores(42, dice.STORES, dice.DAYS, MONDAY)


def test_the_simulator_shares_no_dice_that_it_should_not(stores: list[dice.Dice]) -> None:
    """A new effect that stores are meant to share goes in SHARED_ON_PURPOSE, with the reason."""
    assert dice.shared_by_stores(stores, 42) == {}
    assert dice.used_in_two_places(stores) == {}


def test_the_dice_of_the_whole_simulator_are_seen(stores: list[dice.Dice]) -> None:
    # Without this, the test above could pass because nobody looked.
    effects = {dice.effect(name, 42) for names in stores for name in names}
    assert {"choices-v2", "traffic-day-v1", "life-v2", "promotion-v2", "bill-line-v1"} <= effects
    assert {"runtime-v1/arrivals", "runtime-v1/losses", "runtime-v1/late-spell"} <= effects
    assert dice.SHARED_ON_PURPOSE.keys() <= effects


def test_with_every_habit_on_nothing_else_is_shared() -> None:
    made = dice.dice_of_stores(42, dice.STORES, dice.DAYS, MONDAY, dice.WITH_HABITS)
    assert dice.shared_by_stores(made, 42) == {}
    assert dice.used_in_two_places(made) == {}
    effects = {dice.effect(name, 42) for names in made for name in names}
    assert dice.SHARED_WITH_HABITS.keys() <= effects


def test_only_the_evening_of_a_look_may_be_shared_by_two_markdowns() -> None:
    both = set(dice.SAME_LOOK)
    shoe = "style-markdown-v1/42/store-0/style-21/grey"
    assert dice.used_in_two_places([{f"{shoe}/phase": both, f"{shoe}/skip/2026-01-05": both}]) == {}
    assert dice.used_in_two_places([{f"{shoe}/whole": both}])
    assert dice.used_in_two_places([{f"{shoe}/phase": both | {"another"}}])


def test_the_wider_shops_share_nothing_else_either() -> None:
    made = dice.dice_of_stores(42, dice.STORES, dice.DAYS, MONDAY, dice.EVERYTHING)
    assert dice.shared_by_stores(made, 42) == {}
    assert dice.used_in_two_places(made) == {}
    effects = {dice.effect(name, 42) for names in made for name in names}
    assert {"shop-sizes-v1", "opening-move-v1"} <= effects
    assert dice.SHARED_WITH_SHOPS.keys() <= effects


def test_the_rebuilt_world_shares_nothing_else_either() -> None:
    """Half the shops: with people on the floor a run throws many more dice."""
    made = dice.dice_of_stores(42, dice.STORES // 2, dice.DAYS, MONDAY, dice.REBUILT)
    assert dice.shared_by_stores(made, 42) == {}
    assert dice.used_in_two_places(made) == {}
    effects = {dice.effect(name, 42) for names in made for name in names}
    assert dice.SHARED_WITH_REBUILT.keys() <= effects


def test_what_no_list_has_on_yet_shares_only_what_it_says() -> None:
    asked = replace(dice.REBUILT, bad_spells=True, writes_off=True)
    made = dice.dice_of_stores(42, dice.STORES // 2, dice.DAYS, MONDAY, asked)
    assert dice.shared_by_stores(made, 42) == {}
    assert dice.used_in_two_places(made) == {}
    effects = {dice.effect(name, 42) for names in made for name in names}
    assert dice.SHARED_IF_ASKED.keys() <= effects
