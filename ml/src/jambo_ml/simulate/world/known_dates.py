"""Dates that everybody in town knows ahead: the tax holiday, Easter, refund weeks, a street fair.

Off by default. Without it a year has the seasons and holidays of calendar.py, Easter moves nothing,
and nothing outside the shop has a name.

FOUND OUTSIDE (docs/world/THE-STREET.md has the pages): 18 American states have a tax holiday for
clothes and shoes in 2026, most on three days of early August, and households buy 45% more shoes on
such days. Part of that is taken from the weeks around them. When Easter fell in March a family shoe
chain sold 13% more in March and 10% less in April. When refunds came late, so did February's
sales. What a street fair does to a shop goes both ways. How much of each reaches one shop, and all
about street fairs, is OUR ASSUMPTION.

A shop's own dates are the same every year. They are public, so an owner or a model may know them
ahead. What they do to this shop is hidden.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from functools import lru_cache
from math import exp, isfinite, log
from random import Random
from typing import Final

from .calendar import easter

TAX_HOLIDAY: Final = "tax holiday"
HAS_TAX_HOLIDAY: Final = 0.35  # of American shops: 18 states of 50
WEEK_LONG: Final = 0.15  # of those. The others have three days
TAX_LIFT: Final = (0.1, 0.9)  # more people on those days
TAKEN_FROM_AROUND: Final = (0.0, 0.8)  # of them, who would have come in the weeks beside it
AROUND_DAYS: Final = 14  # before, and as many after
EASTER_LIFT: Final = (0.0, 0.2)  # in the days before Easter
EASTER_DAYS: Final = 16
REFUND_LIFT: Final = (0.0, 0.12)  # American shops only
NO_REFUNDS: Final = 0.4  # of them are where hardly anybody waits for a refund
REFUND_FROM: Final = (2, 16)  # the middle of February, when the first large ones are paid
REFUND_DAYS: Final = 35
LATE_YEAR: Final = 0.15  # of years refunds come later, the same for all shops
LATE_BY: Final = 14
FAIRS: Final = (4, 3, 2, 1)  # how likely 0, 1, 2 and 3 a year are
FAIR_WEEKS: Final = (17, 50)  # of the year. A street has none in the depth of winter
FAIR_DOES: Final = (0.55, 2.0)  # times as many people as usual, by ratio
FAIR_NAMES: Final = (
    "street fair",
    "road race",
    "music weekend",
    "market day",
    "parade",
    "home game",
)


@dataclass(frozen=True, slots=True)
class Fair:
    """A day or a weekend that comes back every year."""

    name: str
    week: int  # of the year
    days: int  # 1: the Saturday. 2: the Sunday too
    does: float  # times as many people as usual


@dataclass(frozen=True, slots=True)
class KnownDates:
    """What the dates do to one shop, the same for the whole run."""

    tax_days: int  # 0: its state has no tax holiday
    tax_lift: float
    taken_from_around: float
    easter_lift: float
    refund_lift: float
    fairs: tuple[Fair, ...]

    def __post_init__(self) -> None:
        lifts = (self.tax_lift, self.easter_lift, self.refund_lift)
        if (
            any(not isfinite(x) or not 0 <= x <= 2 for x in lifts)
            or not 0 <= self.taken_from_around <= 1
            or not 0 <= self.tax_days <= 7
            or any(fair.does <= 0 or fair.days not in (1, 2) for fair in self.fairs)
        ):
            raise ValueError(f"impossible dates: {self!r}")


def known_dates(seed: int, store_id: str, currency: str) -> KnownDates:
    """One shop's draw. Canada has neither a tax holiday nor refund weeks here."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"known-dates-v1/{seed}/{store_id}/{name}")

    american = currency == "USD"
    tax, refunds, fairs = draw("tax"), draw("refunds"), draw("fairs")
    has, long = tax.random() < HAS_TAX_HOLIDAY, tax.random() < WEEK_LONG
    waits = refunds.random() >= NO_REFUNDS
    low, high = FAIR_DOES
    weeks = fairs.sample(range(*FAIR_WEEKS), fairs.choices(range(len(FAIRS)), FAIRS)[0])
    return KnownDates(
        tax_days=(7 if long else 3) if american and has else 0,
        tax_lift=draw("tax-lift").uniform(*TAX_LIFT),
        taken_from_around=draw("taken").uniform(*TAKEN_FROM_AROUND),
        easter_lift=draw("easter").uniform(*EASTER_LIFT),
        refund_lift=refunds.uniform(*REFUND_LIFT) if american and waits else 0.0,
        fairs=tuple(
            Fair(
                fairs.choice(FAIR_NAMES),
                week,
                fairs.randint(1, 2),
                exp(fairs.uniform(log(low), log(high))),
            )
            for week in sorted(weeks)
        ),
    )


def tax_holiday(rule: KnownDates, year: int) -> tuple[date, date] | None:
    """The first and the last day: from the first Friday of August, or the week after it."""
    if not rule.tax_days:
        return None
    first = date(year, 8, 1)
    friday = first + timedelta(days=(4 - first.weekday()) % 7)
    begins = friday if rule.tax_days < 7 else friday + timedelta(days=9)
    return begins, begins + timedelta(days=rule.tax_days - 1)


@lru_cache(maxsize=1024)
def _refunds_begin(seed: int, year: int) -> date:
    """The same for all shops: the tax office pays everybody late or nobody."""
    late = Random(f"refund-year-v1/{seed}/{year}").random() < LATE_YEAR
    return date(year, *REFUND_FROM) + timedelta(days=LATE_BY if late else 0)


def names_of(rule: KnownDates, day: date) -> tuple[str, ...]:
    """What is on in town on this day, as anybody could say months ahead."""
    found = [TAX_HOLIDAY] if (when := tax_holiday(rule, day.year)) and _in(when, day) else []
    week = day.isocalendar()
    found += [fair.name for fair in rule.fairs if _on(fair, week.week, week.weekday)]
    return tuple(found)


def _in(when: tuple[date, date], day: date) -> bool:
    return when[0] <= day <= when[1]


def _on(fair: Fair, week: int, weekday: int) -> bool:
    return fair.week == week and 6 <= weekday < 6 + fair.days


def share_that_comes_on(rule: KnownDates, seed: int, day: date) -> float:
    """How many of the usual visitors come on this day, for the dates alone."""
    share = 1.0
    if when := tax_holiday(rule, day.year):
        beside = min(abs((day - when[0]).days), abs((day - when[1]).days))
        if _in(when, day):
            share *= 1 + rule.tax_lift
        elif beside <= AROUND_DAYS:
            taken = rule.tax_lift * rule.tax_days * rule.taken_from_around
            share *= 1 - taken / (2 * AROUND_DAYS)
    if 0 < (easter(day.year) - day).days <= EASTER_DAYS:
        share *= 1 + rule.easter_lift
    if 0 <= (day - _refunds_begin(seed, day.year)).days < REFUND_DAYS:
        share *= 1 + rule.refund_lift
    week = day.isocalendar()
    for fair in rule.fairs:
        if _on(fair, week.week, week.weekday):
            share *= fair.does
    return share
