"""Shoppers who stay away after they left with nothing.

Off by default. Without it an empty shelf costs one sale and nothing after it, as in every store
before this file.

The same people might come whatever the owner does: when, for what and at which price is drawn as
before. This file only says which of them stay at home. It goes by how many of the store's shoppers
lately left with nothing, and never by the stock.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/LOST-SHOPPERS.md says why each is what it is.
"""

from dataclasses import dataclass
from math import isfinite, log
from random import Random
from typing import Final

NEVER_STAY_AWAY: Final = 1 / 3  # of stores, as in every store today
STRENGTH: Final = (0.0, 1.0)  # in the others
# After this many days half of a disappointment is forgotten.
HALF_LIFE_DAYS: Final = (14.0, 90.0)


@dataclass(frozen=True, slots=True)
class LostShoppers:
    """How one store's shoppers take an empty shelf. Hidden: nobody tells the owner."""

    strength: float  # of those who lately left with nothing, the share that stays away
    half_life_days: float

    def __post_init__(self) -> None:
        numbers = (self.strength, self.half_life_days)
        if (
            any(type(n) not in (int, float) or not isfinite(n) for n in numbers)
            or not 0 <= self.strength <= 1
            or self.half_life_days <= 0
        ):
            raise ValueError(f"impossible lost shoppers: {self!r}")


@dataclass(frozen=True, slots=True)
class Memory:
    """What the shoppers of one store remember tonight. Older days count for less."""

    asked: float  # who came for something, or would have if they had not stayed away
    disappointed: float  # who left with nothing

    def __post_init__(self) -> None:
        if not 0 <= self.disappointed <= self.asked < float("inf"):
            raise ValueError(f"impossible memory: {self!r}")

    @property
    def share(self) -> float:
        """The part of the store's shoppers who lately left with nothing."""
        return self.disappointed / self.asked if self.asked else 0.0


def lost_shoppers(seed: int, store_id: str) -> LostShoppers:
    """One store's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"lost-shoppers-v1/{seed}/{store_id}/{name}")

    strength = draw("strength")
    never = strength.random() < NEVER_STAY_AWAY
    return LostShoppers(
        strength=0.0 if never else strength.uniform(*STRENGTH),
        half_life_days=draw("half-life").uniform(*HALF_LIFE_DAYS),
    )


def first_memory(rule: LostShoppers, weekly_requests: float) -> Memory:
    """The memory on the first morning: that of a store where nobody was disappointed yet.

    It weighs as much as the store's usual weeks do later, so one bad first day is not everything
    that people know of the store.
    """
    if not 0 <= weekly_requests < float("inf"):
        raise ValueError("impossible number of requests")
    return Memory(weekly_requests / 7 * rule.half_life_days / log(2), 0.0)


def after_a_day(
    rule: LostShoppers, memory: Memory, *, asked: int, disappointed: int, stayed_away: int
) -> Memory:
    """The memory after the close. Call it for every day on the calendar, also a closed one.

    asked is who came for something, disappointed those of them who left with nothing at all, and
    stayed_away who would have come for something. Who stays at home is not disappointed again, so
    a bad name wears off even in a store that nobody visits.
    """
    counts = (asked, disappointed, stayed_away)
    if any(type(n) is not int or n < 0 for n in counts) or disappointed > asked:
        raise ValueError("impossible day")
    kept = 0.5 ** (1 / rule.half_life_days)
    return Memory(
        memory.asked * kept + asked + stayed_away, memory.disappointed * kept + disappointed
    )


def stays_away(seed: int, store_id: str, visit_id: str, rule: LostShoppers, memory: Memory) -> bool:
    """Whether this visitor stays at home today. memory is that of last night.

    visit_id has to name the day as well. Each visitor has one draw, so with a better memory
    everybody still comes who came with a worse one.
    """
    if not visit_id:
        raise ValueError("empty visit id")
    chance = rule.strength * memory.share
    if not chance:
        return False
    return Random(f"lost-shoppers-visit-v1/{seed}/{store_id}/{visit_id}").random() < chance
