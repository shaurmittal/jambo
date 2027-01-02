"""A store's own calendar: its seasons, the holidays that close it, its week and its good months.

Off by default. USUAL_CALENDAR is what every store had before this file: four holidays that close
nobody, weekdays that are all alike, no season of the trade and no month that is better than the
last. `conditions` gives the same answers for it as it always did.

The dates are public facts. How strongly a store feels them is OUR ASSUMPTION: none of the ranges
was measured in a store or taken from a dataset. Each holds what every store has today, which is
"not at all". docs/world/CALENDAR.md says why each range is what it is.

A calendar is hidden. It belongs in the private manifest and never among a model's features.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from datetime import date, timedelta
from functools import lru_cache
from math import cos, exp, isfinite, log, pi, sinh
from random import Random
from types import MappingProxyType
from typing import Final

from .business import Store
from .place_year import PlaceYear, left_for_the_months, month_factor
from .spells import spell

HOLIDAYS: Final = (
    "new_year",
    "easter",
    "spring_monday",  # Memorial Day in the USA, Victoria Day in Canada
    "national_day",
    "labour_day",
    "thanksgiving",
    "christmas",
)

# --- The public dates ---


def easter(year: int) -> date:
    """Easter Sunday, by the usual rule for the Gregorian calendar."""
    a, (b, c) = year % 19, divmod(year, 100)
    d, e = divmod(b, 4)
    g = (8 * b + 13) // 25
    h = (19 * a + b - d - g + 15) % 30
    i, k = divmod(c, 4)
    m = (32 + 2 * e + 2 * i - h - k) % 7
    n = (a + 11 * h + 22 * m) // 451
    month, day = divmod(h + m - 7 * n + 114, 31)
    return date(year, month, day + 1)


def _nth(year: int, month: int, weekday: int, n: int) -> date:
    """The n-th Monday (0) to Sunday (6) of a month."""
    first = date(year, month, 1)
    return first + timedelta(days=(weekday - first.weekday()) % 7 + 7 * (n - 1))


@lru_cache(maxsize=256)
def holidays(currency: str, year: int) -> Mapping[date, str]:
    """The days on which a store may close. The country follows from the currency."""
    in_usa = currency == "USD"
    # The last Monday of May, or the last one before 25 May.
    latest = date(year, 5, 31 if in_usa else 24)
    return MappingProxyType(
        {
            date(year, 1, 1): "new_year",
            easter(year): "easter",
            latest - timedelta(days=latest.weekday()): "spring_monday",
            date(year, 7, 4 if in_usa else 1): "national_day",
            _nth(year, 9, 0, 1): "labour_day",
            _nth(year, 11, 3, 4) if in_usa else _nth(year, 10, 0, 2): "thanksgiving",
            date(year, 12, 25): "christmas",
        }
    )


# --- One store's calendar ---


@dataclass(frozen=True, slots=True)
class StoreCalendar:
    """One store's year, week and momentum. The defaults are what every store has today."""

    # How many times the visits at the height of each season. 1: the store does not feel it.
    christmas: float = 1.0
    christmas_days: int = 35  # how long before 25 December the run-up begins
    black_friday: float = 1.0
    boxing_week: float = 1.0
    back_to_school: float = 1.0
    quiet_winter: float = 1.0  # below 1: January and February are quiet
    # The holidays on which it stays shut, by their names in HOLIDAYS.
    closed_on: tuple[str, ...] = ()
    # The day of the week on which it is always shut, Monday being 0. None: it has none.
    closed_weekday: int | None = None
    # Monday to Sunday, on top of the store's weekend_weight.
    week: tuple[float, ...] = (1.0,) * 7
    # How far it grows and fades over the years, and how far a few good or bad weeks go. Both on
    # a log scale: 0.1 is about 10% up or down at most.
    drift: float = 0.0
    swing: float = 0.0
    # An ordinary day against a year without seasons, and the whole year against the same.
    level: float = 1.0
    year_factor: float = 1.0
    # What the twelve months bring on top of the seasons above (place_year.py). None: nothing.
    months: tuple[float, ...] | None = None
    # The months that any shop of such a place has, which is what an owner starts from.
    usual_months: tuple[float, ...] | None = None

    def __post_init__(self) -> None:
        def right(value: object, least: float, most: float) -> bool:
            return type(value) in (int, float) and isfinite(value) and least <= value <= most

        seasons = (self.christmas, self.black_friday, self.boxing_week)
        seasons += (self.back_to_school, self.quiet_winter, self.level, self.year_factor)
        if (
            not all(right(value, 0.01, 100) for value in seasons)
            or type(self.christmas_days) is not int
            or not 10 <= self.christmas_days <= 90
            or not isinstance(self.closed_on, tuple)
            or not set(self.closed_on) <= set(HOLIDAYS)
            or len(set(self.closed_on)) != len(self.closed_on)
            or self.closed_weekday not in (None, 0, 1, 2, 3, 4, 5, 6)
            or not isinstance(self.week, tuple)
            or len(self.week) != 7
            or any(
                months is not None
                and (len(months) != 12 or not all(right(x, 0.01, 100) for x in months))
                for months in (self.months, self.usual_months)
            )
            or not all(right(value, 0, 100) for value in self.week)
            or not all(right(value, 0, 2) for value in (self.drift, self.swing))
        ):
            raise ValueError(f"impossible store calendar: {self!r}")

    def closes(self, currency: str, day: date) -> bool:
        """Whether the calendar keeps the store shut on this day."""
        if day.weekday() == self.closed_weekday:
            return True
        return bool(self.closed_on) and holidays(currency, day.year).get(day) in self.closed_on


