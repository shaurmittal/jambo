"""New styles through the year: how often a store renews its range, and how much of it.

Every number here is an assumption, chosen wide on purpose. None comes from a real store.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from random import Random
from types import MappingProxyType
from typing import Final

# How many collections a year a store brings in, with the weight of each. 0 is a store that never
# renews its range. Assumptions, all of them: a fifth of the stores never do.
A_YEAR = (0, 1, 2, 4, 6)
A_YEAR_WEIGHTS = (20, 20, 25, 20, 15)
# The share of the opening range's styles that is added again in a year.
RENEWED_SHARE = (0.10, 0.80)
# How many days before a collection's first day the store hears of it.
NOTICE_DAYS = (30, 120)
# The opening range has launches of its own in a run's first 60 days (catalog.py). Collections
# start after them. With a steady start it has none, and collections come from the first day on.
LAUNCH_DAYS = 60

DAYS_OF_A_YEAR = 365

# When the trade delivers, by how many collections a store has a year: days of a year without
# February 29, and how many styles come on each beside the others. The large ones are for spring
# (late February) and for autumn (late August), with smaller ones between. A store with one a year
# has either. Every number is an assumption.
DELIVERIES: Final = MappingProxyType(
    {
        2: ((52, 1), (232, 1)),
        4: ((52, 2), (121, 1), (232, 2), (305, 1)),
        6: ((46, 2), (88, 1), (130, 1), (222, 2), (264, 1), (306, 1)),
    }
)
# A store lies up to so many days before or after them, with all its collections alike.
DELIVERY_SPREAD: Final = 10
# From this day of the year on, what comes is for the cold (goods.kind_of says the same).
FOR_THE_COLD_FROM: Final = 182


@dataclass(frozen=True, slots=True)
class CollectionRule:
    """A store's habit. Hidden truth: the store itself only hears of one collection at a time."""

    a_year: int
    renewed_share: float
    # The first collection of the store's calendar, as a day of a year without February 29. The
    # others follow at even steps.
    first_day_of_year: int
    notice_days: int

    def __post_init__(self) -> None:
        if (
            type(self.a_year) is not int
            or self.a_year not in A_YEAR
            or not 0 <= self.renewed_share <= 1
            or type(self.first_day_of_year) is not int
            or not 1 <= self.first_day_of_year <= DAYS_OF_A_YEAR
            or type(self.notice_days) is not int
            or self.notice_days < 1
        ):
            raise ValueError("invalid collection rule")


@dataclass(frozen=True, slots=True)
class Collection:
    """The new styles that go on sale on one day."""

    day: date
    styles: int


@dataclass(frozen=True, slots=True)
class LessNew:
    """Until this day a collection brings only this part of its styles (keeps_up.buys_again)."""

    until: date
    part: float

    def __post_init__(self) -> None:
        if not 0 <= self.part <= 1:
            raise ValueError(f"impossible part of a collection: {self!r}")

    def of(self, day: date, styles: int) -> int:
        return round(styles * self.part) if day < self.until else styles


def _draw(seed: int, store_id: str, field: str) -> Random:
    return Random(f"collections-v1/{seed}/{store_id}/{field}")


def collection_rule(seed: int, store_id: str) -> CollectionRule:
    """Draw one habit per store, from streams of its own, so no other draw moves."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    return CollectionRule(
        a_year=_draw(seed, store_id, "a-year").choices(A_YEAR, weights=A_YEAR_WEIGHTS)[0],
        renewed_share=_draw(seed, store_id, "renewed-share").uniform(*RENEWED_SHARE),
        first_day_of_year=_draw(seed, store_id, "first-day").randint(1, DAYS_OF_A_YEAR),
        notice_days=_draw(seed, store_id, "notice").randint(*NOTICE_DAYS),
    )


def _in_the_trade(
    seed: int, store_id: str, rule: CollectionRule, for_the_cold: float
) -> tuple[tuple[int, float], ...]:
    """Each collection of the store's year when the trade delivers: its day, and its share."""
    if not 0 <= for_the_cold <= 1:
        raise ValueError("the part for the cold is from 0 to 1")
    late = _draw(seed, store_id, "delivery").randint(-DELIVERY_SPREAD, DELIVERY_SPREAD)
    if rule.a_year == 1:
        spring, autumn = (day for day, _ in DELIVERIES[2])
        cold = _draw(seed, store_id, "spring-or-autumn").random() < for_the_cold
        return (((autumn if cold else spring) + late, 1.0),)
    found = DELIVERIES[rule.a_year]
    # Each half of the year has as much weight in the table as the other.
    whole = sum(weight for day, weight in found if day >= FOR_THE_COLD_FROM)
    return tuple(
        (day + late, weight / whole * (for_the_cold if cold else 1 - for_the_cold))
        for day, weight in found
        for cold in [day >= FOR_THE_COLD_FROM]
    )


