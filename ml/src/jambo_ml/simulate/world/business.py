"""Synthetic store profiles v1. All ranges are experimental assumptions."""

from dataclasses import dataclass, replace
from math import ceil, inf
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


def business(
    seed: int,
    index: int,
    *,
    traffic_floor: bool = True,
    flat_weekends_27: bool = False,
    floor_requests: tuple[float, float] = (30, 40),
) -> Store:
    """Generate one store independently of batch order. Hours are local, end exclusive.

    With traffic_floor a store expects at least a number of weekly requests that is drawn for
    it from floor_requests. With flat_weekends_27, the raw flat share is 8.75%.
    The 27% target includes the independent 20% weekly-off traffic rule.
    """
    from .shopper import preferences

    if type(flat_weekends_27) is not bool:
        raise ValueError("flat_weekends_27 must be a boolean")
    if type(traffic_floor) is not bool:
        raise ValueError("traffic_floor must be a boolean")
    if (
        type(floor_requests) is not tuple
        or len(floor_requests) != 2
        or any(type(n) not in (int, float) for n in floor_requests)
        or not 0 < floor_requests[0] <= floor_requests[1] < inf
    ):
        raise ValueError("floor_requests must be two numbers above 0, the lower one first")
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
    slower, faster = rng.uniform(0.4, 0.95), rng.uniform(1.1, 3.0)
    weekend = rng.choice((1.0, slower, faster))
    if flat_weekends_27 and weekend == 1.0:
        # Retain 21/80 of the original flat third. This leaves 7/80 flat,
        # so 1/5 + (4/5)*(7/80) = 27/100 with per-store traffic enabled.
        # The separate draw preserves hours, traffic, and all nonflat stores.
        adjust = Random(f"weekend-flat-v1/{seed}/{index}")
        if adjust.randrange(80) >= 21:
            weekend = adjust.choice((slower, faster))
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
    store = Store(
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
    if not traffic_floor:
        return store
    # Keep the same range and buyer. Draw the minimum independently so the
    # smallest stores do not all have the same neutral request rate.
    minimum = Random(f"traffic-floor-v2/{seed}/{store.store_id}").uniform(*floor_requests)
    required = ceil(minimum / preferences(seed, store).conversion)
    return replace(store, weekly_visits=required) if visits < required else store
