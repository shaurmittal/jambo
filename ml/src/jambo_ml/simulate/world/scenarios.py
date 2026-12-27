"""Opt-in synthetic stress scenarios. Calendar dates are illustrative."""

from datetime import date
from math import exp, log
from random import Random

from .business import Store
from .demand_habits import USUAL, DemandHabits
from .environment import Conditions


def conditions(seed: int, store: Store, day: date, *, habits: DemandHabits = USUAL) -> Conditions:
    """Regional weather shared in three-day blocks, local disruptions and holidays.

    The store's habits say how often, how much and which way. The luck of a day stays the same.
    """
    region = f"weather-v1/{seed}/{store.timezone}/{day.toordinal() // 3}"
    key = f"exposure-v1/{seed}/{store.store_id}"
    profile = Random(key)
    sensitivity = profile.choice((-0.35, 0.0, 0.5, 0.9))
    holiday = profile.choice((0.55, 1.0, 1.8, 3.5))
    dates = {(1, 1), (12, 25), (12, 26), (7, 4) if store.currency == "USD" else (7, 1)}
    if habits.holiday_factor is not None:
        holiday = habits.holiday_factor
    if habits.weather_reach is not None:
        sensitivity = habits.weather_reach
    if (day.month, day.day) not in dates:
        holiday = 1.0
    weather = 1 + sensitivity * Random(region).uniform(-1, 1)
    local = Random(f"{key}/{day}")
    closed = local.random() < habits.closed_chance
    shock = 1.0
    if local.random() < habits.shock_chance:
        if habits.shock_least is None or habits.shock_most is None:
            shock = local.choice((0.1, 2.0, 6.0))
        else:
            shock = exp(local.uniform(log(habits.shock_least), log(habits.shock_most)))
    return Conditions(closed, holiday, weather, shock)
