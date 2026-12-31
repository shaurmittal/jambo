"""Opt-in synthetic stress scenarios. Calendar dates are illustrative."""

from datetime import date
from math import exp, log
from random import Random
from typing import Final

from .business import Store
from .calendar import USUAL_CALENDAR, StoreCalendar, calendar_factor, holidays
from .demand_habits import USUAL, DemandHabits
from .environment import Conditions
from .place import PlaceRule, fair_weather, trade

# OUR ASSUMPTION: what one strange day can do to a shop whose region is known.
PLACE_LEAST: Final = 0.2
PLACE_MOST: Final = 2.5


def conditions(
    seed: int,
    store: Store,
    day: date,
    *,
    habits: DemandHabits = USUAL,
    calendar: StoreCalendar = USUAL_CALENDAR,
    place: PlaceRule | None = None,
) -> Conditions:
    """Regional weather shared in three-day blocks, local disruptions and holidays.

    The store's habits say how often, how much and which way. The luck of a day stays the same.
    With a calendar of its own a store also has seasons, a week, good and bad months, and
    holidays on which it is closed. A holiday it stays open on has its one holiday factor.

    With a place the weather comes in spells and the shops of a region have good and bad months
    together (place.py). One strange day is then a street that is dug up or a fair next door, so it
    brings at most PLACE_MOST times as many people, and at least PLACE_LEAST. Without one a day
    could bring eight times as many for no reason at all.
    """
    region = f"weather-v1/{seed}/{store.timezone}/{day.toordinal() // 3}"
    key = f"exposure-v1/{seed}/{store.store_id}"
    profile = Random(key)
    sensitivity = profile.choice((-0.35, 0.0, 0.5, 0.9))
    holiday = profile.choice((0.55, 1.0, 1.8, 3.5))
    own_calendar = calendar is not USUAL_CALENDAR and calendar != USUAL_CALENDAR
    if own_calendar:
        special = day in holidays(store.currency, day.year)
    else:
        dates = {(1, 1), (12, 25), (12, 26), (7, 4) if store.currency == "USD" else (7, 1)}
        special = (day.month, day.day) in dates
    if habits.holiday_factor is not None:
        holiday = habits.holiday_factor
    if habits.weather_reach is not None:
        sensitivity = habits.weather_reach
    if not special:
        holiday = 1.0
    if place is None:
        weather = 1 + sensitivity * Random(region).uniform(-1, 1)
    else:
        weather = 1 + sensitivity * fair_weather(seed, store.timezone, day)
        weather *= trade(seed, store.timezone, day) ** place.trade_reach
    local = Random(f"{key}/{day}")
    closed = local.random() < habits.closed_chance
    shock = 1.0
    if local.random() < habits.shock_chance:
        if habits.shock_least is None or habits.shock_most is None:
            shock = local.choice((0.1, 2.0, 6.0))
        else:
            shock = exp(local.uniform(log(habits.shock_least), log(habits.shock_most)))
    if place is not None:
        shock = min(PLACE_MOST, max(PLACE_LEAST, shock))
    if not own_calendar:
        return Conditions(closed, holiday, weather, shock)
    return Conditions(
        closed or calendar.closes(store.currency, day),
        holiday,
        weather,
        shock,
        calendar_factor(seed, store, day, calendar),
    )
