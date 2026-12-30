"""One store's stock: what is on the shelf, what the records say, and the checkout."""

import pytest
from sim_fixture import DAY_ONE, SIZE_8, SIZE_9, at

from jambo_ml.simulate.core.interfaces import Request
from jambo_ml.simulate.inventory.checkout import checkout
from jambo_ml.simulate.inventory.ledger import Inventory


def one_of_each() -> Inventory:
    return Inventory({SIZE_8: 1, SIZE_9: 1})


def wants_8(*alternatives: str, request_id: str = "r1") -> Request:
    return Request(request_id, at(DAY_ONE, 11), SIZE_8, alternatives=alternatives)


def test_a_sale_takes_one_unit_from_the_shelf_and_from_the_record() -> None:
    stock = one_of_each()
    stock.sell("r1", SIZE_8)
    assert (stock.physical(SIZE_8), stock.recorded(SIZE_8)) == (0, 0)
    assert (stock.physical(SIZE_9), stock.recorded(SIZE_9)) == (1, 1)


def test_an_empty_shelf_cannot_sell() -> None:
    stock = Inventory({SIZE_8: 0})
    with pytest.raises(ValueError, match="none on the shelf"):
        stock.sell("r1", SIZE_8)
    assert stock.physical(SIZE_8) == 0


def test_the_same_event_cannot_change_stock_twice() -> None:
    stock = Inventory({SIZE_8: 2})
    stock.sell("r1", SIZE_8)
    with pytest.raises(ValueError, match="already applied"):
        stock.sell("r1", SIZE_8)
    assert stock.physical(SIZE_8) == 1


def test_an_adjustment_changes_the_record_and_never_the_shelf() -> None:
    stock = one_of_each()
    stock.adjust_record("count-1", SIZE_9, -1)
    assert (stock.physical(SIZE_9), stock.recorded(SIZE_9)) == (1, 0)


def both(stock: Inventory, variant_id: str) -> tuple[int, int]:
    return stock.physical(variant_id), stock.recorded(variant_id)


def test_what_comes_back_is_put_back_on_the_shelf_and_on_the_record() -> None:
    stock = one_of_each()
    stock.take_back("return/r1", SIZE_8)
    assert (both(stock, SIZE_8), both(stock, SIZE_9)) == ((2, 2), (1, 1))


def test_an_item_can_come_back_on_the_record_as_another_than_it_is() -> None:
    """The 8 was rung up as a 9. So the record takes back a 9, and the shelf the 8."""
    stock = one_of_each()
    stock.take_back("return/r1", SIZE_8, recorded_as=SIZE_9)
    assert (both(stock, SIZE_8), both(stock, SIZE_9)) == ((2, 1), (1, 2))
    # What the store does not carry is refused, and then nothing has moved.
    with pytest.raises(KeyError, match="boot-black-13"):
        stock.take_back("return/r2", SIZE_8, recorded_as="boot-black-13")
    assert (both(stock, SIZE_8), both(stock, SIZE_9)) == ((2, 1), (1, 2))
    stock.take_back("return/r2", SIZE_8)


def test_a_record_can_start_apart_from_the_shelf() -> None:
    stock = Inventory({SIZE_8: 2, SIZE_9: 1}, {SIZE_8: 1, SIZE_9: 4})
    assert (both(stock, SIZE_8), both(stock, SIZE_9)) == ((2, 1), (1, 4))
    stock.sell("r1", SIZE_8)
    assert both(stock, SIZE_8) == (1, 0)


def test_a_pair_in_the_box_of_another_size_moves_the_shelf_and_not_the_record() -> None:
    stock = Inventory({SIZE_8: 1, SIZE_9: 1})
    stock.mix_up("box/r1", SIZE_8, SIZE_9)
    assert (both(stock, SIZE_8), both(stock, SIZE_9)) == ((0, 1), (2, 1))
    # What cannot be is refused, and then nothing has moved.
    with pytest.raises(ValueError, match="none on the shelf"):
        stock.mix_up("box/r2", SIZE_8, SIZE_9)
    with pytest.raises(KeyError, match="boot-black-13"):
        stock.mix_up("box/r2", SIZE_9, "boot-black-13")
    with pytest.raises(ValueError, match="already applied"):
        stock.mix_up("box/r1", SIZE_9, SIZE_8)
    assert (both(stock, SIZE_8), both(stock, SIZE_9)) == ((0, 1), (2, 1))
    stock.mix_up("box/r2", SIZE_9, SIZE_8)
    assert (both(stock, SIZE_8), both(stock, SIZE_9)) == ((1, 1), (1, 1))


def test_a_variant_the_store_does_not_carry_is_refused() -> None:
    stock = one_of_each()
    with pytest.raises(KeyError, match="boot-black-13"):
        stock.physical("boot-black-13")


def test_opening_units_cannot_be_negative() -> None:
    with pytest.raises(ValueError, match="negative"):
        Inventory({SIZE_8: -1})


def test_variants_are_listed_in_a_steady_order() -> None:
    assert Inventory({SIZE_9: 1, SIZE_8: 1}).variants == (SIZE_8, SIZE_9)


def test_checkout_sells_the_first_choice_when_it_is_on_the_shelf() -> None:
    stock = one_of_each()
    assert checkout(wants_8(SIZE_9), stock) == SIZE_8
    assert (stock.physical(SIZE_8), stock.physical(SIZE_9)) == (0, 1)


def test_checkout_falls_back_to_the_first_alternative_on_the_shelf() -> None:
    stock = Inventory({SIZE_8: 0, SIZE_9: 1, "boot-black-10": 1})
    assert checkout(wants_8("boot-black-10", SIZE_9), stock) == "boot-black-10"
    assert (stock.physical(SIZE_9), stock.physical("boot-black-10")) == (1, 0)


def test_checkout_sells_nothing_when_nothing_acceptable_is_on_the_shelf() -> None:
    stock = Inventory({SIZE_8: 0, SIZE_9: 1})
    assert checkout(wants_8(), stock) is None
    assert stock.physical(SIZE_9) == 1


def test_checkout_goes_by_the_shelf_not_by_the_record() -> None:
    # The record says one pair is left, but the shelf is empty.
    stock = Inventory({SIZE_8: 0, SIZE_9: 0})
    stock.adjust_record("count-1", SIZE_8, 1)
    assert stock.recorded(SIZE_8) == 1
    assert checkout(wants_8(), stock) is None
