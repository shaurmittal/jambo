"""Shoppers who move on from a shoe that left the shop.

Off by default. Without it every shoe a shop ever launched goes on having people who want it, for
as long as the run lasts. Most of them find another one or leave without a word (on_the_wall.py),
so a shop that changes its range as every shop does loses more people every year. In 15 older shops
that were followed for four years those whose shoe was there in no size went from 2.4 to 6.2 of 100
visits, and it rose in all 15 (docs/realism-rebuild/21-shrinking-sales.md).

With it fewer people have a shoe in mind the longer it is gone. The others never thought of it, and
want something that is there: what they would have taken instead, or else any shoe of their size, by
how wanted it is. A shoe that is back is wanted as before.

A smaller range is still worth less. Who does not think of a missing shoe finds another one only as
far as range_pull of the shop says (demand_habits.py), which is how much its crowd cares for choice.

Ishnoor said on 2 January 2027 that most take the shoe that came instead, and that the wish for an
old one fades within a few months (docs/realism-rebuild/22-two-causes.md). The range of months is
OUR ASSUMPTION. Nothing was measured in a store. docs/world/MOVES-ON.md says what was tested.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import exp, isfinite, log
from random import Random
from typing import Final

from .markdown_steps import shoe_of
from .on_the_wall import Wants

# After so many days half of those who wanted a shoe that is gone do not think of it any more.
HALF_LIFE_DAYS: Final = (30.0, 120.0)


@dataclass(frozen=True, slots=True)
class MovesOn:
    """How soon the crowd of one shop forgets a shoe, and how much it cares for choice. Hidden."""

    half_life_days: float
    range_pull: float = 0.0

    def __post_init__(self) -> None:
        if (
            not isfinite(self.half_life_days)
            or self.half_life_days <= 0
            or not 0 <= self.range_pull <= 1
        ):
            raise ValueError(f"impossible way to move on: {self!r}")

    def still_think_of_it(self, days: int) -> float:
        """The share of those who wanted a shoe that do so after it was gone for so many days."""
        return 0.5 ** (days / self.half_life_days)


def moves_on(seed: int, store_id: str, range_pull: float) -> MovesOn:
    """One shop's draw, the same for the whole run."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    low, high = HALF_LIFE_DAYS
    draw = Random(f"moves-on-v1/{seed}/{store_id}/half-life")
    return MovesOn(exp(draw.uniform(log(low), log(high))), range_pull)


def finds_another(
    rule: MovesOn, gone_days: Mapping[str, int], menu: Sequence[tuple[str, float]]
) -> float:
    """How many of those who do not think of a missing shoe want another one, from 0 to 1.

    All of them together leave the shop with as many shoppers as range_pull gives a range of what is
    there and what is still thought of.
    """
    everything = sum(wanted for _, wanted in menu)
    if not everything:
        return 0.0
    left = sum(
        wanted * (rule.still_think_of_it(gone_days[shoe]) if shoe in gone_days else 1.0)
        for shoe, wanted in ((shoe_of(one), wanted) for one, wanted in menu)
    )
    share = min(1.0, left / everything)
    if share >= 1:
        return 1.0
    pull = rule.range_pull
    asks = share / (pull + (1 - pull) * share) if share else 0.0
    return min(1.0, max(0.0, (asks - share) / (1 - share)))


def in_mind(
    seed: int,
    store_id: str,
    rule: MovesOn,
    wants: Wants,
    gone_days: Mapping[str, int],
    menu: Sequence[tuple[str, float]],
) -> Wants | None:
    """What this shopper has in mind when they come in, or None: nothing in this shop.

    gone_days and menu are those of what_they_ask (on_the_wall.py). Each shopper has throws of
    their own, so whoever forgot a shoe has also forgotten it a month later.
    """
    days = gone_days.get(shoe_of(wants.first))
    if days is None:
        return wants
    draw = Random(f"moves-on-shopper-v1/{seed}/{store_id}/{wants.visit_id}")
    if draw.random() < rule.still_think_of_it(days):
        return wants
    if draw.random() >= finds_another(rule, gone_days, menu):
        return None
    seen = tuple(one for one in wants.alternatives if shoe_of(one) not in gone_days)
    if seen:
        return Wants(wants.visit_id, seen[0], seen[1:], wants.certain)
    there = [(one, wanted) for one, wanted in menu if wanted > 0 and shoe_of(one) not in gone_days]
    if not there:
        return None
    found = draw.choices([one for one, _ in there], weights=[wanted for _, wanted in there])[0]
    return Wants(wants.visit_id, found, (), wants.certain)
