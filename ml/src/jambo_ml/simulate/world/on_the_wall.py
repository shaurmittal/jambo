"""Shoppers who choose from what the shop shows, and do not ask for a shoe that is not there.

Off by default. Without it a shoe that is gone in every size is asked for like any other, for as
long as the run lasts, and each time it counts as somebody whose size was not there.

Some come for one certain shoe and ask for it by name. The longer it is gone, the fewer remember
it. The others look at the wall. They take what they would have taken instead anyway, or find
something else, or leave without having asked. What they pick can still be gone in their size.

This is the one place where a shopper goes by the shelf, and only by whether a shoe is there in any
size. What they would have asked for stays known, and is what they wanted. Hidden: a till sees none
of it. Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/ON-THE-WALL.md says why each is what it is.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from math import exp, isfinite, log
from random import Random
from typing import Final

from .markdown_steps import shoe_of

# Of those who would want a shoe that went yesterday: who came for that one and asks for it.
BY_NAME: Final = (0.05, 1.0)
# After this many days half of them do not think of it any more. Drawn evenly on a log scale.
HALF_LIFE_DAYS: Final = (7.0, 365.0)
# Of those who look at the wall and had no second choice: who finds something there all the same.
FINDS: Final = (0.3, 1.0)


@dataclass(frozen=True, slots=True)
class OnTheWall:
    """How the shoppers of one store choose when a shoe is not there. Hidden from the owner."""

    by_name: float
    half_life_days: float
    finds: float

    def __post_init__(self) -> None:
        numbers = (self.by_name, self.half_life_days, self.finds)
        if (
            any(type(n) not in (int, float) or not isfinite(n) for n in numbers)
            or not 0 <= self.by_name <= 1
            or not 0 <= self.finds <= 1
            or self.half_life_days <= 0
        ):
            raise ValueError(f"impossible way to choose from the wall: {self!r}")


@dataclass(frozen=True, slots=True)
class Wants:
    """What somebody would ask for if the shop had everything it ever had."""

    visit_id: str  # it has to name the day as well
    first: str
    alternatives: tuple[str, ...] = ()
    # They only ever want one certain shoe (the kind "exact" of shopper_types.py).
    certain: bool = False


@dataclass(frozen=True, slots=True)
class Asks:
    """What they ask for in the shop as it is."""

    first: str
    alternatives: tuple[str, ...]


def on_the_wall(seed: int, store_id: str) -> OnTheWall:
    """One store's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"on-the-wall-v1/{seed}/{store_id}/{name}")

    low, high = HALF_LIFE_DAYS
    return OnTheWall(
        by_name=draw("by-name").uniform(*BY_NAME),
        half_life_days=exp(draw("half-life").uniform(log(low), log(high))),
        finds=draw("finds").uniform(*FINDS),
    )


def what_they_ask(
    seed: int,
    store_id: str,
    rule: OnTheWall,
    wants: Wants,
    gone_days: Mapping[str, int],
    menu: Sequence[tuple[str, float]],
) -> Asks | None:
    """What this shopper asks for today, or None if they leave without a word.

    gone_days has every shoe that is not there in any size this morning, by shoe_of, and for how
    many days: since it was last there, or since its launch if it never was. menu is everything of
    this shopper's size, there or not, with how wanted each is (SizeMenu.wanted).

    A shopper has throws of their own. So who asks by name for a shoe that has been gone for long
    would have done so sooner too.
    """
    days = gone_days.get(shoe_of(wants.first))
    if days is None:
        return Asks(wants.first, wants.alternatives)
    if type(days) is not int or days < 0:
        raise ValueError(f"impossible number of days: {days!r}")
    draw = Random(f"on-the-wall-shopper-v1/{seed}/{store_id}/{wants.visit_id}")
    by_name = 1.0 if wants.certain else rule.by_name
    if draw.random() < by_name * 0.5 ** (days / rule.half_life_days):
        return Asks(wants.first, wants.alternatives)
    if wants.certain:
        return None
    seen = tuple(one for one in wants.alternatives if shoe_of(one) not in gone_days)
    if seen:
        return Asks(seen[0], seen[1:])
    if draw.random() >= rule.finds:
        return None
    there = [(one, wanted) for one, wanted in menu if wanted > 0 and shoe_of(one) not in gone_days]
    if not there:
        return None
    found = draw.choices([one for one, _ in there], weights=[wanted for _, wanted in there])[0]
    return Asks(found, ())
