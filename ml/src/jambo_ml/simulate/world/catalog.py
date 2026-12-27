"""Synthetic assortment. All draws are stress-test assumptions."""

from collections import defaultdict
from dataclasses import dataclass, replace
from datetime import date, timedelta
from random import Random

from .business import Store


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


def _opening_depth(seed: int, store: Store, weekly: float, styles: int) -> float:
    """Expected units per style-colour at the chosen reference breadth."""
    weeks = Random(f"opening-cover-v2/{seed}/{store.store_id}").uniform(6, 10)
    # Style zero always launches, each remaining colour launches by opening with probability 2/3.
    # Two colours on average. Approximate the anchor's protection using mean size share.
    colors = 2 * (1 + (styles - 1) * 2 / 3)
    ranged = 1 - (0.15 + 0.4) / 3 * (1 - 1 / len(store.size_weights))
    return weekly * weeks / (colors * ranged * 0.88)


def _informed_opening(seed: int, rows: list[Variant]) -> tuple[Variant, ...]:
    """Reassign part of each size's stock using a noisy proxy for style appeal."""
    # A common synthetic cause for opening stock and shoppers, never a merchant input.
    from .lifecycle import lifecycle

    by_size: dict[int, list[int]] = defaultdict(list)
    for i, row in enumerate(rows):
        if row.opening_units:
            by_size[row.size_index].append(i)
    result = rows.copy()
    for indices in by_size.values():
        # Leave ceil(n/2) on every stocked line. No empty size becomes available.
        pool = sum(rows[i].opening_units // 2 for i in indices)
        if not pool:
            continue
        weights = {}
        for i in indices:
            row = rows[i]
            appeal = lifecycle(seed, row.store_id, row.style_id, row.color).appeal
            weights[i] = row.opening_units * round(appeal * 1_000_000)
        total = sum(weights.values())
        shares = {i: divmod(pool * w, total) for i, w in weights.items()}
        leftover = pool - sum(q for q, _ in shares.values())
        ranked = sorted(indices, key=lambda i: (-shares[i][1], rows[i].variant_id))
        for rank, i in enumerate(ranked):
            row = rows[i]
            kept = row.opening_units - row.opening_units // 2
            units = kept + shares[i][0] + (rank < leftover)
            result[i] = replace(row, opening_units=units)
    return tuple(result)


def catalog(
    seed: int,
    store: Store,
    start: date,
    styles: int | None = 24,
    *,
    informed_opening: bool | None = None,
) -> tuple[Variant, ...]:
    """None sizes the range to traffic. Informed opening redistributes units across styles."""
    if informed_opening is None:
        informed_opening = styles is None
    if type(informed_opening) is not bool:
        raise ValueError("informed_opening must be a boolean")
    weekly = _weekly_requests(seed, store)
    adaptive = styles is None
    if styles is None:
        styles = max(6, min(24, round(24 * weekly / 200)))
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
    typical = _opening_depth(seed, store, weekly, styles if adaptive else 24)
    result = []
    for i in range(styles):
        key = f"catalog-v1/{seed}/{store.store_id}/{i}"
        rng = Random(key)
        supplier = f"supplier-{rng.randrange(4)}"
        cost = rng.randint(500, 12000)
        price = round(cost * rng.uniform(1.35, 3.5))
        for color in ("black", "blue", "sand")[: rng.randint(1, 3)]:
            draw = Random(f"{key}/{color}")
            offset = 0 if i == 0 else draw.choice((0, draw.randint(-180, -1), draw.randint(1, 60)))
            launch = start + timedelta(days=offset)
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
                result.append(
                    Variant(
                        store.store_id,
                        f"style-{i}",
                        color,
                        j,
                        label,
                        supplier,
                        launch,
                        cost,
                        price,
                        units,
                    )
                )
    return _informed_opening(seed, result) if informed_opening else tuple(result)
