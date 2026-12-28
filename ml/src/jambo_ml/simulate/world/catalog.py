"""Synthetic assortment. All draws are stress-test assumptions."""

from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date, timedelta
from math import sqrt
from random import Random

from .business import Store
from .catalog_habits import USUAL, CatalogHabits, believed_appeal
from .collections import collection_rule, collections_in_run

# A range drawn for the store. All four are assumptions and come from no real store.
RANGE_BASE = 1.2  # times the root of the weekly requests: 12 styles at 100, as the usual rule gives
RANGE_SPREAD = 0.4  # of the store's own factor, in the logarithm: most are 0.45 to 2.2
FEWEST_STYLES = 2  # a guard rail that few stores should touch
MOST_STYLES = 120  # likewise


@dataclass(frozen=True, slots=True)
class Variant:
    store_id: str
    style_id: str
    color: str
    size_index: int
    size: str
    supplier_id: str
    launch: date
    cost_cents: int
    price_cents: int
    opening_units: int
    # The day the store hears of the item. None: it has known since before the run.
    announced: date | None = None

    @property
    def variant_id(self) -> str:
        return f"{self.store_id}/{self.style_id}/{self.color}/{self.size}"


def _buying_weights(seed: int, store: Store) -> tuple[float, ...]:
    """A persistent store-level sizing error cannot average away across many styles."""
    rng = Random(f"opening-mix-v2/{seed}/{store.store_id}")
    count = len(store.size_weights)
    center = rng.uniform(0.5, count - 1.5)
    width = rng.uniform(0.9, 2.2)
    prior = [2 ** (-(((i - center) / width) ** 2)) for i in range(count)]
    total = sum(prior)
    confidence = rng.choice((0.25, 0.5, 0.75))
    return tuple(
        confidence * actual + (1 - confidence) * guess / total
        for actual, guess in zip(store.size_weights, prior, strict=True)
    )


def _weekly_requests(seed: int, store: Store) -> float:
    # Import here because shopper uses Variant in its public signature.
    from .shopper import preferences

    return store.weekly_visits * preferences(seed, store).conversion


@dataclass(frozen=True)
class RangeDraw:
    """How a store came to its number of styles. Hidden truth, never a merchant input."""

    weekly_requests: float  # actual baseline for the private manifest, before owner error
    factor: float  # the store's own breadth. A specialist is under 1, a generalist over 1
    wanted: int  # before the limits
    styles: int  # after them
    moved: bool  # a limit changed it


def _limited(weekly: float, factor: float, wanted: int, low: int, high: int) -> RangeDraw:
    styles = max(low, min(high, wanted))
    return RangeDraw(weekly, factor, wanted, styles, styles != wanted)


def usual_range(seed: int, store: Store, *, habits: CatalogHabits = USUAL) -> RangeDraw:
    """The range proportional to the traffic the owner expects."""
    weekly = _weekly_requests(seed, store)
    return _limited(weekly, 1.0, round(24 * weekly * habits.traffic_guess / 200), 6, 24)


def drawn_range(seed: int, store: Store, *, habits: CatalogHabits = USUAL) -> RangeDraw:
    """A range of the store's own, around a base that grows more slowly than its traffic."""
    weekly = _weekly_requests(seed, store)
    factor = Random(f"range-v1/{seed}/{store.store_id}").lognormvariate(0, RANGE_SPREAD)
    wanted = round(RANGE_BASE * sqrt(weekly * habits.traffic_guess) * factor)
    return _limited(weekly, factor, wanted, FEWEST_STYLES, MOST_STYLES)


def _opening_depth(
    seed: int, store: Store, weekly: float, styles: int, habits: CatalogHabits
) -> float:
    """Expected units per style-colour at the chosen reference breadth."""
    weeks = habits.cover_weeks
    if weeks is None:
        weeks = Random(f"opening-cover-v2/{seed}/{store.store_id}").uniform(6, 10)
    # What the owner reckons with, which only without habits is what will come.
    weekly *= habits.traffic_guess
    # Style zero always launches, each remaining colour launches by opening with probability 2/3.
    # Two colours on average, without habits. Approximate the anchor's protection using mean size
    # share.
    colors = habits.colors_on_average * (1 + (styles - 1) * 2 / 3)
    ranged = 1 - (0.15 + 0.4) / 3 * (1 - 1 / len(store.size_weights))
    return weekly * weeks / (colors * ranged * 0.88)


