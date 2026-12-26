"""Acceptance tests A to D from the parallel build guide (Dec 27, 2026), on one two-size store.

A. Shortage: three shoppers want a size 8, there is one, and only the second takes a 9.
B. The same shoppers with enough size 8s: only the stock changed, so only the outcomes do.
C. The same case gives the same events again, whatever else is in the batch.
D. What a forecast may see: nothing hidden, and nothing that was not yet known.
"""

from collections import Counter
from dataclasses import fields, replace
from datetime import datetime, timedelta

import pytest
from sim_fixture import (
    DAY_ONE,
    DAY_THREE,
    DAY_TWO,
    SIZE_8,
    SIZE_9,
    FixtureStore,
    at,
    three_shoppers_want_size_8,
    two_size_store,
)

from jambo_ml.simulate.core.interfaces import Adjustment, Request, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.observations.features import (
    FEATURE_ALLOWLIST,
    KEY_COLUMNS,
    FeatureRow,
    daily_features,
)
from jambo_ml.simulate.observations.hidden import (
    AdjustmentCause,
    PhysicalBalance,
    RequestOutcome,
    demand_totals,
)
from jambo_ml.simulate.observations.observed import (
    ObservedAdjustment,
    ObservedSale,
    StockSnapshot,
)


def run(*scenarios: StoreScenario, run_id: str = "run-1") -> RunResult:
    return run_batch(run_id=run_id, seed=1, scenarios=scenarios, code_revision="test")


def units_sold(result: RunResult, store_id: str = "store-0") -> Counter[str]:
    sold: Counter[str] = Counter()
    for sale in result.observed.for_store(store_id).sales:
        sold[sale.variant_id] += sale.units
    return sold


def closing_shelf(result: RunResult, store_id: str = "store-0") -> dict[str, int]:
    """Physical units of each variant at the last close of the run."""
    balances = result.hidden.for_store(store_id).balances
    last = max(balance.at for balance in balances)
    return {b.variant_id: b.physical_units for b in balances if b.at == last}


def everything_but_the_run_id(result: RunResult, store_id: str) -> list[object]:
    observed, hidden = result.observed.for_store(store_id), result.hidden.for_store(store_id)
    rows = [
        *observed.sales,
        *observed.snapshots,
        *observed.adjustments,
        *hidden.outcomes,
        *hidden.balances,
        *hidden.adjustment_causes,
    ]
    return [replace(row, run_id="") for row in rows]


# --- A. Shortage ---


def test_a_first_choice_demand_counts_every_shopper_who_asked() -> None:
    totals = demand_totals(run(two_size_store()).hidden.outcomes)
    assert totals.first_choice_demand == {SIZE_8: 3}


def test_a_the_pos_sells_one_of_each_size() -> None:
    assert units_sold(run(two_size_store())) == {SIZE_8: 1, SIZE_9: 1}


def test_a_one_substitution_one_lost_sale_two_unmet_first_choices() -> None:
    totals = demand_totals(run(two_size_store()).hidden.outcomes)
    assert totals.substitutions == 1
    assert totals.walk_aways == 1
    assert totals.unmet_first_choices == 2


def test_a_both_balances_end_at_zero() -> None:
    result = run(two_size_store())
    assert closing_shelf(result) == {SIZE_8: 0, SIZE_9: 0}
    recorded = {s.variant_id: s.recorded_units for s in result.observed.snapshots}
    assert recorded == {SIZE_8: 0, SIZE_9: 0}


def test_a_every_request_has_exactly_one_outcome() -> None:
    outcomes = run(two_size_store()).hidden.outcomes
    assert [o.event_id for o in outcomes] == ["r1", "r2", "r3"]
    assert [o.fulfilled_variant for o in outcomes] == [SIZE_8, SIZE_9, None]
    assert [o.substituted for o in outcomes] == [False, True, False]
    assert [o.walked_away for o in outcomes] == [False, False, True]


def test_a_a_shopper_who_left_leaves_no_trace_in_what_the_store_sees() -> None:
    with_her = run(two_size_store())
    first_two = three_shoppers_want_size_8()[:2]
    without_her = run(two_size_store(requests=first_two))
    assert with_her.observed == without_her.observed