USUAL_CALENDAR: Final = StoreCalendar()

# --- The seasons ---


def _smooth(x: float) -> float:
    """From 0 to 1 while x goes from 0 to 1, without a corner at either end."""
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def _christmas(day: date, run_up: int) -> float:
    """Rises to its height five days before Christmas, stays there and is gone on the day."""
    before = (date(day.year, 12, 25) - day).days
    return _smooth((run_up - before) / (run_up - 5)) if 1 <= before < run_up else 0.0


def _black_friday(day: date, currency: str) -> float:
    """The days around the Friday after the American Thanksgiving, in both countries."""
    friday = _nth(day.year, 11, 3, 4) + timedelta(days=1)
    away = (day - friday).days
    if abs(away) > 4 or (away == -1 and currency == "USD"):  # Thanksgiving itself
        return 0.0
    return exp(-0.5 * (away / 1.5) ** 2)


def _boxing_week(day: date) -> float:
    """At its height on 26 December and nearly gone ten days later."""
    since = (day - date(day.year - (day.month < 12), 12, 26)).days
    return exp(-since / 2.5) if 0 <= since <= 10 else 0.0


def _back_to_school(day: date) -> float:
    """From 25 July to 12 September, highest around 18 August."""
    since = (day - date(day.year, 7, 25)).days
    return (1 - cos(2 * pi * since / 49)) / 2 if 0 <= since <= 49 else 0.0


def _quiet_winter(day: date) -> float:
    """Comes in January, stays until the middle of February and has gone by 12 March."""
    since = (day - date(day.year, 1, 1)).days
    return min(_smooth((since - 1) / 13), 1 - _smooth((since - 45) / 25))


def season_factor(calendar: StoreCalendar, currency: str, day: date) -> float:
    """What the seasons do to this day's visits. 1 on a day that is in none of them."""
    factor = 1.0
    if calendar.christmas != 1:
        factor *= calendar.christmas ** _christmas(day, calendar.christmas_days)
    if calendar.black_friday != 1:
        factor *= calendar.black_friday ** _black_friday(day, currency)
    if calendar.boxing_week != 1:
        factor *= calendar.boxing_week ** _boxing_week(day)
    if calendar.back_to_school != 1:
        factor *= calendar.back_to_school ** _back_to_school(day)
    if calendar.quiet_winter != 1:
        factor *= calendar.quiet_winter ** _quiet_winter(day)
    if calendar.months is not None:
        factor *= month_factor(calendar.months, day)
    return factor


# After so many times every month is within one part in a hundred of what it should be.
_SET_RIGHT: Final = 8


def months_of(calendar: StoreCalendar, currency: str) -> tuple[float, ...]:
    """What the seasons make of each month, as a mean of its days."""
    found = []
    for month in range(1, 13):
        first = date(_A_YEAR, month, 1)
        days = ((first + timedelta(days=31)).replace(day=1) - first).days
        every = [season_factor(calendar, currency, first + timedelta(days=n)) for n in range(days)]
        found.append(sum(every) / days)
    return tuple(found)


