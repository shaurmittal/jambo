"""A landlord may take less rent for a time from a shop that pays late."""

from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.lower_rent import (
    LowerRent,
    asks_for_less,
    lower_rent,
    rent_due,
    yes_per_late,
)

D = date(2026, 6, 1)
STORES = [(seed, f"store-{n}") for seed in range(20) for n in range(500)]


def rents_late(count: int, until: date = D) -> list[date]:
    return [until - timedelta(days=30 * n) for n in range(count)]


def answers(count: int, day: date = D, late: list[date] | None = None) -> list[LowerRent | None]:
    late = rents_late(count) if late is None else late
    return [lower_rent(*store, day, late=late, last_asked=None, was=None) for store in STORES]


def test_only_a_shop_that_paid_late_gets_it_and_more_often_the_longer_that_goes_on() -> None:
    yes = {n: mean(a is not None for a in answers(n)) for n in (0, 1, 3, 6, 12)}
    assert yes[0] == 0
    # 0 to 12% for each late rent: 6 of 100 on average.
    assert yes[1] == pytest.approx(0.06, abs=0.01)
    assert yes[3] == pytest.approx(0.18, abs=0.02)
    assert yes[6] == pytest.approx(0.36 - 0.02, abs=0.03)
    # Nobody gives way more often than every second time.
    assert yes[6] < yes[12] < 0.5
    # A yes to three late rents is still a yes to six.
    assert all(more for less, more in zip(answers(3), answers(6), strict=True) if less)


def test_nobody_asks_for_less_who_has_paid_every_rent_on_its_day() -> None:
    def asks(late: list[date], asked: date | None = None, was: LowerRent | None = None) -> bool:
        return asks_for_less(D, late=late, last_asked=asked, was=was)

    assert not asks([])
    assert asks([D]) and asks([D - timedelta(365)]) and not asks([D - timedelta(366)])
    # Once a year at most, and not while the rent is low or within a year after it.
    assert not asks([D], D - timedelta(364)) and asks([D], D - timedelta(365))
    ended = LowerRent(D - timedelta(500), D - timedelta(365), 0.7)
    assert asks([D], was=ended)
    assert not asks([D], was=replace(ended, ends=D - timedelta(364)))
    assert not asks([D], was=replace(ended, ends=None))


def test_what_is_more_than_a_year_ago_is_forgotten() -> None:
    old = [D - timedelta(days=366)] * 12
    assert not any(answers(0, late=old))
    assert answers(0, late=[D - timedelta(days=365)]) == answers(1)


def test_mostly_the_old_rent_comes_back() -> None:
    given = [a for a in answers(12) if a]
    assert {a.begins for a in given} == {D + timedelta(1)}
    assert mean(a.ends is None for a in given) == pytest.approx(0.2, abs=0.02)
    days = [(a.ends - a.begins).days for a in given if a.ends]
    assert (min(days), max(days)) == (60, 270)
    off = [1 - a.keeps for a in given]
    assert 0.1 <= min(off) < 0.101 and 0.499 < max(off) <= 0.5
    assert mean(off) == pytest.approx(0.3, abs=0.01)


def test_nobody_is_asked_twice_in_a_year() -> None:
    seed, store = next(s for s, a in zip(STORES, answers(12), strict=True) if a)

    def asks(asked: int | None, was: LowerRent | None = None) -> LowerRent | None:
        last = None if asked is None else D - timedelta(days=asked)
        return lower_rent(seed, store, D, late=rents_late(12), last_asked=last, was=was)

    given = asks(None)
    assert given is not None
    assert asks(364) is None and asks(365) == given
    # The year begins when the old rent is back, and with a rent that stays lower there is none.
    began = D - timedelta(days=900)
    back = LowerRent(began, D - timedelta(days=365), 0.7)
    assert asks(None, back) == given
    assert asks(None, replace(back, ends=D - timedelta(days=364))) is None
    assert asks(None, replace(back, ends=None)) is None


def test_the_rent_is_lower_from_the_next_day_to_the_day_agreed() -> None:
    agreed = LowerRent(D, D + timedelta(90), 0.71234)
    assert rent_due(200_000, D - timedelta(1), agreed) == 200_000
    assert rent_due(200_000, D, agreed) == 142_000
    assert rent_due(200_000, D + timedelta(89), agreed) == 142_000
    assert rent_due(200_000, D + timedelta(90), agreed) == 200_000
    assert rent_due(200_000, D + timedelta(9999), replace(agreed, ends=None)) == 142_000
    assert rent_due(200_000, D, None) == 200_000
    # A very small rent stays a rent.
    half = replace(agreed, keeps=0.5)
    assert [rent_due(rent, D, half) for rent in (0, 600, 1000, 2000, 5000)] == [
        0, 600, 1000, 1000, 2000,
    ]  # fmt: skip


def test_each_landlord_is_their_own() -> None:
    shares = [yes_per_late(*store) for store in STORES]
    assert 0 <= min(shares) < 0.001 and 0.119 < max(shares) <= 0.12
    assert answers(3) == answers(3)
    assert answers(12) != answers(12, day=D + timedelta(1))


def test_what_cannot_be_is_refused() -> None:
    with pytest.raises(ValueError, match="missing store"):
        yes_per_late(1, " ")
    with pytest.raises(ValueError, match="from the future"):
        answers(0, late=[D + timedelta(1)])
    with pytest.raises(ValueError, match="before today"):
        lower_rent(1, "s", D, late=[], last_asked=D, was=None)
    for wrong in ({"ends": D}, {"keeps": 0}, {"keeps": 1}, {"keeps": float("nan")}):
        with pytest.raises(ValueError, match="impossible rent"):
            replace(LowerRent(D, None, 0.5), **wrong)
