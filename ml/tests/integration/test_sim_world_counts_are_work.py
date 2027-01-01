"""Counts that cost hours, can be wrong, and are made weekly of the best shoes, in a run."""

from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache

import pytest

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.run import run_batch
from jambo_ml.simulate.core.store_run import RECOUNT
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.counts_are_work import CountsAreWork
from jambo_ml.simulate.world.stock_counts import StockCounts

MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
OFF = replace(REBUILT, counts_are_work=False)
ON = replace(OFF, counts_are_work=True)
STAFFED, FAMILY = 5, 19  # shops of seed 42. Nobody is paid in the second
# A count of everything on the third evening, 400 sizes a morning, and nothing else.
WHOLE = StockCounts(
    times_a_year=1,
    begins=(MONDAY + 2 * DAY).toordinal() % 365,
    sizes_a_morning=400,
    odd_a_night=0,
    writes_down=0.0,
)
NEVER = replace(WHOLE, times_a_year=0)
WELL = CountsAreWork(pairs_an_hour=300.0, wrong=0.0, weekday=None)


@lru_cache(maxsize=16)
def lived(index: int, counts: StockCounts, work: CountsAreWork | None, days: int = 30) -> tuple:
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(assembly_back_office, "stock_counts", lambda *_: counts)
        patch.setattr(assembly_back_office, "counts_are_work", lambda *_: work)
        scenario = world_store(42, index, MONDAY, days, OFF if work is None else ON)
        result = run_batch(run_id="run-1", seed=42, scenarios=[scenario], code_revision="test")
    return scenario, result


def counted(result: object) -> dict[date, set[str]]:
    causes = {
        row.observed_event_id for row in result.hidden.adjustment_causes if row.cause == RECOUNT
    }
    found = defaultdict(set)
    for row in result.observed.adjustments:
        if row.event_id in causes:
            found[row.day].add(row.variant_id)
    return found


def paid_for_counts(result: object) -> int:
    return sum(
        row.cents
        for row in result.observed.postings
        if row.kind == "invoice" and row.reference.startswith("staff/count/")
    )


def test_it_is_off_and_needs_somebody_who_counts_and_what_an_hour_costs() -> None:
    assert not WorldOptions().counts_are_work
    for missing in ("stock_counts", "staff_roster"):
        others = {"fixed_costs": True, "stock_counts": True, "staff_roster": True}
        with pytest.raises(ValueError, match="counts_are_work is about"):
            WorldOptions(**others | {missing: False, "counts_are_work": True})


def test_the_manifest_says_what_was_drawn() -> None:
    off, on = (world_store(42, 3, MONDAY, 1, one).source["resolved"] for one in (OFF, ON))
    assert set(on) - set(off) == {"counts_are_work"}
    assert set(on["counts_are_work"]) == {"pairs_an_hour", "wrong", "weekday"}


def test_the_staff_are_paid_for_the_pairs_they_count() -> None:
    _, free = lived(STAFFED, WHOLE, None)
    scenario, result = lived(STAFFED, WHOLE, WELL)
    assert counted(free) == counted(result)  # the same is counted, and somebody is paid for it
    assert paid_for_counts(free) == 0
    hour = scenario.source["resolved"]["staff_roster"]["hour_costs_cents"]
    first = min(counted(result))
    there = {
        row.variant_id: row.physical_units
        for row in result.hidden.balances
        if row.day == first - DAY
    }
    names = set().union(*counted(result).values())
    hours = sum(there.get(name, 0) for name in names) / WELL.pairs_an_hour
    assert paid_for_counts(result) == pytest.approx(hours * hour, rel=0.1)
    assert reconcile(result.observed, result.hidden) == ()


def test_who_counts_twice_as_fast_costs_half() -> None:
    slow, fast = (
        paid_for_counts(lived(STAFFED, WHOLE, replace(WELL, pairs_an_hour=pace))[1])
        for pace in (300.0, 600.0)
    )
    assert fast == pytest.approx(slow / 2, rel=0.02)


def test_nobody_is_paid_in_a_family_shop() -> None:
    _, result = lived(FAMILY, WHOLE, WELL)
    assert counted(result)
    assert paid_for_counts(result) == 0