def _limit_opening(seed: int, store: Store, weekly: float, rows: list[Variant]) -> list[Variant]:
    """Limit the realized total before reallocating stock within each size.

    A single exact ceiling would reveal weekly demand for every capped store.
    Vary it privately from the longest usual buying horizon to one year.
    """
    total = sum(row.opening_units for row in rows)
    if total <= 40 * weekly:
        return rows
    weeks = Random(f"opening-limit-v1/{seed}/{store.store_id}").uniform(40, 52)
    budget = int(weekly * weeks)
    if total <= budget:
        return rows
    shares = [divmod(row.opening_units * budget, total) for row in rows]
    remainder = budget - sum(q for q, _ in shares)
    order = sorted(range(len(rows)), key=lambda i: (-shares[i][1], rows[i].variant_id))
    extra = set(order[:remainder])
    return [replace(row, opening_units=shares[i][0] + (i in extra)) for i, row in enumerate(rows)]


def _informed_opening(
    seed: int, rows: list[Variant], habits: CatalogHabits = USUAL
) -> tuple[Variant, ...]:
    """Reassign part of each size's stock using a noisy proxy for style appeal.

    With an eye of the owner's own, the part is as large as the eye is good, and it goes to the
    styles that the owner believes in.
    """
    # A common synthetic cause for opening stock and shoppers, never a merchant input.
    from .lifecycle import lifecycle

    eye = habits.eye

    def movable(units: int) -> int:
        # Leave ceil(n/2) on every stocked line, or at least one. No empty size becomes available.
        return units // 2 if eye is None else min(units - 1, int(units * eye))

    by_size: dict[int, list[int]] = defaultdict(list)
    for i, row in enumerate(rows):
        if row.opening_units:
            by_size[row.size_index].append(i)
    result = rows.copy()
    for indices in by_size.values():
        pool = sum(movable(rows[i].opening_units) for i in indices)
        if not pool:
            continue
        weights = {}
        for i in indices:
            row = rows[i]
            key = seed, row.store_id, row.style_id, row.color
            if eye is None:
                appeal = lifecycle(*key).appeal
            else:
                appeal = believed_appeal(*key, eye, spread=habits.appeal_spread)
            weights[i] = row.opening_units * round(appeal * 1_000_000)
        total = sum(weights.values())
        shares = {i: divmod(pool * w, total) for i, w in weights.items()}
        leftover = pool - sum(q for q, _ in shares.values())
        ranked = sorted(indices, key=lambda i: (-shares[i][1], rows[i].variant_id))
        for rank, i in enumerate(ranked):
            row = rows[i]
            kept = row.opening_units - movable(row.opening_units)
            units = kept + shares[i][0] + (rank < leftover)
            result[i] = replace(row, opening_units=units)
    return tuple(result)


def _style_rows(
    key: str,
    store: Store,
    start: date,
    number: int,
    labels: tuple[str, ...],
    typical: float,
    mix: tuple[float, ...],
    habits: CatalogHabits,
    arrives: date | None = None,
    announced: date | None = None,
) -> list[Variant]:
    """Every row of one style, drawn from its key.

    With arrives, all its colours launch on that day, after the opening, so it opens with nothing.
    The draws stay in one order for both, because a draw more or less would move every run. With
    habits of the store's own too: a habit makes something of a draw, or has a stream of its own.
    """
    rng = Random(key)
    supplier = habits.supplier(key, f"supplier-{rng.randrange(4)}")
    cost = habits.cost(rng.randint(500, 12000))
    price = habits.list_price(key, round(cost * rng.uniform(*habits.markup)), cost)
    rows = []
    for color in habits.colors(key, rng.randint(1, 3)):
        draw = Random(f"{key}/{color}")
        offset = 0 if number == 0 else draw.choice((0, draw.randint(-180, -1), draw.randint(1, 60)))
        launch = start + timedelta(days=offset) if arrives is None else arrives
        depth = typical * draw.choice((0.4, 0.8, 1.2, 1.6))
        omit = draw.choice((0.0, 0.15, 0.4))
        anchor = draw.randrange(len(labels))
        # Independent rounding avoids wiping out tiny stores or shifting assortment draws.
        rounding = Random(f"opening-round-v2/{key}/{color}")
        for j, label in enumerate(labels):
            if j != anchor and draw.random() < omit:
                continue
            units = int(depth * mix[j] * draw.uniform(0.3, 1.7) + rounding.random())
            if launch > start or draw.random() < 0.12:
                units = 0
            rows.append(
                Variant(
                    store.store_id,
                    f"style-{number}",
                    color,
                    j,
                    label,
                    supplier,
                    launch,
                    cost,
                    price,
                    units,
                    announced,
                )
            )
    return rows


