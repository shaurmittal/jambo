"""New prices during a run: what the store's records say of them, and when.

The stores here are written by hand. The brands' own price lists come from world/price_rises.py, and
tests/integration/test_sim_world_price_rises.py has the stores that get them.
"""

from collections.abc import Callable
from dataclasses import fields, replace
from datetime import date, timedelta
from pathlib import Path

import polars as pl
import pytest
from sim_fixture import (
    DAY_ONE,
    DAY_THREE,
    DAY_TWO,
    SIZE_8,
    SIZE_9,
    FixtureStore,
    at,
    two_size_store,
)
from test_sim_back_office import QUIET_EVENING, WrittenOffice, normal_morning
from test_sim_catalog import boot

from jambo_ml.simulate.core.interfaces import (
    Morning,
    NewPrice,
    Request,
    ReturnVisit,
    StoreScenario,
    VariantInfo,
)
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST, daily_features
from jambo_ml.simulate.observations.observed import ObservedLog, PriceListChange
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, read_observed, run_fingerprint, write_run
from jambo_ml.simulate.weekly import daily_sales_table, on_the_list, weekly_sales_table

SIZE_10 = "boot-black-10"
DAY_FOUR = DAY_ONE + timedelta(days=3)
OLD, NEW = 12000, 12500
DEARER = NewPrice(DAY_TWO, 5200, NEW)


def store(
    *new_prices: NewPrice,
    days: int = 3,
    size_10: VariantInfo | None = None,
    mornings: dict[date, Morning] | None = None,
    **changes: object,
) -> StoreScenario:
    """Two boots for 120 dollars. Size 8 gets these new prices, and size 9 none.

    The owner puts the list price of each day on every tag, unless a morning is written out.
    """
    eight = replace(boot("8", 0, SIZE_8), new_prices=new_prices)
    variants = (eight, boot("9", 1, SIZE_9), *(() if size_10 is None else (size_10,)))
    base = two_size_store(size_8_units=3, days=days, requests=())
    tags = {
        day: normal_morning(
            price_cents={
                v.variant_id: v.on_day(day).list_price_cents
                for v in variants
                if v.launch_day <= day
            }
        )
        for day in (DAY_ONE + timedelta(days=n) for n in range(days))
    }
    if size_10 is not None:
        base = replace(
            base,
            opening_units={**base.opening_units, SIZE_10: 0},
            price_cents={**base.price_cents, SIZE_10: size_10.list_price_cents},
            launch_day={SIZE_10: size_10.launch_day},
        )
    office = WrittenOffice(tags | (mornings or {}))
    return replace(base, variants=variants, back_office=office, **changes)


def run(scenario: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=[scenario], code_revision="test")


def new_lines(result: RunResult) -> list[tuple[date, str, int, int]]:
    return [
        (row.day, row.variant_id, row.cost_cents, row.list_price_cents)
        for row in result.observed.price_list_changes
    ]


def new_tags(result: RunResult) -> list[tuple[date, str, int]]:
    return [(row.day, row.variant_id, row.price_cents) for row in result.observed.price_changes]


def in_the_catalog(result: RunResult, variant_id: str) -> tuple[int, int]:
    (row,) = [row for row in result.observed.catalog if row.variant_id == variant_id]
    return row.cost_cents, row.list_price_cents


def ten(launch: date = DAY_ONE, announced: date | None = None, *new: NewPrice) -> VariantInfo:
    ten = boot("10", 2, SIZE_10)
    return replace(ten, launch_day=launch, announced_day=announced, new_prices=new)


# --- The row ---


