"""Owners who try to win people back, with messages and small events.

Off by default: nothing uses it until the runtime calls it. It costs money every month. In many
stores nobody comes for it, and in the others at most a tenth more people do, for a while.

When it begins and ends is not decided here: that belongs to the rescues (docs/world/RESCUES.md).

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/WINS-BACK.md says why each is what it is.
"""

from dataclasses import dataclass
from datetime import date
from math import isfinite
from random import Random
from typing import Final

NOBODY_COMES: Final = 0.5  # of stores do it for nothing
MOST_MORE: Final = (0.0, 0.1)  # in the others, of the usual visits, once all of them know
COST_SHARE: Final = (0.01, 0.06)  # of the margin the owner expects, a month
LEAST_CENTS: Final = 5000  # a month. Nobody has messages and an event for nothing
MONTH_DAYS: Final = 30  # from one bill to the next
BUILDS_DAYS: Final = (14, 60)  # until all who will come do
FADES_DAYS: Final = (14, 90)  # after the end, until none of them do


@dataclass(frozen=True, slots=True)
class WinsBack:
    """What this effort costs one store and brings it. Hidden: the owner only sees the bills."""

    cost_cents: int  # a month
    most_more: float  # of the usual visits. 0: nobody comes for it
    builds_days: int
    fades_days: int

    def __post_init__(self) -> None:
        whole = (self.cost_cents, self.builds_days, self.fades_days)
        if (
            any(type(n) is not int or n < 1 for n in whole)
            or type(self.most_more) not in (int, float)
            or not 0 <= self.most_more <= MOST_MORE[1]
        ):
            raise ValueError(f"impossible way to win people back: {self!r}")


def wins_back(seed: int, store_id: str, expected_margin: float) -> WinsBack:
    """One store's draw, the same for the whole run. Each part has a stream of its own.

    expected_margin is what the owner expects to keep in a week once the goods are paid for
    (fixed_costs.expected_margin). A larger shop has more people to write to.
    """
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    if not isfinite(expected_margin):
        raise ValueError("a margin in cents is needed")

    def draw(name: str) -> Random:
        return Random(f"wins-back-v1/{seed}/{store_id}/{name}")

    more = draw("more")
    a_month = max(0.0, expected_margin) * 52 / 12
    # In whole tens, as rents are.
    cost = round(a_month * draw("cost").uniform(*COST_SHARE) / 1000) * 1000
    return WinsBack(
        cost_cents=max(LEAST_CENTS, cost),
        most_more=0.0 if more.random() < NOBODY_COMES else more.uniform(*MOST_MORE),
        builds_days=draw("builds").randint(*BUILDS_DAYS),
        fades_days=draw("fades").randint(*FADES_DAYS),
    )


def _check(began: date | None, ended: date | None) -> None:
    if ended is not None and (began is None or ended < began):
        raise ValueError("an effort ends before it begins")


def win_back_bills(
    rule: WinsBack, day: date, began: date | None, ended: date | None
) -> list[tuple[str, int]]:
    """Who wants how much today, as other_costs.other_bills says it. On most days nobody.

    A month is paid when it begins, and all of it, also when the effort stops halfway. began is the
    first day of the effort, None before there is one. ended is the first day without it, None while
    it goes on.
    """
    _check(began, ended)
    if began is None or day < began or (ended is not None and day >= ended):
        return []
    return [("events/win-back", rule.cost_cents)] if (day - began).days % MONTH_DAYS == 0 else []


def visits_factor(rule: WinsBack, day: date, began: date | None, ended: date | None) -> float:
    """How many people come on this day for each one who would have come anyway: 1 or a bit more.

    began and ended are as in win_back_bills. It is exactly 1 before the effort, and again once all
    of it has faded.
    """
    _check(began, ended)
    if began is None or day < began:
        return 1.0
    going = ended is None or day < ended
    # What it had got to when it ended is what fades, also when it was not complete yet.
    lasted = (day - began).days + 1 if going else (ended - began).days
    left = 1.0 if going else max(0.0, 1 - ((day - ended).days + 1) / rule.fades_days)
    return 1 + rule.most_more * min(1.0, lasted / rule.builds_days) * left
