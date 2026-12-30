"""Arrivals: turning an expected number of visits per hour into the moments shoppers walk in."""

import math
from datetime import UTC, datetime, timedelta

import pytest

from jambo_ml.simulate.core.streams import stream
from jambo_ml.simulate.demand.arrivals import arrival_times

OPENS_AT = datetime(2026, 3, 2, 15, tzinfo=UTC)
HOUR = timedelta(hours=1)


def test_no_expected_visits_means_nobody_comes() -> None:
    assert arrival_times(stream(1, "t"), OPENS_AT, [0.0, 0.0, 0.0]) == []
    assert arrival_times(stream(1, "t"), OPENS_AT, []) == []


def test_everyone_arrives_in_order_while_the_store_is_open() -> None:
    times = arrival_times(stream(1, "t"), OPENS_AT, [40.0, 5.0, 80.0])
    assert times
    assert times == sorted(times)
    assert all(OPENS_AT <= at < OPENS_AT + 3 * HOUR for at in times)
    assert all(at.tzinfo is UTC for at in times)


def test_the_same_stream_gives_the_same_arrivals() -> None:
    expected = [3.0, 12.5, 0.4]
    first = arrival_times(stream(1, "t"), OPENS_AT, expected)
    assert first == arrival_times(stream(1, "t"), OPENS_AT, expected)
    assert first != arrival_times(stream(2, "t"), OPENS_AT, expected)


def test_a_quiet_hour_between_busy_ones_stays_empty() -> None:
    times = arrival_times(stream(1, "t"), OPENS_AT, [60.0, 0.0, 60.0])
    hours = {(at - OPENS_AT) // HOUR for at in times}
    assert hours == {0, 2}


def test_each_hour_gets_about_the_visits_it_expects() -> None:
    # The number of arrivals in an hour varies by about its square root. So the average of many
    # draws should be within a few "standard errors" of the expectation. Five is very safe.
    expected = [2.0, 9.0, 0.5]
    draws = 400
    counts = [0, 0, 0]
    for seed in range(draws):
        for at in arrival_times(stream(seed, "t"), OPENS_AT, expected):
            counts[(at - OPENS_AT) // HOUR] += 1
    for count, mean in zip(counts, expected, strict=True):
        assert abs(count / draws - mean) < 5 * math.sqrt(mean / draws)
    assert abs(sum(counts) / draws - sum(expected)) < 5 * math.sqrt(sum(expected) / draws)


def test_the_number_of_arrivals_varies_as_much_as_chance_arrivals_do() -> None:
    # For arrivals that do not depend on each other, the variance equals the mean. A sampler
    # that always returned exactly the expected number would fail here.
    counts = [len(arrival_times(stream(seed, "t"), OPENS_AT, [10.0])) for seed in range(400)]
    mean = sum(counts) / len(counts)
    variance = sum((count - mean) ** 2 for count in counts) / (len(counts) - 1)
    assert 6 < variance < 15


@pytest.mark.parametrize("rate", [-0.1, math.nan, math.inf])
def test_an_impossible_rate_is_refused(rate: float) -> None:
    with pytest.raises(ValueError, match="expected visits"):
        arrival_times(stream(1, "t"), OPENS_AT, [1.0, rate])


def test_the_opening_time_must_be_a_utc_time() -> None:
    with pytest.raises(ValueError, match="UTC"):
        arrival_times(stream(1, "t"), datetime(2026, 3, 2, 10), [1.0])
