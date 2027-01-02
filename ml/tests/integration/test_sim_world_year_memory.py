"""The runtime remembers the year before the last weeks by the store's records (YEAR-MEMORY.md)."""

from collections import Counter, defaultdict
from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.interfaces import Visible
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.buying import Line
from jambo_ml.simulate.world.catalog import Variant
from jambo_ml.simulate.world.year_memory import YearMemory

SEED, FIRST, DAYS = 42, date(2026, 1, 5), 150
ON, OFF = replace(REBUILT, year_memory=True), replace(REBUILT, year_memory=False)
SHOP = 3  # a small one, which is quick to run
YEAR = 100  # of days here, so that the oldest evenings are forgotten within the run


def run(options: WorldOptions, rule: YearMemory | None = None) -> tuple:
    scenario = world_store(SEED, SHOP, FIRST, DAYS, options)
    if rule is not None:
        scenario.back_office.year_memory = rule
    ((observed, _),) = run_stores(run_id="x", scenarios=[scenario])
    return scenario.back_office, observed


def test_it_is_off_and_needs_all_year_shoes() -> None:
    assert not WorldOptions().year_memory
    with pytest.raises(ValueError, match="year_memory is about"):
        WorldOptions(year_memory=True)


def test_the_setting_gives_each_owner_their_own_way() -> None:
    drawn = set()
    for index in range(6):
        scenario = world_store(SEED, index, FIRST, 7, ON)
        weeks = scenario.back_office.year_memory.weeks
        assert scenario.source["resolved"]["year_memory"] == {"weeks": weeks}
        drawn.add(weeks)
    assert len(drawn) > 3
    assert world_store(SEED, 0, FIRST, 7, OFF).back_office.year_memory is None


def test_an_owner_who_never_looks_changes_nothing() -> None:
    (_, was), (_, now) = run(OFF), run(ON, YearMemory(None))
    assert was.sales == now.sales
    assert was.purchase_orders == now.purchase_orders


@pytest.fixture(scope="module")
def told() -> tuple[WorldBackOffice, object, dict]:
    """A run, its tables, and what every line of every evening remembered."""
    line, found = WorldBackOffice._line, {}

    def watched(
        office: WorldBackOffice, row: Variant, today: date, visible: Visible, *more: object
    ) -> Line:
        asked = line(office, row, today, visible, *more)
        all_year = (row.style_id, row.color) not in office._seasons_begin
        rule, office.buying_rule = office.buying_rule, "weeks_of_stock"
        simple = office._before(row)
        office.buying_rule = rule
        found[today, row.variant_id] = asked.before, all_year, simple
        return asked

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("jambo_ml.simulate.assembly_back_office.YEAR_DAYS", YEAR)
        patch.setattr(WorldBackOffice, "_line", watched)
        return *run(ON, YearMemory(8.0)), found


def test_it_is_what_the_records_say_of_the_days_before(told: tuple) -> None:
    """Counted again from the exported tables, for every line of every evening."""
    office, observed, lines = told
    looks_back = office.policy.habits.look_back_days
    sold: defaultdict[str, Counter[date]] = defaultdict(Counter)
    for sale in observed.sales:
        sold[sale.variant_id][sale.day] += sale.units
    there = defaultdict(set)
    for shot in observed.snapshots:
        if shot.recorded_units > 0:
            there[shot.variant_id].add(shot.day)
    launch = {row.variant_id: row.launch for row in office.rows}
    kinds: Counter[str] = Counter()
    for (today, name), (before, all_year, _) in lines.items():
        last = today - timedelta(days=looks_back)
        since = max(FIRST, today - timedelta(days=YEAR - 1))
        days = (last - max(since, launch[name])).days + 1
        if not all_year:
            assert before is None
            kinds["seasonal"] += 1
            continue
        evenings = sum(since <= day <= last and day >= launch[name] for day in there[name])
        if days < 1 or not evenings:
            assert before is None, (today, name, launch[name], sorted(there[name])[:5])
            kinds["nothing yet"] += 1
            continue
        units = sum(n for day, n in sold[name].items() if since <= day <= last)
        assert (before.sold, before.evenings, before.days) == (units, evenings, days)
        assert before.counts_as == min(56, evenings)
        kinds["forgets" if since > FIRST else "remembers all"] += 1
    assert len(kinds) == 4 and min(kinds.values()) > 100, kinds


def test_a_simple_rule_in_the_owners_place_has_no_memory(told: tuple) -> None:
    assert all(simple is None for _, _, simple in told[2].values())
