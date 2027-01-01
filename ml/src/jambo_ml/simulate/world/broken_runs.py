"""A shoe of which few sizes are left is passed over, also by people whose size is still there.

Off by default. Without it each size that is left sells as well as before, or better. In two years
of 60 shops a pair sold as often with a third of the run left as with all of it. So a run with
holes costs nothing but the holes, and nobody here could learn why shops clear odd sizes.

With it a shop draws from how many sizes on a shoe looks picked over, and how many of the people who
would have asked for it still see it when next to nothing is left. Odd pairs hang at the end of the
row or lie on the sale table. Who came for that shoe asks for it all the same. The others take
their second choice, or find something else, or leave, as with a shoe that is gone (on_the_wall.py).

Goods that few sizes are left of sold more slowly at any price at a US chain (R6-078), and where
many sizes lacked at once fewer shoppers took another (R2-002). Neither gives a number for a shoe
shop. Every number here is OUR ASSUMPTION, and no effect at all is in the range.
docs/world/THREE-SMALL-RULES.md says why each is what it is.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from random import Random
from typing import Final

from .markdown_steps import shoe_of

NO_EFFECT: Final = 0.2  # of shops: a shoe is a shoe there, whatever is left of it
# Below this share of its sizes a shoe looks picked over.
LOOKS_BROKEN_BELOW: Final = (0.25, 0.6)
# Of those who would have asked, how many still see a shoe of which next to nothing is left.
STILL_SEEN: Final = (0.3, 0.9)


@dataclass(frozen=True, slots=True)
class BrokenRuns:
    """How a picked-over shoe fares in one shop. Hidden from the owner."""

    below: float
    still_seen: float  # 1: no effect

    def __post_init__(self) -> None:
        if any(
            type(n) not in (int, float) or not 0 <= n <= 1 for n in (self.below, self.still_seen)
        ):
            raise ValueError(f"impossible effect of a broken run: {self!r}")

    def seen(self, sizes_there: float) -> float:
        """Of those who would have asked for the shoe, how many see it, by the share of its sizes
        that is there. It falls evenly from the first size that makes it look broken."""
        if not 0 <= sizes_there <= 1:
            raise ValueError("the sizes that are there are a share of all of them")
        if sizes_there >= self.below:
            return 1.0
        return self.still_seen + (1 - self.still_seen) * sizes_there / self.below


def broken_runs(seed: int, store_id: str) -> BrokenRuns:
    """One shop's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"broken-runs-v1/{seed}/{store_id}/{name}")

    still_seen = draw("still-seen").uniform(*STILL_SEEN)
    return BrokenRuns(
        below=draw("below").uniform(*LOOKS_BROKEN_BELOW),
        still_seen=1.0 if draw("no-effect").random() < NO_EFFECT else still_seen,
    )


def passed_over(
    rule: BrokenRuns,
    seed: int,
    store_id: str,
    visit_id: str,
    wants: Sequence[str],
    sizes_there: Mapping[str, float],
) -> frozenset[str]:
    """Those of the shoes this shopper would have asked for that they do not see today.

    wants are variants, the first choice and the second ones. sizes_there has the share of its sizes
    for every shoe that is there, by shoe_of. A shoe that is gone is not in it: that is for
    on_the_wall. visit_id has to name the day as well.

    Each shopper has one throw for each shoe. So who overlooks a shoe with half of its sizes would
    have overlooked it with fewer too.
    """
    if rule.still_seen == 1:
        return frozenset()
    missed = set()
    for shoe in {shoe_of(one) for one in wants}:
        seen = rule.seen(sizes_there.get(shoe, 1.0))
        if seen < 1:
            luck = Random(f"broken-runs-shopper-v1/{seed}/{store_id}/{visit_id}/{shoe}")
            if luck.random() >= seen:
                missed.add(shoe)
    return frozenset(missed)


def as_they_see_it(
    rule: BrokenRuns, menu: Sequence[tuple[str, float]], sizes_there: Mapping[str, float]
) -> list[tuple[str, float]]:
    """The same menu for somebody who looks for anything at all: odd pairs catch the eye less."""
    return [(one, wanted * rule.seen(sizes_there.get(shoe_of(one), 1.0))) for one, wanted in menu]
