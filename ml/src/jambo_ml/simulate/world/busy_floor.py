"""A floor that can be full: who is helped, who waits, and who leaves because nobody is free.

Off by default. Without it everybody who asks is served the moment they walk in, so a busy Saturday
sells to the same share of its visitors as a quiet Tuesday, and the staff could as well stay home.

With it each person on the floor helps one shopper at a time. Whoever finds nobody free waits until
their patience is over, and then leaves without having asked for anything: neither the till nor
anybody in the shop knows what they wanted. When others are waiting, a shopper is helped faster and
gets less: nobody says what else would do, and nobody brings a second thing.

Some shoppers help themselves and only need somebody at the till.

It never hears what is on the shelf. The minutes and the patience are held against what was found
outside (docs/realism-rebuild/evidence/R2). No source is about shops like these, so every number is
still OUR ASSUMPTION. docs/world/BUSY-FLOOR.md says why each is what it is.
"""

from bisect import bisect_right
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from math import exp, log
from random import Random
from typing import Final

# The minutes that somebody of the staff is with one shopper, by ratio.
SHOES: Final = (7, 18)
CLOTHES: Final = (4, 12)
SWING: Final = 0.45  # how far one shopper's minutes are from the usual ones, as the width of ln
SHOES_THEMSELVES: Final = (0.0, 0.2)  # of shoppers who need nobody until the till
CLOTHES_THEMSELVES: Final = (0.2, 0.7)
AT_THE_TILL: Final = 2.0  # minutes for those
PATIENCE: Final = (10, 60)  # minutes that a shopper waits before they leave, on average
HURRIES: Final = (0.0, 0.4)  # of the minutes that are saved on each shopper when many wait
# The most of a usual week's hours that go to shoppers. A shop where help would take more has put
# its goods where people can help themselves.
MOST_AT_WORK: Final = (0.25, 0.7)
LESS_HELP: Final = (0.2, 0.9)  # of the shoppers who get only what they asked for when many wait


@dataclass(frozen=True, slots=True)
class BusyFloor:
    """How one shop serves, the same for the whole run. Hidden."""

    minutes: float
    help_themselves: float
    patience: float
    hurries: float
    less_help: float
    most_at_work: float = 1.0  # of all the hours of a usual week, that goes to shoppers

    def __post_init__(self) -> None:
        shares = (self.help_themselves, self.hurries, self.less_help, self.most_at_work)
        if self.minutes <= 0 or self.patience <= 0 or any(not 0 <= n <= 1 for n in shares):
            raise ValueError(f"impossible floor: {self!r}")

    @property
    def minutes_each(self) -> float:
        """The minutes that a shopper takes on average, those who help themselves among them."""
        alone = self.help_themselves
        return alone * AT_THE_TILL + (1 - alone) * self._with_help

    @property
    def _with_help(self) -> float:
        return self.minutes * exp(SWING**2 / 2)

    def with_hands(self, *, shoppers: float, hours: float) -> "BusyFloor":
        """The same shop once it has found a way to serve so many shoppers in so many hours a week.

        Where help for everybody would take more of the hours than most_at_work, more is out on the
        shelf and more shoppers help themselves. A shop with enough hands stays as it was drawn.
        """
        if shoppers <= 0 or hours <= 0 or self._with_help <= AT_THE_TILL:
            return self
        there_is = self.most_at_work * hours * 60 / shoppers
        alone = (self._with_help - there_is) / (self._with_help - AT_THE_TILL)
        return replace(self, help_themselves=min(1.0, max(self.help_themselves, alone)))


@dataclass(frozen=True, slots=True)
class Comes:
    """Somebody who wants to be served, by the minutes since the shop opened."""

    visit_id: str
    at: float


@dataclass(frozen=True, slots=True)
class AtWork:
    """Somebody on the floor, by the minutes since the shop opened."""

    person_id: str
    starts: float
    ends: float


