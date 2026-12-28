"""Shoppers who stay at home: what the runtime tells their memory, and what it does with the answer.

The memory here is written by hand. The world's own is tested in tests/integration/.
"""

from dataclasses import dataclass, field, replace
from datetime import date, timedelta

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, DAY_TWO, SIZE_8, at, two_size_store
from test_sim_demand import WrittenDemand

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import DayDemand, Request, StoreScenario, TryOn
from jambo_ml.simulate.core.run import RunResult, run_batch

DAYS = (DAY_ONE, DAY_TWO, DAY_THREE)


@dataclass
class WrittenMemory:
    """Keeps the named shoppers at home, and one who only looks. It notes what it was told."""

    at_home: frozenset[str] = frozenset()
    told: list[tuple[int, int, int]] = field(default_factory=list)

    def fresh(self) -> "WrittenMemory":
        return self

    def who_comes(self, day: BusinessDay, demand: DayDemand) -> DayDemand:
        came = tuple(r for r in demand.requests if r.request_id not in self.at_home)
        gone = len(demand.requests) - len(came)
        return DayDemand(demand.visits - gone - (gone > 0), came)

    def after_close(self, *, asked: int, disappointed: int, stayed_away: int) -> None:
        self.told.append((asked, disappointed, stayed_away))


def shoppers(day: date, count: int) -> DayDemand:
    """Everybody wants size 8. The store has two of them."""
    made = tuple(Request(f"{day}/{n}", at(day, 11 + n), SIZE_8) for n in range(count))
    return DayDemand(visits=count + 5, requests=made)


def store(memory: WrittenMemory | None, **changes: object) -> StoreScenario:
    demand = WrittenDemand({DAY_ONE: shoppers(DAY_ONE, 3), DAY_THREE: shoppers(DAY_THREE, 2)})
    plain = two_size_store(requests=(), days=3, size_8_units=2)
    return replace(plain, adjustments=(), demand=demand, memory=memory, **changes)


def run(scenario: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=[scenario], code_revision="test")


def test_it_hears_how_every_day_went_also_a_closed_one() -> None:
    memory = WrittenMemory(frozenset({f"{DAY_THREE}/1"}))
    run(store(memory, closed_days=frozenset({DAY_TWO})))
    # Two of the three found their size on the first day. On the third day one stayed at home.
    assert memory.told == [(3, 1, 0), (0, 0, 0), (1, 1, 1)]


def test_who_stays_at_home_is_only_in_the_table_of_those_who_did() -> None:
    result = run(store(WrittenMemory(frozenset({f"{DAY_ONE}/0"}))))
    home = [(row.day, row.visits, row.requests) for row in result.hidden.stayed_home]
    assert home == [(DAY_ONE, 2, 1), (DAY_TWO, 0, 0), (DAY_THREE, 0, 0)]
    came = [(row.day, row.visits, row.requests) for row in result.hidden.traffic]
    assert came == [(DAY_ONE, 6, 2), (DAY_TWO, 0, 0), (DAY_THREE, 7, 2)]
    # The others keep their names, and the first of them now finds a pair.
    names = [row.event_id for row in result.hidden.outcomes]
    assert names == [f"{DAY_ONE}/1", f"{DAY_ONE}/2", f"{DAY_THREE}/0", f"{DAY_THREE}/1"]
    assert [row.fulfilled_variant for row in result.hidden.outcomes] == [SIZE_8, SIZE_8, None, None]


def test_a_memory_that_keeps_nobody_at_home_changes_no_other_table() -> None:
    with_it, without = run(store(WrittenMemory())), run(store(None))
    assert with_it.observed == without.observed
    assert replace(with_it.hidden, stayed_home=()) == without.hidden
    assert without.hidden.stayed_home == ()


def test_a_memory_that_brings_somebody_in_is_refused() -> None:
    @dataclass
    class Crowd(WrittenMemory):
        def who_comes(self, day: BusinessDay, demand: DayDemand) -> DayDemand:
            stranger = Request("stranger", day.opens_at + timedelta(hours=1), SIZE_8)
            return DayDemand(demand.visits, (*demand.requests, stranger)[-demand.visits :])

    with pytest.raises(ValueError, match="somebody came who was never made"):
        run(store(Crowd()))


def test_a_memory_that_brings_in_somebody_who_only_tries_on_is_refused() -> None:
    @dataclass
    class Crowd(WrittenMemory):
        def who_comes(self, day: BusinessDay, demand: DayDemand) -> DayDemand:
            stranger = TryOn("stranger", day.opens_at + timedelta(hours=1), SIZE_8)
            return DayDemand(demand.visits, demand.requests, (stranger,) * (demand.visits > 0))

    with pytest.raises(ValueError, match="somebody came who was never made"):
        run(store(Crowd()))