def with_months(calendar: StoreCalendar, currency: str, months: tuple[float, ...]) -> StoreCalendar:
    """The same seasons, with what is missing of these months on top of them.

    A day between two months takes from both, so the first answer is a little off and is set right
    a few times.
    """
    found = replace(calendar, months=(1.0,) * 12)
    for _ in range(_SET_RIGHT):
        missing = left_for_the_months(months_of(found, currency), months)
        so_far = zip(found.months or (), missing, strict=True)
        found = replace(found, months=tuple(has * more for has, more in so_far))
    return found


# --- Good and bad months ---

# How many days a store keeps growing or fading at one rate, and how many days it takes to go from
# one good or bad moment to the next. Assumptions.
DRIFT_DAYS: Final = (250, 500)
SWING_DAYS: Final = (14, 42)


@lru_cache(maxsize=4096)
def _turn(kind: str, seed: int, store_id: str, day: int) -> float:
    """How good a turning point is, from -1 to 1."""
    return Random(f"{kind}-turn-v1/{seed}/{store_id}/{day}").uniform(-1, 1)


def _between_turns(
    kind: str, seed: int, store_id: str, limits: tuple[int, int], size: float, day: int
) -> float:
    """A factor that goes in a straight line, on a log scale, from one turning point to the next.

    Its average over all that could be drawn is exactly 1 on every day, so no store creeps up or
    down in the long run. That average of exp(x), with x drawn evenly from -a to a, is sinh(a)/a.
    """
    start, end = spell(kind, seed, store_id, limits, day)
    done = (day - start) / (end - start)
    line = (1 - done) * _turn(kind, seed, store_id, start) + done * _turn(kind, seed, store_id, end)
    average = 1.0
    for reach in (size * (1 - done), size * done):
        average *= sinh(reach) / reach if reach else 1.0
    return exp(size * line) / average


def momentum(seed: int, store_id: str, day: date, calendar: StoreCalendar) -> float:
    """How well the store does these weeks, against its long-run average."""
    factor, number = 1.0, day.toordinal()
    if calendar.drift:
        factor *= _between_turns("drift", seed, store_id, DRIFT_DAYS, calendar.drift, number)
    if calendar.swing:
        factor *= _between_turns("swing", seed, store_id, SWING_DAYS, calendar.swing, number)
    return factor


def calendar_factor(seed: int, store: Store, day: date, calendar: StoreCalendar) -> float:
    """What the whole calendar does to an open day's visits. Closed days are not in it."""
    return (
        calendar.level
        * calendar.week[day.weekday()]
        * season_factor(calendar, store.currency, day)
        * momentum(seed, store.store_id, day, calendar)
    )


# --- What is drawn ---

# The lowest and highest value. All are assumptions, wide on purpose.
RANGES: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {"christmas_days": (24, 47), "drift": (0.0, 0.7), "swing": (0.0, 0.8)}
)
# The share of stores that do not feel a season at all, drawn for each season by itself.
_NO_SEASON: Final = 0.2
# The share whose Monday to Friday are all alike, that never grow or fade, or have no good weeks.
_AS_TODAY: Final = 0.15
# How much more a Friday can bring than a Monday, and how far any weekday is off that line. Both on
# a log scale.
_TILT: Final = (-0.2, 0.6)
_UNEVEN: Final = (0.0, 0.25)
# The same for a Saturday against a Sunday.
_SATURDAY: Final = (-0.3, 0.9)
# Stores that never close, and the chance of each holiday in the others. All of those close on
# Christmas Day.
_NEVER_CLOSES: Final = 0.04
_CLOSES: Final[Mapping[str, float]] = MappingProxyType(
    {
        "new_year": 0.75,
        "easter": 0.5,
        "spring_monday": 0.25,
        "national_day": 0.35,
        "labour_day": 0.3,
        "thanksgiving": 0.5,
        "christmas": 1.0,
    }
)
_CLOSES_AMERICAN_THANKSGIVING: Final = 0.85
# Shut every Sunday, and shut every Monday.
_SUNDAY_OFF, _MONDAY_OFF = 0.12, 0.08
# Any year without 29 February will do to add up what the seasons do to a year.
_A_YEAR: Final = 2026


