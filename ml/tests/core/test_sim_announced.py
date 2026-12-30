"""Items a store first hears of during the run: when they are listed, and what stays silent before.

These are small stores written by hand, so each test shows one rule by itself. Generated stores
with new collections are tested in tests/integration/test_sim_world_collections.py.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, replace
from datetime import date, timedelta

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, DAY_TWO, SIZE_8, SIZE_9, at, two_size_store

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import (
    Adjustment,
    Delivery,
    Evening,
    LateSpell,
    Loss,
    Morning,
    PlacedOrder,
    Request,
    ReturnVisit,
    StoreScenario,
    VariantInfo,
    Visible,
    listed_later,
)
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.observations.observed import CatalogRow
from jambo_ml.simulate.reconcile import reconcile

SIZE_10 = "boot-black-10"
PRICE = 12000
DAY = timedelta(days=1)
DAY_FOUR = DAY_ONE + 3 * DAY


def boot(variant_id: str, launch: date = DAY_ONE, announced: date | None = None) -> VariantInfo:
    size = variant_id.rsplit("-", 1)[1]
    return VariantInfo(
        variant_id=variant_id,
        style_id="boot",
        color="black",
        size=size,
        size_index=int(size),
        supplier_id="supplier-1",
        launch_day=launch,
        cost_cents=5000,
        list_price_cents=PRICE,
        announced_day=announced,
    )


def store(
    *,
    announced: date | None = DAY_TWO,
    launch: date = DAY_FOUR,
    days: int = 4,
    units: int = 0,
    **changes: object,
) -> StoreScenario:
    """The two boots of the fixture, and a size 10 that the store hears of later."""
    base = two_size_store(days=days, requests=())
    return replace(
        base,
        opening_units={**base.opening_units, SIZE_10: units},
        price_cents={**base.price_cents, SIZE_10: PRICE},
        launch_day={SIZE_10: launch},
        variants=(boot(SIZE_8), boot(SIZE_9), boot(SIZE_10, launch, announced)),
        **changes,
    )


def run(scenario: StoreScenario) -> RunResult:
    return run_batch(run_id="run-1", seed=1, scenarios=[scenario], code_revision="test")


def listed(result: RunResult) -> dict[str, CatalogRow]:
    return {row.variant_id: row for row in result.observed.catalog}


def mentions(result: RunResult, variant_id: str) -> set[str]:
    """The tables of both layers that have a row about this variant."""
    return {
        table.name
        for log in (result.observed, result.hidden)
        for table in fields(log)
        for row in getattr(log, table.name)
        if getattr(row, "variant_id", None) == variant_id
    }


# --- When the row is written ---


def test_an_item_is_listed_at_the_opening_of_the_day_the_store_hears_of_it() -> None:
    result = run(store())
    rows = listed(result)
    assert list(rows) == [SIZE_8, SIZE_9, SIZE_10]
    assert rows[SIZE_8].available_at == at(DAY_ONE, 10)
    new = rows[SIZE_10]
    assert (new.at, new.available_at, new.launch_day) == (
        at(DAY_TWO, 10),
        at(DAY_TWO, 10),
        DAY_FOUR,
    )
    # The day the store heard of it is its time. There is no column that says it again.
    assert "announced_day" not in {column.name for column in fields(CatalogRow)}


def test_it_was_not_there_at_the_opening_so_it_has_no_opening_stock() -> None:
    result = run(store())
    assert {row.variant_id for row in result.observed.opening_stock} == {SIZE_8, SIZE_9}
    assert {row.variant_id for row in result.hidden.opening_balances} == {SIZE_8, SIZE_9}
    # Its first closing row is the one of its launch day, and the stock adds up without the other.
    closing = [row for row in result.observed.snapshots if row.variant_id == SIZE_10]
    assert [(row.day, row.recorded_units) for row in closing] == [(DAY_FOUR, 0)]
    assert reconcile(result.observed, result.hidden) == ()


@pytest.mark.parametrize("announced", [None, DAY_ONE, DAY_ONE - DAY])
def test_an_item_known_by_the_first_day_is_listed_like_the_others(announced: date | None) -> None:
    result = run(store(announced=announced))
    assert result.observed == run(store(announced=None)).observed
    assert listed(result)[SIZE_10].available_at == at(DAY_ONE, 10)
    assert SIZE_10 in {row.variant_id for row in result.observed.opening_stock}


def test_on_a_closed_day_it_waits_for_the_next_opening() -> None:
    result = run(store(closed_days=frozenset({DAY_TWO})))
    assert listed(result)[SIZE_10].available_at == at(DAY_THREE, 10)


def test_an_item_the_store_never_hears_of_in_the_run_is_nowhere_in_the_records() -> None:
    later = DAY_FOUR + 5 * DAY
    assert mentions(run(store(announced=DAY_FOUR + DAY, launch=later)), SIZE_10) == set()
    # The last day is a closed one, so the next opening is after the run.
    shut = store(announced=DAY_FOUR, launch=later, closed_days=frozenset({DAY_FOUR}))
    assert mentions(run(shut), SIZE_10) == set()


def test_the_numbers_of_the_records_follow_the_time_they_were_written() -> None:
    # Someone corrects a record in the night, before the opening at which the item is listed.
    night = Adjustment("a1", at(DAY_ONE, 23), SIZE_8, 1, "typing")
    opening = Adjustment("a2", at(DAY_TWO, 10), SIZE_9, 1, "typing")
    observed = run(store(adjustments=(night, opening))).observed
    corrected = {row.at: row.sequence for row in observed.adjustments}
    new = next(row for row in observed.catalog if row.variant_id == SIZE_10)
    assert corrected[night.at] < new.sequence < corrected[opening.at]
    numbered = {
        row.sequence: row.available_at
        for table in ("catalog", "snapshots", "adjustments", "opening_stock")
        for row in getattr(observed, table)
    }
    assert sorted(numbered) == list(range(1, len(numbered) + 1))
    assert [numbered[n] for n in sorted(numbered)] == sorted(numbered.values())
    assert new.event_id == f"obs-{new.sequence:06d}"


def test_the_days_new_items_are_listed_are_worked_out_in_one_place() -> None:
    variants = store().variants
    assert listed_later(variants, DAY_ONE, frozenset()) == {SIZE_10: DAY_TWO}
    assert listed_later(variants, DAY_ONE, frozenset({DAY_TWO, DAY_THREE})) == {SIZE_10: DAY_FOUR}
    assert listed_later(variants, DAY_TWO, frozenset()) == {}


# --- What may not happen before ---


@dataclass
class Owner:
    """An owner who does what it is told, whatever the store's list says."""

    order_on: date | None = None
    count_on: date | None = None
    put_off_on: date | None = None
    too_small_on: date | None = None

    def fresh(self) -> "Owner":
        return self

    def morning(self, day: BusinessDay, visible: Visible) -> Morning:
        prices = {SIZE_8: PRICE, SIZE_9: PRICE} | ({SIZE_10: PRICE} if day.day >= DAY_FOUR else {})
        boxes = ()
        if self.order_on is not None and day.day == self.order_on + DAY:
            boxes = (Delivery("po-1/final", "po-1", SIZE_10, 3),)
        return Morning(prices, deliveries=boxes, recounts=self._if(self.count_on, day))

    def evening(self, day: BusinessDay, visible: Visible) -> Evening:
        order = PlacedOrder("po-1", SIZE_10, "supplier-1", 3, 5000, day.day, day.day + DAY)
        orders = (order,) if day.day == self.order_on else ()
        too_small = tuple((name, "sum") for name in self._if(self.too_small_on, day))
        put_off = self._if(self.put_off_on, day)
        return Evening(0, 0, orders=orders, deferred=put_off, too_small=too_small)

    @staticmethod
    def _if(chosen: date | None, day: BusinessDay) -> tuple[str, ...]:
        return (SIZE_10,) if day.day == chosen else ()


