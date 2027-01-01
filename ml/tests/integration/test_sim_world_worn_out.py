"""Cut hours cost people and a tired owner, in a run (world/worn_out.py)."""

from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache

from jambo_ml.simulate import assembly_back_office as office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.people import OWNER, STANDS_IN

FIRST, DAYS = date(2026, 1, 5), 150
OFF = WorldOptions(
    fixed_costs=True,
    cuts_hours=True,
    buying=True,
    staff_roster=True,
    busy_floor=True,
    able_staff=True,
    paid_cover=True,
)


@lru_cache
def lived(index: int, on: bool, part: int):  # noqa: ANN201
    was = office.hours_from_now_on, office.looks_tonight
    office.hours_from_now_on = lambda rule, hours_bps, books: part
    office.looks_tonight = lambda rule, first_day, today: True
    try:
        options = replace(OFF, steady_hours=on, tired_owner=on)
        scenario = world_store(42, index, FIRST, DAYS, options)
        ((observed, hidden),) = run_stores(run_id="worn", scenarios=[scenario])
    finally:
        office.hours_from_now_on, office.looks_tonight = was
    return scenario, observed, hidden


def staff_of(index: int, on: bool, part: int, since: int) -> set[str]:
    _, observed, _ = lived(index, on, part)
    late = FIRST + timedelta(days=since)
    return {r.person_id for r in observed.shifts if r.day >= late} - {OWNER, STANDS_IN}


def test_a_shop_that_cuts_nothing_keeps_its_people() -> None:
    for index in range(6):
        scenario, observed, _ = lived(index, True, 10_000)
        known = {one.person_id for one in scenario.crew.everybody}
        assert {r.person_id for r in observed.shifts} - {OWNER, STANDS_IN} <= known


def test_half_the_hours_cost_the_shop_some_of_its_people() -> None:
    without = sum(len(staff_of(index, False, 5_000, 90)) for index in range(6))
    with_it = sum(len(staff_of(index, True, 5_000, 90)) for index in range(6))
    assert with_it < without


def test_the_same_shop_gives_the_same_days_again() -> None:
    one, two = (
        run_stores(run_id="worn", scenarios=[world_store(42, 1, FIRST, 40, options)])
        for options in [replace(OFF, steady_hours=True, tired_owner=True)] * 2
    )
    assert [log.shifts for log, _ in one] == [log.shifts for log, _ in two]
