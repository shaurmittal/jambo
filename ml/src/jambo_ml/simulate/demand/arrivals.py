"""When shoppers walk in.

The world says how many visits to expect in each open hour. A real hour never has exactly the
expected number, so this draws the actual moments by chance. It uses a Poisson process: each
shopper comes on their own, without regard to the others. The gaps between such arrivals
follow the "exponential" distribution, so the code draws one gap after another until the hour
is used up.
"""

import math
from collections.abc import Sequence
from datetime import datetime, timedelta
from random import Random

from jambo_ml.simulate.core.clock import is_utc

MICROSECONDS_PER_HOUR = 3_600_000_000


def arrival_times(
    rng: Random, opens_at: datetime, expected_visits: Sequence[float]
) -> list[datetime]:
    """The UTC instants of one day's arrivals, earliest first.

    expected_visits[h] is the average number of visits in the h-th hour after opening. Every
    effect of the calendar and the weather is already in it, so nothing is multiplied here.
    """
    if not is_utc(opens_at):
        raise ValueError(f"The opening time has to be a UTC time, not {opens_at!r}")
    for rate in expected_visits:
        if not math.isfinite(rate) or rate < 0:
            raise ValueError(f"The expected visits in an hour cannot be {rate}")

    times = []
    for hour, rate in enumerate(expected_visits):
        if rate == 0:
            continue
        hour_starts = opens_at + timedelta(hours=hour)
        elapsed = rng.expovariate(rate)  # in hours
        while elapsed < 1:
            # Cut to whole microseconds, never rounded up, so nobody slips into the next hour.
            microseconds = int(elapsed * MICROSECONDS_PER_HOUR)
            times.append(hour_starts + timedelta(microseconds=microseconds))
            elapsed += rng.expovariate(rate)
    return times
