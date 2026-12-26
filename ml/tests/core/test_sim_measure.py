"""What is in a run: worked out by hand for small runs, and checked on generated ones."""

import json
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, SIZE_8, SIZE_9, FixtureStore, at
from test_sim_weekly import SIZE_10, boot_store, buy, in_days, save

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import Adjustment, DayDemand, Request, StoreScenario
from jambo_ml.simulate.measure import RunMeasures, SizeShare, Stockouts, Variation, measure_run
from jambo_ml.simulate.storage.parquet import read_hidden, read_observed, run_to_disk


def recount(name: str, day: date, delta: int, variant_id: str = SIZE_8) -> Adjustment:
    """A change to the record at 3 PM. The shelf does not change."""
    return Adjustment(name, at(day, 15), variant_id, delta, cause="typing mistake")


def with_recounts(scenario: StoreScenario, *recounts: Adjustment) -> StoreScenario:
    return replace(scenario, adjustments=recounts)


def variation(rows: Sequence[Variation], measure: str) -> Variation:
    (row,) = [row for row in rows if row.measure == measure]
    return row


@pytest.fixture
def shortage(tmp_path: Path) -> RunMeasures:
    """Three shoppers want size 8 on Monday, there is one of each size, and a week goes by."""
    return measure_run(save(tmp_path, boot_store(days=7)))


