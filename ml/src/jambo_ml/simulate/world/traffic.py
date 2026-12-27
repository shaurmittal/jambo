"""Optional per-store traffic mechanisms. The runtime still draws the arrival times."""

from dataclasses import dataclass, replace
from datetime import date
from math import cos, isfinite, tau
from random import Random
from typing import Literal

from .business import Store
from .environment import Conditions, Day, environment


@dataclass(frozen=True, slots=True)
class TrafficRules:
    annual: Literal["none", "additive", "multiplicative"]
    counts: Literal["poisson", "gamma_poisson", "zero_inflated"]
    weekly: bool
    hourly: bool
    amplitude: float
    peak: float
    shape: float
    quiet_chance: float

    def __post_init__(self) -> None:
        if (
            self.annual not in ("none", "additive", "multiplicative")
            or self.counts not in ("poisson", "gamma_poisson", "zero_inflated")
            or type(self.weekly) is not bool
            or type(self.hourly) is not bool
            or any(
                type(x) not in (float, int) or not isfinite(x)
                for x in (self.amplitude, self.peak, self.shape, self.quiet_chance)
            )
            or not 0 <= self.amplitude <= 1
            or not 0 <= self.peak < 1
            or self.shape <= 0
            or not 0 <= self.quiet_chance < 1
        ):
            raise ValueError("invalid traffic rules")


def traffic_rules(seed: int, store_id: str) -> TrafficRules:
    """Draw once per store. Each mechanism has its own random stream."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"traffic-rules-v1/{seed}/{store_id}/{name}")

    return TrafficRules(
        annual=draw("annual").choice(("none", "additive", "multiplicative")),
        counts=draw("counts").choice(("poisson", "gamma_poisson", "zero_inflated")),
        weekly=draw("weekly").random() < 0.8,
        hourly=draw("hourly").random() < 0.8,
        amplitude=draw("amplitude").uniform(0.1, 0.65),
        peak=draw("peak").random(),
        shape=draw("shape").choice((1.0, 4.0, 16.0)),
        quiet_chance=draw("quiet").uniform(0.02, 0.2),
    )


def _daily_multiplier(seed: int, store_id: str, day: date, rules: TrafficRules) -> float:
    """Condition a Poisson day on one mean-one draw shared across its hours."""
    if rules.counts == "poisson":
        return 1.0
    rng = Random(f"traffic-day-v1/{seed}/{store_id}/{day}/{rules.counts}")
    if rules.counts == "gamma_poisson":
        return rng.gammavariate(rules.shape, 1 / rules.shape)
    return 0.0 if rng.random() < rules.quiet_chance else 1 / (1 - rules.quiet_chance)


def traffic_day(
    seed: int,
    store: Store,
    day: date,
    rules: TrafficRules,
    conditions: Conditions | None = None,
    *,
    seasonal: bool = True,
    hourly: bool = True,
) -> Day:
    """Replace environment for a wide run. Do not multiply calendar effects twice."""
    if conditions is None:
        conditions = Conditions()
    profile = store if rules.weekly else replace(store, weekend_weight=1.0)
    base = environment(
        seed, profile, day, conditions, seasonal=False, hourly=hourly and rules.hourly
    )
    if conditions.closed or not any(base.expected_visits):
        return base
    annual = 1.0
    if seasonal and rules.annual != "none":
        wave = rules.amplitude * cos(tau * (day.toordinal() / 365.2425 - rules.peak))
        if rules.annual == "additive":
            # Add the same number of visits on a weekday and weekend before weather.
            # Normalize by the day's share of an ordinary week to reuse the hourly curve.
            weight = profile.weekend_weight if day.weekday() >= 5 else 1.0
            wave *= (5 + 2 * profile.weekend_weight) / (7 * weight)
        annual = max(0.0, 1 + wave)
    scale = annual * _daily_multiplier(seed, store.store_id, day, rules)
    return replace(base, expected_visits=tuple(v * scale for v in base.expected_visits))
