"""The simulator's clock.

Events are timed in UTC. A store's opening hours and its calendar days are in the store's own
time zone, so this is the one place that turns one into the other.
"""

from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from zoneinfo import ZoneInfo

from jambo_ml.simulate.core.interfaces import StoreLike


@dataclass(frozen=True)
class BusinessDay:
    """One day the store trades. It is open from opens_at up to, but not at, closes_at."""

    day: date
    opens_at: datetime  # UTC
    closes_at: datetime  # UTC


def business_days(store: StoreLike, first_day: date, days: int) -> tuple[BusinessDay, ...]:
    """The store's opening and closing instants for a number of days in a row."""
    if days < 1:
        raise ValueError(f"A run needs at least one day, not {days}")
    if not 0 <= store.open_hour < store.close_hour <= 23:
        raise ValueError(
            f"{store.store_id} has to open before it closes, not open at {store.open_hour} "
            f"and close at {store.close_hour}"
        )
    zone = ZoneInfo(store.timezone)
    result = []
    for offset in range(days):
        # Adding whole days to a date keeps 10 AM at 10 AM when the clocks change.
        day = first_day + timedelta(days=offset)
        midnight = datetime(day.year, day.month, day.day, tzinfo=zone)
        result.append(
            BusinessDay(
                day=day,
                opens_at=midnight.replace(hour=store.open_hour).astimezone(UTC),
                closes_at=midnight.replace(hour=store.close_hour).astimezone(UTC),
            )
        )
    return tuple(result)


def local_day(instant: datetime, timezone: str) -> date:
    """The date on the store's calendar at this instant."""
    return instant.astimezone(ZoneInfo(timezone)).date()


def is_utc(instant: datetime) -> bool:
    """Whether a time says which zone it is in, and that zone is UTC."""
    return instant.utcoffset() == timedelta(0)