def test_a_new_price_is_one_observed_row_at_the_opening_of_its_day() -> None:
    result = run(store(DEARER))
    opening = at(DAY_TWO, 10)
    (row,) = result.observed.price_list_changes
    assert row == PriceListChange(
        run_id="run-1",
        store_id="store-0",
        event_id=row.event_id,
        sequence=row.sequence,
        at=opening,
        available_at=opening,
        day=DAY_TWO,
        variant_id=SIZE_8,
        cost_cents=5200,
        list_price_cents=NEW,
    )
    # The tag follows it, and the catalog keeps what was good when the shoe was listed.
    (tag,) = result.observed.price_changes
    assert (tag.day, tag.price_cents, tag.discount_bps) == (DAY_TWO, NEW, 0)
    assert row.sequence < tag.sequence
    assert in_the_catalog(result, SIZE_8) == (5000, OLD)


def test_it_is_in_the_records_before_the_first_shopper_and_not_on_the_evening_before() -> None:
    log = run(store(DEARER)).observed
    assert log.visible_before(at(DAY_TWO, 10)).price_list_changes == ()
    assert len(log.visible_before(at(DAY_TWO, 10, 1)).price_list_changes) == 1


def test_two_new_prices_are_two_rows_and_the_last_one_stays_good() -> None:
    result = run(store(DEARER, NewPrice(DAY_THREE, 5500, 13000), days=4))
    assert new_lines(result) == [(DAY_TWO, SIZE_8, 5200, NEW), (DAY_THREE, SIZE_8, 5500, 13000)]
    assert new_tags(result) == [(DAY_TWO, SIZE_8, NEW), (DAY_THREE, SIZE_8, 13000)]


def test_a_new_price_after_the_last_day_is_never_written() -> None:
    late = NewPrice(DAY_FOUR, 5200, NEW)
    assert run(store(late)).observed == run(store()).observed


def test_only_the_cost_can_go_up_and_then_the_tag_stays() -> None:
    result = run(store(NewPrice(DAY_TWO, 5200, OLD)))
    assert new_lines(result) == [(DAY_TWO, SIZE_8, 5200, OLD)]
    assert new_tags(result) == []


def test_a_new_price_on_a_closed_day_is_in_the_records_that_day() -> None:
    result = run(store(DEARER, closed_days=frozenset({DAY_TWO})))
    assert new_lines(result) == [(DAY_TWO, SIZE_8, 5200, NEW)]


# --- What a shopper pays ---


def test_who_buys_after_it_pays_the_new_price_and_who_bought_before_gets_the_old_one_back() -> None:
    requests = (
        Request("before", at(DAY_ONE, 11), SIZE_8, return_after_days=2),
        Request("after", at(DAY_TWO, 11), SIZE_8),
        Request("other", at(DAY_TWO, 12), SIZE_9),
    )
    visits = {"before": ReturnVisit(timedelta(hours=2), True, "unworn")}
    result = run(store(DEARER, requests=requests, return_visits=visits))
    assert [sale.paid_cents for sale in result.observed.sales] == [OLD, NEW, OLD]
    (back,) = result.observed.returns
    assert (back.day, back.refund_cents) == (DAY_THREE, OLD)
    assert reconcile(result.observed, result.hidden) == ()


# --- What comes later ---


def test_a_shoe_that_is_listed_and_not_on_sale_yet_has_a_line_and_no_new_tag() -> None:
    waiting = ten(DAY_THREE, None, DEARER)
    result = run(store(size_10=waiting))
    assert in_the_catalog(result, SIZE_10) == (5000, OLD)
    assert new_lines(result) == [(DAY_TWO, SIZE_10, 5200, NEW)]
    # On its first day on sale it has the price that a buyer would expect by then.
    assert new_tags(result) == []


@pytest.mark.parametrize("announced", [DAY_TWO, DAY_THREE], ids=["that day", "later"])
def test_a_shoe_listed_on_that_day_or_later_has_the_new_price_in_the_catalog(
    announced: date,
) -> None:
    result = run(store(size_10=ten(DAY_FOUR, announced, DEARER), days=4))
    assert in_the_catalog(result, SIZE_10) == (5200, NEW)
    assert new_lines(result) == new_tags(result) == []


