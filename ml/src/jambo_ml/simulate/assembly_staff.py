"""The people of one generated store, as the runtime asks for them (Staff in core/interfaces.py).

The rules are the world's: who works (world/people.py), who is helped (busy_floor.py), how well
(able_staff.py), when mistakes happen (stretched.py) and when a box is unpacked (boxes_wait.py).
This puts one day together from them, and remembers what still stands in the back.
"""

from collections import Counter, deque
from collections.abc import Callable, Collection, Mapping, Sequence
from dataclasses import asdict, dataclass, field, replace
from datetime import date, datetime, timedelta
from math import exp
from random import Random
from typing import Literal

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import (
    DayDemand,
    Delivery,
    FloorDay,
    NewFace,
    OnShift,
    Request,
    Service,
    Unserved,
)
from jambo_ml.simulate.world.able_staff import STANDS_IN as A_STRANGER
from jambo_ml.simulate.world.able_staff import AbleStaff, ability, is_told, is_won, learned, skill
from jambo_ml.simulate.world.boxes_wait import Box, BoxesWait, unpack
from jambo_ml.simulate.world.busy_floor import (
    AtWork,
    BusyFloor,
    Comes,
    Helped,
    Left,
    load_by_hour,
    serve,
)
from jambo_ml.simulate.world.people import (
    OWNER,
    STANDS_IN,
    Person,
    Shift,
    Team,
    UsualWeek,
    on_the_floor,
    works_today,
)
from jambo_ml.simulate.world.stretched import Stretched
from jambo_ml.simulate.world.thin_floor import ThinFloor, cover_hours, hours_of, won_with
from jambo_ml.simulate.world.worn_out import (
    REMEMBERS_DAYS,
    SteadyHours,
    TiredOwner,
    falls_ill,
    needed,
    somebody_new,
    wants_to_leave,
    without,
    worn,
)

# The days before the first one that an owner knows the shop from, and that a usual year is made of.
YEAR_BEFORE = 364
# A box that is unpacked as the shop closes is on the shelf just before that.
A_MOMENT = timedelta(seconds=1)
_HOUR = 60


