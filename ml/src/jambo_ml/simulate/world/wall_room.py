"""A wall with so many places. What does not fit waits in the back, and nobody sees it.

Off by default (wall_room). Without it a shop shows every shoe it has, however many that are. In
five of nine shops looked at on 1 January 2027 there were over 15% more than on the first day for
most of the year, so an old boot never kept a new shoe from being seen.

Here a shop has places for the shoes it opened with and a few more. When there are more, the owner
chooses. Most hang what came in lately and what sells, and take odd sizes down first. Some leave
what hangs there, and then it is the new shoe that waits. A shoe in the back is there: who asks for
it by name gets it, and who chooses from the wall never knows of it (on_the_wall.py).

That there is a limit is a founder's answer of 1 January 2027. Every number is OUR ASSUMPTION.
docs/world/WALL-ROOM.md says why each is what it is.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from random import Random
from typing import Final

PLACES: Final = (1.0, 1.4)  # for each shoe that the shop opened with
CHOOSES: Final = 0.7  # of the owners. The others leave what hangs there
JUST_IN_DAYS: Final = 42  # a shoe is new for as long
ODD_BELOW: Final = 0.35  # with fewer of its sizes than this a shoe is odd pairs
LOOKS_BACK_DAYS: Final = 28  # for what sells


@dataclass(frozen=True, slots=True)
class WallRoom:
    """One shop's wall. The owner knows both."""

    places: int
    chooses: bool

    def __post_init__(self) -> None:
        if type(self.places) is not int or self.places < 1 or type(self.chooses) is not bool:
            raise ValueError(f"impossible wall: {self!r}")


@dataclass(frozen=True, slots=True)
class Shown:
    """One shoe in one colour that the shop has this morning, as its owner sees it."""

    shoe: str
    days_here: int  # since it was first on sale
    sold: int  # lately, by the records
    sizes_there: float  # of all its sizes, the share that is there


def wall_room(seed: int, store_id: str, opening_shoes: int) -> WallRoom:
    """One shop's draw. opening_shoes: how many it has on the first day."""
    if not store_id.strip() or opening_shoes < 0:
        raise ValueError("missing store identity or impossible stock")

    def draw(name: str) -> Random:
        return Random(f"wall-room-v1/{seed}/{store_id}/{name}")

    return WallRoom(
        places=max(1, round(opening_shoes * draw("places").uniform(*PLACES))),
        chooses=draw("chooses").random() < CHOOSES,
    )


def in_the_back(rule: WallRoom, there: Iterable[Shown]) -> frozenset[str]:
    """The shoes for which there is no place on the wall today."""
    shoes = list(there)
    if len(shoes) <= rule.places:
        return frozenset()
    if rule.chooses:
        shoes.sort(
            key=lambda one: (
                one.sizes_there < ODD_BELOW,
                one.days_here >= JUST_IN_DAYS,
                -one.sold,
                one.days_here,
                one.shoe,
            )
        )
    else:
        shoes.sort(key=lambda one: (-one.days_here, one.shoe))
    return frozenset(one.shoe for one in shoes[rule.places :])
