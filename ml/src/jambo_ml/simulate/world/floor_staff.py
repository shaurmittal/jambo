"""How many shoppers the people on the floor can help, and who walks out because nobody is free.

Staff used to be a bill and nothing else: an owner could send everybody home and sell as before.
Here a shop has room for so many shoppers an hour. In a full hour a smaller part of them is helped.
People fall ill and leave, a new one is slow at first, and hours that the owner cuts are missed on
busy days. On a quiet morning they are not: one seller is always there, and that is the owner's own
time in a small shop.

What is known (docs/rebuild/evidence/customers.md, stock.md): in chains sales grow with traffic to
the power 0.4 to 0.85 (EC-010, EC-011), 2 to 6 of 100 scheduled hours are missed (ES-033) and 20 to
80 of 100 people leave in a year (ES-034). No study is of small shops. All else is OUR ASSUMPTION.
"""

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from math import isfinite
from random import Random
from typing import Final

# Shoppers who ask for something that one seller helps in an hour.
ONE_SELLER: Final = (3.0, 8.0)
# How many times a usual hour the shop is staffed for. Below 1.5 the lunch hour is already tight.
ROOM: Final = (1.2, 3.0)
# In an hour with twice as many as there is room for, 2 to the power -this are helped.
CROWDS: Final = (0.15, 0.6)
MISSES_A_DAY: Final = (0.02, 0.06)
LEAVES_IN_A_YEAR: Final = (0.2, 0.8)
# Days until a new seller is there, and until they are as fast as the others.
EMPTY_DAYS: Final = (10, 45)
LEARNS_DAYS: Final = (30, 90)
NEW_AT_FIRST: Final = 0.5
# What is left on the floor when nobody is paid: the owner, who also has the rest of the shop to do.
OWNER_ALONE: Final = (0.55, 1.0)
MONTH: Final = 30


@dataclass(frozen=True, slots=True)
class FloorRule:
    """How one shop's floor works. Hidden."""

    one_seller: float  # shoppers an hour
    sellers: int  # on the floor of a usual hour, by the shop's own plan
    crowds: float
    owner_alone: float  # of a seller
    misses_a_day: float
    leaves_in_a_year: float

    def __post_init__(self) -> None:
        shares = (self.misses_a_day, self.leaves_in_a_year)
        if (
            not isfinite(self.one_seller)
            or self.one_seller <= 0
            or type(self.sellers) is not int
            or self.sellers < 1
            or not 0 <= self.crowds <= 1
            or not 0 < self.owner_alone <= 1
            or any(not 0 <= share <= 1 for share in shares)
        ):
            raise ValueError(f"impossible floor: {self!r}")


def floor_rule(seed: int, store_id: str, asks_an_hour: float) -> FloorRule:
    """One shop's draw. asks_an_hour is what its owner knows of a usual open hour."""
    if not store_id.strip() or not isfinite(asks_an_hour) or asks_an_hour < 0:
        raise ValueError("missing store identity or impossible number of shoppers")

    def draw(name: str) -> Random:
        return Random(f"floor-rule-v1/{seed}/{store_id}/{name}")

    one_seller = draw("one-seller").uniform(*ONE_SELLER)
    room = draw("room").uniform(*ROOM)
    return FloorRule(
        one_seller=one_seller,
        sellers=max(1, round(room * asks_an_hour / one_seller)),
        crowds=draw("crowds").uniform(*CROWDS),
        owner_alone=draw("alone").uniform(*OWNER_ALONE),
        misses_a_day=draw("misses").uniform(*MISSES_A_DAY),
        leaves_in_a_year=draw("leaves").uniform(*LEAVES_IN_A_YEAR),
    )


@lru_cache(maxsize=4096)
def _place_empty(
    seed: int, store_id: str, rule: FloorRule, seller: int, month: int
) -> tuple[int, int, int] | None:
    """When this seller leaves in this month, when a new one comes, and when that one is good."""
    dice = Random(f"floor-leaves-v1/{seed}/{store_id}/{seller}/{month}")
    if dice.random() >= rule.leaves_in_a_year * MONTH / 365:
        return None
    left = month * MONTH + dice.randrange(MONTH)
    came = left + dice.randint(*EMPTY_DAYS)
    return left, came, came + dice.randint(*LEARNS_DAYS)


def sellers_on(seed: int, store_id: str, rule: FloorRule, day: date, hours_share: float) -> float:
    """How many usual sellers' worth of help there is on this day. The first never leaves."""
    if not 0 <= hours_share <= 1:
        raise ValueError(f"the hours are a share of the usual ones, not {hours_share}")
    today, there = day.toordinal(), 1.0
    reach = (EMPTY_DAYS[1] + LEARNS_DAYS[1]) // MONTH + 1
    for seller in range(1, rule.sellers):
        ill = Random(f"floor-ill-v1/{seed}/{store_id}/{seller}/{today}").random()
        if ill < rule.misses_a_day:
            continue
        worth = 1.0
        for month in range(today // MONTH - reach, today // MONTH + 1):
            gone = _place_empty(seed, store_id, rule, seller, month)
            if gone is not None and gone[0] <= today < gone[2]:
                worth = min(worth, 0.0 if today < gone[1] else NEW_AT_FIRST)
        there += worth
    # The owner cuts from what they pay others for, and then stands on the floor alone.
    return max(rule.owner_alone, there * hours_share)


def share_helped(rule: FloorRule, asks: int, sellers: float) -> float:
    """Which part of the shoppers of one hour is helped."""
    load = asks / (rule.one_seller * sellers)
    return 1.0 if load <= 1 else load**-rule.crowds


@dataclass(frozen=True)
class FloorStaff:
    """Who is helped in one shop, day by day. It never knows what is on the shelf."""

    seed: int
    store_id: str
    rule: FloorRule

    def busyness(self, day: date, asks_by_hour: Counter[int], hours_share: float) -> float:
        """The fullest hour of the day, as a part of what there is room for."""
        room = self.rule.one_seller * sellers_on(
            self.seed, self.store_id, self.rule, day, hours_share
        )
        return max(asks_by_hour.values(), default=0) / room

    def who_walks_out(
        self, day: date, asks: Sequence[tuple[str, int]], hours_share: float
    ) -> frozenset[str]:
        """The requests, given as an id and an hour, that nobody has time for."""
        sellers = sellers_on(self.seed, self.store_id, self.rule, day, hours_share)
        by_hour = Counter(hour for _, hour in asks)
        helped = {hour: share_helped(self.rule, asks, sellers) for hour, asks in by_hour.items()}
        return frozenset(
            name
            for name, hour in asks
            if Random(f"floor-helped-v1/{self.seed}/{self.store_id}/{name}").random()
            >= helped[hour]
        )
