"""Shoppers who ask for another size right after their refund: what the runtime does then.

The answers here are written by hand. The world's own are tested in tests/integration/. One boot in
sizes 8 and 9. Somebody buys on the first day and is back on the second, two hours after opening.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import timedelta
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, DAY_TWO, SIZE_8, SIZE_9, at
from test_sim_comes_again import WrittenHope
from test_sim_demand import WrittenDemand
from test_sim_memory import WrittenMemory
from test_sim_weekly import SIZE_10, boot_store, save

from jambo_ml.simulate.core.interfaces import (
    DayDemand,
    LateEntry,
    Request,
    ReturnVisit,
    StoreScenario,
)
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.hidden import (
    RequestOutcome,
    demand_totals,
    is_asked_again,
    is_first_ask,
)
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.truth import daily_true_demand, weekly_true_demand

UNWORN = ReturnVisit(timedelta(hours=2), sellable=True, reason="unworn")
WORN = ReturnVisit(timedelta(hours=2), sellable=False, reason="worn")
BACK_AT = at(DAY_TWO, 12)
BUYS = Request("r1", at(DAY_ONE, 11), SIZE_8, return_after_days=1)
SWAP = "r1/exchange"


@dataclass
class WrittenExchanges:
    """Whoever is named asks for that size. It notes all that it hears."""

    answers: Mapping[str, str] = field(default_factory=lambda: {"r1": SIZE_9})
    heard: list[tuple[str, str, str]] = field(default_factory=list)

    def asks_instead(self, request_id: str, came_for: str, bought: str) -> str | None:
        self.heard.append((request_id, came_for, bought))
        return self.answers.get(request_id)


def store(
    swaps: WrittenExchanges | None,
    *requests: Request,
    units: tuple[int, int] = (1, 1),
    visit: ReturnVisit = UNWORN,
    **changes: object,
) -> StoreScenario:
    requests = requests or (BUYS,)
    wishes = [wish for one in requests for wish in (one, one.second) if wish is not None]
    visits = {wish.request_id: visit for wish in wishes if wish.return_after_days is not None}
    plain = boot_store(days=3, units=units, requests=requests)
    return replace(plain, return_visits=visits, exchanges=swaps, **changes)


def run(scenario: StoreScenario) -> RunResult:
    result = run_batch(run_id="run-1", seed=1, scenarios=[scenario], code_revision="test")
    assert reconcile(result.observed, result.hidden) == ()
    return result


def outcomes(result: RunResult) -> list[tuple[str, str, str | None]]:
    return [(r.event_id, r.first_choice, r.fulfilled_variant) for r in result.hidden.outcomes]


def test_who_brings_a_pair_back_can_ask_for_another_size_right_after_the_refund() -> None:
    swaps = WrittenExchanges()
    result = run(store(swaps))
    assert swaps.heard == [("r1", SIZE_8, SIZE_8)]
    first, swap = result.hidden.outcomes
    assert (swap.event_id, swap.at, swap.first_choice, swap.fulfilled_variant) == (
        SWAP,
        BACK_AT,
        SIZE_9,
        SIZE_9,
    )
    assert (swap.alternatives, swap.return_after_days) == ((), None)
    # In the store's records it is a refund and a sale, and nothing says that they go together.
    (back,), (bought, taken) = result.observed.returns, result.observed.sales
    assert (back.variant_id, back.sale_id, back.at) == (SIZE_8, bought.event_id, BACK_AT)
    assert (taken.event_id, taken.variant_id, taken.at) == (swap.sale_event_id, SIZE_9, BACK_AT)
    assert back.sequence < taken.sequence
    assert taken.paid_cents == back.refund_cents == 12000
    shelf = {(row.day, row.variant_id): row.physical_units for row in result.hidden.balances}
    assert (shelf[DAY_TWO, SIZE_8], shelf[DAY_TWO, SIZE_9]) == (1, 0)


def test_everything_but_the_ask_is_what_it_was_without_it() -> None:
    without, unheard = run(store(None)), run(store(WrittenExchanges({})))
    assert (without.observed, without.hidden) == (unheard.observed, unheard.hidden)
    with_it = run(store(WrittenExchanges()))
    assert with_it.observed.returns == without.observed.returns
    assert with_it.hidden.outcomes[:-1] == without.hidden.outcomes


def test_who_does_not_get_the_other_size_leaves_with_their_money() -> None:
    result = run(store(WrittenExchanges(), units=(1, 0)))
    assert outcomes(result)[-1] == (SWAP, SIZE_9, None)
    assert len(result.observed.returns) == len(result.observed.sales) == 1


def test_who_brings_a_worn_pair_back_only_wants_their_money() -> None:
    swaps = WrittenExchanges()
    result = run(store(swaps, visit=WORN))
    assert swaps.heard == [] and len(result.hidden.outcomes) == len(result.observed.returns) == 1


def test_it_hears_what_they_came_for_and_what_they_took() -> None:
    """They came for a 9 that was gone and left with an 8. A 9 is still not there."""
    swaps = WrittenExchanges()
    result = run(
        store(swaps, replace(BUYS, first_choice=SIZE_9, alternatives=(SIZE_8,)), units=(1, 0))
    )
    assert swaps.heard == [("r1", SIZE_9, SIZE_8)]
    assert outcomes(result) == [("r1", SIZE_9, SIZE_8), (SWAP, SIZE_9, None)]


def test_what_one_brings_back_is_there_for_the_next() -> None:
    """The second comes back an hour later, for the size that the first one brought back."""
    also = Request("r2", at(DAY_ONE, 12), SIZE_9, return_after_days=1)
    scenario = store(WrittenExchanges({"r1": SIZE_9, "r2": SIZE_8}), BUYS, also)
    later = replace(UNWORN, after_opening=timedelta(hours=3))
    result = run(replace(scenario, return_visits={"r1": UNWORN, "r2": later}))
    assert outcomes(result)[2:] == [(SWAP, SIZE_9, None), ("r2/exchange", SIZE_8, SIZE_8)]


def test_a_second_wish_can_be_exchanged_by_itself() -> None:
    both = replace(BUYS, second=Request("r1/2", BUYS.at, SIZE_9, return_after_days=2))
    swaps = WrittenExchanges({"r1/2": SIZE_8})
    result = run(store(swaps, both))
    assert [name for name, _, _ in swaps.heard] == ["r1", "r1/2"]
    assert outcomes(result)[-1] == ("r1/2/exchange", SIZE_8, SIZE_8)
    assert result.hidden.outcomes[-1].at == at(DAY_THREE, 12)


def test_the_new_sale_can_be_keyed_in_late_like_any_other() -> None:
    late = LateEntry(timedelta(minutes=5), "till was down")
    wants = WrittenDemand({DAY_ONE: DayDemand(3, (BUYS,))})
    scenario = store(WrittenExchanges(), requests=(), demand=wants, late_entries={SWAP: late})
    result = run(replace(scenario, return_visits={"r1": UNWORN}))
    sale = next(row for row in result.observed.sales if row.variant_id == SIZE_9)
    assert (sale.at, sale.available_at) == (BACK_AT, at(DAY_THREE, 10, 5))
    (entry,) = result.hidden.late_entries
    assert (entry.at, entry.observed_event_id) == (BACK_AT, sale.event_id)


@pytest.mark.parametrize("size_9", [0, 1])
def test_they_are_no_new_person_and_no_other_rule_hears_of_them(size_9: int) -> None:
    memory, hope = WrittenMemory(), WrittenHope({})
    wants = WrittenDemand({DAY_ONE: DayDemand(3, (BUYS,)), DAY_TWO: DayDemand(4, ())})
    scenario = store(WrittenExchanges(), requests=(), units=(1, size_9), demand=wants)
    scenario = replace(scenario, return_visits={"r1": UNWORN}, memory=memory, hope=hope)
    result = run(scenario)
    assert outcomes(result)[-1][0] == SWAP
    assert [(day.visits, day.requests) for day in result.hidden.traffic][:2] == [(3, 1), (4, 0)]
    assert memory.told == [(1, 0, 0), (0, 0, 0), (0, 0, 0)]
    assert [let_down for _, let_down, _ in hope.told] == [(), (), ()]


@pytest.mark.parametrize("asks", [SIZE_8, SIZE_10, "slipper-red-9"])
def test_an_answer_that_is_no_other_size_of_that_shoe_is_refused(asks: str) -> None:
    other = boot_store(
        days=3, requests=(BUYS,), size_10_launch=DAY_ONE, size_10_style="another boot"
    )
    swaps = WrittenExchanges({"r1": asks})
    with pytest.raises(ValueError, match="r1/exchange"):
        run(replace(other, return_visits={"r1": UNWORN}, exchanges=swaps))


# --- How it counts ---


@pytest.mark.parametrize(
    ("name", "first", "again"),
    [
        ("d/visit-1", True, False),
        ("d/visit-1/2", True, False),
        ("d/visit-1/again-1", False, True),
        ("d/visit-1/exchange", False, False),
        ("d/visit-1/2/exchange", False, False),
        ("d/visit-1/again-2/exchange", False, False),
        ("d2/waited/d/visit-1", True, False),
        ("d2/waited/d/visit-1/exchange", False, False),
    ],
)
def test_the_id_says_who_is_nobody_new(name: str, first: bool, again: bool) -> None:
    assert (is_first_ask(name), is_asked_again(name)) == (first, again)


@pytest.mark.parametrize("size_9", [0, 1])
def test_it_is_a_demand_of_that_day_and_no_first_choice(size_9: int, tmp_path: Path) -> None:
    run_dir = save(tmp_path, store(WrittenExchanges(), units=(1, size_9), days=7))
    days = daily_true_demand(run_dir, level="variant")
    asked = {
        (series.split("|")[-1], day): (first, exchange)
        for series, day, first, exchange in days.select(
            "series_id", "date", "first_choice_requests", "exchange_requests"
        ).iter_rows()
        if first or exchange
    }
    assert asked == {(SIZE_8, DAY_ONE): (1, 0), (SIZE_9, DAY_TWO): (0, 1)}
    (week,) = weekly_true_demand(run_dir).to_dicts()
    assert (week["first_choice_requests"], week["got_first_choice"]) == (1, 1)
    assert (week["left_with_nothing"], week["exchange_requests"]) == (0, 1)

    report = measure_run(run_dir)
    hidden = report.hidden
    assert (hidden.requests, hidden.unmet_first_choices) == (1, 0)
    assert (hidden.asked_for_an_exchange, hidden.got_the_exchange) == (1, size_9)
    assert hidden.people_who_came_again is None
    assert "| Brought it back and asked for another size | 1 |" in report.to_markdown()


def test_the_totals_of_a_run_leave_it_out() -> None:
    result = run(store(WrittenExchanges(), units=(1, 0)))
    rows: tuple[RequestOutcome, ...] = result.hidden.outcomes
    assert [row.first_ask for row in rows] == [True, False]
    totals = demand_totals(rows)
    assert (totals.first_choice_demand, totals.unmet_first_choices) == ({SIZE_8: 1}, 0)


def test_a_run_without_it_says_nothing_of_it(tmp_path: Path) -> None:
    run_dir = save(tmp_path, store(None))
    report = measure_run(run_dir)
    assert report.hidden.asked_for_an_exchange is report.hidden.got_the_exchange is None
    assert "another size" not in report.to_markdown()
    assert daily_true_demand(run_dir, level="variant")["exchange_requests"].sum() == 0
