"""Hours on the floor reach the till, and hours that nobody could work reach the books."""

from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.observations.hidden import NOT_WON

FIRST = date(2026, 1, 5)
DAYS = 90
OFF = WorldOptions(
    fixed_costs=True, buying=True, staff_roster=True, busy_floor=True, able_staff=True
)
SHOPS = range(6)


@lru_cache
def lived(index: int, thin: bool, cover: bool, half: bool):  # noqa: ANN201
    scenario = world_store(42, index, FIRST, DAYS, replace(OFF, thin_floor=thin, paid_cover=cover))
    if half:
        crew = scenario.crew
        team = replace(crew.team, paid_hours=crew.team.paid_hours / 2)
        scenario = replace(scenario, crew=replace(crew, team=team))
    ((observed, hidden),) = run_stores(run_id="thin", scenarios=[scenario])
    return scenario, observed, hidden


def won(thin: bool, half: bool) -> int:
    """How many were not won over, of all shops."""
    return sum(
        row.why == NOT_WON for n in SHOPS for row in lived(n, thin, False, half)[2].not_served
    )


def test_a_usual_quarter_wins_as_many_and_one_with_half_the_hours_fewer() -> None:
    usual, thin, cut = won(False, False), won(True, False), won(True, True)
    assert thin == pytest.approx(usual, rel=0.12)
    assert cut > 1.15 * thin
    # Without the setting half the hours lose nobody whom somebody helped.
    assert won(False, True) <= usual * 1.05


def test_the_bills_for_cover_are_what_the_hours_cost() -> None:
    bills = 0
    for n in SHOPS:
        scenario, observed, _ = lived(n, False, True, False)
        crew, costs = scenario.crew, scenario.back_office.fixed_costs
        booked = {
            row.day: row.cents
            for row in observed.postings
            if row.kind == "invoice" and row.reference.startswith("staff/cover")
        }
        if not costs.wages_cents:
            continue
        due = {}
        for day in (FIRST + timedelta(days=n) for n in range(DAYS)):
            if (day.toordinal() + costs.payday_phase) % costs.pay_every == 0:
                since = max(FIRST, day - timedelta(days=costs.pay_every - 1))
                if cents := crew.cover_cents(scenario.closed_days, since, day, 10_000):
                    due[day] = cents
        assert booked == due
        bills += len(due)
    assert bills  # few shops: most owners can work what their staff leaves open


def test_whoever_sends_everybody_home_pays_for_what_the_owner_cannot_work() -> None:
    more = 0
    for n in SHOPS:
        crew = lived(n, False, True, False)[0].crew
        month = (frozenset(), FIRST, FIRST + timedelta(days=27))
        usual, nobody = (crew.cover_cents(*month, bps) for bps in (10_000, 0))
        assert nobody >= usual
        assert crew.team.paid_hours or nobody == usual  # a family has nobody to send home
        more += nobody > usual
    assert more
