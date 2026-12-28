"""Shoppers of different kinds in one store, and people who only try a shoe on.

Off by default. Without it every shopper of a store follows the store's one rule (Preferences).

A visitor comes once and nobody knows them again. So it would change nothing if one shopper always
took another shoe and the next one never did: over the day it is the same share. Kinds count because
their traits go together. Who comes for the price also takes another bargain, and so a sale does
not only bring more people, it brings other people.

Hidden: a till does not know who is who. Every number is OUR ASSUMPTION. None was measured in a
store or taken from a dataset. docs/world/SHOPPER-TYPES.md says why each is what it is.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from itertools import accumulate
from random import Random
from typing import Final

from .choice import Offers
from .shopper import Intent, Preferences

USUAL: Final = "usual"  # follows the store's own rule
BARGAIN: Final = "bargain"  # comes for the price, and takes another bargain easily
EXACT: Final = "exact"  # wants one shoe, at any price, and no other
EASY: Final = "easy"  # takes something else when it is not there
RETURNER: Final = "returner"  # brings a lot back
KINDS: Final = (USUAL, BARGAIN, EXACT, EASY, RETURNER)

ONE_KIND: Final = 0.15  # of stores have only the usual kind
USUAL_SHARE: Final = (0.2, 0.9)  # in the others. The rest is split between the other four
# How often a bargain hunter buys at the full price, beside a usual shopper ...
FULL_PRICE: Final = (0.1, 0.6)
# ... and how strongly a discount pulls them, in the units of Preferences.markdown_response.
PULL: Final = (2.0, 4.0)
SWAPS: Final = (0.6, 1.0)  # bargain hunters and easy ones who take something else
BRINGS_BACK: Final = (0.3, 0.8)  # of what returners buy
# Who tries something on with no wish to buy it here, of the visitors who ask for nothing else.
NOBODY_TRIES: Final = 0.25  # of stores
TRIES: Final = (0.05, 0.6)  # in the others


@dataclass(frozen=True, slots=True)
class ShopperTypes:
    """The kinds of shoppers of one store. The shares are in the order of KINDS."""

    shares: tuple[float, ...]
    full_price: float
    pull: float
    swaps: float
    brings_back: float
    tries: float

    def __post_init__(self) -> None:
        parts = (self.full_price, self.swaps, self.brings_back, self.tries)
        if (
            len(self.shares) != len(KINDS)
            or not all(0 <= part <= 1 for part in (*self.shares, *parts))
            or abs(sum(self.shares) - 1) > 1e-9
            or not 0 <= self.pull <= 4
        ):
            raise ValueError(f"impossible shopper types: {self!r}")

    def policies(self, store: Preferences) -> dict[str, Preferences]:
        """How each kind that this store has shops, by the store's own rule."""
        kinds = {
            USUAL: store,
            BARGAIN: replace(
                store,
                conversion=store.conversion * self.full_price,
                markdown_response=self.pull,
                comes_for_the_price=True,
                substitution=self.swaps,
            ),
            EXACT: replace(store, markdown_response=0.0, substitution=0.0),
            EASY: replace(store, substitution=self.swaps),
            RETURNER: replace(store, return_probability=self.brings_back),
        }
        return {
            kind: kinds[kind] for kind, share in zip(KINDS, self.shares, strict=True) if share > 0
        }


def shopper_types(seed: int, store_id: str) -> ShopperTypes:
    """One store's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"shopper-types-v1/{seed}/{store_id}/{name}")

    shares = (1.0, 0.0, 0.0, 0.0, 0.0)
    if draw("one-kind").random() >= ONE_KIND:
        usual = draw("usual").uniform(*USUAL_SHARE)
        split = draw("split")
        # Any split is as likely as any other, so there is often one large kind.
        parts = [split.expovariate(1) for _ in KINDS[1:]]
        shares = (usual, *((1 - usual) * part / sum(parts) for part in parts))
    tries = 0.0
    if draw("nobody-tries").random() >= NOBODY_TRIES:
        tries = draw("tries").uniform(*TRIES)
    return ShopperTypes(
        shares=shares,
        full_price=draw("full-price").uniform(*FULL_PRICE),
        pull=draw("pull").uniform(*PULL),
        swaps=draw("swaps").uniform(*SWAPS),
        brings_back=draw("brings-back").uniform(*BRINGS_BACK),
        tries=tries,
    )


@dataclass(frozen=True, slots=True)
class MixedOffers:
    """The day's menu for every kind: prepare_kinds of the policies. Use it in place of Offers."""

    types: ShopperTypes
    offers: Mapping[str, Offers]

    def kind(self, visit_id: str) -> str:
        """What kind this visitor is, whatever is on offer and at whatever price."""
        draw = Random(f"shopper-type/{self.offers[USUAL].key}/{visit_id}")
        return draw.choices(KINDS, cum_weights=tuple(accumulate(self.types.shares)))[0]

    def choose(self, visit_id: str) -> Intent | None:
        """What they want. A usual shopper wants what they would without other kinds beside them."""
        return self.offers[self.kind(visit_id)].choose(visit_id)

    def tries_on(self, visit_id: str) -> str | None:
        """The item a visitor tries on who wants to buy nothing here, or None.

        Ask it of visitors for whom choose gave None. It is no request: no sale when the item is
        there, and no missed demand when it is not.
        """
        usual = self.offers[USUAL]
        draw = Random(f"tries-on/{usual.key}/{visit_id}")
        if draw.random() >= self.types.tries:
            return None
        menu = draw.choices(usual.menus, weights=usual.sizes)[0]
        return draw.choices(menu.ids, cum_weights=menu.cumulative)[0] if menu.ids else None
