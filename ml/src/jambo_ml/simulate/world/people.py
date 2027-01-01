"""The people of a shop: who works on which day, for how long, and who comes and goes.

Off by default. Without it staff are a wage bill and nobody is ever on the floor.

The wages buy hours, at what an hour costs this shop. The hours become shifts of some hours, more of
them on the days and at the hours that are usually busy, as far as this owner plans by that. The
owner works some of the day too, and every hour in which nobody else is there. A shop that pays no
wages is run by a family, who draw none and do not leave.

People are off sick, and some leave. Finding somebody else takes weeks, and until then their shifts
are only filled when a colleague takes them. When the owner pays for fewer hours there are fewer
shifts, and the others stay where they were.

The schedule is the shop's own record. Everything here depends on the day alone and not on the days
before it, so a short run is the beginning of a longer one.

Pay, absence, leaving and the weeks until somebody new begins lie in ranges found outside
(docs/realism-rebuild/evidence, R2, R4 and R7), of which hardly any is about shops like these. All
else is OUR ASSUMPTION. docs/world/PEOPLE.md says which is which.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from functools import cache
from math import ceil, exp, log
from random import Random
from typing import Final

# What an hour of work costs the shop in cents, with what it pays on top of the wage.
HOUR_COSTS: Final = (1500, 2800)
SHIFT_HOURS: Final = (4, 8)  # the usual shift of a shop. Nobody comes in for less than SHORTEST
SHORTEST: Final = 3
# The hours a week that one person usually has. It says how many people share the shifts.
HOURS_EACH: Final = (16, 38)
PLANS_WELL: Final = (0.0, 1.0)  # 0: as many people at every hour. 1: as busy as it usually is
OWNER_THERE: Final = (0.4, 0.95)  # of the open hours of a day that the owner works on the floor
OWNER_DAYS_OFF: Final = (0, 2)  # a week, as far as somebody else is there
SICK: Final = (0.015, 0.08)  # of shifts that somebody planned does not come to
COVERS: Final = (0.3, 0.95)  # of those that a colleague takes
LEAVES_A_YEAR: Final = (0.1, 0.8)  # how often a year a place becomes free, by ratio
HIRES_AFTER_DAYS: Final = (14, 56)  # until somebody new begins, by ratio
FAMILY: Final = (1, 4)  # the people beside the owner in a shop that pays no wages, at most
FAMILY_HOURS: Final = 40  # a week for each of them, at most
# Days on which the owner is not there at all. How often a year, and how many days each time.
AWAY: Final[Mapping[str, tuple[tuple[int, int], tuple[int, int]]]] = {
    "a trade show": ((0, 2), (2, 4)),
    "a holiday": ((0, 2), (3, 10)),
    "ill": ((0, 2), (1, 5)),
}
OWNER: Final = "owner"
STANDS_IN: Final = "stand-in"  # opens the door when nobody else is there
_WEEK: Final = 7
_YEAR: Final = 365


@dataclass(frozen=True, slots=True)
class Team:
    """How one shop is staffed, the same for the whole run."""

    hour_costs_cents: int
    paid_hours: float  # a week, that the usual wages buy. 0: the family runs the shop
    family_hours: float  # a week, without a wage. 0 in a shop that pays wages
    places: int  # how many people beside the owner the shop has when nobody is missing
    shift_hours: int
    plans_well: float
    owner_there: float
    owner_days_off: int
    sick: float
    covers: float
    leaves_a_year: float  # 0: nobody ever leaves
    hires_after_days: int

    def __post_init__(self) -> None:
        shares = (self.plans_well, self.owner_there, self.sick, self.covers)
        if (
            type(self.hour_costs_cents) is not int
            or self.hour_costs_cents < 1
            or min(self.paid_hours, self.family_hours, self.leaves_a_year) < 0
            or (self.paid_hours > 0 and self.family_hours > 0)
            or type(self.places) is not int
            or self.places < 0
            or type(self.shift_hours) is not int
            or self.shift_hours < 1
            or any(not 0 <= share <= 1 for share in shares)
            or not 0 <= self.owner_days_off < _WEEK
            or type(self.hires_after_days) is not int
            or self.hires_after_days < 1
        ):
            raise ValueError(f"impossible team: {self!r}")

    @property
    def hours(self) -> float:
        """The hours a week that others than the owner work when nothing is cut."""
        return self.paid_hours + self.family_hours


@dataclass(frozen=True, slots=True)
class Person:
    """Somebody who has a place in the shop, from one day to another."""

    person_id: str
    place: int
    begins: date
    leaves: date | None  # the first day they are not there any more. None: they stay

    def works_on(self, day: date) -> bool:
        return self.begins <= day and (self.leaves is None or day < self.leaves)


@dataclass(frozen=True, slots=True, order=True)
class Shift:
    """Some hours of one day that one person was on the floor. Hours are those of the store."""

    starts: int
    ends: int  # not included
    person_id: str

    def __post_init__(self) -> None:
        if not 0 <= self.starts < self.ends <= 24:
            raise ValueError(f"impossible shift: {self!r}")


# How many people a shop can usually expect in each open hour, for each day of the week from Monday
# on. An owner knows it from the years before.
type UsualWeek = Sequence[Sequence[float]]


def _draw(seed: int, store_id: str, name: str) -> Random:
    return Random(f"people-v1/{seed}/{store_id}/{name}")


def _by_ratio(luck: Random, limits: tuple[float, float]) -> float:
    low, high = limits
    return exp(luck.uniform(log(low), log(high)))


def team(
    seed: int,
    store_id: str,
    *,
    wages_a_week_cents: float,
    would_pay_cents: float,
    open_hours: int,
    days_open: int,
) -> Team:
    """One shop's draw. Each part has a stream of its own.

    wages_a_week_cents: what the shop pays. would_pay_cents: what a shop that sells as much usually
    pays, which says how much there is to do for a family. open_hours: of one day. days_open: of a
    week.
    """
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    if min(wages_a_week_cents, would_pay_cents) < 0 or open_hours < 1 or not 1 <= days_open <= 7:
        raise ValueError(f"impossible shop to staff: {store_id}")

    def draw(name: str) -> Random:
        return _draw(seed, store_id, name)

    costs = draw("hour-costs").randint(*HOUR_COSTS)
    shift = min(open_hours, draw("shift").randint(*SHIFT_HOURS))
    paid = wages_a_week_cents / costs
    family = 0.0
    if not wages_a_week_cents:
        family = min(would_pay_cents / costs, draw("family").randint(*FAMILY) * FAMILY_HOURS)
    hours = paid + family
    # Enough people for the week, and for the fullest day if everybody works once on it.
    each = FAMILY_HOURS if family else draw("hours-each").randint(*HOURS_EACH)
    on_one_day = 2 * hours / days_open / shift
    places = ceil(max(hours / each, on_one_day)) if hours else 0
    return Team(
        hour_costs_cents=costs,
        paid_hours=paid,
        family_hours=family,
        places=places,
        shift_hours=shift,
        plans_well=draw("plans-well").uniform(*PLANS_WELL),
        owner_there=draw("owner-there").uniform(*OWNER_THERE),
        owner_days_off=draw("owner-days-off").randint(*OWNER_DAYS_OFF),
        sick=draw("sick").uniform(*SICK),
        covers=draw("covers").uniform(*COVERS),
        leaves_a_year=0.0 if family else _by_ratio(draw("leaves"), LEAVES_A_YEAR),
        hires_after_days=round(_by_ratio(draw("hires"), HIRES_AFTER_DAYS)),
    )


def people(rule: Team, seed: int, store_id: str, first_day: date, last_day: date) -> list[Person]:
    """Everybody who has a place on one of these days, the owner not among them.

    Whoever is there on the first day began some time before it. A longer run has the same people,
    and more of them.
    """
    found = []
    for place in range(rule.places):
        luck = _draw(seed, store_id, f"place-{place}")
        stays = _YEAR / rule.leaves_a_year if rule.leaves_a_year else None
        # By then they have been there for as long as they will still be, on average.
        been = luck.expovariate(1 / stays) if stays else luck.uniform(0.5, 10) * _YEAR
        begins, number = first_day - timedelta(days=round(been)), 0
        since = first_day
        while begins <= last_day:
            left = luck.expovariate(1 / stays) if stays else None
            leaves = None if left is None else max(since, begins) + timedelta(days=1 + round(left))
            found.append(Person(f"person-{place + 1:02d}-{number + 1}", place, begins, leaves))
            if leaves is None:
                break
            wait = max(1, round(rule.hires_after_days * luck.uniform(0.5, 1.5)))
            begins, number = leaves + timedelta(days=wait), number + 1
            since = begins
    return found


@cache
def _spells(seed: int, store_id: str, year: int) -> tuple[tuple[date, int, str], ...]:
    found = []
    for why, (times, length) in AWAY.items():
        # An owner who never goes to a show does not go next year either.
        usual = _draw(seed, store_id, f"away/{why}").randint(*times)
        luck = _draw(seed, store_id, f"away/{why}/{year}")
        for _ in range(usual):
            begins = date(year, 1, 1) + timedelta(days=luck.randrange(_YEAR))
            found.append((begins, luck.randint(*length), why))
    return tuple(found)


def owner_away(seed: int, store_id: str, day: date) -> str | None:
    """Why the owner is not there on this day, or None when they are."""
    for year in (day.year, day.year - 1):
        for begins, days, why in _spells(seed, store_id, year):
            if 0 <= (day - begins).days < days:
                return why
    return None


def _busy_at(rule: Team, usual: UsualWeek) -> tuple[list[float], list[list[float]]]:
    """The share of the week's hours for each day, and what each hour of it counts, by this owner.

    A day on which nobody ever comes is one on which the shop is closed, and gets nothing.
    """
    whole = sum(sum(day) for day in usual)
    is_open = [sum(day) > 0 for day in usual]
    if not whole:
        raise ValueError("a shop to which nobody ever comes needs no staff")
    well, flat = rule.plans_well, 1 - rule.plans_well
    of_the_week = [
        (flat / sum(is_open) + well * sum(day) / whole) if there else 0.0
        for day, there in zip(usual, is_open, strict=True)
    ]
    of_the_day = [
        [flat / len(day) + well * hour / sum(day) for hour in day] if there else [0.0] * len(day)
        for day, there in zip(usual, is_open, strict=True)
    ]
    return of_the_week, of_the_day


def _best_start(needs: Sequence[float], there: Sequence[int], length: int) -> int:
    """Where a shift of this length does most, by how much each hour needs and who is there."""

    def gain(start: int) -> float:
        # The second person at an hour counts half as much as the first, and so on.
        return sum(needs[h] / (1 + there[h]) for h in range(start, start + length))

    return max(range(len(needs) - length + 1), key=lambda start: (gain(start), -start))


def planned(
    rule: Team,
    seed: int,
    store_id: str,
    day: date,
    usual: UsualWeek,
    *,
    hours_bps: int = 10_000,
) -> tuple[tuple[int, int], ...]:
    """The shifts the owner plans for others than themselves today, in hours since the opening.

    hours_bps: how much of the usual hours the owner pays for now. Less only ever takes shifts away
    and moves none of the whole ones: those that are planned first are the ones needed most.
    """
    if not 0 <= hours_bps <= 10_000:
        raise ValueError(f"impossible hours: {hours_bps!r}")
    of_the_week, of_the_day = _busy_at(rule, usual)
    needs = of_the_day[day.weekday()]
    # The family is not paid, so there is nothing to save by sending it home.
    hours = rule.family_hours + rule.paid_hours * hours_bps / 10_000
    left = hours * of_the_week[day.weekday()]
    if left <= 0:
        return ()
    length = min(rule.shift_hours, len(needs))
    whole, rest = divmod(left, length)
    # A part of a shift is a shorter one, or none on some days and a shorter one on the others.
    shorter = min(length, max(SHORTEST, ceil(rest)))
    luck = _draw(seed, store_id, f"rest/{day}")
    lengths = [length] * int(whole) + ([shorter] if luck.random() < rest / shorter else [])
    there, found = [0] * len(needs), []
    for one in lengths:
        start = _best_start(needs, there, one)
        found.append((start, start + one))
        for hour in range(start, start + one):
            there[hour] += 1
    return tuple(found)


def _owners_hours(
    rule: Team, seed: int, store_id: str, day: date, needs: Sequence[float], there: Sequence[int]
) -> list[int]:
    """The hours, since the opening, that the owner is on the floor on a day they are there."""
    hours = len(needs)
    off = _draw(seed, store_id, "days-off").sample(range(_WEEK), rule.owner_days_off)
    stays = 0 if day.weekday() in off else round(rule.owner_there * hours)
    own = set()
    if stays:
        start = _best_start(needs, there, stays)
        own = set(range(start, start + stays))
    return sorted(own | {hour for hour in range(hours) if not there[hour]})


def works_today(
    rule: Team,
    seed: int,
    store_id: str,
    day: date,
    usual: UsualWeek,
    everybody: Sequence[Person],
    *,
    open_hour: int,
    hours_bps: int = 10_000,
    extra: Sequence[tuple[int, int]] = (),
) -> tuple[Shift, ...]:
    """Who was on the floor today, and when. At every open hour somebody is.

    extra: more shifts than the owner planned, in hours since the opening, to ask what one more
    person would have done. Somebody nobody else needs takes them, so all other shifts stay.
    """
    shifts = planned(rule, seed, store_id, day, usual, hours_bps=hours_bps)
    luck = _draw(seed, store_id, f"who/{day}")
    # Everybody has a throw, also who has left, so nobody's goes by who else is there.
    order = sorted((luck.random(), one.place) for one in _one_a_place(everybody))
    there = {one.place: one for one in everybody if one.works_on(day)}
    turn = [there.get(place) for _, place in order]
    found, others = [], turn[len(shifts) :]
    waiting = iter([one for one in others if one is not None])
    for number, (start, end) in enumerate(shifts):
        one = turn[number] if number < len(turn) else None
        dice = _draw(seed, store_id, f"comes/{day}/{number}")
        if one is None or dice.random() < rule.sick:
            one = next(waiting, None) if dice.random() < rule.covers else None
        if one is not None:
            found.append(Shift(open_hour + start, open_hour + end, one.person_id))
    needs = _busy_at(rule, usual)[1][day.weekday()]
    hours = len(needs)
    count = [sum(s.starts <= open_hour + h < s.ends for s in found) for h in range(hours)]
    if owner_away(seed, store_id, day) is None:
        whose, own = OWNER, _owners_hours(rule, seed, store_id, day, needs, count)
    else:
        whose, own = STANDS_IN, [hour for hour in range(hours) if not count[hour]]
    found += [Shift(open_hour + a, open_hour + b, whose) for a, b in _in_a_row(own)]
    found += [
        Shift(open_hour + a, open_hour + b, f"extra-{number}")
        for number, (a, b) in enumerate(extra, start=1)
    ]
    return tuple(sorted(found))


def _one_a_place(everybody: Sequence[Person]) -> list[Person]:
    return sorted({one.place: one for one in everybody}.values(), key=lambda one: one.place)


def _in_a_row(hours: Sequence[int]) -> list[tuple[int, int]]:
    """These hours as stretches without a gap, each with its first hour and the one after it."""
    found: list[tuple[int, int]] = []
    for hour in hours:
        if found and found[-1][1] == hour:
            found[-1] = found[-1][0], hour + 1
        else:
            found.append((hour, hour + 1))
    return found


def on_the_floor(shifts: Sequence[Shift], hour: int) -> int:
    """How many people are there in this hour of the store's clock."""
    return sum(shift.starts <= hour < shift.ends for shift in shifts)
