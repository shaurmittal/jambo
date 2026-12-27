"""V2 hidden style demand weights, never POS fields. Experimental scenarios only."""

from dataclasses import dataclass, replace
from datetime import date
from functools import lru_cache
from math import cos, exp, isfinite, tau
from random import Random
from typing import Literal

from .catalog import Variant
from .product import Mix

Shape = Literal["basic", "fad", "slow_start", "seasonal"]


@dataclass(frozen=True, slots=True)
class Lifecycle:
    shape: Shape
    appeal: float
    scale_days: int
    peak_day: int

    def __post_init__(self) -> None:
        if self.shape not in ("basic", "fad", "slow_start", "seasonal"):
            raise ValueError("unknown shape")
        if (
            not isfinite(self.appeal)
            or self.appeal <= 0
            or self.scale_days < 1
            or not 1 <= self.peak_day <= 366
        ):
            raise ValueError("invalid lifecycle")

    def weight(self, launch: date, day: date) -> float:
        age = (day - launch).days
        if age < 0:
            return 0.0
        if self.shape == "fad":
            return self.appeal * (0.04 + 3 * 2 ** (-age / self.scale_days))
        if self.shape == "slow_start":
            return self.appeal * (0.08 + 0.92 * (1 - exp(-age / self.scale_days)))
        if self.shape == "seasonal":
            return self.appeal * (
                1 + 0.88 * cos(tau * (day.timetuple().tm_yday - self.peak_day) / 365.2425)
            )
        return self.appeal


@lru_cache(maxsize=8192)
def lifecycle(seed: int, store_id: str, style_id: str, color: str) -> Lifecycle:
    """Same style and colour share a profile across sizes, independent of opening stock."""
    rng = Random(f"life-v2/{seed}/{store_id}/{style_id}/{color}")
    return Lifecycle(
        rng.choice(("basic", "fad", "slow_start", "seasonal")),
        min(15, max(0.05, rng.lognormvariate(0, 1.1))),
        rng.randint(7, 90),
        rng.randint(1, 365),
    )


@dataclass(frozen=True, slots=True)
class Market:
    """Latent economic state affecting relative price preferences across a region."""

    price_pressure: float
    trend_group: int
    trend_factor: float

    def __post_init__(self) -> None:
        if (
            not -1 <= self.price_pressure <= 1
            or not 0 <= self.trend_group < 8
            or not 0 < self.trend_factor <= 20
        ):
            raise ValueError("invalid market")


@lru_cache(maxsize=4096, typed=True)
def market(
    seed: int, region: str, day: date, *, trends: bool = True, legacy_spikes: bool = False
) -> Market:
    """Disable only fortnightly shifts in style mix, preserving regional price pressure."""
    if type(trends) is not bool or type(legacy_spikes) is not bool:
        raise ValueError("trend switches must be boolean")
    economy = Random(f"economy-v2/{seed}/{region}/{day.toordinal() // 91}")
    trend = Random(f"trend-v2/{seed}/{region}/{day.toordinal() // 14}")
    return Market(
        economy.choice((0.0, 0.0, -0.5, 0.6, 1.0)),
        trend.randrange(8),
        trend.choice((1.0, 1.0, 1.0, 0.2, 5.0, 12.0 if legacy_spikes else 5.0)) if trends else 1.0,
    )


@lru_cache(maxsize=8192)
def _trend_group(seed: int, store_id: str, style_id: str) -> int:
    """Style numbers are local. Only the regional shock is shared across stores."""
    return Random(f"group-local-v2/{seed}/{store_id}/{style_id}").randrange(8)


def trend_factor(seed: int, v: Variant, state: Market) -> float:
    """Return the variant's multiplier given the market for its store's local day."""
    group = _trend_group(seed, v.store_id, v.style_id)
    return state.trend_factor if group == state.trend_group else 1.0


@lru_cache(maxsize=8192)
def product_lifecycle(
    seed: int, store_id: str, style_id: str, color: str, mix: Mix | None
) -> Lifecycle:
    """Change shape only. Sizes within a colour keep a common profile."""
    initial = lifecycle(seed, store_id, style_id, color)
    if mix is None:
        return initial
    rng = Random(f"product-shape-v1/{seed}/{store_id}/{style_id}/{color}")
    shapes: tuple[Shape, ...] = ("basic", "fad", "slow_start", "seasonal")
    return replace(initial, shape=rng.choices(shapes, weights=mix)[0])


def weight(seed: int, v: Variant, day: date, state: Market, *, mix: Mix | None = None) -> float:
    base = product_lifecycle(seed, v.store_id, v.style_id, v.color, mix).weight(v.launch, day)
    factor = trend_factor(seed, v, state)
    return base * factor * (v.price_cents / 10000) ** (-state.price_pressure)
