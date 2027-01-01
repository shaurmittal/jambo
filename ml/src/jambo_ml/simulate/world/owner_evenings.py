"""An owner who has only so much time in an evening.

Off by default. Without it the owner looks at every size of every shoe every evening, checks every
bill on the day it comes and pays it on the day it is due, 365 days a year.

With it an evening has so many minutes: fewer after a long day on the floor, fewer still when that
day was a full one, and none when the owner is away. Each thing to do costs some of them. What does
not fit waits for the next evening. Some owners do the bills first and others the stock, and a bill
that somebody has reminded them of goes before everything else.

An owner looks at a whole shoe at a time, those that sell best or that have waited for longest
first. How often they would like to look is a habit they have already (habits.py, order_days.py).

What an evening holds is worked out from the shop's own records and from what the owner knows of
themselves. Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/OWNER-EVENINGS.md says why each is what it is.

With quiet_hours, a setting of its own, an owner also does some of it in the shop while no shopper
needs them.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import exp, log
from random import Random
from types import MappingProxyType
from typing import Final, Literal, get_args

# What an owner has to do of an evening: pay suppliers, lay their bills beside what came, and look
# at the stock list and order. With what is left they change price tags and have odd sizes counted.
type Task = Literal["pay", "check", "stock"]
TASKS: Final[tuple[Task, ...]] = get_args(Task.__value__)

MINUTES: Final = (20, 150)  # that an owner has on an evening after a day off, by ratio
TIRED: Final = (0.2, 0.8)  # the part of them that a whole day on the floor takes
FULL_DAY: Final = (0.0, 0.5)  # the part of the rest that the busiest day of all takes
WHOLE_DAY_HOURS: Final = 10  # on the floor
# Who does what first, by the share of owners.
FIRST: Final[Mapping[str, float]] = MappingProxyType(
    {"the money": 0.35, "the stock": 0.4, "as it comes": 0.25}
)
STICKS_TO_IT: Final = (0.5, 0.9)
LOOKS: Final = (0.15, 1.0)  # minutes for one shoe with all its sizes, by ratio
ORDERS: Final = (4.0, 20.0)  # for one order to one brand
TAGS: Final = (0.5, 3.0)  # for the tags of one shoe
CHECKS: Final = (1.0, 6.0)  # for the bills of one supplier beside what came
PAYS: Final = (1.0, 5.0)  # for all that is due to one supplier
COUNTS: Final = (0.5, 3.0)  # for one odd size
REMINDED_AFTER: Final = (3, 21)  # days after which the supplier of a late bill calls
# quiet_hours: the part of the time without a shopper that an owner on the floor gets to use for the
# list and the bills. The rest goes to shelves, boxes, the phone and waiting for the door. An owner
# is there 30 to 45 hours a week and half of that is quiet, so these are 2 to 11 hours a week. With
# the evenings that is about the 4 to 14 hours of office work that worn_out.py already counts.
USES_QUIET: Final = (0.1, 0.5)
# For each pair sold this many shoppers were helped, those who bought nothing among them.
HELPED_PER_SALE: Final = 2


@dataclass(frozen=True, slots=True)
class OwnerEvenings:
    """One owner's evenings, the same for the whole run. Hidden."""

    minutes: float
    tired: float
    full_day: float
    first: str
    sticks_to_it: float  # the most of an evening that one task takes while others wait
    looks: float
    orders: float
    tags: float
    checks: float
    pays: float
    counts: float
    reminded_after: int

    def __post_init__(self) -> None:
        costs = (self.looks, self.orders, self.tags, self.checks, self.pays, self.counts)
        if (
            self.minutes < 0
            or not 0 <= self.tired <= 1
            or not 0 <= self.full_day <= 1
            or self.first not in FIRST
            or not 0 < self.sticks_to_it <= 1
            or min(costs) <= 0
            or self.reminded_after < 1
        ):
            raise ValueError(f"impossible evenings: {self!r}")


