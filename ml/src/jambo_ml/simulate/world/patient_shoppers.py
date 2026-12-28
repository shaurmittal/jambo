"""Shoppers who have learned that a price comes down, and wait for it.

Off by default. Without it a markdown brings more people, and nobody ever holds back because the
last one was so recent. So marking down a lot costs an owner nothing at the full price.

Somebody who would ask for a shoe at the full price goes home instead, the more often the more of
the store was marked down lately. If that shoe is marked down while they still want it, they come
back for it. Otherwise they are gone. It goes by the published prices and never by the stock.

Hidden: who waits, and for what. The owner sees fewer sales, and then a wave of them. Every number
is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/PATIENT-SHOPPERS.md says why each is what it is.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from math import isfinite
from random import Random
from typing import Final

NOBODY_WAITS: Final = 1 / 3  # of stores, as in every store today
# In the others: who waits, if everything was marked down lately. With a tenth of the store marked
# down it is a tenth of that.
STRENGTH: Final = (0.0, 0.5)
# After this many days half of what people saw of the store's prices is forgotten.
HALF_LIFE_DAYS: Final = (14.0, 90.0)
# The longest that anybody waits. Each waits for some days up to it, any number equally likely.
LONGEST_DAYS: Final = (14, 120)
# The least that has to be off the price before they come, in basis points.
LEAST_BPS: Final = (500, 3000)
# How many of those who wait notice a markdown on any one day of it.
NOTICES: Final = (0.05, 0.5)


@dataclass(frozen=True, slots=True)
class PatientShoppers:
    """How the shoppers of one store wait for a markdown. Hidden: nobody tells the owner."""

    strength: float
    half_life_days: float
    longest_days: int
    least_bps: int
    notices: float

    def __post_init__(self) -> None:
        numbers = (self.strength, self.half_life_days, self.notices)
        if (
            any(type(n) not in (int, float) or not isfinite(n) for n in numbers)
            or not 0 <= self.strength <= 1
            or self.half_life_days <= 0
            or not 0 < self.notices <= 1
            or type(self.longest_days) is not int
            or self.longest_days < 1
            or type(self.least_bps) is not int
            or not 1 <= self.least_bps < 10_000
        ):
            raise ValueError(f"impossible patient shoppers: {self!r}")


@dataclass(frozen=True, slots=True)
class Wish:
    """Somebody who would ask for this today."""

    visit_id: str  # it has to name the day as well
    variant_id: str  # their first choice
    # Whether a discount moves this shopper at all (choice.moved_by_a_discount). Who buys at any
    # price does not wait for a lower one.
    moved: bool = True


@dataclass(frozen=True, slots=True)
class Waiting:
    """Somebody who went home, and until when they still want it."""

    visit_id: str
    variant_id: str
    until: date


@dataclass(frozen=True, slots=True)
class Prices:
    """What the shoppers of one store know of its prices tonight, and who waits."""

    marked: float = 0.0  # the part of the store marked down lately. Older days count for less
    day: date | None = None  # the last day in it. None: nobody has seen the store yet
    waiting: tuple[Waiting, ...] = ()

    def __post_init__(self) -> None:
        if not 0 <= self.marked <= 1:
            raise ValueError(f"impossible part of a store: {self.marked!r}")


@dataclass(frozen=True, slots=True)
class PatientDay:
    """One day: who of its shoppers goes home to wait, and who comes that waited."""

    waits: tuple[Waiting, ...]
    comes: tuple[Waiting, ...]
    tonight: Prices


def patient_shoppers(seed: int, store_id: str) -> PatientShoppers:
    """One store's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"patient-shoppers-v1/{seed}/{store_id}/{name}")

    strength = draw("strength")
    nobody = strength.random() < NOBODY_WAITS
    return PatientShoppers(
        strength=0.0 if nobody else strength.uniform(*STRENGTH),
        half_life_days=draw("half-life").uniform(*HALF_LIFE_DAYS),
        longest_days=draw("longest").randint(*LONGEST_DAYS),
        least_bps=draw("least").randint(*LEAST_BPS),
        notices=draw("notices").uniform(*NOTICES),
    )


def one_day(
    seed: int,
    store_id: str,
    rule: PatientShoppers,
    known: Prices,
    today: date,
    wishes: Sequence[Wish],
    discounts: Mapping[str, int],
    on_offer: int,
) -> PatientDay:
    """One day on which the store is open. The days have to come in order, closed ones left out.

    wishes is everybody who would ask for something today. discounts has what is off the price of
    each variant that is marked down, in basis points, and on_offer is how many variants the store
    sells today, marked down or not and in stock or not.

    Who waits goes by the prices up to last night. A shopper has one draw, so with fewer markdowns
    before today nobody waits who did not wait with more.
    """
    if known.day is not None and today <= known.day:
        raise ValueError("the days have to come in order")
    marked = sum(bps > 0 for bps in discounts.values())
    if type(on_offer) is not int or not marked <= on_offer:
        raise ValueError("more is marked down than the store sells")
    if len({wish.visit_id for wish in wishes}) != len(wishes):
        raise ValueError("a shopper is there twice")

    waits = []
    chance = rule.strength * known.marked
    for wish in wishes if chance else ():
        if not wish.moved or discounts.get(wish.variant_id, 0) > 0:
            continue
        draw = Random(f"patient-shopper-v1/{seed}/{store_id}/{wish.visit_id}")
        if draw.random() < chance:
            until = today + timedelta(days=draw.randint(1, rule.longest_days))
            waits.append(Waiting(wish.visit_id, wish.variant_id, until))

    comes, still = [], []
    for one in known.waiting:
        if one.until < today:
            continue  # bought elsewhere, or no longer wanted
        cheap = discounts.get(one.variant_id, 0) >= rule.least_bps
        name = f"patient-shopper-comes-v1/{seed}/{store_id}/{one.visit_id}/{today}"
        noticed = cheap and Random(name).random() < rule.notices
        (comes if noticed else still).append(one)

    days = 1 if known.day is None else (today - known.day).days
    kept = 0.5 ** (days / rule.half_life_days)
    now = marked / on_offer if on_offer else 0.0
    tonight = Prices(known.marked * kept + now * (1 - kept), today, (*still, *waits))
    return PatientDay(tuple(waits), tuple(comes), tonight)
