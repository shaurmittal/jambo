"""People who come because the owner wrote to them: what the runtime does with them.

The people here are written by hand. The world's own are tested in tests/integration/.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import date
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, DAY_TWO, SIZE_8, at, two_size_store
from test_sim_back_office import WrittenOffice, normal_morning
from test_sim_demand import WrittenDemand
from test_sim_memory import WrittenMemory
from test_sim_weekly import boot_store, save

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import DayDemand, Request, StoreScenario, TryOn
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.hidden import WonBack
from jambo_ml.simulate.storage.parquet import read_hidden
from jambo_ml.simulate.truth import who_set_out

WON = f"{DAY_TWO}/won/1"


@dataclass
class Crowd(WrittenDemand):
    """The day's own shoppers from a table, and more of them when it is asked for more."""

    more: DayDemand = field(default_factory=lambda: DayDemand(3, (wish(WON, 13),)))
    asked_for_more: list[tuple[date, float]] = field(default_factory=list)

    def more_requests(
        self, day: BusinessDay, discount_bps: Mapping[str, int], share: float
    ) -> DayDemand:
        self.asked_for_more.append((day.day, share))
        return self.more


def wish(name: str, hour: int, day: date = DAY_TWO) -> Request:
    return Request(name, at(day, hour), SIZE_8)


def store(share: float = 0.1, days: int = 3, **changes: object) -> StoreScenario:
    """Two people want a size 8 on each day, and on the second day the owner's cards bring more."""
    by_day = {
        day: DayDemand(5, tuple(wish(f"{day}/{n}", 11 + n, day) for n in range(2)))
        for day in (DAY_ONE, DAY_TWO, DAY_THREE)
    }
    office = WrittenOffice({DAY_TWO: normal_morning(more_visits=share)})
    plain = two_size_store(requests=(), days=days, size_8_units=4)
    demand = changes.pop("demand", None) or Crowd(by_day)
    return replace(plain, adjustments=(), demand=demand, back_office=office, **changes)


def run(scenario: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=[scenario], code_revision="test")


def traffic(result: RunResult) -> list[tuple[int, int]]:
    return [(row.visits, row.requests) for row in result.hidden.traffic]


def test_they_are_shoppers_like_all_others_and_counted_apart() -> None:
    result = run(store())
    assert traffic(result) == [(5, 2), (8, 3), (5, 2)]
    (row,) = result.hidden.won_back
    assert isinstance(row, WonBack)
    assert (row.day, row.visits, row.requests) == (DAY_TWO, 3, 1)
    # There were four units. The one who was won back takes nothing from those who came before.
    got = {row.event_id: row.fulfilled_variant for row in result.hidden.outcomes}
    assert list(got) == [
        f"{DAY_ONE}/0", f"{DAY_ONE}/1", f"{DAY_TWO}/0", f"{DAY_TWO}/1", WON,
        f"{DAY_THREE}/0", f"{DAY_THREE}/1",
    ]  # fmt: skip
    assert [variant is not None for variant in got.values()] == [True] * 4 + [False] * 3


def test_the_demand_is_only_asked_for_more_when_the_owner_does_something() -> None:
    quiet, busy = store(share=0.0), store()
    result = run(quiet)
    assert quiet.demand.asked_for_more == []
    assert result.hidden.won_back == ()
    run(busy)
    assert busy.demand.asked_for_more == [(DAY_TWO, 0.1)]


def test_a_day_on_which_nobody_came_for_it_has_no_row() -> None:
    demand = replace(store().demand, more=DayDemand(0))
    assert run(store(demand=demand)).hidden.won_back == ()


def test_nobody_comes_on_a_day_the_store_is_shut() -> None:
    demand = Crowd({DAY_ONE: DayDemand(0)})
    result = run(store(demand=demand, closed_days=frozenset({DAY_TWO})))
    assert demand.asked_for_more == []
    assert result.hidden.won_back == ()


def test_they_do_not_stay_at_home_but_the_memory_hears_of_them() -> None:
    """Who stays at home is said of the day's own people, by the number of their visit."""
    memory = WrittenMemory(frozenset({f"{DAY_TWO}/0", WON}))
    result = run(store(memory=memory))
    assert traffic(result)[1] == (8 - 2, 2)
    assert [(row.visits, row.requests) for row in result.hidden.won_back] == [(3, 1)]
    assert [asked for asked, _, _ in memory.told] == [2, 2, 2]


def test_who_set_out_is_without_them(tmp_path: Path) -> None:
    def people(name: str, share: float) -> object:
        scenario = store(share)
        boots = boot_store(days=3, units=(4, 1), requests=())
        saved = replace(boots, demand=scenario.demand, back_office=scenario.back_office)
        return who_set_out(save(tmp_path / name, saved))

    assert people("with", 0.1).equals(people("without", 0.0))


@pytest.mark.parametrize("share", [-0.1, float("nan"), float("inf"), "much"])
def test_an_impossible_share_is_refused(share: object) -> None:
    with pytest.raises(ValueError, match="more visits"):
        run(store(share))


def test_a_visit_that_only_tries_something_on_is_one_of_them() -> None:
    demand = replace(
        store().demand,
        more=DayDemand(1, (), (TryOn(f"{DAY_TWO}/won/2", at(DAY_TWO, 14), SIZE_8),)),
    )
    result = run(store(demand=demand))
    assert [(row.visits, row.requests) for row in result.hidden.won_back] == [(1, 0)]
    assert [row.visit_id for row in result.hidden.tried_on] == [f"{DAY_TWO}/won/2"]


def test_the_table_has_a_file_only_when_it_has_a_row(tmp_path: Path) -> None:
    boots = boot_store(days=3, units=(4, 1), requests=())
    with_it = replace(boots, demand=store().demand, back_office=store().back_office)
    for name, scenario, rows in (("with", with_it, 1), ("without", boots, 0)):
        run_dir = save(tmp_path / name, scenario)
        assert len(read_hidden(run_dir).won_back) == rows
        assert bool(list(run_dir.rglob("*won_back*"))) == bool(rows)


def test_the_report_counts_them_apart(tmp_path: Path) -> None:
    boots = boot_store(days=3, units=(4, 1), requests=())
    with_it = replace(boots, demand=store().demand, back_office=store().back_office)
    for name, scenario, counts in (("with", with_it, (3, 1)), ("without", boots, (None, None))):
        true = measure_run(save(tmp_path / name, scenario)).hidden
        assert (true.visits_won_back, true.requests_won_back) == counts
