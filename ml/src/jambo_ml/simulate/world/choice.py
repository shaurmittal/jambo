"""Prepare V2 shopper choices once per offer change. Inputs exclude availability."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date
from hashlib import blake2b
from itertools import accumulate, pairwise
from math import exp, log
from random import Random

from .business import Store
from .catalog import Variant
from .demand_habits import USUAL, DemandHabits
from .lifecycle import Market, market, range_appeal, size_lean, weight
from .price_sense import PriceSense
from .product import ProductRules
from .shopper import Intent, Preferences, return_delay


@dataclass(frozen=True, slots=True)
class SizeMenu:
    ids: tuple[str, ...]
    cumulative: tuple[float, ...]
    conversion: float
    replay_weights: tuple[float, ...] = ()

    def rank(self, key: str) -> list[str]:
        """Exponential race with one stable taste per visitor and variant."""
        prefix = blake2b(key.encode(), digest_size=8, person=b"jambo-price-v1")
        prefix.update(b"\0")

        def time(pair: tuple[str, float]) -> float:
            vid, score = pair
            draw = prefix.copy()
            draw.update(vid.encode())
            # Midpoints of 2**52 bins exclude both endpoints in binary64.
            u = ((int.from_bytes(draw.digest()) >> 12) + 0.5) * 2**-52
            return -log(u) / score

        pairs = zip(self.ids, self.replay_weights, strict=True)
        return [vid for vid, _ in sorted(pairs, key=time)]

    def wanted(self) -> tuple[tuple[str, float], ...]:
        """Everything in this size, and how wanted each is beside the others."""
        scores = (now - before for before, now in pairwise((0.0, *self.cumulative)))
        return tuple(zip(self.ids, scores, strict=True))


@dataclass(frozen=True, slots=True)
class Offers:
    key: str
    sizes: tuple[float, ...]
    menus: tuple[SizeMenu, ...]
    policy: Preferences
    # Only for when a return comes. Left out of the text of a menu, which older ones are held to.
    habits: DemandHabits = field(default=USUAL, repr=False)

    def choose(self, visit_id: str) -> Intent | None:
        """Stable visit ID is unique within store-day, including across discount changes."""
        if not visit_id:
            raise ValueError("empty visit id")
        key = f"{self.key}/{visit_id}"
        rng = Random(key)
        menu = rng.choices(self.menus, weights=self.sizes)[0]
        if not menu.ids or rng.random() >= menu.conversion:
            return None
        if menu.replay_weights:
            ranked = menu.rank(key)
            first = ranked[0]
            rng.random()  # Keep substitution on the legacy fourth draw.
            alternatives = ranked[1:4] if rng.random() < self.policy.substitution else []
        else:
            first = rng.choices(menu.ids, cum_weights=menu.cumulative)[0]
            alternatives: list[str] = []
            if len(menu.ids) > 1 and rng.random() < self.policy.substitution:
                ranks = Random(key + "/alternatives")
                for _ in range(12):
                    item = ranks.choices(menu.ids, cum_weights=menu.cumulative)[0]
                    if item != first and item not in alternatives:
                        alternatives.append(item)
                        if len(alternatives) == min(3, len(menu.ids) - 1):
                            break
                if not alternatives:
                    alternatives.append(next(v for v in menu.ids if v != first))
        returns = Random(key + "/returns")
        delay = (
            return_delay(returns, self.habits)
            if returns.random() < self.policy.return_probability
            else None
        )
        return Intent(first, tuple(alternatives), delay)


def _pull(now: float, opening: float, strength: float) -> float:
    """How many more visitors ask for something than with the opening range. It levels off."""
    if not opening:
        return 1.0
    times = now / opening
    return times / (strength + (1 - strength) * times) if times else 0.0


def _lift(policy: Preferences, products: ProductRules | None, discount: int) -> float:
    """How many times as wanted an item is with this discount."""
    if products and not (policy.comes_for_the_price and products.response == "none"):
        return products.multiplier(policy.markdown_response, discount)
    return 1 + policy.markdown_response * discount / 10000


def moved_by_a_discount(policy: Preferences, products: ProductRules | None) -> bool:
    """Whether half off the price makes these shoppers want a shoe more than they did."""
    return _lift(policy, products, 5000) > 1


def prepare(
    seed: int,
    store: Store,
    day: date,
    rows: Sequence[Variant],
    policy: Preferences,
    *,
    discounts: Mapping[str, int] | None = None,
    state: Market | None = None,
    trends: bool | None = None,
    price_replay: bool = False,
    products: ProductRules | None = None,
    habits: DemandHabits = USUAL,
    drawn_spells: bool = False,
    opening: tuple[float, ...] | None = None,
    wishes: Mapping[tuple[str, str], float] | None = None,
    price_sense: PriceSense | None = None,
    asked: Mapping[str, tuple[int, int]] | None = None,
) -> Offers:
    """Build a hidden daily menu. Keep every offered SKU, even at zero stock.

    The arguments are those of prepare_kinds, for shoppers who all follow one policy.
    """
    return prepare_kinds(
        seed,
        store,
        day,
        rows,
        {"": policy},
        discounts=discounts,
        state=state,
        trends=trends,
        price_replay=price_replay,
        products=products,
        habits=habits,
        drawn_spells=drawn_spells,
        opening=opening,
        wishes=wishes,
        price_sense=price_sense,
        asked=asked,
    )[""]


def prepare_kinds(
    seed: int,
    store: Store,
    day: date,
    rows: Sequence[Variant],
    policies: Mapping[str, Preferences],
    *,
    discounts: Mapping[str, int] | None = None,
    state: Market | None = None,
    trends: bool | None = None,
    price_replay: bool = False,
    products: ProductRules | None = None,
    habits: DemandHabits = USUAL,
    drawn_spells: bool = False,
    opening: tuple[float, ...] | None = None,
    wishes: Mapping[tuple[str, str], float] | None = None,
    price_sense: PriceSense | None = None,
    asked: Mapping[str, tuple[int, int]] | None = None,
) -> dict[str, Offers]:
    """One hidden daily menu for each kind of shopper, from the same styles on the same day.

    habits are the store's own, and drawn_spells is the same for every store of a run: the
    region's trends and moods then begin on no fixed grid. opening is the range_appeal of the
    range on the store's first day, which habits.range_pull compares today's range with. Without
    it there is no such pull. wishes says how wanted a style in a colour is today against its season
    (core_styles.py), and it only moves shoppers from one style to another.

    With price_sense the shoppers mind every price (price_sense.py), and the product rules and
    policy.markdown_response have no say in it any more. asked has of each variant the price its
    shoppers are used to and the one on its tag today, in cents. A variant that is not in it is
    asked its own price less today's discount.
    """
    if opening is not None and len(opening) != len(store.size_weights):
        raise ValueError("opening needs one number for each size")
    if type(drawn_spells) is not bool:
        raise ValueError("drawn_spells must be a boolean")
    if drawn_spells and state is not None:
        raise ValueError("drawn_spells draws the market, so state must be None")
    if type(price_replay) is not bool:
        raise ValueError("price_replay must be a boolean")
    if trends is not None and type(trends) is not bool:
        raise ValueError("trends must be a boolean")
    if products is not None:
        # Either the run or the store may disable trend shocks.
        trends = products.trends and trends is not False
    if state is None:
        # Unversioned callers omit trends. Preserve their historical menu until
        # the runtime declares the setting alongside its range and buying mode.
        state = market(
            seed,
            store.timezone,
            day,
            trends=trends is not False,
            legacy_spikes=trends is None and not drawn_spells,
            drawn_spells=drawn_spells,
        )
    elif trends is False:
        state = Market(state.price_pressure, state.trend_group, 1.0)
    deals = {} if discounts is None else discounts
    ids: list[list[str]] = [[] for _ in store.size_weights]
    # For each size, how wanted every item is at its full price, and what is taken off it today.
    wanted: list[list[tuple[float, int]]] = [[] for _ in store.size_weights]
    # With price_sense: the price they are used to and the one that is asked today.
    tags: list[list[tuple[int, int]]] = [[] for _ in store.size_weights]
    base = [0.0] * len(ids)
    seen: set[str] = set()
    for v in sorted(rows, key=lambda v: v.variant_id):
        vid = v.variant_id
        if (
            v.store_id != store.store_id
            or vid in seen
            or not 0 <= v.size_index < len(ids)
            or v.price_cents <= 0
        ):
            raise ValueError("invalid variant")
        seen.add(vid)
        discount = deals.get(vid, 0)
        if type(discount) is not int or not 0 <= discount <= 10000:
            raise ValueError("discount requires integer basis points in 0..10000")
        if v.launch > day:
            continue
        i = v.size_index
        w = weight(seed, v, day, state, mix=products.mix if products else None, habits=habits)
        if wishes is not None:
            w *= wishes.get((v.style_id, v.color), 1.0)
        if habits.size_lean:
            w *= exp(habits.size_lean * size_lean(seed, v, len(ids)))
        ids[i].append(vid)
        wanted[i].append((w, discount))
        if price_sense is not None:
            marked = v.price_cents * (10000 - discount) // 10000
            tags[i].append(
                (v.price_cents, marked)
                if asked is None
                else asked.get(vid, (v.price_cents, marked))
            )
        base[i] += w
    if set(deals) - seen:
        raise ValueError("discount on unknown variant")
    pulls = [1.0] * len(ids)
    if habits.range_pull and opening is not None:
        now = range_appeal(seed, store, rows, day, habits)
        pulls = [_pull(*pair, habits.range_pull) for pair in zip(now, opening, strict=True)]
    offers = {}
    for kind, policy in policies.items():
        menus = []
        hunter = policy.comes_for_the_price
        for options, items, total, pull, prices in zip(ids, wanted, base, pulls, tags, strict=True):
            if price_sense is None:
                scores = [w * _lift(policy, products, discount) for w, discount in items]
            else:
                scores = [
                    w * price_sense.beside(price_sense.times(usual, today, hunter=hunter))
                    for (w, _), (usual, today) in zip(items, prices, strict=True)
                ]
            cumulative = tuple(accumulate(scores))
            # How many times as wanted the shoes of this size are as at their usual prices. With
            # price_sense part of that is taken by one shoe from another, and brings nobody new.
            more = cumulative[-1] / total if total else 0.0
            if price_sense is not None:
                more = price_sense.buying(more)
            chance = min(1.0, policy.conversion * more * pull)
            menus.append(
                SizeMenu(tuple(options), cumulative, chance, tuple(scores) if price_replay else ())
            )
        offers[kind] = Offers(
            f"choices-v2/{seed}/{store.store_id}/{day}",
            store.size_weights,
            tuple(menus),
            policy,
            habits,
        )
    return offers