def test_a_only_the_hidden_layer_can_link_a_request_to_its_sale() -> None:
    result = run(two_size_store())
    sale_of = {o.event_id: o.sale_event_id for o in result.hidden.outcomes}
    sold = {sale.event_id: sale.variant_id for sale in result.observed.sales}
    assert sold[sale_of["r1"]] == SIZE_8
    assert sold[sale_of["r2"]] == SIZE_9
    assert sale_of["r3"] is None
    assert not {"r1", "r2", "r3"} & set(sold)


# --- B. Availability counterfactual ---


def test_b_with_enough_size_8s_everyone_gets_their_first_choice() -> None:
    result = run(two_size_store(size_8_units=3))
    totals = demand_totals(result.hidden.outcomes)
    assert units_sold(result) == {SIZE_8: 3}
    assert totals.substitutions == 0
    assert totals.walk_aways == 0
    assert totals.unmet_first_choices == 0
    assert closing_shelf(result) == {SIZE_8: 0, SIZE_9: 1}


def test_b_changing_only_the_stock_leaves_first_choices_unchanged() -> None:
    short = run(two_size_store()).hidden.outcomes
    plenty = run(two_size_store(size_8_units=3)).hidden.outcomes
    asked = [(o.event_id, o.at, o.first_choice, o.alternatives) for o in short]
    assert asked == [(o.event_id, o.at, o.first_choice, o.alternatives) for o in plenty]
    assert demand_totals(short).first_choice_demand == demand_totals(plenty).first_choice_demand


# --- C. Reproducibility ---


def test_c_the_same_case_twice_gives_the_same_events() -> None:
    first = run(two_size_store(), run_id="run-1")
    second = run(two_size_store(), run_id="run-2")
    assert first.observed != second.observed  # only because the run id differs
    assert everything_but_the_run_id(first, "store-0") == everything_but_the_run_id(
        second, "store-0"
    )


def another_store() -> StoreScenario:
    """A second store that carries the same two variants, in another time zone."""
    store = FixtureStore(store_id="store-1", timezone="America/Vancouver", open_hour=9)
    zone = "America/Vancouver"
    requests = (
        Request("r1", at(DAY_ONE, 9, 30, zone), SIZE_9),
        Request("r2", at(DAY_ONE, 14, 0, zone), SIZE_9),
    )
    return two_size_store(store=store, size_8_units=5, size_9_units=5, requests=requests)


def test_c_batch_order_and_an_unrelated_store_change_nothing() -> None:
    alone = run(two_size_store())
    shuffled = tuple(reversed(three_shoppers_want_size_8()))
    together = run(another_store(), two_size_store(requests=shuffled), run_id="run-2")

    assert everything_but_the_run_id(together, "store-0") == everything_but_the_run_id(
        alone, "store-0"
    )
    assert demand_totals(together.hidden.for_store("store-0").outcomes) == demand_totals(
        alone.hidden.outcomes
    )


def test_c_no_stock_moves_between_stores() -> None:
    other_alone = run(another_store())
    together = run(two_size_store(), another_store())

    assert closing_shelf(together, "store-1") == {SIZE_8: 5, SIZE_9: 3}
    assert closing_shelf(together, "store-0") == {SIZE_8: 0, SIZE_9: 0}
    assert everything_but_the_run_id(together, "store-1") == everything_but_the_run_id(
        other_alone, "store-1"
    )


# --- D. Information boundary ---

# The forecast is made when the store opens on day two, so "yesterday" is day one.
CUTOFF = at(DAY_TWO, 10)
A_MOMENT = timedelta(microseconds=1)


def three_plain_days() -> StoreScenario:
    return two_size_store(days=3)


def three_days_with_a_late_correction_and_other_hidden_habits() -> StoreScenario:
    """The same visible first day, with three things changed that day one cannot show."""
    r1, r2, r3 = three_shoppers_want_size_8()
    return two_size_store(
        days=3,
        # The store's hidden size preferences are different.
        store=FixtureStore(size_weights=(0.4, 0.3, 0.1, 0.05, 0.05, 0.05, 0.05)),
        # The third shopper would have taken a size 9, but it was gone by then.
        requests=(r1, r2, replace(r3, alternatives=(SIZE_9,))),
        # On day three a recount finds a size 9 the record had lost.
        adjustments=(Adjustment("recount-1", at(DAY_THREE, 9), SIZE_9, 1, "found in the back"),),
    )


