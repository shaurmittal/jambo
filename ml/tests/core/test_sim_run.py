"""The batch run: what it writes for each store, what it refuses, and the run manifest."""

import platform
from dataclasses import replace
from datetime import UTC, datetime

import pytest
from sim_fixture import DAY_ONE, DAY_TWO, SIZE_8, SIZE_9, FixtureStore, at, two_size_store

from jambo_ml.simulate.core.interfaces import Adjustment, Request, StoreScenario
from jambo_ml.simulate.core.run import (
    RunResult,
    manifest_of_stores,
    run_batch,
    run_manifest,
    run_stores,
    store_settings,
)


def run(*scenarios: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=7, scenarios=scenarios, code_revision="abc1234")


def test_a_sale_row_says_what_sold_when_and_for_how_much() -> None:
    first, second = run(two_size_store()).observed.sales
    assert (first.run_id, first.store_id, first.event_id, first.sequence) == (
        "run-1",
        "store-0",
        "obs-000001",
        1,
    )
    assert (first.variant_id, first.units, first.paid_cents, first.currency) == (
        SIZE_8,
        1,
        12000,
        "CAD",
    )
    assert first.at == first.available_at == at(DAY_ONE, 11)
    assert first.day == DAY_ONE
    assert (second.event_id, second.sequence, second.variant_id) == ("obs-000002", 2, SIZE_9)


def test_every_close_writes_one_snapshot_for_every_variant() -> None:
    snapshots = run(two_size_store(days=2)).observed.snapshots
    assert [(s.day, s.variant_id, s.recorded_units) for s in snapshots] == [
        (DAY_ONE, SIZE_8, 0),
        (DAY_ONE, SIZE_9, 0),
        (DAY_TWO, SIZE_8, 0),
        (DAY_TWO, SIZE_9, 0),
    ]
    assert {s.at for s in snapshots} == {at(DAY_ONE, 18), at(DAY_TWO, 18)}
    assert all(s.available_at == s.at for s in snapshots)
    # Observed rows are numbered on their own, so the numbers give away no hidden event.
    assert [s.sequence for s in snapshots] == [3, 4, 5, 6]


def test_an_adjustment_shows_in_the_record_and_its_cause_only_in_the_hidden_layer() -> None:
    lost = Adjustment("miscount-1", at(DAY_ONE, 10, 30), SIZE_9, 2, "typed 3 instead of 1")
    result = run(two_size_store(requests=(), adjustments=(lost,)))

    (seen,) = result.observed.adjustments
    assert (seen.variant_id, seen.delta_units, seen.at, seen.available_at, seen.day) == (
        SIZE_9,
        2,
        at(DAY_ONE, 10, 30),
        at(DAY_ONE, 10, 30),
        DAY_ONE,
    )
    assert seen.event_id == "obs-000001"
    assert not hasattr(seen, "cause")

    (cause,) = result.hidden.adjustment_causes
    assert (cause.event_id, cause.observed_event_id, cause.cause) == (
        "miscount-1",
        "obs-000001",
        "typed 3 instead of 1",
    )

    recorded = {s.variant_id: s.recorded_units for s in result.observed.snapshots}
    shelf = {b.variant_id: b.physical_units for b in result.hidden.balances}
    assert recorded == {SIZE_8: 1, SIZE_9: 3}
    assert shelf == {SIZE_8: 1, SIZE_9: 1}


def test_the_record_can_show_units_when_the_shelf_is_empty() -> None:
    # The record gains a size 8 that is not there. The second shopper still cannot buy it.
    ghost = Adjustment("miscount-1", at(DAY_ONE, 11, 30), SIZE_8, 1, "counted a display shoe")
    result = run(two_size_store(adjustments=(ghost,)))

    assert [o.fulfilled_variant for o in result.hidden.outcomes] == [SIZE_8, SIZE_9, None]
    recorded = {s.variant_id: s.recorded_units for s in result.observed.snapshots}
    shelf = {b.variant_id: b.physical_units for b in result.hidden.balances}
    assert (recorded[SIZE_8], shelf[SIZE_8]) == (1, 0)


