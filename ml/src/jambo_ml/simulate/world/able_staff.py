"""Who serves you matters: a good seller, a poor one, and somebody who began last week.

Off by default. Without it all staff are alike, so nobody is missed when they leave.

Everybody has an ability of their own, and whoever is new begins below it and learns. The better the
seller, the more of the same shoppers buy, and the more often a shopper hears what else would do, or
of a second thing.

Those whom nobody won over ask for nothing, and the shop knows nothing of them, as with whoever
only looked around. So that a seller can do better than the usual one, somewhat more people come in
who could be won than in a shop without this. With a usual seller about as many buy as before.

Hidden: no shop has a number for this. Every number is OUR ASSUMPTION. None was measured in a store
or taken from a dataset. docs/world/ABLE-STAFF.md says why each is what it is.
"""

from dataclasses import dataclass
from datetime import date
from math import exp
from random import Random
from typing import Final

SPREAD: Final = (0.05, 0.25)  # how far the staff of one shop are apart, as the width of ln
STARTS_AT: Final = (0.5, 0.9)  # of their ability, on the first day
HALF_LEARNED_DAYS: Final = (10, 60)  # after which half of the rest is learned
# With a usual seller one in USUAL of those who could be won is won.
COULD_BE_WON: Final = 1.25
WIDEST: Final = 2.0  # nobody is further from the usual seller than so many widths
STANDS_IN: Final = 0.6  # somebody who is not of the shop, against a usual seller


@dataclass(frozen=True, slots=True)
class AbleStaff:
    """How the staff of one shop differ and learn. Hidden."""

    spread: float
    starts_at: float
    half_learned_days: int

    def __post_init__(self) -> None:
        if self.spread < 0 or not 0 < self.starts_at <= 1 or self.half_learned_days < 1:
            raise ValueError(f"impossible staff: {self!r}")


def able_staff(seed: int, store_id: str) -> AbleStaff:
    """One shop's draw. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"able-staff-v1/{seed}/{store_id}/{name}")

    return AbleStaff(
        spread=draw("spread").uniform(*SPREAD),
        starts_at=draw("starts-at").uniform(*STARTS_AT),
        half_learned_days=draw("half-learned").randint(*HALF_LEARNED_DAYS),
    )


def ability(rule: AbleStaff, seed: int, store_id: str, person_id: str) -> float:
    """What somebody can do once they know the shop. 1 is the usual seller."""
    luck = Random(f"able-staff-v1/{seed}/{store_id}/person/{person_id}")
    widths = max(-WIDEST, min(WIDEST, luck.gauss(0, 1)))
    # The mean of such draws is a little above their middle, and it is the mean that is 1.
    return exp(rule.spread * widths - rule.spread**2 / 2)


def learned(rule: AbleStaff, days: int) -> float:
    """The part of their ability that somebody has after so many days in the shop."""
    if days < 0:
        raise ValueError("nobody works before they begin")
    return 1 - (1 - rule.starts_at) * 0.5 ** (days / rule.half_learned_days)


def skill(
    rule: AbleStaff, seed: int, store_id: str, person_id: str, began: date | None, day: date
) -> float:
    """What this person does today, against a usual seller who knows the shop.

    began None: the owner, or somebody who has always been there.
    """
    knows = 1.0 if began is None else learned(rule, (day - began).days)
    return ability(rule, seed, store_id, person_id) * knows


def is_won(seed: int, store_id: str, visit_id: str, skill_now: float) -> bool:
    """Whether this shopper wants to buy, once this person has helped them.

    The throw is the shopper's own. Whom a poor seller wins, a better one wins too.
    """
    luck = Random(f"able-staff-v1/{seed}/{store_id}/won/{visit_id}")
    return luck.random() < skill_now / COULD_BE_WON


def is_told(seed: int, store_id: str, visit_id: str, skill_now: float) -> bool:
    """Whether this person thinks of what else there is: a size, a style, or a second thing."""
    luck = Random(f"able-staff-v1/{seed}/{store_id}/told/{visit_id}")
    return luck.random() < skill_now / COULD_BE_WON
