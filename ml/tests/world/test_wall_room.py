"""A wall with so many places (docs/world/WALL-ROOM.md)."""

import pytest

from jambo_ml.simulate.world.wall_room import Shown, WallRoom, in_the_back, wall_room

NEW = Shown("new", days_here=3, sold=0, sizes_there=1.0)
SELLS = Shown("sells", days_here=300, sold=20, sizes_there=0.8)
SLOW = Shown("slow", days_here=200, sold=1, sizes_there=1.0)
ODD = Shown("odd", days_here=250, sold=4, sizes_there=0.1)
ALL = [SLOW, NEW, ODD, SELLS]


def test_everything_hangs_while_there_is_room() -> None:
    assert in_the_back(WallRoom(4, True), ALL) == frozenset()
    assert in_the_back(WallRoom(9, False), ALL) == frozenset()


def test_who_chooses_takes_odd_sizes_down_first_and_then_what_does_not_sell() -> None:
    assert in_the_back(WallRoom(3, True), ALL) == {"odd"}
    assert in_the_back(WallRoom(2, True), ALL) == {"odd", "slow"}


def test_who_leaves_what_hangs_keeps_the_new_shoe_in_the_back() -> None:
    assert in_the_back(WallRoom(3, False), ALL) == {"new"}


def test_a_shop_has_places_for_what_it_opened_with_and_some_more() -> None:
    walls = [wall_room(42, f"s{n}", 100) for n in range(300)]
    assert all(100 <= wall.places <= 140 for wall in walls)
    assert 0.6 < sum(wall.chooses for wall in walls) / 300 < 0.8
    assert wall_room(42, "s1", 100) == walls[1]


def test_an_impossible_wall_is_refused() -> None:
    with pytest.raises(ValueError, match="impossible wall"):
        WallRoom(0, True)
