"""A whole shop with an adviser: what the adviser is given, and what the owner does without it."""

from collections.abc import Sequence
from dataclasses import replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.core.interfaces import Visible
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.observations.hidden import HiddenLog
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.world import adviser
from jambo_ml.simulate.world.adviser import Suggestion
from jambo_ml.simulate.world.buying import Line, Plan

SEED = 42
FIRST = date(2026, 1, 5)
HEARS = WorldOptions(owner_hears=True, stock_multiplier=0.3)  # many a size is gone


def life(options: WorldOptions, days: int = 60, index: int = 5) -> tuple[ObservedLog, HiddenLog]:
    scenario = world_store(SEED, index, FIRST, days, options)
    ((observed, hidden),) = run_stores(run_id="adviser", scenarios=[scenario])
    return observed, hidden


@pytest.mark.parametrize("knows", ["sales", "notes", "all-requests"])
def test_the_adviser_reads_the_till_and_not_what_the_owner_heard(
    monkeypatch: pytest.MonkeyPatch, knows: str
) -> None:
    """The owner takes a part of what they heard for sales. No adviser may be given that part."""
    till: dict[str, int] = {}
    owner_more, wrong, suggest = 0, [], assembly_back_office.suggest
    take = WorldBackOffice._take_advice

    def spy_owner(
        self: WorldBackOffice, today: date, visible: Visible, lines: Sequence[Line], own: Plan
    ) -> Plan:
        nonlocal owner_more
        since = self._look_back_from(today)
        till.clear()
        for line in lines:
            name = line.visible.variant_id
            till[name] = visible.units_sold(name, since, today)
            owner_more += line.visible.sold_28d - till[name]
        return take(self, today, visible, lines, own)

    def spy_adviser(lines: Sequence[Line], **more: object) -> list[Suggestion]:
        wrong.extend(
            line.visible.variant_id
            for line in lines
            if line.visible.sold_28d != till[line.visible.variant_id]
        )
        return suggest(lines, **more)

    monkeypatch.setattr(WorldBackOffice, "_take_advice", spy_owner)
    monkeypatch.setattr(assembly_back_office, "suggest", spy_adviser)
    life(replace(HEARS, adviser=knows))
    assert owner_more > 0  # the owner did hear something, or this would show nothing
    assert wrong == []


def without_the_advice(observed: ObservedLog) -> dict[str, object]:
    return {name: rows for name, rows in vars(observed).items() if name != "advice_given"}


def test_an_owner_who_skips_everything_does_the_same_whatever_the_adviser_knows(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The one that knows all requests used to come with an owner who heard all of them."""
    monkeypatch.setattr(adviser, "FOLLOWS", (0.0, 0.0))
    alone, _ = life(HEARS)
    lives = {knows: life(replace(HEARS, adviser=knows))[0] for knows in ("sales", "all-requests")}
    for observed in lives.values():
        assert {row.answer for row in observed.advice_given} == {"skip"}
        assert observed.purchase_orders == alone.purchase_orders
        # And neither the notebook nor anything else of the shop is another one.
        assert without_the_advice(observed) == without_the_advice(alone)
    assert lives["sales"].advice_given != lives["all-requests"].advice_given


@pytest.mark.parametrize("knows", ["sales", "notes", "all-requests"])
def test_each_adviser_is_told_of_the_misses_it_may_know_and_of_no_other(
    monkeypatch: pytest.MonkeyPatch, knows: str
) -> None:
    given: dict[date, dict[str, int]] = {}
    suggest = assembly_back_office.suggest

    def spy(lines: Sequence[Line], **more: object) -> list[Suggestion]:
        given[lines[0].visible.as_of] = more["heard"]
        return suggest(lines, **more)

    monkeypatch.setattr(assembly_back_office, "suggest", spy)
    observed, hidden = life(replace(HEARS, adviser=knows), days=20)
    evening = max(given)
    since = evening - timedelta(days=27)
    if knows == "sales":
        rows = []
    elif knows == "notes":
        rows = [row.variant_id for row in observed.request_notes if since <= row.day <= evening]
        assert rows
    else:
        # The run is shorter than the look back, and it ends on the evening that is looked at.
        assert evening == FIRST + timedelta(days=19)
        rows = [
            row.first_choice
            for row in hidden.outcomes
            if row.first_ask and row.fulfilled_variant != row.first_choice
        ]
        assert len(rows) > 2 * len(observed.request_notes)
    told = {name: count for name, count in given[evening].items() if count}
    assert told == {name: rows.count(name) for name in set(rows)}
