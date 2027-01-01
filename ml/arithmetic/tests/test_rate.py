"""The rate behind the wishes: made again from the seed, and read for why a shoe is dead."""

from datetime import date, timedelta

import polars as pl
import pytest

from arithmetic.rate import expected, rates, why_dead
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.clock import business_days

DAY = date(2026, 12, 31)


def known(**halves: tuple) -> pl.DataFrame:
    """Shoes with (rate, people, own) a day in the half-year of a year ago, before and ahead."""
    rows = [
        {"day": DAY + timedelta(start + n), "style_id": shoe, "color": "red"}
        | dict(zip(("rate", "people", "own"), map(float, values), strict=True))
        for shoe, three in halves.items()
        for start, values in zip((-364, -182, 0), three, strict=True)
        for n in range(1, 183, 5)
    ]
    return pl.DataFrame(rows)


def test_expected_wishes_are_a_day_times_the_days() -> None:
    got = expected(known(x=((1, 9, 1), (2, 9, 1), (3, 9, 1))), DAY, -182, 0)
    assert got["expected"].item() == pytest.approx(2 * 182)


@pytest.mark.parametrize(
    ("then", "before", "ahead", "stock", "why", "by"),
    [
        ((0.01, 9, 1), (0.01, 9, 1), (0.01, 9, 1), 30, "never wanted", None),
        ((1, 9, 1), (1, 9, 1), (1, 9, 1), 300, "bad luck", None),
        ((1, 9, 1), (1, 9, 1), (1, 9, 1), 400, "too many", None),
        ((0.1, 9, 1), (1, 9, 1), (0.1, 9, 1), 400, "season over", None),
        ((1, 9, 1), (1, 9, 1), (0.4, 9, 0.4), 400, "faded", "itself"),
        ((1, 9, 1), (1, 9, 1), (0.4, 9, 1), 400, "faded", "crowded"),
        ((1, 9, 1), (1, 9, 1), (0.4, 3.6, 1), 400, "faded", "people"),
    ],
)
def test_why_dead(then, before, ahead, stock, why, by) -> None:  # noqa: ANN001
    dead = pl.DataFrame({"style_id": ["x"], "color": ["red"], "stock": [stock]})
    got = why_dead(dead, known(x=(then, before, ahead)), DAY)
    assert (got["why"].item(), got["by"].item()) == (why, by)


def test_the_rate_is_what_the_shoppers_of_the_shop_ask_for() -> None:
    shop = world_store(5, 0, date(2026, 1, 5), 60, WorldOptions())
    found = rates(shop, every=1)
    asked = sum(
        len(shop.demand.requests_for(day, {}).requests)
        for day in business_days(shop.store, shop.first_day, 60)
        if day.day not in shop.closed_days
    )
    assert found["rate"].sum() == pytest.approx(asked, rel=0.1)
