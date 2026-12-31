"""What it costs to have stock: keeping it, unpacking it, too little room, and pairs nobody finds.

Before this a pair on the shelf cost its price and nothing more, so three times the stock was free
and more was always better. Here a shop pays for what it keeps and for every shipment. It has a back
room of some size. Over that it rents room elsewhere, and more of what is there is not found.

What is known (docs/rebuild/evidence/stock.md): keeping stock is said to cost 12 to 35% of its cost
a year, money tied up and old stock included. The number has no good source (ES-030, ES-031). Money
and old stock are in this world already, so only insurance, damage, handling and small losses are
taken here. A pair that is in the building is not found 1 to 12 times in 100, from one chain
(ES-006, ES-007). A room elsewhere costs about US$134 a month (ES-032). All the ranges are OUR
ASSUMPTION for a small shop.
"""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date
from math import isfinite
from random import Random
from typing import Final

from .fixed_costs import FixedCosts

KEEPING_BPS: Final = (400, 1600, 900)  # of the stock at cost, a year: least, most, likeliest
# Labels, hangers and extra hours. The hours the staff is there anyway are in the wages, and the
# way here is in the freight. Counted again, a shop with small boxes every day paid 19% of sales.
SHIPMENT_CENTS: Final = (200, 1500)  # to take in one shipment, small or large
PAIR_CENTS: Final = (10, 50)  # to unpack, tag and put away one unit
ROOM: Final = (1.15, 2.2)  # of the units the shop opens with
OUTSIDE_CENTS: Final = (25, 120)  # a unit a month that has to be kept elsewhere
NOT_FOUND: Final = (0.01, 0.12, 0.03)  # of the units asked for that are there, in a full room
NEVER_WORSE: Final = 0.4
RENT_KEEPS: Final = 0.5  # at least this share of the rent is for the walls
BPS: Final = 10_000


@dataclass(frozen=True, slots=True)
class StockRule:
    """What stock costs one shop, and its room. The owner knows all but not_found."""

    keeping_bps: int
    shipment_cents: int
    pair_cents: int
    room_units: int
    outside_cents: int
    not_found: float

    def __post_init__(self) -> None:
        whole = (self.keeping_bps, self.shipment_cents, self.pair_cents, self.outside_cents)
        if (
            any(type(cents) is not int or cents < 0 for cents in whole)
            or type(self.room_units) is not int
            or self.room_units < 1
            or not isfinite(self.not_found)
            or not 0 <= self.not_found <= NEVER_WORSE
        ):
            raise ValueError(f"impossible cost of stock: {self!r}")


def stock_rule(seed: int, store_id: str, usual_units: int) -> StockRule:
    """One shop's draw. usual_units is what it opens with."""
    if not store_id.strip() or usual_units < 0:
        raise ValueError("missing store identity or impossible stock")

    def draw(name: str) -> Random:
        return Random(f"stock-costs-v1/{seed}/{store_id}/{name}")

    return StockRule(
        keeping_bps=round(draw("keeping").triangular(*KEEPING_BPS)),
        shipment_cents=draw("shipment").randint(*SHIPMENT_CENTS),
        pair_cents=draw("pair").randint(*PAIR_CENTS),
        room_units=max(1, round(usual_units * draw("room").uniform(*ROOM))),
        outside_cents=draw("outside").randint(*OUTSIDE_CENTS),
        not_found=draw("not-found").triangular(*NOT_FOUND),
    )


def without_keeping(costs: FixedCosts, rule: StockRule, usual_at_cost: int) -> FixedCosts:
    """The same shop with a rent that no longer holds what a usual stock costs to keep."""
    keeping = usual_at_cost * rule.keeping_bps // (12 * BPS)
    least = round(costs.rent_cents * RENT_KEEPS)
    return replace(costs, rent_cents=max(least, costs.rent_cents - keeping))


def stock_bills(
    rule: StockRule, today: date, *, units: int, at_cost: int, shipments: int, came_in: int
) -> list[tuple[str, int]]:
    """Who wants how much today. All of it comes on the first of the month."""
    if today.day != 1:
        return []
    due = [
        ("premises/keeping", at_cost * rule.keeping_bps // (12 * BPS)),
        ("premises/outside", max(0, units - rule.room_units) * rule.outside_cents),
        ("carrier/unpacking", shipments * rule.shipment_cents + came_in * rule.pair_cents),
    ]
    return [(name, cents) for name, cents in due if cents > 0]


@dataclass(frozen=True)
class BackRoom:
    """Which of the units that are there nobody finds today."""

    seed: int
    store_id: str
    rule: StockRule

    def not_found(self, units: int, asks: Sequence[str]) -> frozenset[str]:
        """The requests, by id, for a unit that is there and that nobody finds."""
        chance = chance_not_found(self.rule, units)
        return frozenset(
            name
            for name in asks
            if Random(f"stock-found-v1/{self.seed}/{self.store_id}/{name}").random() < chance
        )


def chance_not_found(rule: StockRule, units: int) -> float:
    """How often a unit that is there is not found, with so many units in the building."""
    return min(NEVER_WORSE, rule.not_found * (units / rule.room_units) ** 2)
