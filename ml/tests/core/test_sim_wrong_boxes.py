"""A pair in the box of another size, and a record that is wrong before the first day.

Who puts what where is written by hand here. The world's own mistakes are tested in
tests/integration/. One boot in sizes 8 and 9, two of each. A mix-up moves the shelf and never the
record, and a hidden row says so. The check of the stock is tested by hand in test_sim_reconcile.py.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field, fields, replace
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, DAY_TWO, SIZE_8, SIZE_9, at
from test_sim_exchanges import WrittenExchanges
from test_sim_late_entries import HALF_PAST_TEN, Bookkeeper
from test_sim_wrong_rings import BACK_TOMORROW, BUYS_8, UNWORN, WrittenTill, closes, with_a_catalog
from test_sim_wrong_rings import store as shop_with_a_till

from jambo_ml.simulate.core.interfaces import Request, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.observations.hidden import WrongBox
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, run_to_disk

WANTS_9 = Request("r2", at(DAY_ONE, 12), SIZE_9)
AN_8_IN_A_9 = (SIZE_8, SIZE_9)


@dataclass
class WrittenFloor:
    """After whoever is named, a pair of the one is in the box of the other. It notes all."""

    answers: Mapping[str, tuple[str, str]] = field(default_factory=lambda: {"r1": AN_8_IN_A_9})
    heard: list[tuple[str, str, dict[str, int]]] = field(default_factory=list)

    def put_back_as(
        self, request_id: str, asked_for: str, shelf: Mapping[str, int]
    ) -> tuple[str, str] | None:
        self.heard.append((request_id, asked_for, dict(shelf)))
        return self.answers.get(request_id)


def store(floor: WrittenFloor | None, *requests: Request, **changes: object) -> StoreScenario:
    """Two of each size and three days."""
    return shop_with_a_till(None, *requests, **{"floor": floor, **changes})


def run(scenario: StoreScenario) -> RunResult:
    result = run_batch(run_id="run-1", seed=1, scenarios=[scenario], code_revision="test")
    opening = None if scenario.variants else scenario.opening_units
    assert reconcile(result.observed, result.hidden, opening_units=opening) == ()
    return result


def shelves(floor: WrittenFloor) -> list[tuple[str, str, int, int]]:
    return [(name, asked, shelf[SIZE_8], shelf[SIZE_9]) for name, asked, shelf in floor.heard]


# --- After a request ---


def test_the_shelf_moves_the_record_does_not_and_a_hidden_row_says_so() -> None:
    floor = WrittenFloor()
    result = run(store(floor))
    # They hear of the shelf once the 8 is sold: one 8 is left. That one goes into the box of a 9.
    assert shelves(floor) == [("r1", SIZE_8, 1, 2)]
    assert closes(result) == [((0, 1), (3, 2))] * 3
    (box,), (outcome,) = result.hidden.wrong_boxes, result.hidden.outcomes
    assert box == WrongBox(
        run_id="run-1",
        store_id="store-0",
        event_id="r1",
        sequence=outcome.sequence,
        at=BUYS_8.at,
        pair=SIZE_8,
        box=SIZE_9,
    )
    # The shopper has what they came for.
    assert outcome.fulfilled_variant == SIZE_8


def test_a_floor_where_all_goes_back_where_it_belongs_changes_nothing() -> None:
    back = {"return_visits": {"r1": UNWORN}, "exchanges": WrittenExchanges()}
    without, never = (run(store(f, BACK_TOMORROW, **back)) for f in (None, WrittenFloor({})))
    assert (without.observed, without.hidden) == (never.observed, never.hidden)
    assert never.hidden.wrong_boxes == ()


def test_the_next_shopper_finds_what_the_boxes_say() -> None:
    """By the boxes there are three 9s, and the last 8 is gone for whoever wants one."""
    wants_8 = replace(WANTS_9, first_choice=SIZE_8)
    result = run(store(WrittenFloor(), BUYS_8, wants_8))
    assert [row.fulfilled_variant for row in result.hidden.outcomes] == [SIZE_8, None]
    floor = WrittenFloor({"r1": (SIZE_9, SIZE_8), "r2": AN_8_IN_A_9})
    result = run(store(floor, BUYS_8, wants_8))
    assert shelves(floor) == [("r1", SIZE_8, 1, 2), ("r2", SIZE_8, 1, 1)]
    assert closes(result) == [((0, 0), (2, 2))] * 3


def test_also_after_somebody_who_got_nothing() -> None:
    floor = WrittenFloor({"r1": (SIZE_9, SIZE_8)})
    result = run(store(floor, opening_units={SIZE_8: 0, SIZE_9: 2}))
    assert result.hidden.outcomes[0].fulfilled_variant is None
    assert shelves(floor) == [("r1", SIZE_8, 0, 2)]
    assert closes(result) == [((1, 0), (1, 2))] * 3


def test_it_is_asked_after_every_wish_that_is_answered() -> None:
    """After each of two wishes, before the second is answered, and after an exchange."""
    second = replace(BUYS_8, request_id="r1/second", first_choice=SIZE_9)
    floor, swaps = WrittenFloor({}), WrittenExchanges()
    both = replace(BACK_TOMORROW, second=second)
    run(store(floor, both, return_visits={"r1": UNWORN}, exchanges=swaps))
    assert shelves(floor) == [
        ("r1", SIZE_8, 1, 2),
        ("r1/second", SIZE_9, 1, 1),
        # On the next day the 8 is back on the shelf, and a 9 has gone for it.
        ("r1/exchange", SIZE_9, 2, 0),
    ]


def test_a_late_sale_mixes_up_the_shelf_on_the_day_itself() -> None:
    office = Bookkeeper()
    late = {"late_entries": {"r1": HALF_PAST_TEN}, "back_office": office}
    result = run(store(WrittenFloor(), **late))
    assert closes(result) == [((0, 2), (3, 2)), ((0, 1), (3, 2)), ((0, 1), (3, 2))]


def test_a_count_of_both_puts_both_records_right() -> None:
    office = Bookkeeper(recounts={DAY_TWO: (SIZE_8, SIZE_9)})
    result = run(store(WrittenFloor(), back_office=office))
    assert closes(result) == [((0, 1), (3, 2)), ((0, 0), (3, 3)), ((0, 0), (3, 3))]


def test_with_a_till_that_is_wrong_too_the_two_add_up() -> None:
    """The 8 is rung up as a 9, and then the other 8 goes into the box of a 9."""
    result = run(replace(store(WrittenFloor()), till=WrittenTill()))
    assert closes(result) == [((0, 2), (3, 1))] * 3
    assert len(result.hidden.wrong_rings) == len(result.hidden.wrong_boxes) == 1


@pytest.mark.parametrize(
    "mixed",
    [
        (SIZE_8, SIZE_8),
        (SIZE_8, "boot-brown-8"),
        (SIZE_8, "sandal-black-8"),
        (SIZE_8, "boot-black-10"),
        ("boot-black-10", SIZE_8),
        (SIZE_8, "boot-black-13"),
        ("boot-black-13", SIZE_8),
    ],
)
def test_a_box_that_is_of_no_other_size_of_the_shoe_is_refused(mixed: tuple[str, str]) -> None:
    """Its own box, another colour, another style, one not on sale yet and one nobody carries."""
    shop = replace(with_a_catalog(WrittenTill({})), floor=WrittenFloor({"r1": mixed}))
    with pytest.raises(ValueError, match="r1.*no other size of the same shoe"):
        run(shop)


def test_a_pair_that_is_not_there_is_refused() -> None:
    with pytest.raises(ValueError, match=f"{SIZE_8}.*none on the shelf"):
        run(store(WrittenFloor(), opening_units={SIZE_8: 1, SIZE_9: 0}))


def test_the_floor_can_look_at_the_shelf_and_not_move_it() -> None:
    class Grabs(WrittenFloor):
        def put_back_as(self, request_id: str, asked_for: str, shelf: Mapping[str, int]) -> None:
            shelf[SIZE_8] = 7

    with pytest.raises(TypeError):
        run(store(Grabs()))


# --- Before the first day ---


def test_the_record_can_start_at_another_number_than_the_shelf() -> None:
    shop = replace(
        with_a_catalog(WrittenTill({})),
        opening_record={**with_a_catalog(WrittenTill({})).opening_units, SIZE_8: 0, SIZE_9: 5},
    )
    result = run(shop)
    says = {row.variant_id: row.recorded_units for row in result.observed.opening_stock}
    there = {row.variant_id: row.physical_units for row in result.hidden.opening_balances}
    assert (says, there) == (shop.opening_record, shop.opening_units)
    # One 8 is sold, of which the record had none.
    assert closes(result) == [((1, -1), (2, 5))] * 3


def test_a_record_that_starts_right_is_the_same_as_none() -> None:
    shop = with_a_catalog(WrittenTill({}))
    one, two = run(shop), run(replace(shop, opening_record=dict(shop.opening_units)))
    assert (one.observed, one.hidden) == (two.observed, two.hidden)


@pytest.mark.parametrize(
    ("changes", "why"),
    [
        ({SIZE_8: -1}, "whole units, 0 or more"),
        ({SIZE_8: 1.5}, "whole units, 0 or more"),
        ({"boot-black-13": 1}, "exactly the variants"),
        # It is not on sale before the second day, so nobody can have mixed it up or lost it.
        ({"boot-black-10": 3}, "not on sale yet"),
    ],
)
def test_a_first_record_that_could_not_be_is_refused(changes: dict[str, int], why: str) -> None:
    shop = with_a_catalog(WrittenTill({}))
    with pytest.raises(ValueError, match=why):
        run(replace(shop, opening_record={**shop.opening_units, **changes}))


def test_a_first_record_has_to_have_every_variant() -> None:
    with pytest.raises(ValueError, match="exactly the variants"):
        run(store(None, opening_record={SIZE_8: 2}))


# --- What is hidden ---


def test_the_table_has_a_file_only_when_it_has_a_row(tmp_path: Path) -> None:
    for name, floor, rows in (("never", WrittenFloor({}), 0), ("once", WrittenFloor(), 1)):
        folder = run_to_disk(run_id="r", seed=1, scenarios=[store(floor)], root=tmp_path / name)
        assert len(read_hidden(folder).wrong_boxes) == rows
        assert bool(list(folder.rglob("*wrong_boxes*"))) == bool(rows)


def test_nothing_the_store_can_see_says_that_it_happened() -> None:
    """As long as nobody counts and nobody is let down, every row of the store is the same."""
    office = Bookkeeper()
    mixed = run(store(WrittenFloor(), back_office=office.fresh()))
    right = run(store(None, back_office=office.fresh()))
    for table in fields(mixed.observed):
        assert getattr(mixed.observed, table.name) == getattr(right.observed, table.name)
    assert mixed.hidden != right.hidden
