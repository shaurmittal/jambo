"""An owner has other things to do: evenings without a look at the stock, and days away.

Every owner used to go through the whole shop on every evening they had chosen, for ever, and to
count whatever looked odd. Here some evenings are skipped, more of them after a busy day, a few
times a year nobody orders for a week or two, and only so many sizes are counted in a morning.
Skipping leaves things undone. Nothing in the records says so.

An owner works 35 to 60 hours a week (ES-036, docs/rebuild/evidence/stock.md). Which jobs slip first
was found nowhere: that it is these, and every number, is OUR ASSUMPTION.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from random import Random
from typing import Final

SKIPS: Final = (0.03, 0.5, 0.15)  # of evenings: least, most, likeliest
BUSY_ADDS: Final = (0.1, 0.5)  # to that, after a day with twice the usual sales or more
AWAY_A_YEAR: Final = (0, 1, 1, 2, 3)
AWAY_DAYS: Final = (4, 14)
COUNTS: Final = (3, 40)  # sizes in one morning


@dataclass(frozen=True, slots=True)
class OwnerTime:
    skips: float
    busy_adds: float
    away_a_year: int
    counts: int

    def __post_init__(self) -> None:
        if (
            not 0 <= self.skips <= 1
            or not 0 <= self.busy_adds <= 1
            or min(self.away_a_year, self.counts) < 0
        ):
            raise ValueError(f"impossible owner's time: {self!r}")


def owner_time(seed: int, store_id: str) -> OwnerTime:
    if not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"owner-time-v1/{seed}/{store_id}/{name}")

    return OwnerTime(
        skips=draw("skips").triangular(*SKIPS),
        busy_adds=draw("busy").uniform(*BUSY_ADDS),
        away_a_year=draw("away").choice(AWAY_A_YEAR),
        counts=draw("counts").randint(*COUNTS),
    )


@lru_cache(maxsize=4096)
def _trips(seed: int, store_id: str, times: int, year: int) -> tuple[tuple[int, int], ...]:
    dice = Random(f"owner-away-v1/{seed}/{store_id}/{year}")
    first = date(year, 1, 1).toordinal()
    begins = [first + dice.randrange(350) for _ in range(times)]
    return tuple((day, day + dice.randint(*AWAY_DAYS)) for day in begins)


def is_away(rule: OwnerTime, seed: int, store_id: str, day: date) -> bool:
    today = day.toordinal()
    trips = (
        trip
        for year in (day.year - 1, day.year)
        for trip in _trips(seed, store_id, rule.away_a_year, year)
    )
    return any(begins <= today < ends for begins, ends in trips)


def has_time(
    rule: OwnerTime, seed: int, store_id: str, day: date, *, sold: int, usual: float
) -> bool:
    """Whether the owner looks at the stock tonight. sold is today's, usual that of such a day."""
    if is_away(rule, seed, store_id, day):
        return False
    over = 0.0 if usual <= 0 else min(1.0, max(0.0, sold / usual - 1))
    chance = min(1.0, rule.skips + rule.busy_adds * over)
    return Random(f"owner-evening-v1/{seed}/{store_id}/{day}").random() >= chance


def what_gets_counted(rule: OwnerTime, wanted: Sequence[str]) -> tuple[str, ...]:
    return tuple(wanted[: rule.counts])
