"""A stand-in store and the two-size case. For tests only.

The real store profiles come from simulate/world/business.py, which is on Ishnoor's branch.
Until the two branches are joined, FixtureStore stands in for one. It has the same nine
fields, so swapping in a real profile later changes no test.
"""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import UTC, date, datetime
from zoneinfo import ZoneInfo

from jambo_ml.simulate.core.interfaces import Adjustment, Request, StoreScenario

SIZE_8 = "boot-black-8"
SIZE_9 = "boot-black-9"

# Three days in a row with no clock change. March 2, 2026 is a Monday.
DAY_ONE = date(2026, 3, 2)
DAY_TWO = date(2026, 3, 3)
DAY_THREE = date(2026, 3, 4)


@dataclass(frozen=True)
class FixtureStore:
    store_id: str = "store-0"
    segment: str = "footwear"
    currency: str = "CAD"
    timezone: str = "America/Toronto"
    open_hour: int = 10
    close_hour: int = 18
    # The runtime must never read the three below: they are the store's hidden habits.
    weekly_visits: int = 267
    weekend_weight: float = 1.0
    size_weights: tuple[float, ...] = (0.1, 0.1, 0.2, 0.2, 0.2, 0.1, 0.1)


def at(day: date, hour: int, minute: int = 0, timezone: str = "America/Toronto") -> datetime:
    """A time on the store's wall clock, as the UTC instant the simulator works in."""
    local = datetime(day.year, day.month, day.day, hour, minute, tzinfo=ZoneInfo(timezone))
    return local.astimezone(UTC)


def three_shoppers_want_size_8(day: date = DAY_ONE) -> tuple[Request, ...]:
    """Three shoppers ask for size 8. Only the second would also take a size 9."""
    return (
        Request("r1", at(day, 11), SIZE_8),
        Request("r2", at(day, 12), SIZE_8, alternatives=(SIZE_9,)),
        Request("r3", at(day, 13), SIZE_8),
    )


def two_size_store(
    *,
    store: FixtureStore | None = None,
    size_8_units: int = 1,
    size_9_units: int = 1,
    days: int = 1,
    requests: Sequence[Request] | None = None,
    adjustments: Sequence[Adjustment] = (),
) -> StoreScenario:
    """One store that sells one boot in two sizes. By default: one of each, three shoppers."""
    return StoreScenario(
        store=store or FixtureStore(),
        first_day=DAY_ONE,
        days=days,
        opening_units={SIZE_8: size_8_units, SIZE_9: size_9_units},
        price_cents={SIZE_8: 12000, SIZE_9: 12000},
        requests=tuple(three_shoppers_want_size_8() if requests is None else requests),
        adjustments=tuple(adjustments),
    )