def test_a_shoe_that_is_listed_before_a_second_rise_has_a_line_for_that_one_only() -> None:
    second = NewPrice(DAY_FOUR, 5500, 13000)
    result = run(store(size_10=ten(DAY_FOUR, DAY_THREE, DEARER, second), days=4))
    assert in_the_catalog(result, SIZE_10) == (5200, NEW)
    assert new_lines(result) == [(DAY_FOUR, SIZE_10, 5500, 13000)]


def test_a_shoe_heard_of_on_a_closed_day_is_listed_with_the_price_of_the_next_open_one() -> None:
    dearer = NewPrice(DAY_THREE, 5200, NEW)
    shut = frozenset({DAY_TWO})
    result = run(store(size_10=ten(DAY_FOUR, DAY_TWO, dearer), days=4, closed_days=shut))
    assert in_the_catalog(result, SIZE_10) == (5200, NEW)
    assert new_lines(result) == []


# --- Nothing gives it away before its day ---


@pytest.mark.parametrize("scenario", ["on sale", "listed", "not heard of"])
def test_until_that_opening_every_row_is_the_one_it_is_without_a_new_price(scenario: str) -> None:
    shoppers = tuple(Request(f"r{n}", at(DAY_ONE, 11 + n), SIZE_8) for n in range(2))
    dearer = NewPrice(DAY_THREE, 5200, NEW)

    def result(*new: NewPrice) -> ObservedLog:
        if scenario == "on sale":
            made = store(*new, requests=shoppers, days=4)
        else:
            heard = DAY_FOUR if scenario == "not heard of" else None
            made = store(size_10=ten(DAY_FOUR, heard, *new), requests=shoppers, days=4)
        return run(made).observed

    opening = at(DAY_THREE, 10)
    before = result(dearer).visible_before(opening)
    assert before == result().visible_before(opening)
    assert before.sales
    assert result(dearer) != result()


# --- Saved, and refused ---


def test_the_table_has_a_file_only_in_a_run_with_a_row_and_survives_the_disk(
    tmp_path: Path,
) -> None:
    result = run(store(DEARER))
    folder = write_run(result, tmp_path / "with")
    assert (read_observed(folder), read_hidden(folder)) == (result.observed, result.hidden)
    without = write_run(run(store()), tmp_path / "without")
    name = "observed/synthetic_observed_price_list_changes.parquet"
    assert (folder / name).exists()
    assert not (without / name).exists()
    assert run_fingerprint(folder) != run_fingerprint(without)


def test_no_column_of_the_records_says_that_a_new_price_is_coming() -> None:
    names = {column.name for column in fields(type(run(store(DEARER)).observed.catalog[0]))}
    assert not {"new_prices", "announced_day"} & names


@pytest.mark.parametrize(
    ("new_prices", "message"),
    [
        ((NewPrice(DAY_ONE, 5200, NEW),), "after the first day"),
        ((DEARER, DEARER), "in the order of their days"),
        ((NewPrice(DAY_THREE, 5200, NEW), DEARER), "in the order of their days"),
        ((NewPrice(DAY_TWO, 5200.0, NEW),), "whole cents"),
        ((NewPrice(DAY_TWO, -1, NEW),), "whole cents"),
        ((NewPrice(DAY_TWO, 5200, 0),), "whole cents"),
    ],
    ids=["on the first day", "twice", "the wrong order", "half cents", "a cost below 0", "free"],
)
def test_an_impossible_new_price_is_refused(new_prices: tuple[NewPrice, ...], message: str) -> None:
    with pytest.raises(ValueError, match=f"{SIZE_8}.*{message}"):
        run(store(*new_prices))


def test_new_prices_need_an_owner_who_puts_them_on_the_tag() -> None:
    with pytest.raises(ValueError, match="nobody"):
        run(replace(store(DEARER), back_office=None))