def test_d_yesterdays_features_ignore_a_later_correction_and_hidden_changes() -> None:
    plain = run(three_plain_days())
    changed = run(three_days_with_a_late_correction_and_other_hidden_habits())

    assert plain.hidden != changed.hidden
    assert plain.observed != changed.observed
    assert plain.observed.visible_before(CUTOFF) == changed.observed.visible_before(CUTOFF)

    features = daily_features(changed.observed, CUTOFF)
    assert features == daily_features(plain.observed, CUTOFF)
    assert features == (
        FeatureRow("store-0", SIZE_8, DAY_ONE, 1, 12000, 0, 0),
        FeatureRow("store-0", SIZE_9, DAY_ONE, 1, 12000, 0, 0),
    )


def test_d_a_correction_never_rewrites_an_earlier_snapshot() -> None:
    plain = run(three_plain_days()).observed
    changed = run(three_days_with_a_late_correction_and_other_hidden_habits()).observed

    def size_9_by_day(snapshots: tuple[StockSnapshot, ...]) -> dict[object, int | None]:
        return {s.day: s.recorded_units for s in snapshots if s.variant_id == SIZE_9}

    assert size_9_by_day(plain.snapshots) == {DAY_ONE: 0, DAY_TWO: 0, DAY_THREE: 0}
    assert size_9_by_day(changed.snapshots) == {DAY_ONE: 0, DAY_TWO: 0, DAY_THREE: 1}


@pytest.mark.parametrize("cutoff", [at(DAY_ONE, 11), at(DAY_ONE, 18), at(DAY_THREE, 9)])
def test_d_a_row_available_exactly_at_the_cutoff_is_excluded(cutoff: datetime) -> None:
    # A sale, a closing snapshot and a correction each become available at one of these times.
    observed = run(three_days_with_a_late_correction_and_other_hidden_habits()).observed
    just_before = daily_features(observed, cutoff - A_MOMENT)
    assert daily_features(observed, cutoff) == just_before
    assert daily_features(observed, cutoff + A_MOMENT) != just_before


def test_d_a_stock_snapshot_that_is_not_in_yet_stays_unknown() -> None:
    observed = run(three_plain_days()).observed
    during_day_one = daily_features(observed, at(DAY_ONE, 11, 30))
    assert during_day_one == (FeatureRow("store-0", SIZE_8, DAY_ONE, 1, 12000, 0, None),)


def test_d_a_day_with_stock_and_no_sales_is_a_row_of_zero_sales() -> None:
    observed = run(three_plain_days()).observed
    day_two = [row for row in daily_features(observed, at(DAY_THREE, 10)) if row.day == DAY_TWO]
    assert day_two == [
        FeatureRow("store-0", SIZE_8, DAY_TWO, 0, 0, 0, 0),
        FeatureRow("store-0", SIZE_9, DAY_TWO, 0, 0, 0, 0),
    ]


def test_d_the_feature_schema_is_the_allowlist_and_holds_nothing_hidden() -> None:
    def names(*kinds: type) -> set[str]:
        return {field.name for kind in kinds for field in fields(kind)}

    observed = names(ObservedSale, StockSnapshot, ObservedAdjustment)
    hidden_only = names(RequestOutcome, PhysicalBalance, AdjustmentCause, FixtureStore) - observed
    # These sit on observed rows too, but only to join tables. A model must not learn from them.
    join_only = {"run_id", "event_id", "sequence", "store_id", "variant_id", "seed"}

    assert {"first_choice", "fulfilled_variant", "physical_units", "cause"} <= hidden_only
    assert {"size_weights", "weekly_visits", "weekend_weight"} <= hidden_only
    assert names(FeatureRow) == set(KEY_COLUMNS) | set(FEATURE_ALLOWLIST)
    assert not set(FEATURE_ALLOWLIST) & (hidden_only | join_only)
    assert not names(FeatureRow) & hidden_only


def test_d_the_cutoff_must_be_a_utc_time() -> None:
    observed = run(three_plain_days()).observed
    with pytest.raises(ValueError, match="UTC"):
        daily_features(observed, datetime(2026, 3, 3, 10))
