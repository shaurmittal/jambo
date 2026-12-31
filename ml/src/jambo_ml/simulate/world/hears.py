"""What reaches the owner of the shoppers who did not get what they came for.

Some of them say so. Some of that is passed on, less of it when the shop is full, and now and then
the size is wrong. In most shops it stays in somebody's head: the owner orders a little more of what
they heard of. Some keep a notebook, and only there is it a record that anybody else could read. So
a quiet notebook means nobody wrote, and not that nobody asked.

No study says how often shoppers speak up or owners write it down, and no till was found that keeps
it (ES-026 and the searches in docs/rebuild/evidence/customers.md). Every number is OUR ASSUMPTION.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from random import Random
from typing import Final

SAYS_IT: Final = (0.15, 0.7, 0.35)  # least, most, likeliest
PASSED_ON: Final = (0.1, 0.85, 0.4)
IN_A_CROWD: Final = (0.1, 0.7)  # of that is left on a day with twice the usual shoppers
WRONG_SIZE: Final = (0.02, 0.15)
TAKEN_FOR: Final = (0.0, 1.0)  # of a sale, when the owner next orders
KEEPS_A_NOTEBOOK: Final = 0.25


def as_sales(sold: int, heard: float, days_there: int, days_looked_at: int) -> int:
    """How many units to add to what sold, for what was asked for and not there.

    An owner works out a pace as the units sold over the days the size was on the shelf. A request
    is heard on a day it was not: put on top of the sales and divided by the days on the shelf, a
    size that sold 3 in 4 days there and was asked for 9 times in 24 empty days comes out at 3 a
    day. What it shows is 12 wanted in 28 days. So the pace is the higher of two: what sold a day
    it was there, and what sold or was asked for a day that was looked at. The answer is what has
    to be added to the units sold for that pace to come out over the days on the shelf.
    """
    if sold < 0 or heard < 0 or days_there < 1 or days_looked_at < days_there:
        raise ValueError("impossible days or units")
    return max(0, round((sold + heard) * days_there / days_looked_at) - sold)


@dataclass(frozen=True, slots=True)
class HearsRule:
    says_it: float
    passed_on: float
    in_a_crowd: float
    wrong_size: float
    taken_for: float
    notebook: bool

    def __post_init__(self) -> None:
        shares = (self.says_it, self.passed_on, self.in_a_crowd, self.wrong_size, self.taken_for)
        if any(not 0 <= share <= 1 for share in shares):
            raise ValueError(f"impossible ears: {self!r}")


def hears_rule(seed: int, store_id: str) -> HearsRule:
    if not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"hears-v1/{seed}/{store_id}/{name}")

    return HearsRule(
        says_it=draw("says").triangular(*SAYS_IT),
        passed_on=draw("passed").triangular(*PASSED_ON),
        in_a_crowd=draw("crowd").uniform(*IN_A_CROWD),
        wrong_size=draw("wrong").uniform(*WRONG_SIZE),
        taken_for=draw("taken").uniform(*TAKEN_FOR),
        notebook=draw("notebook").random() < KEEPS_A_NOTEBOOK,
    )


@dataclass(frozen=True)
class Ears:
    """One shop's. next_to has the sizes beside each variant, in the same colour."""

    seed: int
    store_id: str
    rule: HearsRule
    next_to: Mapping[str, tuple[str, ...]]
    usual_asks: float  # of a day

    @property
    def notebook(self) -> bool:
        return self.rule.notebook

    def heard_as(self, request_id: str, wanted: str, asks_today: int) -> str | None:
        """What the owner is told that somebody wanted. None: nothing."""
        dice = Random(f"heard-v1/{self.seed}/{self.store_id}/{request_id}")
        over = 0.0
        if self.usual_asks > 0:
            over = min(1.0, max(0.0, asks_today / self.usual_asks - 1))
        passed_on = self.rule.passed_on * (1 - over * (1 - self.rule.in_a_crowd))
        says, passes, wrong, which = (dice.random() for _ in range(4))
        if says >= self.rule.says_it or passes >= passed_on:
            return None
        beside = self.next_to.get(wanted, ())
        if beside and wrong < self.rule.wrong_size:
            return beside[int(which * len(beside))]
        return wanted
