"""Prepare V2 shopper choices once per offer change. Inputs exclude availability."""

from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass, field, replace
from datetime import date
from hashlib import blake2b
from itertools import accumulate, pairwise
from math import exp, log
from random import Random

from .business import Store
from .catalog import Variant
from .demand_habits import USUAL, DemandHabits
from .lifecycle import Market, market, range_appeal, size_lean, weight
from .product import ProductRules
from .shopper import Intent, Preferences, return_delay
from .size_runs import in_its_run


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
    minds: float = 0.0,
    opening: tuple[float, ...] | None = None,
    wishes: Mapping[tuple[str, str], float] | None = None,
    draws: Mapping[tuple[str, str], float] | None = None,
    priced: Callable[[tuple[str, str], int, bool], float] | None = None,
    plain: Callable[[tuple[str, str], bool], float] | None = None,
    new_buyers: float | None = None,
    at_usual: float | None = None,
    left: Mapping[tuple[str, str], float] | None = None,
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
        minds=minds,
        opening=opening,
        wishes=wishes,
        draws=draws,
        priced=priced,
        plain=plain,
        new_buyers=new_buyers,
        at_usual=at_usual,
        left=left,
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
    minds: float = 0.0,
    opening: tuple[float, ...] | None = None,
    wishes: Mapping[tuple[str, str], float] | None = None,
    draws: Mapping[tuple[str, str], float] | None = None,
    priced: Callable[[tuple[str, str], int, bool], float] | None = None,
    plain: Callable[[tuple[str, str], bool], float] | None = None,
    new_buyers: float | None = None,
    at_usual: float | None = None,
    left: Mapping[tuple[str, str], float] | None = None,
) -> dict[str, Offers]:
    """One hidden daily menu for each kind of shopper, from the same styles on the same day.

    habits are the store's own, and drawn_spells is the same for every store of a run: the region's
    trends and moods then begin on no fixed grid. minds is added to how much people mind a price
    that day, for bad times or a new shop near by (economy.py, neighbours.py). opening is the
    range_appeal of the range on the store's first day, which habits.range_pull compares today's
    range with. Without it there is no such pull. wishes says how wanted a style in a colour is
    today against its season (core_styles.py), and it only moves shoppers from one style to another.
    draws says how many times as many people ask for it as usual, for the weather, its season or its
    age (goods.py): that also changes how many ask for anything. priced says the same of the price
    that is asked for it today, the tag and the discount together, and whether the shopper is one
    who comes for the price. With it the price moves every kind of shopper by that one rule, and the
    older rules of who a discount moves are not asked: two rules for one price let a tag that was
    put up and marked back down sell more than before.

    plain and new_buyers let one shoe take a sale from another (goods.py, NEW_BUYERS). plain says
    what priced would say of the shop's own tag with nothing off. Where the owner made a shoe
    cheaper than that, new_buyers of the buyers it wins are new and the rest are taken from the
    shoes beside it. Where they made it dearer, some of its shoppers take the next shoe. A shop
    as it was drawn is not touched. Without them the chance that a visitor buys rises by all
    that a cheaper shoe wins, and a markdown is all gain.

    at_usual is what priced says of a shoe that costs here what it costs elsewhere, where shoppers
    know that (goods.py, price_elsewhere). Then the shop's own tags are no line any more, and the
    price elsewhere is. A shoe that is dearer than elsewhere loses its buyers to other shops: each
    is lost to this one, and each is new when the price comes down. Below that only new_buyers of
    those it wins are new, and only as many are lost when it gets dearer again. What a shoe brings
    the shop goes by its price alone, so no order of changes brings more than another.

    left is what is left of the wish for each shoe that is not new any more (worn_range.py). It
    says only how much range there is for range_pull. The wish itself has it in wishes.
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
    if minds:
        pressure = min(1.0, max(-1.0, state.price_pressure + minds))
        state = replace(state, price_pressure=pressure)
    deals = {} if discounts is None else discounts
    ids: list[list[str]] = [[] for _ in store.size_weights]
    # For each size, how wanted every item is at its full price, and what is taken off it today.
    wanted: list[list[tuple[float, int, float, tuple[str, str]]]] = [[] for _ in store.size_weights]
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
            place, sizes = in_its_run(store.size_weights, i)
            w *= exp(habits.size_lean * size_lean(seed, v, sizes, place))
        ids[i].append(vid)
        item = (v.style_id, v.color)
        more = 1.0 if draws is None else draws.get(item, 1.0)
        wanted[i].append((w, discount, more, item))
        base[i] += w
    if set(deals) - seen:
        raise ValueError("discount on unknown variant")
    pulls = [1.0] * len(ids)
    if habits.range_pull and opening is not None:
        now = range_appeal(seed, store, rows, day, habits, left=left)
        pulls = [_pull(*pair, habits.range_pull) for pair in zip(now, opening, strict=True)]
    offers = {}
    by_price: dict[tuple[tuple[str, str], int, bool], float] = {}

    def price(item: tuple[str, str], off: int, hunter: bool) -> float:
        if (item, off, hunter) not in by_price:
            by_price[item, off, hunter] = priced(item, off, hunter)
        return by_price[item, off, hunter]

    if (plain is None) != (new_buyers is None) or (plain is not None and priced is None):
        raise ValueError("plain and new_buyers go together, and with priced")
    if new_buyers is not None and not 0 < new_buyers <= 1:
        raise ValueError("new_buyers is a share above 0")
    if at_usual is not None and (new_buyers is None or not at_usual > 0):
        raise ValueError("at_usual is above 0, and goes with plain and new_buyers")
    as_drawn: dict[tuple[tuple[str, str], bool], float] = {}

    def drawn(item: tuple[str, str], hunter: bool) -> float:
        if (item, hunter) not in as_drawn:
            as_drawn[item, hunter] = plain(item, hunter)
        return as_drawn[item, hunter]

    def beside(item: tuple[str, str], off: int, hunter: bool) -> float:
        """How wanted an item is next to the others, where one shoe takes from another."""
        before, now = drawn(item, hunter), price(item, off, hunter)
        if now >= before or not before:
            return now
        return before * (now / before) ** (1 / new_buyers)

    def brings(asked: float) -> float:
        """How much of the wish for a shoe at its price is there for the shop, and not only moved
        from the shoes beside it. As drawn and now set side by side say what a change is worth."""
        if asked <= at_usual:
            return asked
        return at_usual * (asked / at_usual) ** new_buyers

    for kind, policy in policies.items():
        menus = []
        hunter = policy.comes_for_the_price
        for options, items, total, pull in zip(ids, wanted, base, pulls, strict=True):
            if priced is None:
                scores = [w * more * _lift(policy, products, off) for w, off, more, _ in items]
            elif plain is None or at_usual is not None:
                scores = [w * more * price(it, off, hunter) for w, off, more, it in items]
            else:
                scores = [w * more * beside(it, off, hunter) for w, off, more, it in items]
            cumulative = tuple(accumulate(scores))
            more_buy = cumulative[-1] / total if total else 0.0
            if plain is not None and more_buy:
                # What the shop's own tags make of it stays. Of what the owner's changes add, only
                # the share that is new brings a buyer more.
                usual = sum(w * more * drawn(it, hunter) for w, _, more, it in items)
                if usual and at_usual is not None:
                    now = sum(
                        w * more * brings(price(it, off, hunter)) for w, off, more, it in items
                    )
                    was = sum(w * more * brings(drawn(it, hunter)) for w, _, more, it in items)
                    more_buy = (usual / total) * (now / was)
                elif usual:
                    more_buy = (usual / total) * (cumulative[-1] / usual) ** new_buyers
            chance = min(1.0, policy.conversion * more_buy * pull)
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