def test_requests_at_the_same_instant_are_served_in_id_order() -> None:
    noon = at(DAY_ONE, 12)
    requests = (Request("b", noon, SIZE_8), Request("a", noon, SIZE_8))
    outcomes = run(two_size_store(requests=requests)).hidden.outcomes
    assert [(o.event_id, o.sequence, o.fulfilled_variant) for o in outcomes] == [
        ("a", 1, SIZE_8),
        ("b", 2, None),
    ]


def test_stores_come_out_in_id_order() -> None:
    second = two_size_store(store=FixtureStore(store_id="store-1"))
    result = run(second, two_size_store())
    assert [s.store_id for s in result.observed.sales] == ["store-0"] * 2 + ["store-1"] * 2


def test_the_manifest_records_what_is_needed_to_repeat_the_run() -> None:
    manifest = run(two_size_store()).manifest
    assert (manifest.run_id, manifest.seed, manifest.code_revision) == ("run-1", 7, "abc1234")
    assert manifest.python_version == platform.python_version()
    assert manifest.scenario == {
        "stores": [
            {
                "store_id": "store-0",
                "currency": "CAD",
                "timezone": "America/Toronto",
                "open_hour": 10,
                "close_hour": 18,
                "first_day": "2026-03-02",
                "days": 1,
                "opening_units": {SIZE_8: 1, SIZE_9: 1},
                "price_cents": {SIZE_8: 12000, SIZE_9: 12000},
                "requests": 3,
                "adjustments": 0,
            }
        ]
    }


def test_the_manifest_of_a_generated_store_records_its_source_and_only_counts_its_stock() -> None:
    # A generated store has hundreds of variants. The source is enough to make them again.
    source = {"generator": "world", "seed": 42, "index": 0, "options": {"styles": 24}}
    scenario = replace(two_size_store(size_8_units=5), source=source)
    assert run(scenario).manifest.scenario == {
        "stores": [
            {
                "store_id": "store-0",
                "currency": "CAD",
                "timezone": "America/Toronto",
                "open_hour": 10,
                "close_hour": 18,
                "first_day": "2026-03-02",
                "days": 1,
                "source": source,
                "variants": 2,
                "opening_units": 6,
                "requests": 3,
                "adjustments": 0,
            }
        ]
    }


def test_the_code_revision_comes_from_git_when_none_is_given() -> None:
    manifest = run_batch(run_id="run-1", seed=7, scenarios=[two_size_store()]).manifest
    assert manifest.code_revision
    assert manifest.code_revision != "abc1234"


# --- What a run refuses ---


