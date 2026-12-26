"""Hidden shopper preferences. Checkout and availability belong to the runtime."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from random import Random

from .business import Store
from .catalog import Variant


@dataclass(frozen=True)
class Preferences:
    conversion: float
    markdown_response: float
    substitution: float
    return_probability: float

    def __post_init__(self) -> None:
        if (
            not all(
                0 <= v <= 1
                for v in (self.conversion, self.substitution, self.return_probability)
            )
            or not 0 <= self.markdown_response <= 4
        ):
            raise ValueError("invalid shopper parameters")


def preferences(seed: int, store: Store) -> Preferences:
    rng = Random(f"preferences-v1/{seed}/{store.store_id}")
    return Preferences(
        rng.uniform(0.05, 0.65),
        rng.choice((0.0, rng.uniform(0.2, 4))),
        rng.choice((0.0, rng.uniform(0.1, 0.95))),
        rng.uniform(0, 0.4),
    )


@dataclass(frozen=True)
class Intent:
    first: str
    alternatives: tuple[str, ...]
    return_after_days: int | None


def shopper(
    seed: int,
    store: Store,
    day: date,
    visit_id: str,
    assortment: Sequence[Variant],
    policy: Preferences,
    *,
    discount_bps: int = 0,
) -> Intent | None:
    """One potential unit per visit. V1 discount applies to the whole supplied selection."""
    if not 0 <= discount_bps <= 10000:
        raise ValueError("discount outside 0..10000 basis points")
    if any(v.store_id != store.store_id for v in assortment):
        raise ValueError("mixed stores")
    key = f"shopper-v1/{seed}/{store.store_id}/{day}/{visit_id}"
    chance = policy.conversion * (1 + policy.markdown_response * discount_bps / 10000)
    if Random(key).random() >= min(chance, 1):
        return None
    size = Random(key + "/size").choices(
        range(len(store.size_weights)), weights=store.size_weights
    )[0]
    options = sorted(
        (v for v in assortment if v.launch <= day and v.size_index == size),
        key=lambda v: v.variant_id,
    )
    if not options:
        return None
    rng = Random(key + "/ranking")
    rng.shuffle(options)
    first = options.pop()
    others = ()
    if rng.random() < policy.substitution:
        options.sort(key=lambda v: v.style_id != first.style_id)
        others = tuple(
            v.variant_id for v in options[:3] if v.variant_id != first.variant_id
        )
    returns = Random(key + "/returns")
    delay = (
        returns.randint(1, 30) if returns.random() < policy.return_probability else None
    )
    return Intent(first.variant_id, others, delay)
