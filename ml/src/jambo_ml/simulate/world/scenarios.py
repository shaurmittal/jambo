"""Opt-in synthetic stress scenarios. Calendar dates are illustrative."""

from datetime import date
from random import Random

from .business import Store
from .environment import Conditions


def conditions(seed: int, store: Store, day: date) -> Conditions:
    """Regional weather shared in three-day blocks, local disruptions and holidays."""
    region = f"weather-v1/{seed}/{store.timezone}/{day.toordinal() // 3}"
    key = f"exposure-v1/{seed}/{store.store_id}"
    profile = Random(key)
    sensitivity = profile.choice((-0.35, 0.0, 0.5, 0.9))
    holiday = profile.choice((0.55, 1.0, 1.8, 3.5))
    dates = {(1, 1), (12, 25), (12, 26), (7, 4) if store.currency == "USD" else (7, 1)}
    if (day.month, day.day) not in dates:
        holiday = 1.0
    weather = 1 + sensitivity * Random(region).uniform(-1, 1)
    local = Random(f"{key}/{day}")
    closed = local.random() < 0.008
    shock = local.choice((0.1, 2.0, 6.0)) if local.random() < 0.025 else 1.0
    return Conditions(closed, holiday, weather, shock)
