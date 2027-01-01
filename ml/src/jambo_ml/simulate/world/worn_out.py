"""What cutting the hours of the staff costs in people: some of them leave, and the owner wears out.

Two settings, both off by default.

steady_hours. Without it nobody minds fewer hours. Here everybody has a part of their usual hours
that they can do without for some weeks. Below that they look for another shop, and once they have
gone the others share the hours that are left, so the next one may stay. The owner looks for
somebody new only when those who are left no longer reach for the hours that are paid. Finding them
takes the weeks it always takes in this shop, showing them round is paid, and they begin as a
beginner (able_staff.py).

tired_owner. Without it an owner works any week as well as a short one. Here somebody who has been
on the floor for more hours than they can keep up serves worse, makes more mistakes and is ill more
often, and then a stand-in is paid (paid_cover).

A founder's answer of 1 January 2027 is the guide: cutting over 25 to 30 of 100 hours makes people
leave, somebody new takes 2 to 6 weeks to find and 4 to 12 to learn, and an owner keeps up 50 to 60
hours a week in all. He gave directions and no measurements. How likely people leave then, and all
that tiredness does, are OUR ASSUMPTION. docs/world/WORN-OUT.md says which is which.
"""

from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from math import ceil
from random import Random
from typing import Final

from .people import Person

# Of the usual hours that somebody can lose before they look around: least, most, likeliest.
CAN_LOSE: Final = (0.1, 0.5, 0.27)
PATIENT_WEEKS: Final = (1, 8)
LEAVES_A_WEEK: Final = (0.03, 0.25, 0.1)  # of those who look around: least, most, likeliest
SHOWN_ROUND_HOURS: Final = (8, 40)  # that are paid for somebody new, beside their shifts
KEEPS_UP: Final = (45, 65, 55)  # hours a week that an owner can go on with, the office included
OFFICE_HOURS: Final = (4, 14)  # of those are not on the floor
WORSE: Final = (0.05, 0.35)  # that a worn-out owner serves
SLIPS: Final = (1.2, 2.0)  # times as many mistakes
ILL_A_WEEK: Final = (0.02, 0.12)  # how likely a worn-out owner falls ill in a week
ILL_DAYS: Final = (2, 6)
WORN_OUT_AT: Final = 0.4  # over what they can keep up. More does not get worse
REMEMBERS_DAYS: Final = 28  # how far back tiredness goes


@dataclass(frozen=True, slots=True)
class SteadyHours:
    """What one shop pays to show somebody round. What each person minds is drawn for them."""

    shown_round_hours: int


@dataclass(frozen=True, slots=True)
class TiredOwner:
    """What one owner can keep up, and what becomes of them beyond it. Hidden."""

    floor_hours: float  # a week
    worse: float
    slips: float
    ill_a_week: float

    def __post_init__(self) -> None:
        if (
            self.floor_hours <= 0
            or not 0 <= self.worse < 1
            or self.slips < 1
            or not 0 <= self.ill_a_week <= 1
        ):
            raise ValueError(f"impossible owner: {self!r}")


def _draw(seed: int, store_id: str, name: str) -> Random:
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    return Random(f"worn-out-v1/{seed}/{store_id}/{name}")


def steady_hours(seed: int, store_id: str) -> SteadyHours:
    return SteadyHours(_draw(seed, store_id, "shown-round").randint(*SHOWN_ROUND_HOURS))


def tired_owner(seed: int, store_id: str) -> TiredOwner:
    """One owner's draw. Each part has a stream of its own."""
    office = _draw(seed, store_id, "office").uniform(*OFFICE_HOURS)
    return TiredOwner(
        floor_hours=_draw(seed, store_id, "keeps-up").triangular(*KEEPS_UP) - office,
        worse=_draw(seed, store_id, "worse").uniform(*WORSE),
        slips=_draw(seed, store_id, "slips").uniform(*SLIPS),
        ill_a_week=_draw(seed, store_id, "ill").uniform(*ILL_A_WEEK),
    )


def worn(rule: TiredOwner, hours_a_week: float) -> float:
    """How worn out somebody is after weeks of so many hours. 0: not at all. 1: as far as it goes"""
    over = hours_a_week / rule.floor_hours - 1
    return min(1.0, max(0.0, over / WORN_OUT_AT))


def falls_ill(rule: TiredOwner, seed: int, store_id: str, day: date, how_worn: float) -> int:
    """For how many days from this one the owner is ill. 0: they are not."""
    luck = _draw(seed, store_id, f"ill/{day}")
    chance = 1 - (1 - rule.ill_a_week * how_worn) ** (1 / 7)
    return luck.randint(*ILL_DAYS) if luck.random() < chance else 0


def wants_to_leave(
    seed: int, store_id: str, person_id: str, day: date, *, lost: float, for_days: int
) -> bool:
    """Whether somebody goes today who has had this part less of their hours for so many days."""
    own = _draw(seed, store_id, f"minds/{person_id}")
    can_lose = own.triangular(*CAN_LOSE)
    patient = 7 * own.randint(*PATIENT_WEEKS)
    a_week = own.triangular(*LEAVES_A_WEEK)
    if lost <= can_lose or for_days < patient:
        return False
    # Who lost all of them goes three times as soon as who lost a little too much.
    a_week = min(0.9, a_week * (1 + 2 * (lost - can_lose) / (1 - can_lose)))
    luck = _draw(seed, store_id, f"goes/{person_id}/{day}")
    return luck.random() < 1 - (1 - a_week) ** (1 / 7)


def without(
    everybody: Sequence[Person], person_id: str, today: date
) -> tuple[tuple[Person, ...], Person]:
    """The people of the shop when this one is gone from today on, and who that was."""
    (one,) = (person for person in everybody if person.person_id == person_id)
    rest = [replace(p, leaves=today) if p is one else p for p in everybody]
    return tuple(rest), one


def somebody_new(
    everybody: Sequence[Person], place: int, number: int, today: date, wait_days: int
) -> tuple[Person, ...]:
    """The same people and one more, who begins in a free place after so many days.

    They leave when whoever had the place would have left by themselves, and the next one comes as
    they would have. So a shop that cuts no hours has the people it always had.
    """
    begins = today + timedelta(days=max(1, wait_days))
    later = [p.begins for p in everybody if p.place == place and p.begins > today]
    if later and min(later) <= begins:
        return tuple(everybody)  # the next one is nearly there
    leaves = min(later) if later else None
    new = Person(f"person-{place + 1:02d}-after-{number}", place, begins, leaves)
    return (*everybody, new)


def needed(places: int, hours_bps: int) -> int:
    """How many people it takes for the hours that are paid, when each has their usual ones."""
    return ceil(places * hours_bps / 10_000)