@dataclass
class WorldStaff:
    """Who is there from day to day, and what waits for them. Each rule can be None: it is off."""

    seed: int
    store_id: str
    open_hour: int
    team: Team
    usual: UsualWeek  # how many come in each hour of a usual week, as the owner knows it
    everybody: tuple[Person, ...]
    floor: BusyFloor | None = None
    able: AbleStaff | None = None
    usual_skill: float = 1.0  # of this shop's team, which everybody's is held against
    # How sales go with the hours on the floor, and the hours that each day of a usual week has.
    thin: ThinFloor | None = None
    usual_hours: tuple[float, ...] = ()
    # With paid_cover: the hours a week that the owner can work, and those of a usual day for which
    # the shop has to find somebody.
    owner_can: float | None = None
    usual_cover: float = 0.0
    by_hour: Stretched | None = None  # mistakes that happen with a shopper
    by_day: Stretched | None = None  # and those that go by the whole day
    boxes: BoxesWait | None = None
    # More shifts than the owner plans, by the day, in hours since the opening. Only for asking what
    # one more person would have done.
    extra: Mapping[date, tuple[tuple[int, int], ...]] = field(default_factory=dict)
    steady: SteadyHours | None = None  # people leave when their hours are cut
    tires: TiredOwner | None = None
    _in_the_back: tuple[Box, ...] = field(init=False, default=())
    _seen: set[str] = field(init=False, default_factory=set)
    # With steady: everybody as it really went, who has had too few hours and since when, and what
    # it cost to show somebody round on which day.
    _people: tuple[Person, ...] = field(init=False)
    _fewer_since: dict[str, date] = field(init=False, default_factory=dict)
    _shown_round: list[tuple[date, int]] = field(init=False, default_factory=list)
    _left_over_hours: list[int] = field(init=False, default_factory=list)  # the free places
    # With tires: the owner's hours of the last weeks, by the day, and the days they were too ill.
    _own_hours: deque[int] = field(init=False)
    _too_ill: set[date] = field(init=False, default_factory=set)
    _worn: float = field(init=False, default=0.0)

    def __post_init__(self) -> None:
        self._people = tuple(self.everybody)
        # An owner begins as tired as their usual week makes them, or the first weeks were a rest.
        a_day = round(self._usual_own_hours() / 7) if self.tires is not None else 0
        self._own_hours = deque([a_day] * REMEMBERS_DAYS, maxlen=REMEMBERS_DAYS)

    @property
    def books_boxes(self) -> Literal["at the door", "when unpacked"] | None:
        if self.boxes is None:
            return None
        return "at the door" if self.boxes.booked_at_the_door else "when unpacked"

    def fresh(self) -> "WorldStaff":
        return replace(self)

    def _usual_own_hours(self) -> float:
        """The owner's hours on the floor of a week in which nobody is missing."""
        days = [max(len(hours) for hours in self.usual)] * sum(any(day) for day in self.usual)
        return self.team.owner_there * sum(days[: max(0, len(days) - self.team.owner_days_off)])

    def _look_around(self, today: date, hours_bps: int) -> None:
        """Who goes because their hours were cut, and whom the owner looks for instead."""
        there = [one for one in self._people if one.works_on(today)]
        places = self.team.places
        if not there or not self.team.paid_hours:
            return
        # Fewer people share the hours that are left, so each has more of them.
        each = min(1.0, hours_bps / 10_000 * places / len(there))
        for one in there:
            if each >= 1:
                self._fewer_since.pop(one.person_id, None)
                continue
            since = self._fewer_since.setdefault(one.person_id, today)
            if wants_to_leave(
                self.seed,
                self.store_id,
                one.person_id,
                today,
                lost=1 - each,
                for_days=(today - since).days,
            ):
                self._people, _ = without(self._people, one.person_id, today)
                self._fewer_since.pop(one.person_id)
                self._left_over_hours.append(one.place)
                break  # the others wait and see what they get now
        self._find_somebody(today, hours_bps)

    def _find_somebody(self, today: date, hours_bps: int) -> None:
        """Fill a place that somebody left over their hours, once the others no longer reach."""
        places = self.team.places
        soon = today + timedelta(days=self.team.hires_after_days)
        taken = {
            one.place
            for one in self._people
            if one.begins <= soon and (one.leaves is None or one.leaves > today)
        }
        for place in list(self._left_over_hours):
            if place in taken:
                self._left_over_hours.remove(place)
            elif len(taken) < needed(places, hours_bps):
                self._left_over_hours.remove(place)
                self._people = somebody_new(
                    self._people, place, len(self._people), today, self.team.hires_after_days
                )
                cents = self.steady.shown_round_hours * self.team.hour_costs_cents
                self._shown_round.append((today, cents))
                return

    def _tire(self, today: date) -> None:
        """How worn out the owner is this morning, and whether they stay at home."""
        self._worn = worn(self.tires, sum(self._own_hours) * 7 / REMEMBERS_DAYS)
        if today not in self._too_ill and self._worn:
            days = falls_ill(self.tires, self.seed, self.store_id, today, self._worn)
            self._too_ill |= {today + timedelta(days=n) for n in range(days)}

    def _without_the_ill(self, day: date, shifts: tuple[Shift, ...]) -> tuple[Shift, ...]:
        """A stand-in opens the door in the hours that nobody else is there, and no more."""
        if day not in self._too_ill:
            return shifts
        others = [shift for shift in shifts if shift.person_id != OWNER]
        alone = [
            hour
            for shift in shifts
            if shift.person_id == OWNER
            for hour in range(shift.starts, shift.ends)
            if not on_the_floor(others, hour)
        ]
        found, begins = others, None
        for hour in alone:
            if begins is None:
                begins = hour
            if hour + 1 not in alone:
                found.append(Shift(begins, hour + 1, STANDS_IN))
                begins = None
        return tuple(sorted(found))

    def day(
        self,
        day: BusinessDay,
        demand: DayDemand,
        landed: Sequence[Delivery],
        *,
        hours_bps: int,
        is_open: bool,
    ) -> FloorDay:
        if self.boxes is not None:
            number = day.day.toordinal()
            self._in_the_back += tuple(
                Box(d.event_id, d.received, number, self.boxes.minutes(d.received)) for d in landed
            )
        if self.steady is not None:
            self._look_around(day.day, hours_bps)
        if self.tires is not None:
            self._tire(day.day)
        shifts = self.shifts_on(day.day, hours_bps) if is_open else ()
        self._own_hours.append(hours_of(s for s in shifts if s.person_id == OWNER))
        if not is_open:
            return FloorDay((), demand)
        there = FloorDay(
            tuple(self._on_shift(day, shift) for shift in shifts),
            demand,
            new_faces=self._new_faces(shifts),
        )
        return there if self.floor is None else self._serves(day, there, shifts)

    def _on_shift(self, day: BusinessDay, shift: Shift) -> OnShift:
        def at(hour: int) -> datetime:
            return day.opens_at + timedelta(hours=hour - self.open_hour)

        return OnShift(shift.person_id, at(shift.starts), at(shift.ends))

    def _new_faces(self, shifts: Sequence[Shift]) -> tuple[NewFace, ...]:
        found = []
        for person_id in dict.fromkeys(shift.person_id for shift in shifts):
            if person_id not in self._seen:
                self._seen.add(person_id)
                found.append(NewFace(person_id, self._began(person_id), self._ability(person_id)))
        return tuple(found)

    def _began(self, person_id: str) -> date | None:
        """The day they began. None for the owner, and for whoever only helps out."""
        return next((one.begins for one in self._people if one.person_id == person_id), None)

    def _ability(self, person_id: str) -> float | None:
        if self.able is None:
            return None
        if person_id == STANDS_IN:
            return A_STRANGER
        if person_id.startswith("extra-"):
            return 1.0  # the usual seller, so that an extra shift is no matter of luck
        return ability(self.able, self.seed, self.store_id, person_id)

    def _skill(self, person_id: str, today: date) -> float:
        """What they do today, against what the team of this shop usually does."""
        if person_id == STANDS_IN or person_id.startswith("extra-"):
            return self._ability(person_id)
        began = self._began(person_id)
        does = skill(self.able, self.seed, self.store_id, person_id, began, today)
        if person_id == OWNER and self.tires is not None:
            does *= 1 - self.tires.worse * self._worn
        return does / self.usual_skill

    def _unlearned(self, person_id: str, today: date) -> float:
        """1 for somebody on their first day, 0 for somebody who knows the shop."""
        if self.able is None or self.able.starts_at == 1:
            return 0.0
        if person_id == STANDS_IN:
            return 1.0
        if (began := self._began(person_id)) is None:
            return 0.0
        return (1 - learned(self.able, (today - began).days)) / (1 - self.able.starts_at)

    def _serves(self, day: BusinessDay, there: FloorDay, shifts: Sequence[Shift]) -> FloorDay:
        """Who of today's shoppers is helped and by whom, and what is unpacked besides."""
        demand, today = there.demand, day.day

        def minutes(at: datetime) -> float:
            return (at - day.opens_at).total_seconds() / _HOUR

        comes = [Comes(one.request_id, minutes(one.at)) for one in demand.requests]
        comes += [Comes(one.visit_id, minutes(one.at)) for one in demand.tried_on]
        works = [
            AtWork(
                shift.person_id,
                (shift.starts - self.open_hour) * _HOUR,
                (shift.ends - self.open_hour) * _HOUR,
            )
            for shift in shifts
        ]
        said = serve(self.floor, self.seed, self.store_id, comes, works)
        hours = len(self.usual[today.weekday()])
        here = [on_the_floor(shifts, self.open_hour + hour) for hour in range(hours)]
        by_hour = Counter(int(one.at // _HOUR) for one in comes)
        loads = load_by_hour(by_hour, here, self.floor.minutes_each)
        won = 1.0
        if self.thin is not None and (usual := self.usual_hours[today.weekday()]):
            won = won_with(self.thin, hours_of(shifts), usual)
        asks, served, left = [], {}, []
        for request in demand.requests:
            how, name = said[request.request_id], request.request_id
            if isinstance(how, Left):
                left.append(Unserved(request, nobody_free=True, waited_minutes=how.waited))
                continue
            offered = how.offered
            if self.able is not None:
                now = self._skill(how.person_id, today) * won
                if not is_won(self.seed, self.store_id, name, now):
                    left.append(
                        Unserved(
                            request,
                            nobody_free=False,
                            waited_minutes=how.waited,
                            person_id=how.person_id,
                        )
                    )
                    continue
                offered = offered and is_told(self.seed, self.store_id, name, now)
            likelier = 1.0
            if self.by_hour is not None:
                load = loads[int(minutes(request.at) // _HOUR)]
                likelier = self.by_hour.times(load, self._unlearned(how.person_id, today))
                if how.person_id == OWNER and self.tires is not None:
                    likelier *= 1 + (self.tires.slips - 1) * self._worn
            served[name] = Service(how.person_id, how.waited, how.rush, offered, likelier)
            asks.append(request if offered else _not_told(request))
        tried = tuple(one for one in demand.tried_on if isinstance(said[one.visit_id], Helped))
        return replace(
            there,
            demand=DayDemand(demand.visits, tuple(asks), tried),
            served=served,
            left=tuple(left),
            on_the_shelf=self._unpacks(day, here, said.values(), comes),
            mistakes=self._of_the_whole_day(len(comes), sum(here)),
        )

    def cover_cents(
        self, closed: Collection[date], since: date, today: date, hours_bps: int
    ) -> int:
        """What it cost to find somebody for hours of these days that nobody was there for.

        What a usual year has of such hours is in the wages already. INTERIM: all days go by the
        hours the owner pays for now, also when they were cut in between.
        """
        days = [since + timedelta(days=n) for n in range((today - since).days + 1)]
        open_days = [day for day in days if day not in closed and any(self.usual[day.weekday()])]
        # A day on which the shop is shut is part of the owner's week all the same.
        there = dict.fromkeys(days, ()) | {day: self.shifts_on(day, hours_bps) for day in open_days}
        # The wages hold the usual cover, and with fewer hours paid for they hold less of it.
        # A family without staff has none to cut.
        part = min(1.0, hours_bps / 10_000) if self.team.paid_hours else 1.0
        held = self.usual_cover * len(open_days) * part
        hours = cover_hours(there, self.owner_can) - held
        shown = sum(cents for day, cents in self._shown_round if since <= day <= today)
        return round(max(0.0, hours) * self.team.hour_costs_cents) + shown

    def shifts_on(self, day: date, hours_bps: int) -> tuple[Shift, ...]:
        shifts = works_today(
            self.team,
            self.seed,
            self.store_id,
            day,
            self.usual,
            self._people,
            open_hour=self.open_hour,
            hours_bps=hours_bps,
            extra=self.extra.get(day, ()),
        )
        return self._without_the_ill(day, shifts)

    def _of_the_whole_day(self, comes: int, hours: int) -> float:
        if self.by_day is None:
            return 1.0
        return self.by_day.times(comes * self.floor.minutes_each / (_HOUR * hours))

    def _unpacks(
        self,
        day: BusinessDay,
        here: Sequence[int],
        said: "Sequence[Helped | Left]",
        comes: Sequence[Comes],
    ) -> dict[str, datetime]:
        """The boxes that are on the shelf today, in the time that shoppers leave."""
        if self.boxes is None:
            return {}
        at = {one.visit_id: one.at for one in comes}
        busy = [0.0] * len(here)
        for name, how in zip(sorted(at, key=lambda name: (at[name], name)), said, strict=True):
            if isinstance(how, Helped):
                # Whoever is helped from ten to eleven until ten past takes some of both hours.
                begins, takes = at[name] + how.waited, how.minutes
                hour = int(begins // _HOUR)
                while takes > 0 and hour < len(busy):
                    part = min(takes, (hour + 1) * _HOUR - begins)
                    busy[hour] += part
                    begins, takes, hour = begins + part, takes - part, hour + 1
        free = [max(0.0, _HOUR * n - minutes) for n, minutes in zip(here, busy, strict=True)]
        done, self._in_the_back = unpack(self.boxes, self._in_the_back, free, day.day.toordinal())
        latest = day.closes_at - A_MOMENT
        return {
            name: min(latest, day.opens_at + timedelta(seconds=round(minutes * _HOUR)))
            for name, minutes in done.items()
        }

    def settings(self) -> dict[str, object]:
        """What this store drew, for the run manifest. All of it is hidden."""
        found: dict[str, object] = {"staff_roster": asdict(self.team)}
        for name, rule in (
            ("busy_floor", self.floor),
            ("able_staff", self.able),
            ("boxes_wait", self.boxes),
            ("thin_floor", self.thin),
            ("steady_hours", self.steady),
            ("tired_owner", self.tires),
        ):
            if rule is not None:
                found[name] = asdict(rule)
        if self.by_hour is not None:
            found["stretched_mistakes"] = {
                "with_a_shopper": asdict(self.by_hour),
                "of_a_day": asdict(self.by_day),
            }
        return found


def _not_told(request: Request) -> Request:
    """The same wish of somebody whom nobody told what else there is.

    They still ask for a second thing that they came for anyway.
    """
    second = request.second if request.second_anyway else None
    return replace(
        request,
        alternatives=(),
        second=None if second is None else replace(second, alternatives=()),
    )


# --- What a usual year is like, from the year before the first day ---


def year_before(
    expected: Callable[[date], Sequence[float]], first_day: date
) -> dict[date, tuple[float, ...]]:
    """How many people each hour of the year before could expect. A day the shop was shut has 0."""
    days = (first_day - timedelta(days=n) for n in range(YEAR_BEFORE, 0, -1))
    return {day: tuple(expected(day)) for day in days}


def usual_week(year: Mapping[date, Sequence[float]]) -> tuple[tuple[float, ...], ...]:
    """The mean of each hour, for each day of the week from Monday on."""
    found = []
    for weekday in range(7):
        days = [hours for day, hours in year.items() if day.weekday() == weekday]
        found.append(tuple(sum(hour) / len(days) for hour in zip(*days, strict=True)))
    return tuple(found)


def shifts_of_a_year(
    seed: int,
    store_id: str,
    team: Team,
    year: Mapping[date, Sequence[float]],
    usual: UsualWeek,
    *,
    open_hour: int,
) -> dict[date, tuple[Shift, ...]]:
    """Who was on the floor in a usual year, on the days the shop was open: some of them sick, the
    owner away now and then, and nobody's hours cut."""
    everybody = [Person(f"place-{n}", n, date.min, None) for n in range(team.places)]
    return {
        day: works_today(team, seed, store_id, day, usual, everybody, open_hour=open_hour)
        for day, hours in year.items()
        if any(hours)
    }


def usual_loads(
    seed: int,
    store_id: str,
    team: Team,
    year: Mapping[date, Sequence[float]],
    usual: UsualWeek,
    *,
    open_hour: int,
    asks_share: float,
    minutes_each: float,
) -> tuple[list[tuple[float, float]], list[tuple[float, float]]]:
    """How stretched a usual year is with nobody missing and no hours cut: by the hour, by the day.

    Each hour with the people who asked in it, and each day once. The number of people is thrown, as
    a full hour is not one that has as many as could be expected.
    """
    everybody = [Person(f"place-{n}", n, date.min, None) for n in range(team.places)]
    calm = replace(team, sick=0.0)
    by_hour, by_day = [], []
    for day, hours in year.items():
        if not any(hours):
            continue
        shifts = works_today(calm, seed, store_id, day, usual, everybody, open_hour=open_hour)
        here = [on_the_floor(shifts, open_hour + hour) for hour in range(len(hours))]
        luck = Random(f"usual-loads-v1/{seed}/{store_id}/{day}")
        asks = [_thrown(luck, visits * asks_share) for visits in hours]
        loads = load_by_hour(dict(enumerate(asks)), here, minutes_each)
        by_hour += zip(loads, asks, strict=True)
        by_day.append((sum(asks) * minutes_each / (_HOUR * sum(here)), 1.0))
    return by_hour, by_day


def _thrown(luck: Random, expected: float) -> int:
    """How many come when so many can be expected."""
    if expected > 50:  # near enough to a bell curve, and much faster
        return max(0, round(luck.gauss(expected, expected**0.5)))
    number, chance, stop = 0, luck.random(), exp(-expected)
    while chance > stop:
        number, chance = number + 1, chance * luck.random()
    return number
