"""With no calendar, no lean and no pull given, part one of the demand habits answers as before.

The hashes were taken from the code of commit 8b62d4f, before calendar.py was written. They hold
what test_demand_habits_off.py does not: the answers with habits and with drawn spells.
"""

from collections.abc import Callable, Iterator
from dataclasses import replace
from datetime import timedelta

import pytest
from test_demand_habits_off import (
    DAY,
    SEEDS,
    STORES,
    ZONES,
    Answer,
    digests,
    menu,
    same_maths,
    shop,
    some_day,
    state_of,
)

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.choice import Offers, prepare
from jambo_ml.simulate.world.demand_habits import DemandHabits, demand_habits
from jambo_ml.simulate.world.environment import environment
from jambo_ml.simulate.world.lifecycle import market, spell_start
from jambo_ml.simulate.world.product import product_rules
from jambo_ml.simulate.world.scenarios import conditions
from jambo_ml.simulate.world.shopper import preferences
from jambo_ml.simulate.world.traffic import traffic_day, traffic_rules

LATER = ("size_lean", "range_pull")


def first_habits(seed: int, store_id: str) -> DemandHabits:
    """A store's habits without those that came with the calendar."""
    habits = demand_habits(seed, store_id)
    return replace(habits, **{name: 0.0 for name in LATER if hasattr(habits, name)})


def spells() -> Iterator[Answer]:
    for seed in SEEDS:
        for zone in ZONES:
            for n in range(-9000, 9000, 11):
                day = DAY + timedelta(days=n)
                yield spell_start("trend", seed, zone, day.toordinal())
                yield spell_start("economy", seed, zone, day.toordinal())
                yield state_of(market(seed, zone, day, drawn_spells=True))


def menus() -> Iterator[Offers]:
    for seed in SEEDS:
        for index in STORES:
            store, rows = shop(seed, index)
            habits = first_habits(seed, store.store_id)
            rules = product_rules(seed, store.store_id)
            deals = {v.variant_id: 500 * (n % 9) for n, v in enumerate(rows[::3])}
            for n in range(3):
                yield prepare(
                    seed,
                    store,
                    some_day(n * 7 + index),
                    rows,
                    preferences(seed, store),
                    trends=True,
                    price_replay=n != 1,
                    products=rules if n else None,
                    discounts=deals,
                    habits=habits,
                    drawn_spells=True,
                )


def offers() -> Iterator[Answer]:
    for offer in menus():
        yield menu(offer)
        for n in range(20):
            intent = offer.choose(f"visit-{n}")
            yield intent and (intent.first, intent.alternatives, intent.return_after_days)


def special_days() -> Iterator[Answer]:
    for seed in SEEDS:
        for index in range(20):
            store = business(seed, index)
            habits = first_habits(seed, store.store_id)
            rules = traffic_rules(seed, store.store_id)
            for n in range(400):
                day = DAY + timedelta(days=n)
                c = conditions(seed, store, day, habits=habits)
                yield c.closed, c.holiday_factor, c.weather_factor, c.shock_factor
                if n % 9 == 0:
                    yield environment(seed, store, day, c).expected_visits
                    yield traffic_day(seed, store, day, rules, c).expected_visits


CASES: tuple[tuple[Callable[[], Iterator[Answer]], str, str], ...] = (
    (spells, "ce7eaa11a295cd3fee474631ce5bb12a", "c1e7c2672e52dad3eb352667ff2026b2"),
    (offers, "204f28fc77fcb349340a8cd821ae6658", "6413a69f1228606b4eca723b53f2b443"),
    (special_days, "503266d40c455e72818d78ca776e4b2e", "ec7ecc3d56b34328bdd68ac640a9f71b"),
)


@pytest.mark.parametrize(
    ("answers", "exact", "rounded"), CASES, ids=[case[0].__name__ for case in CASES]
)
def test_the_first_habits_answer_as_before(
    answers: Callable[[], Iterator[Answer]], exact: str, rounded: str
) -> None:
    got = digests(answers())
    assert got[1] == rounded
    if same_maths():
        assert got[0] == exact