def _whole_styles(total: int, shares: Sequence[float]) -> list[int]:
    """So many styles by these shares. Those left over go where most is cut off."""
    each = [int(total * share) for share in shares]
    cut = [total * share - whole for share, whole in zip(shares, each, strict=True)]
    for place in sorted(range(len(shares)), key=lambda n: (-cut[n], n))[: total - sum(each)]:
        each[place] += 1
    return each


def _calendar(
    rule: CollectionRule,
    first_day: date,
    days: int,
    steady_start: bool,
    in_the_trade: Sequence[int] | None = None,
) -> list[tuple[date, int]]:
    """Each collection of the run: its day, and which one of the store's year it is."""
    after = first_day + timedelta(days=0 if steady_start else LAUNCH_DAYS)
    # The store hears of this one on the run's last day.
    last = first_day + timedelta(days=days - 1 + rule.notice_days)
    found = []
    for number in range(rule.a_year):
        step = number * DAYS_OF_A_YEAR // rule.a_year
        of_the_year = rule.first_day_of_year + step
        if in_the_trade is not None:
            of_the_year = in_the_trade[number]
        # Read off a year without February 29, so that a leap year has the same dates.
        in_a_year = date(2001, 1, 1) + timedelta(days=(of_the_year - 1) % DAYS_OF_A_YEAR)
        for year in range(first_day.year, last.year + 1):
            day = in_a_year.replace(year=year)
            if after < day <= last:
                found.append((day, number))
    return sorted(found)


def arrival_days(
    rule: CollectionRule, first_day: date, days: int, *, steady_start: bool = False
) -> tuple[date, ...]:
    """The days of the collections that the store hears of by the last day of the run.

    They fall on the same dates every year, whatever day the run starts on. None is in the first
    60 days after the run's first day, but with a steady start (catalog.py). The last ones can be
    after its last day: the store knows then what is coming. So a run is the beginning of any
    longer one.
    """
    return tuple(day for day, _ in _calendar(rule, first_day, days, steady_start))


def collections_in_run(
    seed: int,
    store_id: str,
    rule: CollectionRule,
    opening_styles: int,
    first_day: date,
    days: int,
    *,
    steady_start: bool = False,
    when_the_trade_delivers: bool = False,
    for_the_cold: float = 0.5,
    less: LessNew | None = None,
) -> tuple[Collection, ...]:
    """The collections of arrival_days that bring at least one style, first to last.

    A whole year brings the renewed share of the opening range, spread as evenly as whole styles
    allow. Which collections of the year bring the styles left over is drawn once for the store,
    so it is the same every year and does not depend on how long the run is.

    With when_the_trade_delivers they come in late winter and late summer, with smaller ones
    between, and not on any day of the year. A year brings as many styles as without it. The part
    for_the_cold of them comes in the second half of the year.

    less is the time in which the store lets its range run down. What does not come then is gone,
    and nothing makes up for it later.
    """
    if rule.a_year == 0:
        return ()
    come = less.of if less is not None else lambda day, styles: styles
    if when_the_trade_delivers:
        trade = _in_the_trade(seed, store_id, rule, for_the_cold)
        styles = _whole_styles(round(opening_styles * rule.renewed_share), [w for _, w in trade])
        found = _calendar(rule, first_day, days, steady_start, [day for day, _ in trade])
        made = [Collection(day, come(day, styles[number])) for day, number in found]
        return tuple(collection for collection in made if collection.styles)
    each, left_over = divmod(round(opening_styles * rule.renewed_share), rule.a_year)
    one_more = set(_draw(seed, store_id, "left-over").sample(range(rule.a_year), left_over))
    made = [
        Collection(day, come(day, each + (number in one_more)))
        for day, number in _calendar(rule, first_day, days, steady_start)
    ]
    return tuple(collection for collection in made if collection.styles)