def written(price_cents: int, **changes: object) -> Callable[[], RunResult]:
    tags = normal_morning(price_cents={SIZE_8: price_cents, SIZE_9: OLD}, **changes)
    return lambda: run(store(DEARER, mornings={DAY_TWO: tags}))


def test_a_tag_that_does_not_follow_the_new_list_is_refused() -> None:
    with pytest.raises(ValueError, match=f"{SIZE_8}.*{NEW}"):
        written(OLD)()
    # A discount explains another price. How it is worked out is the owner's business.
    assert (DAY_TWO, SIZE_8, 9375) in new_tags(written(9375, discount_bps={SIZE_8: 2500})())


def test_a_shoe_on_sale_at_less_has_its_line_that_day_and_its_new_tag_when_the_sale_ends() -> None:
    less = normal_morning(price_cents={SIZE_8: 9000, SIZE_9: OLD}, discount_bps={SIZE_8: 2500})
    result = run(store(DEARER, days=4, mornings={DAY_ONE: less, DAY_TWO: less, DAY_THREE: less}))
    assert new_lines(result) == [(DAY_TWO, SIZE_8, 5200, NEW)]
    assert new_tags(result) == [(DAY_ONE, SIZE_8, 9000), (DAY_FOUR, SIZE_8, NEW)]


def dropped(on: date, price_cents: int, *later: NewPrice) -> Callable[[], RunResult]:
    """Size 8 is dropped on this evening, and has this price from the second day on."""
    tags = normal_morning(price_cents={SIZE_8: price_cents, SIZE_9: OLD})
    made = store(DEARER, *later, mornings={DAY_TWO: tags, DAY_THREE: tags})
    eight, nine = made.variants
    made.back_office.evenings = {on: replace(QUIET_EVENING, dropped=(("boot", "black"),))}
    return lambda: run(replace(made, variants=(eight, replace(nine, style_id="shoe"))))


def test_a_dropped_shoe_may_keep_a_tag_that_it_had_and_no_other() -> None:
    result = dropped(DAY_ONE, OLD)()
    assert new_lines(result) == [(DAY_TWO, SIZE_8, 5200, NEW)]
    assert new_tags(result) == []
    # The new one is right as well: it can be dropped after its tag was changed.
    assert new_tags(dropped(DAY_TWO, NEW)()) == [(DAY_TWO, SIZE_8, NEW)]
    with pytest.raises(ValueError, match=f"{SIZE_8}.*{NEW}"):
        dropped(DAY_ONE, OLD - 100)()
    # On the morning of the second day it was not dropped yet.
    with pytest.raises(ValueError, match=f"on {DAY_TWO} .*{SIZE_8}.*{NEW}"):
        dropped(DAY_TWO, OLD)()


def test_a_dropped_shoe_may_keep_the_price_between_two_rises_and_not_one_still_to_come() -> None:
    again = NewPrice(DAY_THREE, 5400, 13000)
    result = dropped(DAY_TWO, NEW, again)()
    assert new_lines(result) == [(DAY_TWO, SIZE_8, 5200, NEW), (DAY_THREE, SIZE_8, 5400, 13000)]
    assert new_tags(result) == [(DAY_TWO, SIZE_8, NEW)]
    with pytest.raises(ValueError, match=f"on {DAY_TWO} .*{SIZE_8}.*{NEW}"):
        dropped(DAY_ONE, 13000, again)()


# --- What a variant costs on a day, and who asks ---