def season_ranges(store: Store) -> dict[str, tuple[float, float]]:
    """How strongly a store of this country and trade can feel each season."""
    in_usa, shoes = store.currency == "USD", store.segment == "footwear"
    return {
        "christmas": (1.0, 4.5),
        "black_friday": (1.0, 5.0 if in_usa else 3.0),
        "boxing_week": (1.0, 2.5 if in_usa else 5.0),
        "back_to_school": (1.0, 2.5 if shoes else 1.8),
        "quiet_winter": (0.5, 1.0),
    }


def _drawn_week(rng: Random, weekend_weight: float, shut: int | None) -> tuple[float, ...]:
    """Seven factors on top of weekend_weight that leave the week's visits what they are.

    Monday to Friday average 1 and so do Saturday and Sunday, so a weekend stays as busy next to
    the other days as it was. What a day off costs goes to the other six.
    """
    weekdays, weekend = [1.0] * 5, [1.0, 1.0]
    alike, tilt, uneven = rng.random() < _AS_TODAY, rng.uniform(*_TILT), rng.uniform(*_UNEVEN)
    bumps = [rng.uniform(-1, 1) for _ in range(5)]
    saturday = rng.uniform(*_SATURDAY)
    if not alike:
        weekdays = [exp(tilt * n / 4 + uneven * bump) for n, bump in enumerate(bumps)]
        # A weekend like any other day has no better Saturday either.
        if weekend_weight != 1:
            weekend = [exp(saturday), 1.0]
    week = [x * 5 / sum(weekdays) for x in weekdays] + [x * 2 / sum(weekend) for x in weekend]
    if shut is not None:
        base = [1.0] * 5 + [weekend_weight] * 2
        week[shut] = 0.0
        more = sum(base) / sum(b * x for b, x in zip(base, week, strict=True))
        week = [x * more for x in week]
    return tuple(week)


def store_calendar(seed: int, store: Store, year: PlaceYear | None = None) -> StoreCalendar:
    """One store's calendar, the same for the whole run.

    The store has to be the one whose traffic is worked out. Where the traffic rules take the
    weekend away, give it with a weekend_weight of 1. Each part has a random stream of its own.

    With the year of its place the months are those. It has as many visits a year as without.
    """

    def draw(name: str) -> Random:
        return Random(f"store-calendar-v1/{seed}/{store.store_id}/{name}")

    seasons = {}
    for name, (low, high) in season_ranges(store).items():
        rng = draw(name)
        feels = rng.random() >= _NO_SEASON
        strength = min(high, max(low, exp(rng.uniform(log(low), log(high)))))
        seasons[name] = strength if feels else 1.0

    closed_on: tuple[str, ...] = ()
    if draw("closes").random() >= _NEVER_CLOSES:
        chances = dict(_CLOSES)
        if store.currency == "USD":
            chances["thanksgiving"] = _CLOSES_AMERICAN_THANKSGIVING
        closed_on = tuple(
            name for name in HOLIDAYS if draw(f"closed_on/{name}").random() < chances[name]
        )
    day_off = draw("closed_weekday").random()
    shut = 6 if day_off < _SUNDAY_OFF else 0 if day_off < _SUNDAY_OFF + _MONDAY_OFF else None

    def size(name: str, power: int) -> float:
        """Many small ones and a few large, the more so the higher the power."""
        rng = draw(name)
        has = rng.random() >= _AS_TODAY
        return RANGES[name][1] * rng.random() ** power if has else 0.0

    days = RANGES["christmas_days"]
    calendar = StoreCalendar(
        **seasons,
        christmas_days=draw("christmas_days").randint(int(days[0]), int(days[1])),
        closed_on=closed_on,
        closed_weekday=shut,
        week=_drawn_week(draw("week"), store.weekend_weight, shut),
        drift=size("drift", 2),
        swing=size("swing", 1),
    )
    # The seasons move visits about, and a drawn part of what they bring comes on top.
    days_of_it = [date(_A_YEAR, 1, 1) + timedelta(days=n) for n in range(365)]
    shut_for = holidays(store.currency, _A_YEAR)

    def mean_of(seasons: StoreCalendar) -> float:
        return sum(
            season_factor(seasons, store.currency, day)
            for day in days_of_it
            if shut_for.get(day) not in closed_on
        ) / len(days_of_it)

    mean = mean_of(calendar)
    year_factor = mean ** draw("on_top").random()
    if year is not None:
        calendar = with_months(calendar, store.currency, year.months)
        calendar = replace(calendar, usual_months=year.usual)
        mean = mean_of(calendar)
    return replace(calendar, level=year_factor / mean, year_factor=year_factor)
