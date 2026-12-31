"""What a shop keeps of missed requests, with owner_hears (ml/docs/world/HEARING.md).

The world has the draws (world/hearing.py). These tests hold the runtime to its part: only what was
said aloud and not met can be kept, the book is a part of what the owner knows, the shoppers are
the same with or without it, and the diagnostic that knows every wish is never a shop.
"""

from collections import Counter
from dataclasses import fields, replace
from datetime import date
from functools import lru_cache

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_buying_rules import BUYING_RULES, DIAGNOSTIC_RULE
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED, EXPORTED_WITH_ROWS, LEFT_OUT
from jambo_ml.simulate.observations.hidden import is_first_ask

SEED = 42
MONDAY = date(2026, 1, 5)
DAYS = 75
HEARS = replace(EVERYTHING, owner_hears=True, request_books=1.0)
SHOPS = (0, 4, 7)


@lru_cache(maxsize=64)
def lived(index: int, options: WorldOptions) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, DAYS, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def test_it_is_off_by_default_and_then_no_shop_keeps_anything() -> None:
    assert WorldOptions().owner_hears is False
    assert WorldOptions().request_books is None
    assert EVERYTHING.owner_hears is False
    scenario = world_store(SEED, 0, MONDAY, 30, EVERYTHING)
    assert scenario.ears is None and not scenario.knows_every_wish
    assert "owner_hears" not in scenario.source["resolved"]
    result = lived(0, EVERYTHING)
    assert result.observed.request_notes == () and result.hidden.heard_requests == ()


def test_settings_that_do_not_go_together_are_refused() -> None:
    with pytest.raises(ValueError, match="owner_hears"):
        WorldOptions(request_books=0.5)
    with pytest.raises(ValueError, match="owner_hears"):
        WorldOptions(buying_rule="assist_requests")
    with pytest.raises(ValueError, match="share"):
        WorldOptions(owner_hears=True, request_books=1.5)
    assert {"assist_sales", "assist_requests", "assist_truth"} < set(BUYING_RULES)


@pytest.mark.parametrize("index", SHOPS)
def test_only_what_was_said_aloud_and_not_met_is_kept(index: int) -> None:
    result = lived(index, HEARS)
    outcome = {row.event_id: row for row in result.hidden.outcomes}
    kept = result.hidden.heard_requests
    assert kept, "a shop that hears, in a world where sizes run out, keeps something"
    for row in kept:
        said = outcome[row.event_id]
        assert row.variant_id == said.first_choice != said.fulfilled_variant
        assert row.how in ("written", "told") and row.busy >= 0
    missed = [row for row in outcome.values() if row.first_choice != row.fulfilled_variant]
    # Never all of it, and nobody is kept twice.
    assert len(kept) < len(missed)
    assert len({row.event_id for row in kept}) == len(kept)
    # Who said nothing is in no book.
    quiet = {row.event_id for row in result.hidden.unspoken_wishes}
    assert not quiet & {row.event_id for row in kept}


@pytest.mark.parametrize("index", SHOPS)
def test_the_book_is_the_written_part_and_takes_no_number_of_the_records(index: int) -> None:
    result = lived(index, HEARS)
    written = [row for row in result.hidden.heard_requests if row.how == "written"]
    notes = result.observed.request_notes
    assert [row.variant_id for row in written] == [note.variant_id for note in notes]
    assert [note.sequence for note in notes] == list(range(1, len(notes) + 1))
    assert [note.event_id for note in notes] == [f"note-{n:06d}" for n in range(1, len(notes) + 1)]
    # A line says the day and the item. It has no time of day and nothing of who asked: the id of
    # a request holds the visitor's number, and that is hidden.
    closes = {day.day: day.closes_at for day in result.observed.store_days}
    assert all(note.at == note.available_at == closes[note.day] for note in notes)
    assert not {note.event_id for note in notes} & {row.event_id for row in result.hidden.outcomes}
    # No export has the book until the founders say that a model may read it.
    assert "request_notes" not in EXPORTED_WITH_ROWS and "request_notes" not in EXPORTED
    assert sorted(LEFT_OUT["request_notes"]) == sorted(f.name for f in fields(notes[0]))
    # A shop without a book hears the same people and writes nothing.
    told_only = lived(index, replace(HEARS, request_books=0.0))
    assert told_only.observed.request_notes == ()
    assert told_only.hidden.heard_requests


@pytest.mark.parametrize("index", SHOPS)
def test_a_rule_that_does_not_read_it_meets_the_same_shop_with_or_without(index: int) -> None:
    """Hearing changes what the shop knows and nothing that happens in it.

    Under a simple rule nobody acts on what was heard, so every sale, order and posting is the same
    row with the same number, with a book or without.
    """
    rule = replace(EVERYTHING, buying_rule="weeks_of_stock")
    without, with_it = lived(index, rule), lived(index, replace(rule, owner_hears=True))
    for table in ("sales", "purchase_orders", "receipts", "postings", "snapshots"):
        assert getattr(with_it.observed, table) == getattr(without.observed, table), table
    assert with_it.hidden.outcomes == without.hidden.outcomes
    assert with_it.hidden.heard_requests


