"""With no habits given, every demand function answers exactly as it did before they existed.

The hashes were taken from the code of commit e9a249d, before demand_habits.py was written. A
hash that changes means a store of an older run would no longer come out the same.

There are two hashes per function. The exact one is of every number to its last bit. It was made
on a Mac, and another system may round the last bit of an exp or a cos the other way, so it is
only asked where a test sum comes out the same as it did there. The other one is of the numbers
to six digits, and holds everywhere.
"""

import math
from collections.abc import Callable, Iterator
from dataclasses import replace
from datetime import date, timedelta
from functools import cache
from hashlib import sha256
from random import Random

import pytest

from jambo_ml.simulate.world.business import Store, business
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.choice import Offers, prepare
from jambo_ml.simulate.world.environment import Conditions, environment
from jambo_ml.simulate.world.lifecycle import (
    Lifecycle,
    Market,
    lifecycle,
    market,
    product_lifecycle,
    trend_factor,
    weight,
)
from jambo_ml.simulate.world.product import product_rules
from jambo_ml.simulate.world.scenarios import conditions
from jambo_ml.simulate.world.shopper import Preferences, preferences, shopper
from jambo_ml.simulate.world.traffic import traffic_day, traffic_rules

DAY = date(2026, 1, 5)
SEEDS = (0, 7, 42, 2**70 + 1)
ZONES = ("America/Los_Angeles", "America/New_York", "America/Toronto", "America/Vancouver")
MIXES = (None, (1, 1, 1, 1), (7, 1, 1, 1), (1, 7, 1, 1), (1, 1, 7, 1), (1, 1, 1, 7))
STORES = range(16)

type Answer = float | int | str | bool | None | tuple["Answer", ...]


@cache
def shop(seed: int, index: int) -> tuple[Store, tuple[Variant, ...]]:
    store = business(seed, index)
    return store, catalog(seed, store, DAY, None)


def some_day(n: int) -> date:
    return DAY + timedelta(days=n * 37 % 800)


def life(profile: Lifecycle) -> Answer:
    return profile.shape, profile.appeal, profile.scale_days, profile.peak_day


def state_of(state: Market) -> Answer:
    return state.price_pressure, state.trend_group, state.trend_factor


def menu(offers: Offers) -> Answer:
    policy = offers.policy
    return (
        offers.key,
        offers.sizes,
        tuple((m.ids, m.cumulative, m.conversion, m.replay_weights) for m in offers.menus),
        (policy.conversion, policy.substitution, policy.return_probability),
    )


def lifecycles() -> Iterator[Answer]:
    for seed in SEEDS:
        for n in range(3000):
            key = seed, f"store-{n % 50}", f"style-{n}", ("black", "blue", "sand")[n % 3]
            yield life(lifecycle(*key))
            yield life(product_lifecycle(*key, MIXES[n % len(MIXES)]))


def ages() -> Iterator[Answer]:
    rng = Random("ages")
    for n in range(20_000):
        shape = ("basic", "fad", "slow_start", "seasonal")[n % 4]
        profile = Lifecycle(shape, rng.uniform(0.05, 15), rng.randint(1, 90), rng.randint(1, 365))
        yield profile.weight(DAY, DAY + timedelta(days=rng.randint(-20, 800)))


def markets() -> Iterator[Answer]:
    for seed in SEEDS:
        for zone in ZONES:
            for n in range(0, 1000, 3):
                day = DAY + timedelta(days=n)
                yield state_of(market(seed, zone, day))
                yield state_of(market(seed, zone, day, trends=False))
                yield state_of(market(seed, zone, day, legacy_spikes=True))


def weights() -> Iterator[Answer]:
    for seed in SEEDS:
        for index in STORES:
            store, rows = shop(seed, index)
            for n, v in enumerate(rows):
                day = some_day(n)
                state = market(seed, store.timezone, day)
                yield trend_factor(seed, v, state)
                yield weight(seed, v, day, state)
                yield weight(seed, v, day, Market(-0.7, n % 8, 12), mix=MIXES[n % len(MIXES)])


def menus() -> Iterator[Offers]:
    for seed in SEEDS:
        for index in STORES:
            store, rows = shop(seed, index)
            policy = preferences(seed, store)
            rules = product_rules(seed, store.store_id)
            deals = {v.variant_id: 500 * (n % 9) for n, v in enumerate(rows[::3])}
            for n in range(3):
                args = seed, store, some_day(n * 7 + index), rows, policy
                yield prepare(*args)
                yield prepare(*args, trends=False, discounts=deals)
                yield prepare(*args, trends=True, price_replay=True, products=rules)
                yield prepare(
                    *args, trends=True, price_replay=n % 2 == 0, products=rules, discounts=deals
                )


