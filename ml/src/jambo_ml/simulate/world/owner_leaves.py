"""Owners who stop although the shop could go on: they retire, or they fall ill.

Off by default. Without it every shop that closes does so for want of money, and a model that sees
a closing coming from the bank alone looks better than it could be in a real street.

Of US retail firms with staff that closed in 2017, 22 of 100 named the owner's retirement and 5 or
6 illness or death (R4-068, several answers allowed). Of shoe and clothing firms that exist for
some years 6 to 10 of 100 close in a year (R4-037, R4-038). Multiplied, that is 1.3 to 2.2 of 100
shops a year that close because somebody retires, and 0.3 to 0.6 for illness or death. The sum is
ours: nobody has counted it for shoe shops.

34 of 100 said that they had sold the shop. That is not here: the shop goes on under another owner.

How long the last sale takes and how deep it goes is OUR ASSUMPTION. docs/world/OWNER-LEAVES.md.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date, timedelta
from math import ceil, log
from random import Random
from types import MappingProxyType
from typing import Final, Literal

from .promotions import Campaign

Why = Literal["retires", "illness"]
# Of shops that exist already, in a year. Each run draws its own two.
RETIRES: Final = (0.013, 0.022)
FALLS_ILL: Final = (0.003, 0.006)
# From the evening on which the owner decides to the last one of the shop.
LAST_DAYS: Final[Mapping[Why, tuple[int, int]]] = MappingProxyType(
    {"retires": (42, 120), "illness": (0, 28)}
)
LAST_SALE_PCT: Final = (20, 50)


@dataclass(frozen=True, slots=True)
class Leaving:
    """When one owner stops, and why. Nobody sees it coming, and the shop's books never say it."""

    why: Why
    tells: date  # the evening on which it is settled. Nothing is bought after it
    closes: date  # the last evening of the shop
    sale_bps: int  # off everything from the next morning on. 0 for who falls ill

    def __post_init__(self) -> None:
        if self.closes < self.tells:
            raise ValueError("no shop closes before its owner has decided")
        if not 0 <= self.sale_bps <= 10_000:
            raise ValueError("an impossible last sale")


def chances(seed: int) -> tuple[float, float]:
    """Of the older shops of this run, how many retire and how many fall ill in a year."""
    luck = Random(f"owner-leaves-shares-v1/{seed}")
    return luck.uniform(*RETIRES), luck.uniform(*FALLS_ILL)


def leaves(seed: int, store_id: str, first_day: date) -> Leaving:
    """When the owner of this store stops. For most that is long after any run has ended.

    For shops that exist already. Who has just opened a shop does not retire from it.
    """
    if not store_id.strip():
        raise ValueError("missing store identity")
    luck = Random(f"owner-leaves-v1/{seed}/{store_id}")
    # As likely on any day as on any other. Whatever comes first is what happens.
    days = {}
    for why, chance in zip(LAST_DAYS, chances(seed), strict=True):
        days[why] = ceil(log(1 - luck.random()) / log(1 - chance) * 365)
    why = min(days, key=days.__getitem__)
    tells = first_day + timedelta(days=min(days[why], 365 * 1000))
    closes = tells + timedelta(days=luck.randint(*LAST_DAYS[why]))
    off = luck.randint(*LAST_SALE_PCT) * 100
    return Leaving(why, tells, closes, off if why == "retires" else 0)


def last_sale(leaving: Leaving, store_id: str) -> Campaign | None:
    """The sale on everything from the morning after until the last evening. Illness has none."""
    if not leaving.sale_bps or leaving.closes == leaving.tells:
        return None
    start = leaving.tells + timedelta(days=1)
    stop = leaving.closes + timedelta(days=1)
    return Campaign(store_id, leaving.tells, start, stop, leaving.sale_bps)
