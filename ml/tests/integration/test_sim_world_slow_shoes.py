"""The runtime refills no shoe that lasts longer than its owner's line (SLOW-SHOES.md)."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.slow_shoes import SlowShoes

SEED, FIRST, DAYS = 42, date(2026, 1, 5), 150
ON, OFF = replace(REBUILT, slow_shoes=True), replace(REBUILT, slow_shoes=False)
SHOPS = (3, 5)  # small ones, which are quick to run


def run(index: int, options: WorldOptions, rule: SlowShoes | None = None) -> tuple:
    scenario = world_store(SEED, index, FIRST, DAYS, options)
    if rule is not None:
        scenario.back_office.slow_shoes = rule
    ((observed, _),) = run_stores(run_id="x", scenarios=[scenario])
    return scenario, observed


@pytest.fixture(scope="module")
def runs() -> dict[str, list]:
    return {
        "off": [run(index, OFF) for index in SHOPS],
        "strict": [run(index, ON, SlowShoes(0.001)) for index in SHOPS],
        "never": [run(index, ON, SlowShoes(None)) for index in SHOPS],
    }


def refills_of_all_year_shoes(one: tuple, since: date) -> Counter[str]:
    """Units ordered of what was on sale on the first day, by variant."""
    scenario, observed = one
    office = scenario.back_office
    of = {row.variant_id: row for row in office.rows}
    found: Counter[str] = Counter()
    for order in observed.purchase_orders:
        row = of[order.variant_id]
        if (
            row.launch <= FIRST
            and (row.style_id, row.color) not in office._seasons_begin
            and order.at.date() > since
        ):
            found[order.variant_id] += order.units
    return found


def test_it_is_off_and_needs_all_year_shoes_that_can_leave() -> None:
    assert not WorldOptions().slow_shoes
    with pytest.raises(ValueError, match="slow_shoes is about"):
        WorldOptions(slow_shoes=True)


def test_an_owner_who_never_looks_changes_nothing(runs: dict[str, list]) -> None:
    for (_, was), (_, now) in zip(runs["off"], runs["never"], strict=True):
        assert was.sales == now.sales
        assert was.purchase_orders == now.purchase_orders


def test_nothing_changes_before_they_can_look_back(runs: dict[str, list]) -> None:
    day = FIRST + timedelta(days=89)
    for (_, was), (_, now) in zip(runs["off"], runs["strict"], strict=True):
        early = [
            [order for order in one.purchase_orders if order.at.date() < day] for one in (was, now)
        ]
        assert early[0] == early[1] != []


def test_a_strict_owner_refills_no_all_year_shoe_that_is_there(runs: dict[str, list]) -> None:
    since = FIRST + timedelta(days=91)
    was = sum(refills_of_all_year_shoes(one, since).total() for one in runs["off"])
    now = sum(refills_of_all_year_shoes(one, since).total() for one in runs["strict"])
    # What is left are shoes that were gone in every size.
    assert was > 50
    assert now < was / 4


class Records:
    """What the system says on one evening, when nothing has sold."""

    def __init__(self, units: int) -> None:
        self.units = units

    def units_sold(self, variant_id: str, first_day: date, last_day: date) -> int:
        return 0

    def recorded_units(self, variant_id: str) -> int:
        return self.units


def test_only_all_year_shoes_that_are_there_for_long_are_judged(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    office = world_store(SEED, 3, FIRST, DAYS, ON).back_office
    office.slow_shoes = SlowShoes(26.0)
    today = FIRST + timedelta(days=140)
    known = {(row.style_id, row.color): row.launch for row in office._known(today)}
    old = {item for item, launch in known.items() if launch <= today - timedelta(days=90)}
    all_year = {item for item in old if item not in office._seasons_begin}
    # There are seasonal shoes and new all-year ones, or this would show nothing.
    assert all_year < old
    assert any(item not in old and item not in office._seasons_begin for item in known)
    assert office._too_slow(today, Records(1)) == all_year
    assert office._too_slow(today, Records(0)) == frozenset()
    # What is ordered counts like what is there.
    monkeypatch.setattr(type(office), "_on_order", lambda self, variant_id: 1)
    assert office._too_slow(today, Records(0)) == all_year
    office.buying_rule = "base stock"
    assert office._too_slow(today, Records(1)) == frozenset()


def test_the_setting_gives_each_owner_their_own_line() -> None:
    for index in SHOPS:
        scenario = world_store(SEED, index, FIRST, 7, ON)
        assert scenario.back_office.slow_shoes is not None
        assert scenario.source["resolved"]["slow_shoes"] == {
            "most_weeks": scenario.back_office.slow_shoes.most_weeks
        }
        assert world_store(SEED, index, FIRST, 7, OFF).back_office.slow_shoes is None