def refused(scenario: StoreScenario, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        run(scenario)


def test_the_same_store_twice_in_a_batch_is_refused() -> None:
    with pytest.raises(ValueError, match="store-0 is in the batch twice"):
        run(two_size_store(), two_size_store())


def test_two_requests_with_one_id_are_refused() -> None:
    twice = (Request("r1", at(DAY_ONE, 11), SIZE_8), Request("r1", at(DAY_ONE, 12), SIZE_9))
    refused(two_size_store(requests=twice), "'r1' is used twice")


@pytest.mark.parametrize(
    "when",
    [at(DAY_ONE, 9, 59), at(DAY_ONE, 18), at(DAY_TWO, 11)],
    ids=["before opening", "at closing time", "after the last day"],
)
def test_a_request_while_the_store_is_closed_is_refused(when: datetime) -> None:
    refused(two_size_store(requests=(Request("r1", when, SIZE_8),)), "r1.*closed")


def test_a_request_at_opening_time_is_served() -> None:
    result = run(two_size_store(requests=(Request("r1", at(DAY_ONE, 10), SIZE_8),)))
    assert len(result.observed.sales) == 1


def test_a_time_that_is_not_utc_is_refused() -> None:
    local = datetime(2026, 3, 2, 11)
    refused(two_size_store(requests=(Request("r1", local, SIZE_8),)), "r1.*UTC")
    count = Adjustment("c1", local, SIZE_8, 1, "recount")
    refused(two_size_store(adjustments=(count,)), "c1.*UTC")


def test_a_request_for_a_variant_the_store_does_not_offer_is_refused() -> None:
    first = Request("r1", at(DAY_ONE, 11), "boot-black-13")
    refused(two_size_store(requests=(first,)), "r1.*boot-black-13")
    alternative = Request("r1", at(DAY_ONE, 11), SIZE_8, alternatives=("boot-black-13",))
    refused(two_size_store(requests=(alternative,)), "r1.*boot-black-13")


def test_an_adjustment_before_the_first_opening_or_for_an_unknown_variant_is_refused() -> None:
    early = Adjustment("c1", at(DAY_ONE, 9), SIZE_8, 1, "recount")
    refused(two_size_store(adjustments=(early,)), "c1.*before the store first opens")
    unknown = Adjustment("c1", at(DAY_ONE, 11), "boot-black-13", 1, "recount")
    refused(two_size_store(adjustments=(unknown,)), "c1.*boot-black-13")


def test_every_variant_needs_a_price_and_nothing_else_has_one() -> None:
    scenario = two_size_store()
    refused(replace(scenario, price_cents={SIZE_8: 12000}), "price")
    extra = {SIZE_8: 12000, SIZE_9: 12000, "boot-black-13": 12000}
    refused(replace(scenario, price_cents=extra), "price")
    refused(replace(scenario, price_cents={SIZE_8: 12000, SIZE_9: 0}), "price")


def test_times_in_the_output_are_utc() -> None:
    result = run(two_size_store())
    rows = [*result.observed.sales, *result.observed.snapshots, *result.hidden.outcomes]
    assert all(row.at.tzinfo is UTC for row in rows)


# --- One store at a time ---


def test_stores_can_be_run_one_at_a_time_and_give_the_same_rows_as_a_batch() -> None:
    second = two_size_store(store=FixtureStore(store_id="store-1"))
    whole = run(second, two_size_store())
    pieces = list(run_stores(run_id="run-1", scenarios=[second, two_size_store()]))

    assert [observed.sales[0].store_id for observed, _ in pieces] == ["store-0", "store-1"]
    for observed, hidden in pieces:
        store_id = observed.sales[0].store_id
        assert observed == whole.observed.for_store(store_id)
        assert hidden == whole.hidden.for_store(store_id)


def test_running_one_at_a_time_still_refuses_the_same_store_twice() -> None:
    with pytest.raises(ValueError, match="store-0 is in the batch twice"):
        next(run_stores(run_id="run-1", scenarios=[two_size_store(), two_size_store()]))


def test_the_manifest_can_be_made_without_running_anything() -> None:
    scenarios = [two_size_store()]
    manifest = run_manifest(run_id="run-1", seed=7, scenarios=scenarios, code_revision="abc1234")
    assert manifest == run(*scenarios).manifest


def test_a_manifest_made_store_by_store_is_the_same_manifest() -> None:
    # A large run keeps what the manifest says about each store, and lets the store itself go.
    scenarios = [two_size_store(store=FixtureStore(store_id="store-1")), two_size_store()]
    kept = [store_settings(scenario) for scenario in reversed(scenarios)]
    assert [store["store_id"] for store in kept] == ["store-0", "store-1"]
    one_by_one = manifest_of_stores(run_id="run-1", seed=7, stores=kept, code_revision="abc1234")
    assert one_by_one == run_manifest(
        run_id="run-1", seed=7, scenarios=scenarios, code_revision="abc1234"
    )


def test_a_manifest_made_store_by_store_refuses_a_store_twice_or_out_of_order() -> None:
    first = store_settings(two_size_store())
    second = store_settings(two_size_store(store=FixtureStore(store_id="store-1")))
    for stores in ([first, first], [second, first]):
        with pytest.raises(ValueError, match="in id order, each of them once"):
            manifest_of_stores(run_id="run-1", seed=7, stores=stores, code_revision="abc1234")