def test_the_helper_says_what_a_variant_costs_on_any_day(tmp_path: Path) -> None:
    last = NewPrice(DAY_FOUR, 5500, 13000)
    new = ten(DAY_FOUR, DAY_THREE, DEARER, last)
    other = replace(
        store(NewPrice(DAY_THREE, 9000, 20000), days=5),
        store=FixtureStore(store_id="store-1"),
    )
    result = run_batch(
        run_id="run-1",
        seed=1,
        scenarios=[store(DEARER, last, days=5, size_10=new), other],
        code_revision="test",
    )
    folder = write_run(result, tmp_path)
    days = [DAY_ONE + timedelta(days=n) for n in range(5)]
    asked = [
        (name, variant, day)
        for day in reversed(days)
        for name, variant in (
            *(("store-0", v) for v in (SIZE_8, SIZE_9, SIZE_10)),
            *(("store-1", v) for v in (SIZE_8, SIZE_9, "unknown")),
        )
    ]
    schema = ["store_id", "variant_id", "day"]
    rows = pl.DataFrame(asked, schema=schema, orient="row").with_columns(n=pl.row_index())
    found = on_the_list(folder, rows.lazy()).collect()
    # The rows it was given, in their order, with two columns more.
    assert found.drop("cost_cents", "list_price_cents").equals(rows)
    said = {row[:3]: row[4:] for row in found.rows()}

    def over_the_days(name: str, variant: str) -> list[tuple[int | None, int | None]]:
        return [said[name, variant, day] for day in days]

    old, usual = (5000, OLD), [(5000, OLD)] * 5
    assert over_the_days("store-0", SIZE_8) == [old, *[(5200, NEW)] * 2, *[(5500, 13000)] * 2]
    assert over_the_days("store-0", SIZE_9) == over_the_days("store-1", SIZE_9) == usual
    # Listed on the third day at the price of that day. Nothing is known of it before.
    assert over_the_days("store-0", SIZE_10)[2:] == [(5200, NEW), *[(5500, 13000)] * 2]
    assert over_the_days("store-1", SIZE_8) == [old, old, *[(9000, 20000)] * 3]
    assert over_the_days("store-1", "unknown") == [(None, None)] * 5


def test_without_a_new_price_the_helper_says_what_the_catalog_says(tmp_path: Path) -> None:
    folder = write_run(run(store()), tmp_path)
    rows = pl.DataFrame(
        {"store_id": ["store-0"] * 2, "variant_id": [SIZE_9, SIZE_8], "day": [DAY_TWO, DAY_ONE]}
    )
    found = on_the_list(folder, rows.lazy()).collect()
    assert found.rows() == [
        ("store-0", SIZE_9, DAY_TWO, 5000, OLD),
        ("store-0", SIZE_8, DAY_ONE, 5000, OLD),
    ]


def test_no_feature_of_a_forecast_goes_by_a_price_or_a_cost_of_the_store(tmp_path: Path) -> None:
    """The catalog has the price of the day a shoe was listed, and not that of another day.

    So a feature that takes a price from it is wrong after a new list. If this test fails, the new
    feature reads a price: ask on_the_list for the one of the day.
    """
    shoppers = tuple(Request(f"r{n}", at(DAY_ONE, 11 + n), SIZE_8) for n in range(2))
    log = run(store(DEARER, requests=shoppers)).observed
    others = replace(
        log,
        catalog=tuple(replace(r, cost_cents=1, list_price_cents=2) for r in log.catalog),
        price_list_changes=tuple(
            replace(r, cost_cents=3, list_price_cents=4) for r in log.price_list_changes
        ),
        price_changes=tuple(replace(r, price_cents=5) for r in log.price_changes),
    )
    cutoff = at(DAY_THREE, 20)
    assert others != log and log.price_list_changes and log.price_changes
    assert daily_features(log, cutoff) == daily_features(others, cutoff) != ()
    assert FEATURE_ALLOWLIST == ("units_sold", "paid_cents", "adjustment_units", "recorded_units")
    result = run(store(DEARER, requests=shoppers))
    one, other = (
        write_run(replace(result, observed=seen), tmp_path / name)
        for name, seen in (("one", log), ("other", others))
    )
    for level in ("variant", "style_color"):
        table = daily_sales_table(one, level=level)
        assert table.equals(daily_sales_table(other, level=level))
        assert not [name for name in table.columns if "price" in name or "cost" in name]
    assert weekly_sales_table(one).equals(weekly_sales_table(other))
