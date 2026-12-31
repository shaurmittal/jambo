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


def test_a_day_on_which_the_last_pair_went_is_a_day_in_stock_for_the_adviser(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The owner counts evenings, and a pair that came and went on one day was there on none."""
    on_the_shelf: dict[str, int] = {}
    wrong, gone_by_evening, suggest = [], 0, assembly_back_office.suggest
    take = WorldBackOffice._take_advice

    def spy_owner(
        self: WorldBackOffice, today: date, visible: Visible, lines: Sequence[Line], own: Plan
    ) -> Plan:
        nonlocal gone_by_evening
        on_the_shelf.clear()
        for line in lines:
            name = line.visible.variant_id
            days = sum(
                name in evening or visible.units_sold(name, day, day) > 0
                for day, evening in self._in_stock
            )
            on_the_shelf[name] = days
            gone_by_evening += days - line.visible.in_stock_days_28d
        return take(self, today, visible, lines, own)

    def spy_adviser(lines: Sequence[Line], **more: object) -> list[Suggestion]:
        wrong.extend(
            line.visible.variant_id
            for line in lines
            if line.visible.in_stock_days_28d != on_the_shelf[line.visible.variant_id]
        )
        return suggest(lines, **more)

    monkeypatch.setattr(WorldBackOffice, "_take_advice", spy_owner)
    monkeypatch.setattr(assembly_back_office, "suggest", spy_adviser)
    life(replace(HEARS, adviser="sales"))
    assert gone_by_evening > 0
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
    given: dict[date, dict[str, int] | None] = {}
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
    # None and not nothing: one that reads no notes must not take their silence for an answer.
    assert (given[evening] is None) is (knows == "sales")
    told = {name: count for name, count in (given[evening] or {}).items() if count}
    assert told == {name: rows.count(name) for name in set(rows)}


def test_a_whole_shop_judges_what_came_and_what_was_left_out(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """An adviser that adds to what is overstocked used to end near the most trust there is."""

    def more_of_the_fullest(lines: Sequence[Line], **more: object) -> list[Suggestion]:
        full = [line for line in lines if line.visible.recorded >= 5 and line.visible.sold_28d >= 2]
        full.sort(key=lambda line: -line.visible.recorded / line.visible.sold_28d)
        orders = more["owner_orders"]
        return [
            Suggestion(name, orders.get(name, 0) + line.terms.pack, "will run out", 1.0)
            for line in full[:5]
            if (name := line.visible.variant_id)
        ]

    monkeypatch.setattr(assembly_back_office, "suggest", more_of_the_fullest)
    monkeypatch.setattr(adviser, "FOLLOWS", (0.6, 0.6))
    trust = []
    take = WorldBackOffice._take_advice

    def spy(self: WorldBackOffice, *evening: object) -> Plan:
        plan = take(self, *evening)
        trust.append(self._listener.trust)
        return plan

    monkeypatch.setattr(WorldBackOffice, "_take_advice", spy)
    life(WorldOptions(adviser="sales"), days=150, index=1)
    assert trust[0] == 0.6
    assert trust[-1] < 0.2


def test_a_size_the_owner_had_no_money_for_can_be_ordered_on_advice(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Their own large order was too dear and the adviser's small one is not. The brand wants a
    larger one, so it waits. The size was put off twice in one evening, which stopped the run."""
    short: set[str] = set()
    found: list[str] = []
    take = WorldBackOffice._take_advice

    def spy(
        self: WorldBackOffice, today: date, visible: Visible, lines: Sequence[Line], own: Plan
    ) -> Plan:
        short.clear()
        short.update(own.deferred)
        plan = take(self, today, visible, lines, own)
        ordered = {order.variant_id for order in plan.orders}
        found.extend(ordered & short)
        assert not ordered & set(plan.deferred)
        return plan

    def a_little_of_it(lines: Sequence[Line], **more: object) -> list[Suggestion]:
        wanted = [line for line in lines if line.visible.variant_id in short]
        return [
            Suggestion(
                line.visible.variant_id,
                -(-line.terms.minimum // line.terms.pack) * line.terms.pack,
                "will run out",
                1.0,
            )
            for line in wanted
        ]

    monkeypatch.setattr(WorldBackOffice, "_take_advice", spy)
    monkeypatch.setattr(assembly_back_office, "suggest", a_little_of_it)
    options = replace(HEARS, adviser="sales", always_follows=True, smallest_order=True)
    life(options)
    assert found