def offers() -> Iterator[Answer]:
    for offer in menus():
        yield menu(offer)


def intents() -> Iterator[Answer]:
    for offer in menus():
        for policy in (offer.policy, Preferences(1, 1, 0.8, 0.9)):
            for n in range(12):
                intent = replace(offer, policy=policy).choose(f"visit-{n}")
                yield intent and (intent.first, intent.alternatives, intent.return_after_days)


def first_shoppers() -> Iterator[Answer]:
    for seed in SEEDS:
        for index in STORES:
            store, rows = shop(seed, index)
            taste = preferences(seed, store)
            yield taste.conversion, taste.markdown_response, taste.substitution
            yield taste.return_probability
            for policy in (taste, Preferences(0.9, 2, 0.5, 0.8)):
                for n in range(25):
                    intent = shopper(
                        seed, store, some_day(n), f"v{n}", rows, policy, discount_bps=n * 100
                    )
                    yield intent and (intent.first, intent.alternatives, intent.return_after_days)


def special_days() -> Iterator[Answer]:
    for seed in SEEDS:
        for index in range(20):
            store = business(seed, index)
            for n in range(800):
                c = conditions(seed, store, DAY + timedelta(days=n))
                yield c.closed, c.holiday_factor, c.weather_factor, c.shock_factor


def visits() -> Iterator[Answer]:
    for seed in SEEDS:
        for index in range(20):
            store = business(seed, index)
            rules = traffic_rules(seed, store.store_id)
            yield rules.annual, rules.counts, rules.weekly, rules.hourly
            yield rules.amplitude, rules.peak, rules.shape, rules.quiet_chance
            for n in range(0, 400, 9):
                day = DAY + timedelta(days=n)
                today = conditions(seed, store, day)
                yield environment(seed, store, day, today).expected_visits
                yield environment(seed, store, day, Conditions(), seasonal=False).expected_visits
                yield traffic_day(seed, store, day, rules, today).expected_visits
                yield traffic_day(seed, store, day, rules, hourly=False).expected_visits


def six_digits(answer: Answer) -> Answer:
    if isinstance(answer, tuple):
        return tuple(six_digits(part) for part in answer)
    return f"{answer:.6g}" if isinstance(answer, float) else answer


def digests(answers: Iterator[Answer]) -> tuple[str, str]:
    exact, rounded = sha256(), sha256()
    for answer in answers:
        exact.update(repr(answer).encode() + b"\n")
        rounded.update(repr(six_digits(answer)).encode() + b"\n")
    return exact.hexdigest()[:32], rounded.hexdigest()[:32]


@cache
def same_maths() -> bool:
    """Whether this system rounds exp, log, cos and powers the way the Mac did."""
    rng = Random("maths")
    total = sha256()
    for _ in range(20_000):
        x = rng.uniform(0.001, 50)
        total.update(repr((math.exp(-x), math.log(x), math.cos(x), x**-0.6, 2**-x)).encode())
    return total.hexdigest()[:32] == "7fb6af0a2de2121038156522555bc2de"


CASES: tuple[tuple[Callable[[], Iterator[Answer]], str, str], ...] = (
    (lifecycles, "ac15d4e16121402f1a2cacd0fcde6679", "4f8a75e4a1d4f627fcafcbd33eac0e48"),
    (ages, "1e9755385efd533be0dda9059fb02c82", "d189155717acdd644e3ccab5739ed184"),
    (markets, "03430c5587e3f8b08886b772cade99d4", "dc4f4657eac070a86b6de19c6a10938a"),
    (weights, "2904a0bc02b860b82d25bba563d9713f", "605865b7eeb44531d1f16da85f75e271"),
    (offers, "6594f1c48f8c6433556cad75d542913d", "c6cac0d0b7af1141b9b1fcaff3770f1d"),
    (intents, "e9b37cb7d67a09d3ddcc37fde623be3c", "e9b37cb7d67a09d3ddcc37fde623be3c"),
    (first_shoppers, "334629b48e9e688a41e6535c5a86f92d", "043da6c3d2b52bd3e297bfa976bdc135"),
    (special_days, "1bb651fb8253cce73b1e942b04295475", "c778e893904ca9ff508dbfde5612a7e2"),
    (visits, "d63066376160043a600d1ba2a497042e", "e54529a9e03a151d7fe3073745ecd8aa"),
)


@pytest.mark.parametrize(
    ("answers", "exact", "rounded"), CASES, ids=[case[0].__name__ for case in CASES]
)
def test_without_habits_nothing_changed(
    answers: Callable[[], Iterator[Answer]], exact: str, rounded: str
) -> None:
    got = digests(answers())
    assert got[1] == rounded
    if same_maths():
        assert got[0] == exact