def test_the_owner_who_hears_orders_differently_in_some_shop() -> None:
    changed = 0
    for index in SHOPS:
        deaf, hears = lived(index, EVERYTHING), lived(index, replace(EVERYTHING, owner_hears=True))
        changed += deaf.observed.purchase_orders != hears.observed.purchase_orders
    assert changed


def test_a_busier_day_keeps_a_smaller_share() -> None:
    kept: Counter[bool] = Counter()
    missed: Counter[bool] = Counter()
    for index in SHOPS:
        result = lived(index, HEARS)
        busy_on = {}
        for row in result.hidden.heard_requests:
            busy_on[row.at.date()] = row.busy
            kept[row.busy > 1.25] += 1
        for row in result.hidden.outcomes:
            if row.first_choice != row.fulfilled_variant and row.at.date() in busy_on:
                missed[busy_on[row.at.date()] > 1.25] += 1
    assert kept[True] and kept[False]
    assert kept[True] / missed[True] < kept[False] / missed[False]


@pytest.mark.parametrize("index", SHOPS[:2])
def test_the_three_assistants_run_and_only_the_diagnostic_knows_every_wish(index: int) -> None:
    for rule in ("assist_sales", "assist_requests", DIAGNOSTIC_RULE):
        options = replace(HEARS, buying_rule=rule)
        scenario = world_store(SEED, index, MONDAY, 30, options)
        assert scenario.knows_every_wish is (rule == DIAGNOSTIC_RULE)
        assert lived(index, options).observed.purchase_orders
    sales, asks, truth = (
        lived(index, replace(HEARS, buying_rule=rule)).observed.purchase_orders
        for rule in ("assist_sales", "assist_requests", DIAGNOSTIC_RULE)
    )
    assert sales != asks and sales != truth


def refilled_units(result: RunResult) -> int:
    """The units a shop ordered after its first day."""
    return sum(order.units for order in result.observed.purchase_orders if order.day > MONDAY)


@pytest.mark.parametrize("rule", ["weeks_of_stock", "assist_sales", DIAGNOSTIC_RULE])
def test_a_rule_told_to_keep_fewer_weeks_orders_less_in_the_same_shop(rule: str) -> None:
    six = replace(HEARS, buying_rule=rule)
    three = replace(six, rule_weeks=3)
    assert six.rule_weeks == 6
    assert refilled_units(lived(0, three)) < refilled_units(lived(0, six))
    scenario = world_store(SEED, 0, MONDAY, DAYS, three)
    assert scenario.source["options"]["rule_weeks"] == 3  # type: ignore[index]


def test_the_weeks_mean_nothing_to_the_world_s_own_owner() -> None:
    usual, other = lived(4, HEARS), lived(4, replace(HEARS, rule_weeks=3))
    for table in ("sales", "purchase_orders", "receipts", "postings", "snapshots"):
        assert getattr(other.observed, table) == getattr(usual.observed, table), table


def test_nobody_in_a_shop_can_ask_what_everybody_came_for() -> None:
    from jambo_ml.simulate.core.owner_view import OwnerRecords

    records = OwnerRecords({"v": 1})
    records.add_wanted(MONDAY, "v")  # nothing keeps it
    with pytest.raises(LookupError):
        records.view_at(None).wanted_units("v", MONDAY, MONDAY)  # type: ignore[arg-type]
    knows = OwnerRecords({"v": 1}, knows_every_wish=True)
    knows.add_wanted(MONDAY, "v")
    knows.add_heard(MONDAY, "v", written=True)
    knows.add_heard(MONDAY, "v", written=False)
    view = knows.view_at(None)  # type: ignore[arg-type]
    assert view.wanted_units("v", MONDAY, MONDAY) == 1
    assert view.heard_units("v", MONDAY, MONDAY) == 2
    assert view.heard_units("v", MONDAY, MONDAY, written_only=True) == 1


def test_the_diagnostic_counts_every_first_wish_once() -> None:
    """What the rule is told is the people who came for a thing, not how often they asked."""
    result = lived(0, replace(HEARS, buying_rule=DIAGNOSTIC_RULE))
    first = [row for row in result.hidden.outcomes if is_first_ask(row.event_id)]
    assert 0 < len(first) <= len(result.hidden.outcomes)


def test_the_diagnostic_is_told_of_each_first_wish_exactly_once(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The test above could not tell a diagnostic that counted every wish three times (audit)."""
    from jambo_ml.simulate.core.owner_view import OwnerRecords

    told: Counter[tuple[date, str]] = Counter()
    real = OwnerRecords.add_wanted

    def add_wanted(self: OwnerRecords, day: date, variant_id: str) -> None:
        told[day, variant_id] += 1
        real(self, day, variant_id)

    monkeypatch.setattr(OwnerRecords, "add_wanted", add_wanted)
    scenario = world_store(SEED, 4, MONDAY, 30, replace(HEARS, buying_rule=DIAGNOSTIC_RULE))
    result = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    first = Counter(
        row.first_choice for row in result.hidden.outcomes if is_first_ask(row.event_id)
    )
    by_variant: Counter[str] = Counter()
    for (_, variant_id), times in told.items():
        by_variant[variant_id] += times
    assert sum(first.values()) > 100
    assert by_variant == first
