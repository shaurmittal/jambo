"""One supplier's own habits, for the runs that do not want every supplier to be the same.

Every range here is OUR ASSUMPTION, chosen to be wide. None was measured, and none comes from a
dataset. Each holds the one value (or the few) that every supplier has without habits, so today's
suppliers stay possible. docs/world/SUPPLIER-HABITS.md says why each range is what it is.

A supplier has the same habits in every store. They are hidden: a store only sees what follows
from them. The functions that take habits (supply, network, billing, suppliers, carton_habits)
answer as they always did when they are given none.
"""

from collections.abc import Mapping
from dataclasses import dataclass, fields
from functools import lru_cache
from math import exp, isfinite, log
from random import Random
from typing import Final

# The lowest and highest value of each habit. Whole numbers have whole ends. All are drawn evenly
# over the range but lead_days, which is drawn evenly on a log scale: short waits are commoner.
HABIT_RANGES: Final[Mapping[str, tuple[int, int] | tuple[float, float]]] = {
    # What is agreed.
    "lead_days": (3, 45),
    "pack": (1, 12),
    "net_days": (0, 60),
    # When the goods come.
    "late_probability": (0.05, 0.5),
    "late_days": (3.0, 25.0),
    "early_probability": (0.0, 0.25),
    "early_days_most": (1, 7),
    # Whether they come in one go, and whether all of them come.
    "split_probability": (0.02, 0.5),
    "rest_days": (2.0, 25.0),
    "rest_never_probability": (0.0, 0.25),
    "cancel_probability": (0.0, 0.15),
    # Bad fortnights, which hit all of a supplier's orders together.
    "trouble_probability": (0.0, 0.3),
    "trouble_cancel_probability": (0.0, 0.35),
    # Bills and credits.
    "bill_error_probability": (0.0, 0.12),
    "unit_error_share": (0.0, 1.0),
    "undercharge_share": (0.0, 0.5),
    "wrong_units_most": (1, 6),
    "wrong_price_most_bps": (200, 2500),
    "credit_probability": (0.4, 1.0),
    "part_credit_probability": (0.0, 0.4),
    "credit_days": (0.0, 45.0),
    "credit_spread_days": (0.0, 15.0),
}


@dataclass(frozen=True, slots=True)
class SupplierHabits:
    lead_days: int  # promised, from order to delivery
    pack: int  # units of one size, and the least it sells
    net_days: int  # days to pay a bill. 0 is cash on delivery
    late_probability: float
    late_days: float  # how late a late order is on average. Most are less late, a few far more
    early_probability: float
    early_days_most: int
    split_probability: float
    rest_days: float  # how long the rest of a split order takes on average, with the same tail
    rest_never_probability: float  # the first box comes and the rest is cancelled
    cancel_probability: float  # on top of that, for the last or only box of any order
    trouble_probability: float  # of each fortnight
    trouble_cancel_probability: float  # of each order in a bad fortnight
    bill_error_probability: float
    unit_error_share: float  # wrong bills with a wrong number of units. The rest: a wrong price
    undercharge_share: float  # wrong bills that are too low
    wrong_units_most: int
    wrong_price_most_bps: int  # 500 is 5% of the price
    credit_probability: float  # of anything at all, after a bill that is too high
    part_credit_probability: float  # a credit that is for less than the whole overcharge
    credit_days: float  # the usual wait for a credit
    credit_spread_days: float  # how far around that a credit commonly comes

    def __post_init__(self) -> None:
        whole = {"lead_days": 1, "pack": 1, "net_days": 0, "early_days_most": 1}
        whole |= {"wrong_units_most": 1, "wrong_price_most_bps": 1}
        days = {"late_days": 1, "rest_days": 1, "credit_days": 0, "credit_spread_days": 0}
        for field in fields(self):
            name, value = field.name, getattr(self, field.name)
            if name in whole:
                right = type(value) is int and value >= whole[name]
            else:
                right = type(value) in (int, float) and isfinite(value)
                right = right and (value >= days[name] if name in days else 0 <= value <= 1)
            if not right:
                raise ValueError(f"impossible supplier habit: {name} {value!r}")
        if self.late_probability + self.early_probability > 1:
            raise ValueError("an order cannot be both late and early")
        if self.wrong_price_most_bps >= 10_000:
            raise ValueError("a price cannot be wrong by all of itself")


@lru_cache(maxsize=4096)
def supplier_habits(seed: int, supplier_id: str) -> SupplierHabits:
    """Draw a supplier's habits. Each has a stream of its own, so adding one moves no other."""
    if not isinstance(supplier_id, str) or not supplier_id.strip():
        raise ValueError("missing supplier identity")

    def draw(name: str) -> int | float:
        low, high = HABIT_RANGES[name]
        rng = Random(f"supplier-habits-v1/{seed}/{supplier_id}/{name}")
        if name == "lead_days":
            return round(exp(rng.uniform(log(low), log(high))))
        if isinstance(low, int) and isinstance(high, int):
            return rng.randint(low, high)
        return rng.uniform(low, high)

    return SupplierHabits(**{name: draw(name) for name in HABIT_RANGES})


def tail_days(rng: Random, average: float, most: int) -> int:
    """A wait of 1 to `most` days: usually short, now and then very long.

    An exponential wait cut off at `most`. It is cut by drawing only below the cut, and not by
    moving longer waits onto it, so no single day stands out.
    """
    mean = average - 0.5  # rounding up to a whole day adds the half back
    days = -mean * log(1 - rng.random() * (1 - exp(-most / mean)))
    return min(most, 1 + int(days))
