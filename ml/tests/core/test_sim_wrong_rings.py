"""A sale that is rung up as another size: what the runtime does with the shelf and the books.

What the till is told is written by hand here. The world's own mistakes are tested in
tests/integration/. One boot in sizes 8 and 9, and the 9 costs ten dollars more. The check of the
stock itself is tested by hand in test_sim_reconcile.py.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, replace
from datetime import timedelta
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, DAY_TWO, SIZE_8, SIZE_9, at
from sim_fixture import two_size_store as plain_store
from test_sim_exchanges import WrittenExchanges
from test_sim_late_entries import HALF_PAST_TEN, PRICES, Bookkeeper

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import (
    Adjustment,
    Evening,
    Request,
    ReturnVisit,
    StoreScenario,
    VariantInfo,
    Visible,
)
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.observations.hidden import WrongRing
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, run_to_disk

BUYS_8 = Request("r1", at(DAY_ONE, 11), SIZE_8)
BACK_TOMORROW = replace(BUYS_8, return_after_days=1)
UNWORN = ReturnVisit(timedelta(hours=2), sellable=True, reason="unworn")
WORN = ReturnVisit(timedelta(hours=2), sellable=False, reason="worn")


@dataclass
class WrittenTill:
    """Whoever is named has their item rung up as that one. It notes all that it hears."""

    answers: Mapping[str, str] = field(default_factory=lambda: {"r1": SIZE_9})
    heard: list[tuple[str, str]] = field(default_factory=list)

    def rung_up_as(self, request_id: str, bought: str) -> str:
        self.heard.append((request_id, bought))
        return self.answers.get(request_id, bought)


def store(till: WrittenTill | None, *requests: Request, **changes: object) -> StoreScenario:
    """Two of each size and three days."""
    shop = plain_store(size_8_units=2, size_9_units=2, days=3, requests=requests or (BUYS_8,))
    return replace(shop, **{"price_cents": PRICES, "till": till, **changes})


def run(scenario: StoreScenario) -> RunResult:
    result = run_batch(run_id="run-1", seed=1, scenarios=[scenario], code_revision="test")
    # A store with a catalog writes its own opening stock down.
    opening = None if scenario.variants else scenario.opening_units
    assert reconcile(result.observed, result.hidden, opening_units=opening) == ()
    return result


def closes(result: RunResult) -> list[tuple[tuple[int, int], tuple[int, int]]]:
    """Of every close the shelf and the record, first of size 8 and then of size 9."""
    shelf = {(row.day, row.variant_id): row.physical_units for row in result.hidden.balances}
    record = {(row.day, row.variant_id): row.recorded_units for row in result.observed.snapshots}
    return [
        tuple((shelf[day, size], record[day, size]) for size in (SIZE_8, SIZE_9))
        for day in (DAY_ONE, DAY_TWO, DAY_THREE)
    ]


def test_the_books_say_what_was_rung_up_and_the_shelf_loses_what_was_bought() -> None:
    till = WrittenTill()
    result = run(store(till))
    assert till.heard == [("r1", SIZE_8)]
    (sale,), (outcome,) = result.observed.sales, result.hidden.outcomes
    assert (sale.variant_id, sale.paid_cents) == (SIZE_9, PRICES[SIZE_9])
    assert (outcome.first_choice, outcome.fulfilled_variant) == (SIZE_8, SIZE_8)
    assert outcome.sale_event_id == sale.event_id
    assert not outcome.substituted
    assert closes(result) == [((1, 2), (2, 1))] * 3
    (ring,) = result.hidden.wrong_rings
    assert ring == WrongRing(
        run_id="run-1",
        store_id="store-0",
        event_id="r1",
        sequence=ring.sequence,
        at=sale.at,
        bought=SIZE_8,
        rung_up=SIZE_9,
        observed_event_id=sale.event_id,
    )


def test_a_till_that_is_never_wrong_changes_nothing() -> None:
    back = {"return_visits": {"r1": UNWORN}, "exchanges": WrittenExchanges()}
    without, never = (run(store(till, BACK_TOMORROW, **back)) for till in (None, WrittenTill({})))
    assert (without.observed, without.hidden) == (never.observed, never.hidden)
    assert never.hidden.wrong_rings == ()


def test_the_till_may_say_that_there_is_none_left() -> None:
    result = run(store(WrittenTill(), opening_units={SIZE_8: 1, SIZE_9: 0}))
    assert closes(result) == [((0, 1), (0, -1))] * 3


def test_the_markdown_is_that_of_what_was_rung_up() -> None:
    office = Bookkeeper(cheap_days=(DAY_ONE,))  # the 8 is a quarter off
    too_dear = run(store(WrittenTill(), back_office=office))
    assert [(s.paid_cents, s.discount_bps) for s in too_dear.observed.sales] == [(13000, 0)]
    buys_9 = replace(BUYS_8, first_choice=SIZE_9)
    too_cheap = run(store(WrittenTill({"r1": SIZE_8}), buys_9, back_office=office))
    assert [(s.paid_cents, s.discount_bps) for s in too_cheap.observed.sales] == [(9000, 2500)]


def test_a_late_sale_is_rung_up_wrong_on_the_day_it_is_keyed_in() -> None:
    """The shelf goes down on day one. The record of the other size only on day two."""
    office = Bookkeeper(cheap_days=(DAY_TWO,))
    late = {"late_entries": {"r1": HALF_PAST_TEN}, "back_office": office}
    till = WrittenTill({"r1": SIZE_8})
    result = run(store(till, replace(BUYS_8, first_choice=SIZE_9), **late))
    assert closes(result) == [((2, 2), (1, 2)), ((2, 1), (1, 2)), ((2, 1), (1, 2))]
    (sale,), (entry,), (ring,) = (
        result.observed.sales,
        result.hidden.late_entries,
        result.hidden.wrong_rings,
    )
    # They paid on day one, so it is the price of that day and not of the day of the entry.
    assert (sale.variant_id, sale.day, sale.paid_cents) == (SIZE_8, DAY_ONE, PRICES[SIZE_8])
    assert (entry.variant_id, entry.observed_event_id) == (SIZE_9, sale.event_id)
    assert (ring.at, ring.observed_event_id) == (sale.at, sale.event_id)
    assert sale.available_at == at(DAY_TWO, 10, 30)


def test_what_comes_back_is_a_9_in_the_books_and_an_8_on_the_shelf() -> None:
    result = run(store(WrittenTill(), BACK_TOMORROW, return_visits={"r1": UNWORN}))
    (sale,), (back,), (why,) = (
        result.observed.sales,
        result.observed.returns,
        result.hidden.return_reasons,
    )
    assert (back.sale_id, back.variant_id) == (sale.event_id, SIZE_9)
    assert back.refund_cents == sale.paid_cents == PRICES[SIZE_9]
    assert (why.variant_id, why.observed_event_id) == (SIZE_8, back.event_id)
    assert closes(result) == [((1, 2), (2, 1)), ((2, 2), (2, 2)), ((2, 2), (2, 2))]


def test_a_worn_one_goes_back_on_neither() -> None:
    result = run(store(WrittenTill(), BACK_TOMORROW, return_visits={"r1": WORN}))
    assert closes(result) == [((1, 2), (2, 1))] * 3


def test_an_exchange_goes_by_what_was_really_bought() -> None:
    """They have an 8 at home. That the books say 9 does not keep them from asking for a 9."""
    till, swaps = WrittenTill({"r1": SIZE_9, "r1/exchange": SIZE_8}), WrittenExchanges()
    result = run(store(till, BACK_TOMORROW, return_visits={"r1": UNWORN}, exchanges=swaps))
    assert swaps.heard == [("r1", SIZE_8, SIZE_8)]
    # The second pair is a sale like any other, so it can be rung up wrong as well.
    assert till.heard == [("r1", SIZE_8), ("r1/exchange", SIZE_9)]
    assert [row.fulfilled_variant for row in result.hidden.outcomes] == [SIZE_8, SIZE_9]
    assert [row.variant_id for row in result.observed.sales] == [SIZE_9, SIZE_8]
    assert closes(result)[-1] == ((2, 1), (1, 2))


@dataclass
class Watcher(Bookkeeper):
    """An owner who also notes what was found empty."""

    empty: list[frozenset[str]] = field(default_factory=list)

    def evening(self, day: BusinessDay, visible: Visible) -> Evening:
        self.empty.append(visible.found_empty_on(day.day))
        return super().evening(day, visible)


def test_the_owner_hears_of_an_empty_place_by_what_the_record_said_before_the_sale() -> None:
    """By the record there is one 9. It is not there, so they take the 8, and that is rung as a 9.

    Then the record says 0 as well. But whoever served them had looked for the 9 before that.
    """
    office, wants_9 = Watcher(), replace(BUYS_8, first_choice=SIZE_9, alternatives=(SIZE_8,))
    typo = Adjustment("typo", at(DAY_ONE, 10, 30), SIZE_9, 1, "typed by mistake")
    shop = store(WrittenTill(), wants_9, opening_units={SIZE_8: 2, SIZE_9: 0}, adjustments=(typo,))
    result = run(replace(shop, back_office=office))
    assert closes(result)[0] == ((1, 2), (0, 0))
    assert result.hidden.outcomes[0].substituted
    assert SIZE_9 in office.empty[0]


def with_a_catalog(till: WrittenTill) -> StoreScenario:
    """The boot in black in two sizes and in brown in one, a sandal, and a 10 that comes later."""
    names = {
        SIZE_8: ("boot", "black", 8),
        SIZE_9: ("boot", "black", 9),
        "boot-brown-8": ("boot", "brown", 8),
        "boot-black-10": ("boot", "black", 10),
        "sandal-black-8": ("sandal", "black", 8),
    }
    launch = {"boot-black-10": DAY_TWO}
    return store(
        till,
        opening_units=dict.fromkeys(names, 2),
        price_cents=dict.fromkeys(names, 12000),
        launch_day=launch,
        variants=tuple(
            VariantInfo(
                name,
                style,
                color,
                str(size),
                size,
                "supplier-1",
                launch.get(name, DAY_ONE),
                5000,
                12000,
            )
            for name, (style, color, size) in names.items()
        ),
    )


def test_another_colour_of_the_same_style_can_be_rung_up() -> None:
    result = run(with_a_catalog(WrittenTill({"r1": "boot-brown-8"})))
    assert [row.variant_id for row in result.observed.sales] == ["boot-brown-8"]


@pytest.mark.parametrize("other", ["boot-black-13", "sandal-black-8", "boot-black-10"])
def test_what_nobody_can_mistake_it_for_is_refused(other: str) -> None:
    """One the store does not carry, another style, and one that is not on sale yet."""
    with pytest.raises(ValueError, match=f"r1.*{other}"):
        run(with_a_catalog(WrittenTill({"r1": other})))


def test_the_table_has_a_file_only_when_it_has_a_row(tmp_path: Path) -> None:
    for name, till, rows in (("never", WrittenTill({}), 0), ("once", WrittenTill(), 1)):
        folder = run_to_disk(run_id="r", seed=1, scenarios=[store(till)], root=tmp_path / name)
        assert len(read_hidden(folder).wrong_rings) == rows
        assert bool(list(folder.rglob("*wrong_rings*"))) == bool(rows)


def test_nothing_the_store_can_see_says_which_sale_it_was() -> None:
    """Beside the same days with somebody who did buy the 9, every row of the store is the same."""
    office = Bookkeeper()
    wrong = run(store(WrittenTill(), back_office=office.fresh()))
    right = run(store(None, replace(BUYS_8, first_choice=SIZE_9), back_office=office.fresh()))
    for table in fields(wrong.observed):
        assert getattr(wrong.observed, table.name) == getattr(right.observed, table.name)
    assert wrong.hidden != right.hidden
