"""An owner who is given advice on what to reorder, and does not always take it.

Off by default. Without it a simple buying rule (assembly_buying_rules.py) decides every refill of
a shop, on every evening, to the unit. That is no owner with an assistant: it is the assistant
alone in the shop. Whatever such a rule earns is what perfect obedience earns, and no product gets
that (reality audit, Agent 2, N-2; register issue RB-077).

With it the rule's refills are advice. The owner still has a plan of their own for the same
evening, which is what they would have ordered without any advice. Then:

    not looked at   Some evenings the owner does not open the advice. They order by their own plan.
    followed        A line of the advice is ordered as it stands.
    changed         Or the owner moves it towards their own number, some all the way.

What is measured and what is not (docs/world/ADOPTION.md has the sources):

    measured-adjacent  The country managers of a fashion chain took a pricing tool's advice as
                       given in 61 of 100 decisions where the chain owned the stores and 46 of
                       100 where franchisees did. After one change to the screen the average
                       was still under 70 of 100.
    mechanism          People use a forecast more when they may change it, and order towards the
                       average of what they have seen.

Those are managers of a chain and prices, not owners and refills. So the shares here are drawn
from wide ranges around them, and how often an owner looks and how far they move a number are OUR
ASSUMPTION. Not built: trust that falls after advice that was seen to be wrong, and advice that is
worth less on a longer list.

**An owner's answer to a line stands for four weeks.** As first written the dice were thrown
again every evening, and a rule repeats tomorrow what was not ordered today. So an owner who
"follows half the advice" had followed 98 lines of 100 within a week, and the setting was close
to obedience under another name (found by an independent audit, Dec 31, 2026). Now an owner who
changed the advice for a size changes it the same way every evening of that spell, with that
evening's numbers. Each size has spells of its own, so the whole shop never thinks again on one
day. The four weeks are OUR ASSUMPTION.

**And the stock they settled on stands with it.** An owner who met the advice half way ordered 8
where it said 12. The next evening the rule advises the missing 4, and half way to that is 2, then
1: within days the owner had bought what was advised after all. So the first evening of a spell
fixes the stock of that size the owner agreed to, and until the spell ends they refill to that and
no further, unless their own plan asks for more (settled_units).
"""

from dataclasses import dataclass
from datetime import date
from math import isfinite
from random import Random
from typing import Final

LOOKS: Final = (0.5, 1.0)  # of evenings, the owner opens the advice
FOLLOWS: Final = (0.25, 0.8, 0.5)  # of advised lines, taken as given: least, most, usual
OWN_WEIGHT: Final = (0.3, 1.0)  # of the way from the advice to their own number, for the others
STANDS_DAYS: Final = 28  # how long an owner's answer to the advice for one size stands


@dataclass(frozen=True)
class Adoption:
    """How one owner takes advice. For good, and hidden: no record says what was advised."""

    looks: float
    follows: float
    own_weight: float

    def __post_init__(self) -> None:
        shares = (self.looks, self.follows, self.own_weight)
        if not all(type(x) in (int, float) and isfinite(x) and 0 <= x <= 1 for x in shares):
            raise ValueError(f"impossible adoption: {self!r}")


OBEDIENT: Final = Adoption(looks=1.0, follows=1.0, own_weight=0.0)


def adoption(seed: int, store_id: str) -> Adoption:
    """One owner's draw."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"adoption-v1/{seed}/{store_id}/{name}")

    return Adoption(
        looks=draw("looks").uniform(*LOOKS),
        follows=draw("follows").triangular(FOLLOWS[0], FOLLOWS[1], FOLLOWS[2]),
        own_weight=draw("own").uniform(*OWN_WEIGHT),
    )


def looks_tonight(how: Adoption, seed: int, store_id: str, day: date) -> bool:
    """Whether the owner opens the advice on this evening."""
    return Random(f"adoption-looks-v1/{seed}/{store_id}/{day}").random() < how.looks


def spell(seed: int, store_id: str, day: date, variant_id: str) -> int:
    """Which spell of this size the evening is in. Every size begins its spells on its own day."""
    begins = Random(f"adoption-spell-v1/{seed}/{store_id}/{variant_id}").randrange(STANDS_DAYS)
    return (day.toordinal() + begins) // STANDS_DAYS


def follows(how: Adoption, seed: int, store_id: str, day: date, variant_id: str) -> bool:
    """Whether the owner takes the advice for this size as it stands, in this spell."""
    now = spell(seed, store_id, day, variant_id)
    luck = Random(f"adoption-line-v2/{seed}/{store_id}/{variant_id}/{now}")
    return luck.random() < how.follows


def taken(
    how: Adoption, seed: int, store_id: str, day: date, variant_id: str, advised: int, own: int
) -> int:
    """How many units the owner orders of one line, given the advice and their own number.

    Either can be 0: advice to order what the owner would not have, or none for what they would.
    """
    if advised < 0 or own < 0:
        raise ValueError("units are never below 0")
    if follows(how, seed, store_id, day, variant_id):
        return advised
    return round(advised + how.own_weight * (own - advised))


def settled_units(
    settled: dict[str, tuple[int, int]],
    now: int,
    variant_id: str,
    *,
    units: int,
    own: int,
    position: int,
) -> int:
    """What an owner orders who changed the advice, once what they settled on is remembered.

    units is what they would order tonight between the advice and their own number, own is their
    own number, position is what the records say is in the shop and on its way, and now is the
    spell. settled is the owner's memory: of each size the spell and the stock they agreed to.
    """
    was = settled.get(variant_id)
    if was is None or was[0] != now:
        settled[variant_id] = (now, position + units)
        return units
    return max(own, min(units, max(0, was[1] - position)))
