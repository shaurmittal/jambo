"""When an owner has a sale of everything, and what else of reasoned_sales.py had no test."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.world.reasoned_sales import (
    AROUND_MID_JULY,
    AROUND_THE_FRIDAY,
    CLASSIC_DEAD_DAYS,
    ReasonedSales,
    Shoe,
    friday_after_thanksgiving,
    reasoned_sales,
    tonight,
)

RULES = [rule for n in range(3000) if (rule := reasoned_sales(42, f"store-{n}"))]
TODAY = date(2026, 3, 1)
BOOT = Shoe(("s/a/red/8", "s/a/red/9"), 20, 4, 3, TODAY + timedelta(days=20), False, 0)


def begins(rule: ReasonedSales, year: int) -> list[date]:
    days = (date(year, 1, 1) + timedelta(days=n) for n in range(365))
    return [day for day in days if rule.storewide_today(day)]


@pytest.mark.parametrize(
    ("year", "day"), [(2024, 29), (2025, 28), (2026, 27), (2027, 26), (2028, 24), (2029, 23)]
)
def test_the_day_after_thanksgiving_is_a_friday_every_year(year: int, day: int) -> None:
    assert friday_after_thanksgiving(year) == date(year, 11, day)
    assert date(year, 11, day).weekday() == 4


@pytest.mark.parametrize("year", [2026, 2027])
def test_shops_do_not_all_begin_on_one_day(year: int) -> None:
    friday, july = friday_after_thanksgiving(year), date(year, 7, 15)
    winter, summer = Counter(), Counter()
    for rule in RULES[:600]:
        found = begins(rule, year)
        assert len(found) == rule.storewide
        summer.update((day - july).days for day in found if day.month < 9)
        winter.update((day - friday).days for day in found if day.month > 9)
    # Half on the Friday and the rest around it. Nobody's sale is a week after it.
    assert min(winter) == AROUND_THE_FRIDAY[0] and max(winter) == AROUND_THE_FRIDAY[1]
    assert winter[0] / winter.total() == pytest.approx(0.55, abs=0.07)
    assert winter.total() > 2 * summer.total()
    assert min(summer) >= AROUND_MID_JULY[0] and max(summer) <= AROUND_MID_JULY[1]
    assert max(summer.values()) < 0.1 * summer.total() and len(summer) > 30


def test_most_owners_have_one_a_year_and_some_none() -> None:
    share = Counter(rule.storewide for rule in RULES)
    assert share[0] / len(RULES) == pytest.approx(0.25, abs=0.03)
    assert share[1] / len(RULES) == pytest.approx(0.5, abs=0.03)
    assert share[2] / len(RULES) == pytest.approx(0.25, abs=0.03)


def test_a_sale_of_everything_ends_after_the_owners_days_at_the_owners_discount() -> None:
    rule = replace(
        RULES[0], storewide=1, storewide_bps=1500, storewide_days=4, storewide_shifts=(-2, 9)
    )
    assert rule.storewide_today(date(2026, 11, 25)) == (date(2026, 11, 29), 1500)
    assert begins(rule, 2026) == [date(2026, 11, 25)]
    assert begins(replace(rule, storewide=2), 2026) == [date(2026, 7, 24), date(2026, 11, 25)]


def test_a_classic_is_dead_by_the_owners_own_count_of_days() -> None:
    days = {rule.classic_dead_days for rule in RULES}
    assert (min(days), max(days)) == CLASSIC_DEAD_DAYS
    classic = replace(BOOT, ends=None)
    for rule in RULES[:20]:
        quiet = replace(classic, quiet_days=rule.classic_dead_days - 1)
        assert tonight(rule, [quiet], {}, TODAY) == {}
        dead = replace(classic, quiet_days=rule.classic_dead_days)
        assert set(tonight(rule, [dead], {}, TODAY).values()) == {rule.first_bps}


def test_the_next_cut_is_one_step_and_comes_when_it_is_due() -> None:
    rule = replace(RULES[0], first_bps=2000, step_bps=1500, step_days=20, deepest_bps=6000)
    since: dict[str, date] = {}
    off, cuts = 0, []
    for n in range(100):
        day = TODAY + timedelta(days=n)
        # It is on the tag that long already when the season is over.
        now = tonight(rule, [replace(BOOT, now_bps=off, off_season=True)], since, day)
        if now[BOOT.names[0]] != off:
            off = now[BOOT.names[0]]
            cuts.append((n, off))
    assert cuts == [(0, 2000), (20, 3500), (40, 5000), (60, 6000)]
