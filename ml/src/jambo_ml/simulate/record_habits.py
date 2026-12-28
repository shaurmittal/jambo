"""How well one store keeps its records: how often a delivery is typed in wrong, how late sales
reach the system, how much stock vanishes, and why.

Off by default (record_habits in assembly.py). Without it every store shares the numbers in
troubles.py, and those stay as they are.

Every range here is OUR ASSUMPTION. None was measured in a store or taken from a dataset. Each
one holds what every store has today, and is meant to run from a careful independent shop to a
careless one, without an end that a shop owner would call impossible. The founders have not
judged the ends yet.

The habits are hidden. They belong in the private manifest and never in a table a store could
show or among a model's features.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from math import exp, isfinite, log
from types import MappingProxyType
from typing import Final

from jambo_ml.simulate.core.streams import stream

# INTERIM: the lowest and the highest value a store can draw.
RANGES: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {
        # Today 3%. Careful: someone counts the box against the packing slip, and 1 in 200 is
        # still wrong. Careless: typed in from memory between two customers, 1 in 8.
        "receipt_error_chance": (0.005, 0.12),
        # Today 2. Careful: only ever one off. Careless: half a dozen off, as when a pack is
        # missed or typed in twice.
        "most_units_wrong": (1, 6),
        # Today half. Low: a store that overlooks what is at the bottom of the box. High: one
        # that types in what was ordered before it counts. Nobody leans one way every time.
        "typed_too_many_share": (0.1, 0.9),
        # Today 1% or 3% of days, for the stores that are ever late. Low: the connection goes
        # down about once a year. High: about 20 days a year, a shop with a bad line or a till
        # that is often left alone. NEVER_LATE_SHARE says how many stores never have such a day.
        "late_day_chance": (0.003, 0.06),
        # Today 120. Low: the slips are keyed in as the shop opens. High: five hours later, once
        # the shop is quiet. It has to be shorter than any store is open, because that day's
        # closing stock has to have the sale (check_late_entry). The world's shortest day is six
        # hours.
        "most_minutes_after_opening": (15, 300),
        # Today half. Low: a shop that writes on paper out of habit. High: one that only does it
        # when the connection is down.
        "connection_down_share": (0.1, 0.9),
        # Today 0.005%, 0.01% or 0.02% of the units on the shelf each day. Low, a quarter of the
        # middle one: a small shop with the owner always on the floor. High, four times the
        # middle one: a busy shop with the stock by the door and nobody watching.
        "daily_loss_chance": (0.000025, 0.0004),
        # Today 70%, and the rest is damage. Low: little is stolen, and most of it is broken or
        # stained and thrown away without a note. High: nearly all of it walks out of the door.
        "theft_share": (0.3, 0.95),
    }
)
# INTERIM: the share of stores whose sales are never late. As many as today: one in three.
NEVER_LATE_SHARE: Final = 1 / 3
# How often and how much is drawn by ratio: half as much is as likely as twice as much. The
# others, all of them shares of one kind against another, are drawn evenly.
BY_RATIO: Final = frozenset(
    (
        "receipt_error_chance",
        "most_units_wrong",
        "late_day_chance",
        "most_minutes_after_opening",
        "daily_loss_chance",
    )
)
# A whole number, with the least it can be at all.
_WHOLE: Final[Mapping[str, int]] = MappingProxyType(
    {"most_units_wrong": 1, "most_minutes_after_opening": 0}
)


@dataclass(frozen=True, slots=True)
class RecordHabits:
    """One store's way of keeping its records, the same for the whole run."""

    # The chance that a delivery is typed in wrong ...
    receipt_error_chance: float
    # ... by one unit up to this many, each as likely ...
    most_units_wrong: int
    # ... and the share of those mistakes that are too many. The others are too few.
    typed_too_many_share: float
    # The chance of a day whose last sales reach the records the next open day. 0: never.
    late_day_chance: float
    # They are keyed in at that opening or up to this many minutes after it, each as likely.
    most_minutes_after_opening: int
    # The share of such days with the connection down. On the others it was written on paper.
    connection_down_share: float
    # The chance that one unit on the shelf vanishes on one day.
    daily_loss_chance: float
    # The share of those that are stolen. The others are damaged.
    theft_share: float

    def __post_init__(self) -> None:
        for name in RANGES:
            value = getattr(self, name)
            if name in _WHOLE:
                possible = type(value) is int and value >= _WHOLE[name]
            else:
                possible = type(value) in (int, float) and isfinite(value) and 0 <= value <= 1
            if not possible:
                raise ValueError(f"impossible record habit: {name} {value!r}")


def record_habits(seed: int, store_id: str) -> RecordHabits:
    """The habits of one store. They follow from the seed and the store alone.

    Each has a stream of its own, so one more habit later changes none of these, and none of
    them changes a draw made anywhere else.
    """
    drawn = {name: _draw(seed, store_id, name) for name in RANGES}
    if stream(seed, "record-habits", store_id, "never_late").random() < NEVER_LATE_SHARE:
        drawn["late_day_chance"] = 0.0
    return RecordHabits(**drawn)


def _draw(seed: int, store_id: str, name: str) -> float:
    low, high = RANGES[name]
    rng = stream(seed, "record-habits", store_id, name)
    if name in _WHOLE:
        return min(int(high), int(exp(rng.uniform(log(low), log(high + 1)))))
    if name in BY_RATIO:
        return float(f"{exp(rng.uniform(log(low), log(high))):.3g}")
    return round(rng.uniform(low, high), 3)
