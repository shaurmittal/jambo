"""Local daily traffic expectations. No sampling of realized footfall here."""

import math
from dataclasses import dataclass
from datetime import date
from random import Random

from .business import Store


@dataclass(frozen=True)
class Conditions:
    closed: bool = False
    holiday_factor: float = 1.0
    weather_factor: float = 1.0
    shock_factor: float = 1.0
    calendar_factor: float = 1.0  # the store's own seasons, week and momentum


@dataclass(frozen=True)
class Day:
    day: date
    first_hour: int
    expected_visits: tuple[float, ...]


def environment(
    seed: int,
    store: Store,
    day: date,
    conditions: Conditions = Conditions(),
    *,
    seasonal: bool = True,
    hourly: bool = True,
) -> Day:
    """Expected visits in each open local hour. Effects may be disabled independently."""
    factors = (
        conditions.holiday_factor,
        conditions.weather_factor,
        conditions.shock_factor,
        conditions.calendar_factor,
    )
    if any(not math.isfinite(x) or x < 0 for x in factors):
        raise ValueError("traffic factors must be finite and nonnegative")
    hours = store.close_hour - store.open_hour
    if conditions.closed:
        return Day(day, store.open_hour, (0.0,) * hours)
    key = f"environment-v1/{seed}/{store.store_id}"
    rate = store.weekly_visits / (5 + 2 * store.weekend_weight)
    if day.weekday() >= 5:
        rate *= store.weekend_weight
    if seasonal:
        rng = Random(key)
        amplitude = rng.choice((0.0, rng.uniform(0.1, 0.65)))
        phase = rng.random()
        rate *= 1 + amplitude * math.cos(math.tau * (day.toordinal() / 365.2425 + phase))
    rate *= math.prod(factors)
    profile = Random(f"{key}/{day.weekday()}")
    peak = profile.uniform(0.1, 0.9)
    width = profile.uniform(0.08, 0.32)
    weights = [1.0] * hours
    if hourly and profile.random() < 0.85:
        weights = [
            0.12 + math.exp(-0.5 * (((h + 0.5) / hours - peak) / width) ** 2) for h in range(hours)
        ]
    total = sum(weights)
    return Day(day, store.open_hour, tuple(rate * x / total for x in weights))