@pytest.mark.parametrize(
    "owner",
    [
        Owner(order_on=DAY_ONE),
        Owner(count_on=DAY_ONE),
        Owner(put_off_on=DAY_ONE),
        Owner(too_small_on=DAY_ONE),
    ],
    ids=["an order", "a count", "an order put off", "an order that is too small"],
)
def test_an_owner_cannot_act_on_an_item_nobody_told_them_of(owner: Owner) -> None:
    with pytest.raises(ValueError, match=f"{SIZE_10}.*not heard of"):
        run(store(back_office=owner))


def test_from_that_day_on_the_owner_can_order_it_and_it_sells_from_its_launch_day() -> None:
    wants = Request("r1", at(DAY_FOUR, 12), SIZE_10)
    result = run(store(back_office=Owner(order_on=DAY_TWO), requests=(wants,)))
    assert [sale.variant_id for sale in result.observed.sales] == [SIZE_10]
    closing = [row for row in result.observed.snapshots if row.variant_id == SIZE_10]
    assert [(row.day, row.recorded_units) for row in closing] == [(DAY_FOUR, 2)]
    assert reconcile(result.observed, result.hidden) == ()


@dataclass(frozen=True)
class WatchedShelf:
    """Nothing goes wrong. It notes which variants it was shown on which day."""

    shown: dict[date, set[str]] = field(default_factory=dict)

    def return_visit(self, request_id: str, day: BusinessDay) -> ReturnVisit | None:
        return None

    def losses_on(self, day: BusinessDay, shelf: Mapping[str, int]) -> tuple[Loss, ...]:
        self.shown[day.day] = set(shelf)
        return ()

    def typed_units(self, delivery: Delivery) -> int:
        return delivery.received

    def late_spell(self, day: BusinessDay) -> LateSpell | None:
        return None


def test_what_goes_missing_is_drawn_from_what_is_listed() -> None:
    # The losses of a day are drawn variant by variant. An item that nobody has heard of would
    # move the draws of all the others, months before it exists for the store.
    watched = WatchedShelf()
    run(store(troubles=watched))
    assert watched.shown[DAY_ONE] == {SIZE_8, SIZE_9}
    assert watched.shown[DAY_TWO] == {SIZE_8, SIZE_9, SIZE_10}


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        ({"units": 2}, "opens with 2"),
        ({"launch": DAY_TWO, "announced": DAY_THREE}, "launch"),
        ({"launch": DAY_TWO, "closed_days": frozenset({DAY_TWO})}, "launch"),
        ({"adjustments": (Adjustment("a", at(DAY_ONE, 12), SIZE_10, 1, "typing"),)}, "not heard"),
    ],
    ids=["stock at the opening", "after the launch", "after it, by a closed day", "an adjustment"],
)
def test_a_scenario_in_which_that_could_not_be_is_refused(
    changes: dict[str, object], message: str
) -> None:
    with pytest.raises(ValueError, match=message):
        run(store(**changes))
