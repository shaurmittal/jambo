"""One person who wants two things, and comes again when both were gone.

What becomes of two wishes on one day is in test_sim_demand.py, and who comes again for one wish in
test_sim_comes_again.py. This is where the two meet. Generated stores with both are tested in
tests/integration/test_sim_baskets_with_others.py.
"""

from dataclasses import replace
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, DAY_TWO, SIZE_8, SIZE_9
from test_sim_comes_again import box, office
from test_sim_demand import WrittenDemand, two_wishes
from test_sim_memory import WrittenMemory
from test_sim_weekly import boot_store, save

from jambo_ml.simulate.assembly import WorldHope
from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import AgainDemand, DayDemand, StoreScenario
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.hidden import HiddenLog, demand_totals
from jambo_ml.simulate.storage.parquet import read_hidden
from jambo_ml.simulate.truth import daily_true_demand, weekly_true_demand
from jambo_ml.simulate.world.comes_again import ComesAgain

SEED = 42


class SeenHope(WorldHope):
    """The world's own, and a test can look into it after the run."""

    def fresh(self) -> "SeenHope":
        return self


# Everybody who is let down is back on the next day, once.
ALWAYS = ComesAgain(share=1.0, names=0.0, gap_days=1, longest_days=60, most_times=1)


def one_person(size_9: int, size_8: int = 0, *, anyway: bool) -> StoreScenario:
    """They want both sizes on the first day. On the second a box brings many of each."""
    wants = two_wishes(SIZE_8, SIZE_9, anyway=anyway)
    boxes = (box(DAY_TWO, 5, SIZE_8), box(DAY_TWO, 5, SIZE_9))
    return replace(
        boot_store(days=7, units=(size_8, size_9), requests=()),
        demand=WrittenDemand({DAY_ONE: DayDemand(3, (wants,))}),
        memory=WrittenMemory(),
        hope=SeenHope(SEED, "store-0", ALWAYS),
        back_office=office({DAY_TWO: boxes}),
    )


def got(hidden: HiddenLog) -> list[tuple[str, str | None]]:
    return [(row.event_id, row.fulfilled_variant) for row in hidden.outcomes]


@pytest.mark.parametrize("anyway", [False, True], ids=["unspoken", "asked"])
def test_who_gets_neither_is_one_person_and_comes_again_for_the_first_thing(
    anyway: bool, tmp_path: Path
) -> None:
    scenario = one_person(0, anyway=anyway)
    run_dir = save(tmp_path, scenario)
    hidden = read_hidden(run_dir)
    second = [("g1/2", None)] if anyway else []
    assert got(hidden) == [("g1", None), *second, ("g1/again-1", SIZE_8)]
    assert [wish.event_id for wish in hidden.unspoken_wishes] == ([] if anyway else ["g1/2"])
    # One of three visitors asked, and the next day it was one of one.
    assert [(row.visits, row.requests) for row in hidden.traffic][:3] == [(3, 1), (1, 1), (0, 0)]

    # The memory hears of one person, and of nobody new on the day they are back.
    assert scenario.memory.told == [(1, 1, 0), *[(0, 0, 0)] * 6]
    assert (scenario.hope.waiting, scenario.hope.wanted) == ((), {})

    # The demand has each thing that was asked for once, on the first day.
    wishes = 1 + anyway
    totals = demand_totals(hidden.outcomes)
    assert sum(totals.first_choice_demand.values()) == totals.walk_aways == wishes
    (week,) = weekly_true_demand(run_dir).to_dicts()
    assert (week["first_choice_requests"], week["left_with_nothing"]) == (wishes, wishes)
    days = daily_true_demand(run_dir, level="style_color")["first_choice_requests"]
    assert days.to_list() == [wishes, 0, 0, 0, 0, 0, 0]
    measured = measure_run(run_dir).hidden
    assert (measured.requests, measured.walk_aways) == (wishes, wishes)
    assert (measured.people_who_came_again, measured.people_who_then_bought) == (1, 1)
    assert measured.conversion == 2 / 4  # of people


@pytest.mark.parametrize(
    ("size_8", "size_9", "anyway", "asked"),
    [
        (1, 0, False, [("g1", SIZE_8), ("g1/2", None)]),
        (0, 1, True, [("g1", None), ("g1/2", SIZE_9)]),
        (1, 1, False, [("g1", SIZE_8), ("g1/2", SIZE_9)]),
    ],
    ids=["only the first", "only the second", "both"],
)
def test_who_gets_one_of_the_two_is_not_let_down_and_does_not_come_again(
    size_8: int, size_9: int, anyway: bool, asked: list[tuple[str, str | None]], tmp_path: Path
) -> None:
    scenario = one_person(size_9, size_8, anyway=anyway)
    hidden = read_hidden(save(tmp_path, scenario))
    assert got(hidden) == asked
    assert scenario.memory.told == [(1, 0, 0), *[(0, 0, 0)] * 6]


def test_who_comes_again_and_finds_it_gone_again_is_not_counted_again(tmp_path: Path) -> None:
    twice = SeenHope(SEED, "store-0", replace(ALWAYS, most_times=2))
    scenario = replace(one_person(0, anyway=False), hope=twice, back_office=None)
    hidden = read_hidden(save(tmp_path, scenario))
    assert got(hidden) == [("g1", None), ("g1/again-1", None), ("g1/again-2", None)]
    assert len(hidden.unspoken_wishes) == 1
    assert scenario.memory.told == [(1, 1, 0), *[(0, 0, 0)] * 6]


def test_who_comes_again_with_a_second_wish_is_refused(tmp_path: Path) -> None:
    class KeepsBoth(SeenHope):
        def who_comes_again(self, day: BusinessDay, demand: DayDemand) -> AgainDemand:
            said = super().who_comes_again(day, demand)
            if not said.again:
                return said
            (back,) = said.demand.requests
            more = replace(two_wishes(SIZE_8, SIZE_9).second, request_id="more", at=back.at)
            return replace(said, demand=DayDemand(1, (replace(back, second=more),)))

    scenario = replace(one_person(0, anyway=False), hope=KeepsBoth(SEED, "store-0", ALWAYS))
    with pytest.raises(ValueError, match="who come again"):
        save(tmp_path, scenario)