def catalog(
    seed: int,
    store: Store,
    start: date,
    styles: int | None = 24,
    *,
    informed_opening: bool | None = None,
    own_range: bool = False,
    days: int | None = None,
    collections: bool = False,
    habits: CatalogHabits = USUAL,
) -> tuple[Variant, ...]:
    """None sizes the range to traffic, and own_range draws it for the store instead.

    Informed opening redistributes units across styles.

    With collections, the styles that the store hears of in a run of this many days come after
    the opening range (collections.py), also those that launch after it. The rows of the opening
    range stay as they are without it.

    habits are the store's own (catalog_habits.py): how dear it is, how it prices, whom it buys
    from, and how deep and how well it buys. They hold for the styles of collections too.
    """
    if type(own_range) is not bool:
        raise ValueError("own_range must be a boolean")
    if own_range and styles is not None:
        raise ValueError("own_range draws the number of styles, so styles must be None")
    if type(collections) is not bool:
        raise ValueError("collections must be a boolean")
    if type(habits) is not CatalogHabits:
        raise ValueError("habits must be CatalogHabits")
    if days is not None and (type(days) is not int or days < 1):
        raise ValueError("days must be a positive integer or None")
    if collections and days is None:
        raise ValueError("collections needs the days of the run")
    if informed_opening is None:
        informed_opening = styles is None
    if type(informed_opening) is not bool:
        raise ValueError("informed_opening must be a boolean")
    weekly = _weekly_requests(seed, store)
    adaptive = styles is None
    if styles is None:
        styles = (drawn_range if own_range else usual_range)(seed, store, habits=habits).styles
    if type(styles) is not int or styles < 1:
        raise ValueError("styles must be a positive integer or None")
    labels = (
        ("6", "7", "8", "9", "10", "11", "12")
        if store.segment == "footwear"
        else ("XS", "S", "M", "L", "XL")
    )
    if len(labels) != len(store.size_weights):
        raise ValueError("size count mismatch")
    mix = _buying_weights(seed, store)
    typical = _opening_depth(seed, store, weekly, styles if adaptive else 24, habits)
    result = []
    for i in range(styles):
        key = f"catalog-v1/{seed}/{store.store_id}/{i}"
        result.extend(_style_rows(key, store, start, i, labels, typical, mix, habits))
    if habits.cover_weeks is not None:
        result = _limit_opening(seed, store, weekly, result)
    opening = _informed_opening(seed, result, habits) if informed_opening else tuple(result)
    if not collections:
        return opening
    rule = collection_rule(seed, store.store_id)
    added = []
    number = styles
    for arriving in collections_in_run(seed, store.store_id, rule, styles, start, days):
        announced = arriving.day - timedelta(days=rule.notice_days)
        for _ in range(arriving.styles):
            key = f"collections-v1/{seed}/{store.store_id}/style/{number}"
            added.extend(
                _style_rows(
                    key,
                    store,
                    start,
                    number,
                    labels,
                    typical,
                    mix,
                    habits,
                    arrives=arriving.day,
                    announced=announced if announced > start else None,
                )
            )
            number += 1
    return opening + tuple(added)