@pytest.fixture(scope="module")
def generated(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return run_to_disk(
        run_id="generated",
        seed=42,
        scenarios=[world_store(42, index, date(2026, 1, 5), 28) for index in range(3)],
        root=tmp_path_factory.mktemp("runs"),
    )


# --- The size of the run ---


def test_the_run_is_counted(shortage: RunMeasures) -> None:
    assert (shortage.run_id, shortage.stores, shortage.days) == ("run-1", 1, 7)
    observed, hidden = shortage.observed, shortage.hidden
    assert (observed.variants_listed, observed.variants_on_offer) == (2, 2)
    assert observed.units_sold == 2
    assert observed.paid_cents == {"CAD": 24000}
    assert hidden.requests == 3


def test_money_in_different_currencies_is_never_added_up(tmp_path: Path) -> None:
    american = FixtureStore("store-1", currency="USD")
    measures = measure_run(save(tmp_path, boot_store(days=7), boot_store(days=7, store=american)))
    assert measures.observed.paid_cents == {"CAD": 24000, "USD": 24000}
    assert [store.observed.paid_cents for store in measures.by_store] == [
        {"CAD": 24000},
        {"USD": 24000},
    ]


# --- Periods with no sales ---


def test_days_and_weeks_without_a_sale_are_a_share_of_those_on_offer(tmp_path: Path) -> None:
    # Two sizes for 14 days, and a size 10 from day 12 on: 28 + 3 variant-days. Two had a sale.
    scenario = boot_store(days=14, size_10_launch=in_days(11), size_10_style="clog")
    observed = measure_run(save(tmp_path, scenario)).observed
    assert (observed.variant_days, observed.variant_days_without_a_sale) == (31, 29)
    assert observed.zero_sales_day_share == pytest.approx(29 / 31)
    # The boot has two weeks and sold in the first. The clog has the week it launched in.
    assert (observed.style_color_weeks, observed.style_color_weeks_without_a_sale) == (3, 2)
    assert observed.zero_sales_week_share == pytest.approx(2 / 3)


def test_two_sales_of_one_variant_on_one_day_are_one_day_with_a_sale(tmp_path: Path) -> None:
    requests = [buy("r1", DAY_ONE, hour=11), buy("r2", DAY_ONE, hour=12)]
    scenario = boot_store(days=7, units=(5, 5), requests=requests)
    observed = measure_run(save(tmp_path, scenario)).observed
    assert observed.units_sold == 2
    assert observed.variant_days_without_a_sale == 13


def test_a_product_that_is_listed_but_never_launched_is_not_on_offer(tmp_path: Path) -> None:
    scenario = boot_store(days=7, size_10_launch=in_days(30))
    observed = measure_run(save(tmp_path, scenario)).observed
    assert (observed.variants_listed, observed.variants_on_offer) == (3, 2)
    assert observed.variant_days == 14


# --- Empty shelves ---


def test_a_shelf_that_empties_and_stays_empty_is_one_long_stockout(shortage: RunMeasures) -> None:
    both_sizes_all_week = Stockouts(
        variant_days=14,
        empty_variant_days=14,
        empty_share=1.0,
        stockouts=2,
        median_days=7.0,
        mean_days=7.0,
        longest_days=7,
        still_empty_at_the_end=2,
    )
    assert shortage.hidden.stockouts == both_sizes_all_week
    assert shortage.observed.stockouts == both_sizes_all_week


def test_a_stockout_ends_when_units_are_back_and_the_next_one_is_counted_apart(
    tmp_path: Path,
) -> None:
    # The record of size 8 goes 0, 1, 0, 1, 0, 0, 0 over the week. Size 9 always has one.
    scenario = with_recounts(
        boot_store(days=7, units=(0, 1), requests=[]),
        recount("a1", in_days(1), +1),
        recount("a2", in_days(2), -1),
        recount("a3", in_days(3), +1),
        recount("a4", in_days(4), -1),
    )
    assert measure_run(save(tmp_path, scenario)).observed.stockouts == Stockouts(
        variant_days=14,
        empty_variant_days=5,
        empty_share=5 / 14,
        stockouts=3,
        median_days=1.0,
        mean_days=pytest.approx(5 / 3),
        longest_days=3,
        still_empty_at_the_end=1,
    )


def test_the_truth_and_the_record_are_measured_apart(tmp_path: Path) -> None:
    # Both shelves are empty from Monday on, but someone typed in three size 8s too many.
    scenario = with_recounts(boot_store(days=7), recount("a1", DAY_ONE, +3))
    measures = measure_run(save(tmp_path, scenario))
    assert measures.hidden.stockouts.empty_share == 1.0
    assert measures.observed.stockouts.empty_share == 0.5


def test_a_record_below_zero_counts_as_empty(tmp_path: Path) -> None:
    scenario = with_recounts(
        boot_store(days=7, units=(1, 1), requests=[]), recount("a1", DAY_ONE, -2)
    )
    measures = measure_run(save(tmp_path, scenario))
    assert measures.observed.stockouts.empty_variant_days == 7
    assert measures.hidden.stockouts.empty_variant_days == 0
    assert measures.hidden.stockouts.stockouts == 0
    assert measures.hidden.stockouts.longest_days is None


# --- What shoppers wanted ---


def test_one_of_three_switches_one_leaves_and_two_miss_their_first_choice(
    shortage: RunMeasures,
) -> None:
    hidden = shortage.hidden
    assert (hidden.substitutions, hidden.walk_aways, hidden.unmet_first_choices) == (1, 1, 2)
    assert hidden.substitution_rate == pytest.approx(1 / 3)
    assert hidden.walk_away_rate == pytest.approx(1 / 3)
    assert hidden.unmet_first_choice_share == pytest.approx(2 / 3)


def test_switching_and_leaving_are_not_mixed_up(tmp_path: Path) -> None:
    shoppers = [Request(f"r{n}", at(DAY_ONE, 11 + n), SIZE_8, (SIZE_9,)) for n in range(4)]
    scenario = boot_store(days=7, units=(0, 3), requests=shoppers)
    hidden = measure_run(save(tmp_path, scenario)).hidden
    assert (hidden.substitutions, hidden.walk_aways) == (3, 1)
    assert (hidden.substitution_rate, hidden.walk_away_rate) == (0.75, 0.25)


@dataclass(frozen=True)
class FourVisitsADay:
    """Four people come in every day and one of them asks for a size 8."""

    def requests_for(self, day: BusinessDay, discount_bps: Mapping[str, int]) -> DayDemand:
        return DayDemand(4, (Request(f"{day.day}/visit-1", day.opens_at, SIZE_8),))


def test_conversion_is_the_share_of_visitors_who_ask_for_something(tmp_path: Path) -> None:
    # The request handed in by hand came with no visit, so it is not part of the share.
    scenario = replace(
        boot_store(days=7, requests=[buy("by-hand", DAY_ONE)]), demand=FourVisitsADay()
    )
    hidden = measure_run(save(tmp_path, scenario)).hidden
    assert (hidden.visits, hidden.requests) == (28, 8)
    assert hidden.conversion == 0.25


# --- A share of nothing ---


def test_a_share_with_nothing_to_divide_by_is_none_and_not_zero(tmp_path: Path) -> None:
    measures = measure_run(save(tmp_path, boot_store(days=7, requests=[])))
    hidden, observed = measures.hidden, measures.observed
    assert hidden.requests == 0
    # Nobody counted the visits, which is not the same as nobody coming in.
    assert hidden.visits is None
    assert hidden.conversion is None
    assert hidden.substitution_rate is None
    assert hidden.walk_away_rate is None
    assert hidden.unmet_first_choice_share is None
    (store,) = measures.by_store
    assert store.observed.best_size_share is None
    assert [size.share for size in store.observed.sizes] == [None, None]
    assert observed.stockouts.median_days is None
    # Here there is something to divide by, and the answer really is 0 or 1.
    assert observed.stockouts.empty_share == 0.0
    assert observed.zero_sales_day_share == 1.0


# --- Sizes ---


def test_sizes_are_listed_from_small_to_large_and_not_by_their_labels(tmp_path: Path) -> None:
    requests = [
        buy("r1", DAY_ONE, SIZE_8),
        buy("r2", DAY_ONE, SIZE_9),
        buy("r3", DAY_ONE, SIZE_9, hour=13),
        buy("r4", DAY_ONE, SIZE_10),
    ]
    scenario = boot_store(days=7, units=(5, 5), requests=requests, size_10_launch=DAY_ONE)
    (store,) = measure_run(save(tmp_path, scenario)).by_store
    assert store.observed.sizes == (
        SizeShare(size_index=0, size="8", units=1, share=0.25),
        SizeShare(size_index=1, size="9", units=2, share=0.5),
        SizeShare(size_index=2, size="10", units=1, share=0.25),
    )
    assert store.observed.best_size_share == 0.5


def test_a_size_that_never_sold_is_listed_with_zero(tmp_path: Path) -> None:
    scenario = boot_store(days=7, units=(5, 5), requests=[buy("r1", DAY_ONE, SIZE_9)])
    (store,) = measure_run(save(tmp_path, scenario)).by_store
    assert [(size.size, size.units, size.share) for size in store.observed.sizes] == [
        ("8", 0, 0.0),
        ("9", 1, 1.0),
    ]


def test_sizes_are_not_added_up_across_stores(tmp_path: Path) -> None:
    # The first size of a clothing store and of a shoe store have nothing in common.
    stores = [boot_store(days=7, store=FixtureStore(f"store-{n}")) for n in range(2)]
    measures = measure_run(save(tmp_path, *stores))
    assert measures.observed.sizes == ()
    assert measures.observed.best_size_share is None
    assert variation(measures.observed_variation, "best_size_share").median == 0.5


# --- Many stores ---


def shop(index: int, sold: int, empty_from: int) -> StoreScenario:
    """A store that sells `sold` size 8s, the last one on the day the shelf has to be empty."""
    last = [buy(f"r{n}", in_days(empty_from), hour=11 + n) for n in range(sold)]
    store = FixtureStore(f"store-{index}")
    return boot_store(days=7, units=(sold, 1), requests=last, store=store)


def test_the_whole_run_and_the_spread_across_stores(tmp_path: Path) -> None:
    # Stockouts of 7, 7 and 1 days. The first store never had a size 8 and nobody asked.
    stores = [shop(0, 0, 0), shop(1, 1, 0), shop(2, 5, 6)]
    measures = measure_run(save(tmp_path, *stores))
    assert [store.store_id for store in measures.by_store] == ["store-0", "store-1", "store-2"]
    assert measures.stores == 3
    assert measures.observed.units_sold == 6
    assert measures.observed.variant_days == 42
    # Over all stockouts together, not an average of each store's average.
    assert measures.hidden.stockouts.stockouts == 3
    assert measures.hidden.stockouts.median_days == 7.0
    assert measures.hidden.stockouts.mean_days == 5.0
    assert variation(measures.observed_variation, "units_sold") == Variation(
        "units_sold", stores=3, smallest=0, median=1, largest=5
    )
    # Two stores had requests. The third has no rate, and it is left out, not counted as 0.
    assert variation(measures.hidden_variation, "walk_away_rate") == Variation(
        "walk_away_rate", stores=2, smallest=0.0, median=0.0, largest=0.0
    )
    assert variation(measures.hidden_variation, "conversion") == Variation(
        "conversion", stores=0, smallest=None, median=None, largest=None
    )


# --- The two reports ---


def test_the_json_keeps_the_two_layers_apart(shortage: RunMeasures) -> None:
    saved = json.loads(shortage.to_json())
    assert saved["observed"]["units_sold"] == 2
    assert saved["hidden"]["substitutions"] == 1
    assert saved["by_store"][0]["store_id"] == "store-0"
    assert "substitutions" not in saved["observed"]
    assert "units_sold" not in saved["hidden"]


def test_the_written_report_explains_its_numbers_and_labels_the_layers(
    shortage: RunMeasures,
) -> None:
    text = shortage.to_markdown()
    observed, hidden = text.index("(observed)"), text.index("(hidden)")
    assert observed < text.index("Units sold") < hidden < text.index("Took something else")
    rows = [line for line in text[:hidden].splitlines() if line.startswith("| Units sold")]
    assert rows[0].split("|")[2].strip() == "2"
    assert "66.7%" in text[hidden:]
    # No number stands there without a sentence next to it.
    for line in text.splitlines():
        if line.startswith("| ") and "|---" not in line and line.count("|") == 4:
            assert line.split("|")[3].strip(), line


def test_an_unknown_number_is_written_as_unknown(tmp_path: Path) -> None:
    text = measure_run(save(tmp_path, boot_store(days=7, requests=[]))).to_markdown()
    assert "None" not in text
    assert "nothing to measure" in text


def test_a_run_that_was_interrupted_is_refused(tmp_path: Path) -> None:
    run_dir = save(tmp_path, boot_store(days=7))
    (run_dir / "manifest.json").unlink()
    with pytest.raises(ValueError, match="not finished"):
        measure_run(run_dir)


# --- Generated stores ---


def test_the_numbers_of_a_generated_run_agree_with_its_rows(generated: Path) -> None:
    measures = measure_run(generated)
    observed, hidden = read_observed(generated), read_hidden(generated)
    assert (measures.stores, measures.days) == (3, 28)
    assert measures.observed.units_sold == sum(sale.units for sale in observed.sales) > 0
    assert measures.observed.variant_days == len(observed.snapshots)
    assert measures.observed.variants_listed == len(observed.catalog)
    assert measures.hidden.requests == len(hidden.outcomes)
    assert measures.hidden.visits == sum(day.visits for day in hidden.traffic)
    empty = sum(balance.physical_units <= 0 for balance in hidden.balances)
    assert measures.hidden.stockouts.empty_variant_days == empty > 0
    assert sum(measures.observed.paid_cents.values()) == sum(s.paid_cents for s in observed.sales)


def test_every_share_of_a_generated_run_is_between_zero_and_one(generated: Path) -> None:
    measures = measure_run(generated)
    checked = 0
    for part in (measures, *measures.by_store):
        shares = [
            part.observed.zero_sales_day_share,
            part.observed.zero_sales_week_share,
            part.observed.best_size_share,
            part.observed.stockouts.empty_share,
            part.hidden.stockouts.empty_share,
            part.hidden.substitution_rate,
            part.hidden.walk_away_rate,
            part.hidden.unmet_first_choice_share,
            part.hidden.conversion,
            *(size.share for size in part.observed.sizes),
        ]
        for share in shares:
            assert share is None or 0 <= share <= 1
            checked += share is not None
    assert checked > 30
    for store in measures.by_store:
        assert sum(size.units for size in store.observed.sizes) == store.observed.units_sold
        assert sum(size.share for size in store.observed.sizes) == pytest.approx(1)
