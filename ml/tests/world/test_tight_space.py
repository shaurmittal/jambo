"""What a shop has room for: the draws, what they go by, and when a pair is not found."""

import pytest

from jambo_ml.simulate.world.owner_pay import SHELF_WEEKS
from jambo_ml.simulate.world.tight_space import (
    AT_WORST,
    FULL_AT,
    HEADROOM,
    Room,
    is_found,
    planned_units,
    room,
)

SHOPS = [f"store-{n}" for n in range(400)]
A_SHOP = Room(planned_units=1000, headroom=1.2, full_at=1.5, at_worst=0.1)


def test_every_draw_is_inside_its_range_and_the_same_every_time() -> None:
    for name in SHOPS[:100]:
        has = room(42, name, 1000.0)
        assert has == room(42, name, 1000.0)
        assert HEADROOM[0] <= has.headroom <= HEADROOM[1]
        assert FULL_AT[0] <= has.full_at <= FULL_AT[1]
        assert AT_WORST[0] <= has.at_worst <= AT_WORST[1]
        assert has.planned_units == 1000 and 1000 <= has.comfortable_units <= 1900


def test_the_draws_fill_their_ranges_and_go_by_the_shop_and_the_seed() -> None:
    drawn = [room(42, name, 1000.0) for name in SHOPS]
    for part, (low, high) in (("headroom", HEADROOM), ("full_at", FULL_AT), ("at_worst", AT_WORST)):
        values = [getattr(one, part) for one in drawn]
        assert min(values) < low + 0.1 * (high - low) and max(values) > high - 0.1 * (high - low)
        assert len(set(values)) == len(values)
    assert room(42, "store-1", 1000.0) != room(7, "store-1", 1000.0)


def test_how_a_shop_is_drawn_does_not_depend_on_its_size() -> None:
    small, large = room(42, "store-1", 100.0), room(42, "store-1", 10_000.0)
    assert (small.headroom, small.full_at, small.at_worst) == (
        large.headroom,
        large.full_at,
        large.at_worst,
    )


def test_the_plan_is_the_opening_stock_or_full_shelves_whichever_is_more() -> None:
    assert planned_units(500, 10.0) == 500
    assert planned_units(100, 10.0) == SHELF_WEEKS * 10
    assert planned_units(0, 0.0) == 0


def test_up_to_its_room_every_pair_is_found_and_above_it_the_chance_grows_to_the_worst() -> None:
    assert A_SHOP.comfortable_units == 1200
    assert [A_SHOP.misses(units) for units in (0, 1000, 1200)] == [0, 0, 0]
    assert A_SHOP.misses(1500) == pytest.approx(0.05)
    assert A_SHOP.misses(1800) == A_SHOP.misses(3600) == pytest.approx(0.1)
    chances = [A_SHOP.misses(units) for units in range(1100, 2000, 50)]
    assert chances == sorted(chances)


def test_who_does_not_find_it_is_as_many_as_the_chance_says() -> None:
    asks = [f"ask-{n}" for n in range(5000)]

    def missed(units: int) -> set[str]:
        return {ask for ask in asks if not is_found(A_SHOP, 42, "store-1", ask, "v", units)}

    assert missed(1200) == set()
    assert len(missed(1500)) / len(asks) == pytest.approx(0.05, abs=0.015)
    assert len(missed(1800)) / len(asks) == pytest.approx(0.1, abs=0.02)
    # The same request meets the same luck: what a fuller shop finds an emptier one finds too.
    assert missed(1500) < missed(1800)
    assert missed(1800) == missed(9000)


def test_two_sizes_that_one_shopper_asks_for_have_luck_of_their_own() -> None:
    asks = [f"ask-{n}" for n in range(2000)]
    first, second = (
        {ask for ask in asks if not is_found(A_SHOP, 42, "store-1", ask, size, 1800)}
        for size in ("8", "9")
    )
    assert first and second and len(first & second) < len(first) / 3


def test_a_shop_without_stock_or_sales_has_room_for_one() -> None:
    empty = room(42, "store-1", planned_units(0, 0.0))
    assert empty.comfortable_units == 1 and empty.misses(1) == 0


@pytest.mark.parametrize(
    "wrong", [{"planned_units": -1.0}, {"headroom": 0.0}, {"full_at": 1.0}, {"at_worst": 1.1}]
)
def test_an_impossible_room_is_refused(wrong: dict[str, float]) -> None:
    fine = {"planned_units": 10.0, "headroom": 1.2, "full_at": 1.5, "at_worst": 0.1}
    with pytest.raises(ValueError, match="impossible room"):
        Room(**{**fine, **wrong})


def test_impossible_questions_are_refused() -> None:
    for units, weekly in ((-1, 1.0), (1, -1.0), (1, float("nan"))):
        with pytest.raises(ValueError):
            planned_units(units, weekly)
    with pytest.raises(ValueError):
        A_SHOP.misses(-1)
    with pytest.raises(ValueError):
        room(42, " ", 10.0)
