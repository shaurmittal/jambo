"""Shoppers who buy two things in one visit.

Off by default. Without it every sale is one unit to one person, so an empty shelf never costs more
than one sale, nothing sells together, and twenty units on a day are always twenty shoppers.

With it some shoppers have a second wish. Usually it goes with the first and is only spoken when
that one was met. A store does not want more units a week for it: it has fewer buyers, and some of
them want two.

Hidden, like every wish. Every number is OUR ASSUMPTION. None was measured in a store or taken from
a dataset. docs/world/BASKETS.md says why each is what it is.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from itertools import pairwise
from random import Random
from types import MappingProxyType
from typing import Final

from .business import Store
from .choice import Offers
from .shopper import Intent, Preferences, return_delay

# Of the shoppers who want something, how many also want a second thing: the least, the most and
# the likeliest share, by what the store sells. Few people buy two pairs of shoes.
SECOND_WISH: Final[Mapping[str, tuple[float, float, float]]] = MappingProxyType(
    {"footwear": (0.0, 0.3, 0.1), "apparel": (0.05, 0.75, 0.4)}
)
# Of the second wishes, how many are for the same item again. In a shoe store none are.
SAME_AGAIN: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {"footwear": (0.0, 0.0), "apparel": (0.0, 0.3)}
)
ANYWAY: Final = (0.0, 0.5)  # and how many stand by themselves


@dataclass(frozen=True, slots=True)
class Baskets:
    """How often the shoppers of one store want two things."""

    second_wish: float  # of the shoppers who want something
    same_again: float  # of the second wishes
    anyway: float  # of the second wishes: spoken also when the first was not met

    def __post_init__(self) -> None:
        if not all(0 <= share <= 1 for share in (self.second_wish, self.same_again, self.anyway)):
            raise ValueError(f"impossible baskets: {self!r}")

    def buyers(self, policy: Preferences) -> Preferences:
        """The store's rule with fewer buyers, so that with the second wishes it wants as much."""
        return replace(policy, conversion=policy.conversion / (1 + self.second_wish))


@dataclass(frozen=True, slots=True)
class SecondWish:
    """What a shopper wants besides the first thing."""

    intent: Intent
    anyway: bool  # they ask for it also when they did not get the first


def baskets(seed: int, store: Store) -> Baskets:
    """One store's draw, the same for the whole run. Each part has a stream of its own."""

    def draw(name: str) -> Random:
        return Random(f"baskets-v1/{seed}/{store.store_id}/{name}")

    least, most, usual = SECOND_WISH[store.segment]
    return Baskets(
        second_wish=draw("second-wish").triangular(least, most, usual),
        same_again=draw("same-again").uniform(*SAME_AGAIN[store.segment]),
        anyway=draw("anyway").uniform(*ANYWAY),
    )


def second_wish(rule: Baskets, offers: Offers, visit_id: str, first: Intent) -> SecondWish | None:
    """What the shopper who wants first also wants, in the same size. None: nothing more.

    It is nothing that they would take instead of the first, or they could go home with the same
    pair twice. offers is the menu that first was chosen from. Nothing here knows what is on the
    shelf. How a shopper comes to the second wish is their own: the same discounts pull them, and
    they have one more go at taking something else and at bringing it back.
    """
    key = f"{offers.key}/{visit_id}"

    def draw(name: str) -> Random:
        return Random(f"second-wish-v1/{name}/{key}")

    if draw("has").random() >= rule.second_wish:
        return None
    menu = next(menu for menu in offers.menus if first.first in menu.ids)
    weights = menu.replay_weights or [b - a for a, b in pairwise((0.0, *menu.cumulative))]
    others = [
        (name, weight)
        for name, weight in zip(menu.ids, weights, strict=True)
        if weight > 0 and name not in (first.first, *first.alternatives)
    ]
    names, weights = zip(*others, strict=True) if others else ((), ())
    others = replace(menu, ids=names, replay_weights=weights).rank(f"second-wish-v1/{key}")
    if draw("same").random() < rule.same_again:
        others.insert(0, first.first)
    if not others:
        return None
    swaps = draw("swaps").random() < offers.policy.substitution
    returns = draw("returns")
    brings_back = returns.random() < offers.policy.return_probability
    return SecondWish(
        Intent(
            others[0],
            tuple(others[1:4]) if swaps else (),
            return_delay(returns, offers.habits) if brings_back else None,
        ),
        anyway=draw("anyway").random() < rule.anyway,
    )
