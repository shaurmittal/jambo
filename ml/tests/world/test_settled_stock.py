"""A shop that has been there for years begins with the stock of one."""

import pytest

from jambo_ml.simulate.world.settled_stock import SOLD_OF_ASKED, settled_weeks


def test_the_ends_and_the_middle() -> None:
    assert settled_weeks(3.0) == pytest.approx(10)
    assert settled_weeks(40.0) == pytest.approx(40)
    assert settled_weeks((3 * 40) ** 0.5) == pytest.approx(20)


def test_who_had_the_least_still_has_and_nobody_has_less_than_before() -> None:
    drawn = [3 + n * 37 / 50 for n in range(51)]
    now = [settled_weeks(weeks) for weeks in drawn]
    assert now == sorted(now)
    assert all(new >= old - 1e-9 for new, old in zip(now, drawn, strict=True))


@pytest.mark.parametrize("weeks", [0.0, 2.0, 50.0])
def test_other_weeks_are_refused(weeks: float) -> None:
    with pytest.raises(ValueError, match="no shop draws"):
        settled_weeks(weeks)


def test_weeks_of_what_it_sells_are_about_half_as_many_of_what_is_asked_for() -> None:
    assert settled_weeks(3.0, of_sales=True) == pytest.approx(9 * SOLD_OF_ASKED)
    assert settled_weeks(40.0, of_sales=True) == pytest.approx(34 * SOLD_OF_ASKED)
    # A founder said 13 to 20 weeks for most shops.
    assert 13 < settled_weeks((3 * 40) ** 0.5, of_sales=True) / SOLD_OF_ASKED < 20
