"""A brand shows more shoes than a shop takes, and the owner picks.

Off by default. Without it every shoe that a shop hears of is one that it buys, drawn by nobody. So
"which shoes should I take for spring" cannot be asked: there is nothing that was left (register
issue RB-084).

With it there are a few shoes to choose from for every place in the range, each a shoe of its own,
with its own brand, price, colours and kind. The owner takes the one they believe in most, and how
good their eye is stays their own (the eye of catalog_habits.py). What they pass over is never in
the shop, and no shopper asks for it. But it is written down, and how wanted it would have been is
as fixed as for any other shoe, so a second run can take it instead.

The opening range was picked in the same way. Otherwise every shoe that is new would be better than
all that were there, only because somebody chose it.

Two things are left out. The owner does not go by what sold here, for the picking is done before the
run begins. And they pick for each place apart, and never ten of one brand for a better price.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/LINE-SHEETS.md says why each is what it is.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from random import Random
from typing import Final

# How many shoes an owner really chooses between for one place. One value for a shop.
FOR_EACH_PLACE: Final = (2, 4)


@dataclass(frozen=True, slots=True)
class LineSheets:
    """How much there is to choose from in one shop."""

    each: int

    def __post_init__(self) -> None:
        if type(self.each) is not int or not 1 <= self.each <= 26:
            raise ValueError(f"impossible number of shoes to choose from: {self!r}")


def line_sheets(seed: int, store_id: str) -> LineSheets:
    """One shop's draw, the same for the whole run."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    return LineSheets(Random(f"line-sheets-v1/{seed}/{store_id}").randint(*FOR_EACH_PLACE))


def names_for(rule: LineSheets, number: int) -> tuple[str, ...]:
    """The shoes that are shown for this place. The first is the one that is there without it."""
    first = f"style-{number}"
    return (first, *(f"{first}{chr(ord('a') + other)}" for other in range(1, rule.each)))


def place_of(style_id: str) -> int:
    """The place in the range that this shoe was shown for."""
    place = style_id.removeprefix("style-").rstrip("abcdefghijklmnopqrstuvwxyz")
    if not style_id.startswith("style-") or not place.isdecimal():
        raise ValueError(f"no such shoe: {style_id!r}")
    return int(place)


def taken(believed: Mapping[str, float], instead: Sequence[str] = ()) -> str:
    """Which of the shoes for one place the shop takes, by how much the owner believes in each.

    instead has what somebody else would take, for any place. One of them goes before the owner's.
    """
    if not believed:
        raise ValueError("nothing was shown")
    told = [name for name in believed if name in instead]
    if len(told) > 1:
        raise ValueError(f"only one shoe fits in a place, and not {told}")
    return told[0] if told else max(believed, key=lambda name: (believed[name], name))