@dataclass(frozen=True, slots=True)
class Helped:
    person_id: str
    waited: float  # minutes
    minutes: float  # that it took
    rush: float  # 0: nobody waited before them. 1: as many as there were people on the floor
    offered: bool  # whether anybody spoke of something else, or of a second thing


@dataclass(frozen=True, slots=True)
class Left:
    """They waited this many minutes and nobody was free."""

    waited: float


def busy_floor(seed: int, store_id: str, *, shoes: bool) -> BusyFloor:
    """One shop's draw. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"busy-floor-v1/{seed}/{store_id}/{name}")

    def by_ratio(name: str, limits: tuple[float, float]) -> float:
        low, high = limits
        return exp(draw(name).uniform(log(low), log(high)))

    return BusyFloor(
        minutes=by_ratio("minutes", SHOES if shoes else CLOTHES),
        help_themselves=draw("themselves").uniform(
            *(SHOES_THEMSELVES if shoes else CLOTHES_THEMSELVES)
        ),
        patience=by_ratio("patience", PATIENCE),
        hurries=draw("hurries").uniform(*HURRIES),
        less_help=draw("less-help").uniform(*LESS_HELP),
        most_at_work=draw("most-at-work").uniform(*MOST_AT_WORK),
    )


def serve(
    rule: BusyFloor,
    seed: int,
    store_id: str,
    comes: Sequence[Comes],
    works: Sequence[AtWork],
) -> dict[str, Helped | Left]:
    """One day. Whoever came first is served first, by somebody who is free, or free soonest.

    Every shopper has throws of their own: how long they take, how long they wait, and whether they
    are spoken to when it is full. So one more person on the floor changes nobody's wishes.

    A shift that ends does not end the help that has begun.
    """
    free = {number: one.starts for number, one in enumerate(works)}
    helped_from: list[float] = []  # when the help of everybody so far began
    found: dict[str, Helped | Left] = {}
    for who in sorted(comes, key=lambda one: (one.at, one.visit_id)):
        luck = Random(f"busy-floor-v1/{seed}/{store_id}/visit/{who.visit_id}")
        alone, swing = luck.random() < rule.help_themselves, exp(luck.gauss(0, SWING))
        patience, spoken_to, whom = (
            luck.expovariate(1 / rule.patience),
            luck.random(),
            luck.random(),
        )
        minutes = AT_THE_TILL if alone else rule.minutes * swing
        could = [
            (max(who.at, free[n]), n)
            for n, one in enumerate(works)
            if max(who.at, free[n]) < one.ends
        ]
        soonest = min(could)[0] if could else float("inf")
        waited = soonest - who.at
        if waited > patience:
            found[who.visit_id] = Left(patience)
            continue
        here = sum(one.starts <= who.at < one.ends for one in works)
        # Nobody is helped before somebody who came earlier, so these are in order.
        in_line = len(helped_from) - bisect_right(helped_from, who.at)
        rush = min(1.0, in_line / here) if here else 1.0
        # Of those who are free by then, any of them. Otherwise the one who is free first.
        idle = [n for at, n in could if at == soonest]
        number = idle[int(whom * len(idle))]
        took = minutes * (1 - rule.hurries * rush)
        free[number] = soonest + took
        helped_from.append(soonest)
        offered = spoken_to >= rule.less_help * rush
        found[who.visit_id] = Helped(works[number].person_id, waited, took, rush, offered)
    return found


def load_by_hour(
    comes: Mapping[int, float], here: Sequence[int], minutes_each: float
) -> tuple[float, ...]:
    """How stretched the floor is in each open hour: 1 is as much to do as there are hands.

    comes: how many wanted to be served, by the hour since the opening. It counts those too who left
    without. here: the people on the floor in each of them.
    """
    return tuple(
        comes.get(hour, 0) * minutes_each / (60 * people) if people else float(hour in comes)
        for hour, people in enumerate(here)
    )
