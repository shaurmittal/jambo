"""How much really comes back to a shop with a door, and what the shop takes back.

Shops used to draw any share from 0 to 40% of what they sold, and refunded worn shoes in full after
months. Returns on that scale are those of web shops. Estimates for goods bought in a store are 3 to
12%, about 7 in the middle, and shops name 14 to 30 days for unworn goods (EC-023 to EC-026 in
docs/rebuild/evidence/customers.md). None of it was measured in an independent shop: the range and
the share of shops that take worn goods back are OUR ASSUMPTION.
"""

from dataclasses import dataclass, replace
from random import Random
from typing import Final

from .demand_habits import DemandHabits
from .shopper_types import ShopperTypes

RATE: Final = (0.02, 0.16, 0.07)  # of what is bought: least, most, likeliest
RETURNERS: Final = (2.0, 4.0)  # times as much as the others of the same shop
WINDOWS: Final = (14, 14, 30, 30, 30, 45, 60)  # days
TAKES_WORN: Final = 0.2  # of shops


@dataclass(frozen=True, slots=True)
class ReturnRule:
    rate: float
    returners: float
    window_days: int
    takes_worn: bool

    def types(self, types: ShopperTypes) -> ShopperTypes:
        return replace(types, brings_back=min(0.5, self.rate * self.returners))

    def habits(self, habits: DemandHabits) -> DemandHabits:
        """Nobody gets money after the window, so whoever would come later keeps the thing."""
        most = min(habits.return_days_most, self.window_days)
        return replace(habits, return_days_most=most, late_return_share=0.0)


def return_rule(seed: int, store_id: str) -> ReturnRule:
    if not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"sound-returns-v1/{seed}/{store_id}/{name}")

    return ReturnRule(
        rate=draw("rate").triangular(*RATE),
        returners=draw("returners").uniform(*RETURNERS),
        window_days=draw("window").choice(WINDOWS),
        takes_worn=draw("worn").random() < TAKES_WORN,
    )