def owner_evenings(seed: int, store_id: str) -> OwnerEvenings:
    """One owner's draw. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"owner-evenings-v1/{seed}/{store_id}/{name}")

    def by_ratio(name: str, limits: tuple[float, float]) -> float:
        low, high = limits
        return exp(draw(name).uniform(log(low), log(high)))

    return OwnerEvenings(
        minutes=by_ratio("minutes", MINUTES),
        tired=draw("tired").uniform(*TIRED),
        full_day=draw("full-day").uniform(*FULL_DAY),
        first=draw("first").choices(tuple(FIRST), tuple(FIRST.values()))[0],
        sticks_to_it=draw("sticks-to-it").uniform(*STICKS_TO_IT),
        looks=by_ratio("looks", LOOKS),
        orders=by_ratio("orders", ORDERS),
        tags=by_ratio("tags", TAGS),
        checks=by_ratio("checks", CHECKS),
        pays=by_ratio("pays", PAYS),
        counts=by_ratio("counts", COUNTS),
        reminded_after=round(by_ratio("reminded", REMINDED_AFTER)),
    )


def minutes_tonight(
    rule: OwnerEvenings, *, on_the_floor: float, sold: int, most_sold: int, away: bool
) -> float:
    """The minutes of this evening.

    on_the_floor: the hours the owner was there today. sold: what the shop sold today, against the
    most it has sold on any day so far. All of it is in the shop's own records.
    """
    if on_the_floor < 0 or not 0 <= sold <= most_sold:
        raise ValueError("impossible day")
    if away:
        return 0.0
    day = min(1.0, on_the_floor / WHOLE_DAY_HOURS)
    full = sold / most_sold if most_sold else 0.0
    return rule.minutes * (1 - rule.tired * day) * (1 - rule.full_day * day * full)


def uses_quiet(seed: int, store_id: str) -> float:
    """The part of the quiet time on the floor that this owner works at the list and the bills."""
    return Random(f"owner-evenings-v1/{seed}/{store_id}/quiet").uniform(*USES_QUIET)


def quiet_minutes(
    share: float, *, on_the_floor: float, all_hours: float, sold: int, minutes_each: float
) -> float:
    """What an owner got done at the counter today, in minutes.

    on_the_floor: the hours the owner was there. all_hours: those of everybody, the owner too.
    sold: what the shop sold. minutes_each: what a shopper takes. The fuller the day for those who
    were there, the less of it is quiet, so a shop with fewer people has fewer quiet hours too.
    """
    if not 0 <= share <= 1 or not 0 <= on_the_floor <= all_hours or sold < 0 or minutes_each < 0:
        raise ValueError("impossible day")
    if not on_the_floor:
        return 0.0
    full = min(1.0, sold * HELPED_PER_SALE * minutes_each / (60 * all_hours))
    return 60 * on_the_floor * (1 - full) * share


def order_of_tasks(rule: OwnerEvenings, seed: int, store_id: str, day: object) -> tuple[Task, ...]:
    """What this owner does first tonight, second, and so on."""
    match rule.first:
        case "the money":
            return "pay", "check", "stock"
        case "the stock":
            return "stock", "pay", "check"
        case _:
            tasks = list(TASKS)
            Random(f"owner-evenings-v1/{seed}/{store_id}/order/{day}").shuffle(tasks)
            return tuple(tasks)


def shares(
    rule: OwnerEvenings, minutes: float, needs: Mapping[Task, float], order: Sequence[Task]
) -> dict[Task, float]:
    """The minutes for each task.

    Each in its turn gets what it needs, but no more than a part of what is left, so the others are
    not forgotten for ever. What nobody needed then goes round once more in the same order.
    """
    left, found = minutes, dict.fromkeys(order, 0.0)
    for part in (rule.sticks_to_it, 1.0):
        for task in order:
            more = min(needs.get(task, 0.0) - found[task], left * part)
            found[task] += more
            left -= more
    return found


@dataclass(frozen=True, slots=True)
class Due:
    """A shoe that the owner would like to look at tonight."""

    sold: int  # lately, all sizes together
    waits: int  # the days it has been due. 0: since tonight
    brand: str


def looked_at(
    rule: OwnerEvenings, due: Mapping[str, Due], minutes: float
) -> tuple[tuple[str, ...], float]:
    """The shoes that the owner gets to, and the minutes that takes with the orders that follow.

    The owner begins with what sells and with what has waited, and looks at whole shoes only. The
    first shoe of a brand needs the time for an order to it too: nobody looks at what they have no
    time left to order.
    """
    order = sorted(due, key=lambda shoe: (-(1 + due[shoe].sold) * (1 + due[shoe].waits), shoe))
    seen, brands, used = [], set(), 0.0
    for shoe in order:
        brand = due[shoe].brand
        costs = rule.looks + (0.0 if brand in brands else rule.orders)
        if used + costs > minutes:
            continue
        used += costs
        brands.add(brand)
        seen.append(shoe)
    return tuple(seen), used
