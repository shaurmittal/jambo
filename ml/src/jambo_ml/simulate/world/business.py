"""Synthetic store profiles v1. All ranges are experimental assumptions."""

from dataclasses import dataclass
from random import Random


@dataclass(frozen=True)
class Store:
    store_id: str
    segment: str
    currency: str
    timezone: str
    open_hour: int
    close_hour: int
    weekly_visits: int
    weekend_weight: float
    size_weights: tuple[float, ...]


def business(seed: int, index: int) -> Store:
    """Generate one store independently of batch order. Hours are local, end exclusive."""
    if index < 0:
        raise ValueError("index must be nonnegative")
    key = f"business-v1/{seed}/{index}"
    rng = Random(key)
    segment = rng.choice(("footwear", "apparel"))
    currency, timezone = rng.choice(
        (
            ("USD", "America/Los_Angeles"),
            ("USD", "America/New_York"),
            ("CAD", "America/Toronto"),
            ("CAD", "America/Vancouver"),
        )
    )
    # Equal sampling across traffic bands stresses both sparse and busy stores.
    low, high = rng.choice(((30, 149), (150, 599), (600, 2400)))
    visits = rng.randint(low, high)
    weekend = rng.choice((1.0, rng.uniform(0.4, 0.95), rng.uniform(1.1, 3.0)))
    count = 7 if segment == "footwear" else 5
    sizes = Random(f"{key}/sizes")
    center = sizes.uniform(1, count - 2)
    width = sizes.uniform(0.65, 2.2)
    shape = sizes.choice(("flat", "peaked", "split"))
    weights = []
    for i in range(count):
        distance = abs(i - center)
        if shape == "split":
            distance = min(distance, abs(i - (count - 1 - center)))
        weight = 1.0 if shape == "flat" else 2 ** (-((distance / width) ** 2))
        weights.append(weight)
    total = sum(weights)
    return Store(
        store_id=f"store-{index}",
        segment=segment,
        currency=currency,
        timezone=timezone,
        open_hour=rng.randint(8, 11),
        close_hour=rng.randint(17, 21),
        weekly_visits=visits,
        weekend_weight=weekend,
        size_weights=tuple(w / total for w in weights),
    )