def test_nobody_is_paid_to_look_up_an_odd_size() -> None:
    _, result = lived(STAFFED, replace(NEVER, odd_a_night=20, writes_down=1.0), WELL)
    assert counted(result)
    assert paid_for_counts(result) == 0


def record_less_shelf(result: object) -> dict[tuple[date, str], int]:
    shelf = {(row.day, row.variant_id): row.physical_units for row in result.hidden.balances}
    return {
        (row.day, row.variant_id): row.recorded_units - shelf[row.day, row.variant_id]
        for row in result.observed.snapshots
        if (row.day, row.variant_id) in shelf
    }


def test_a_count_that_is_wrong_leaves_the_record_wrong() -> None:
    always = replace(WELL, wrong=1.0)
    _, right = lived(STAFFED, WHOLE, WELL)
    _, wrong = lived(STAFFED, WHOLE, always)
    for result, most in ((right, 0.1), (wrong, 1.0)):
        off = record_less_shelf(result)
        shelf = {(r.day, r.variant_id): r.physical_units for r in result.hidden.balances}
        on_the_day = [
            off[day, name]
            for day, names in counted(result).items()
            for name in names
            if (day, name) in off and shelf[day, name]
        ]
        assert len(on_the_day) > 500
        share = sum(gap != 0 for gap in on_the_day) / len(on_the_day)
        assert share < most if most < 1 else share > 0.9
    assert min(row.recorded_units for row in wrong.observed.snapshots) >= -5
    assert reconcile(wrong.observed, wrong.hidden) == ()


def test_an_empty_shelf_is_counted_right() -> None:
    _, result = lived(STAFFED, WHOLE, replace(WELL, wrong=1.0))
    shelf = {(row.day, row.variant_id): row.physical_units for row in result.hidden.balances}
    off = record_less_shelf(result)
    empty = [
        off[day, name]
        for day, names in counted(result).items()
        for name in names
        if (day, name) in off and shelf[day, name] == 0 == shelf.get((day - DAY, name))
    ]
    assert len(empty) > 20
    assert sum(gap != 0 for gap in empty) < 0.02 * len(empty)


def test_the_best_shoes_are_counted_once_a_week() -> None:
    _, result = lived(STAFFED, NEVER, replace(WELL, weekday=2))
    days = {day: names for day, names in counted(result).items() if len(names) > 5}
    assert {day.weekday() for day in days} == {3}  # on the morning after that evening
    assert len(days) == 4
    assert paid_for_counts(result) > 0
    scenario, _ = lived(STAFFED, NEVER, WELL)
    shoe = {row.variant_id: (row.style_id, row.color) for row in scenario.demand.rows}
    sold = defaultdict(int)
    last = max(days)
    for row in result.observed.sales:
        if last - 28 * DAY <= row.day < last:
            sold[shoe[row.variant_id]] += row.units
    best = {shoe[name] for name in days[last]}
    others = [sold[one] for one in sold if one not in best]
    # The owner looks back over some weeks of their own, so it is not the very same list.
    assert sum(sold[one] for one in best) / len(best) > 3 * sum(others) / len(others)


def test_an_owner_without_staff_does_it_in_the_evening() -> None:
    _, without = lived(FAMILY, NEVER, WELL)
    _, result = lived(FAMILY, NEVER, replace(WELL, weekday=2, pairs_an_hour=40.0))
    assert counted(result)
    used = [
        {row.day: row.minutes_used for row in one.hidden.owner_evenings}
        for one in (without, result)
    ]
    first = min(day for day in used[0] if day.weekday() == 2)
    assert used[1][first] > used[0][first]
    names = counted(result)[first + DAY] - counted(without)[first + DAY]
    there = {r.variant_id: r.recorded_units for r in result.observed.snapshots if r.day == first}
    minutes = sum(there[name] for name in names) / 40 * 60
    assert used[1][first] - used[0][first] == pytest.approx(minutes, rel=0.5)
    assert all(row.minutes_used <= row.minutes + 1e-6 for row in result.hidden.owner_evenings)
