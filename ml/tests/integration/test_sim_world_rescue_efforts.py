"""Owners who come to `ask for time` and `win back` by themselves, with the setting rescues.

What each effort does is in test_sim_world_asks_for_time.py and test_sim_world_wins_back.py, on days
that a test chose. Here the owner chooses.
"""

from collections.abc import Mapping
from dataclasses import replace
from datetime import date, timedelta

import pytest
from test_sim_world_rescues import (
    ALL,
    COSTS,
    MONDAY,
    ON,
    RULE,
    SEED,
    by_hand,
    live,
    source,
    steps_of,
    tried,
)

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.core.run import RunResult
from jambo_ml.simulate.world.asks_for_time import LANDLORD, asks_for_time, more_days
from jambo_ml.simulate.world.rescues import weekly_cents

DAY = timedelta(days=1)
# With seed 42. The owner of store 197 writes to the shoppers for 16 days, and some come for it. The
# one of store 88 asks the landlord while nothing is owed, and hears yes.
WRITES, HEARS_YES = 197, 88


def resolved(index: int) -> Mapping[str, object]:
    return source(index, ON)["resolved"]


def day_of(result: RunResult, effort: str, step: str) -> date:
    return next(day for day, name, what in tried(result) if (name, what) == (effort, step))


def test_what_an_owner_begins_tonight_is_paid_and_felt_from_tomorrow_on() -> None:
    result, rule = live(WRITES, ON, 150), resolved(WRITES)["wins_back"]
    began, stopped = (day_of(result, "win back", step) for step in ("begins", "ends"))
    assert (began, stopped) == (date(2026, 3, 2), date(2026, 3, 18))
    bills = [p for p in result.observed.postings if p.reference.startswith("events/win-back/")]
    owed = [p for p in bills if p.kind == "invoice"]
    # It stopped before a second month began.
    assert [(p.day, p.cents) for p in owed] == [(began + DAY, rule["cost_cents"])]
    days = {row.day for row in result.hidden.won_back}
    assert days
    assert began < min(days)
    assert stopped < max(days) <= stopped + rule["fades_days"] * DAY
    # The store has rung up what they bought, and no line of its own says who came for the cards.
    assert any("/won/" in row.event_id and row.fulfilled_variant for row in result.hidden.outcomes)
    assert "/won/" not in repr(result.observed)


def test_a_landlord_who_says_yes_waits_for_the_next_rent_and_no_longer() -> None:
    result = live(HEARS_YES, ON, 120)
    store_id, asked = f"store-{HEARS_YES}", day_of(result, "ask for time", "begins")
    assert asked == date(2026, 1, 19)
    rule = asks_for_time(SEED, store_id)
    days = more_days(SEED, store_id, rule, LANDLORD, asked, late=[], last_asked=None)
    assert days == 17
    rents = {p.reference: p.day for p in result.observed.postings if p.kind == "payment"}
    paid = [day for name, day in rents.items() if name.startswith("landlord/")]
    january, february, march, *_ = [
        p.due_day
        for p in result.observed.postings
        if p.kind == "invoice" and p.reference.startswith("landlord/")
    ]
    assert january < asked < february
    assert paid[:3] == [january, february + days * DAY, march]


def test_a_bill_that_was_put_off_is_not_late_in_the_owners_eyes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Else an owner who heard yes would think the shop as badly off as before."""
    monkeypatch.setattr(assembly_back_office, "more_days", lambda *_, **__: 15)
    # Only a rent on the first of the month, and never the money for it.
    costs = replace(COSTS, rent_cents=100_000, wages_cents=0)
    rule = replace(RULE, short_weeks=0.0, bad_looks=None, efforts=("ask for time",))
    seen, evenings = by_hand(monkeypatch, rule, 51, fixed_costs=costs, opening_cash=5000)
    assert steps_of(evenings) == [(30, "ask for time", "begins")]
    a_week = weekly_cents(costs)
    assert [(day - MONDAY).days for day, *_ in seen] == [10, 20, 30, 40, 50]
    late = -95_000 / a_week
    # The new day is 45 days after the first, so the rent is late again at the last look.
    assert [weeks for _, weeks, _ in seen] == [5000 / a_week] * 2 + [late, 5000 / a_week, late]


@pytest.mark.parametrize("index", [WRITES, HEARS_YES])
def test_with_every_setting_on_the_same_scenario_gives_the_same_run(index: int) -> None:
    assert live(index, ALL, 90) == live(index, ALL, 90)
