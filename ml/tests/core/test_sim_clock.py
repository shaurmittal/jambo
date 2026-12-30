"""The simulator's clock: when each business day opens and closes, as UTC instants."""

from datetime import UTC, date, datetime

import pytest
from sim_fixture import DAY_ONE, FixtureStore

from jambo_ml.simulate.core.clock import business_days, is_utc, local_day


def test_a_day_opens_and_closes_on_the_stores_own_clock() -> None:
    (day,) = business_days(FixtureStore(), DAY_ONE, 1)
    # Toronto is five hours behind UTC in early March.
    assert day.day == DAY_ONE
    assert day.opens_at == datetime(2026, 3, 2, 15, tzinfo=UTC)
    assert day.closes_at == datetime(2026, 3, 2, 23, tzinfo=UTC)


def test_days_follow_the_calendar_across_a_clock_change() -> None:
    # Clocks go forward in Toronto on March 8, 2026, so 10 AM is an hour earlier in UTC.
    saturday, sunday = business_days(FixtureStore(), date(2026, 3, 7), 2)
    assert saturday.opens_at == datetime(2026, 3, 7, 15, tzinfo=UTC)
    assert sunday.day == date(2026, 3, 8)
    assert sunday.opens_at == datetime(2026, 3, 8, 14, tzinfo=UTC)


def test_a_run_needs_at_least_one_day() -> None:
    with pytest.raises(ValueError, match="at least one day"):
        business_days(FixtureStore(), DAY_ONE, 0)


def test_a_store_must_open_before_it_closes() -> None:
    with pytest.raises(ValueError, match="open before it closes"):
        business_days(FixtureStore(open_hour=18, close_hour=18), DAY_ONE, 1)


def test_local_day_is_the_date_on_the_stores_calendar() -> None:
    # 3 AM UTC on March 3 is still the evening of March 2 in Vancouver.
    instant = datetime(2026, 3, 3, 3, tzinfo=UTC)
    assert local_day(instant, "America/Vancouver") == date(2026, 3, 2)
    assert local_day(instant, "America/Toronto") == date(2026, 3, 2)
    assert local_day(datetime(2026, 3, 3, 6, tzinfo=UTC), "America/Toronto") == date(2026, 3, 3)


def test_is_utc_refuses_times_with_no_zone_or_another_zone() -> None:
    assert is_utc(datetime(2026, 3, 2, 15, tzinfo=UTC))
    assert not is_utc(datetime(2026, 3, 2, 15))
    assert not is_utc(datetime.fromisoformat("2026-03-02T10:00:00-05:00"))
