"""What an owner does with a seasonal shoe once its season is over.

One setting, season_ends, off by default. Without it an owner marks such a shoe down and then leaves
it where it is. It goes only when something new comes and it is the slowest of all. So last year's
shoes pile up, and the money in them is missing for what sells.

With it most owners look at every seasonal shoe some weeks after its season. What sold well stays,
and is bought again for the next one. The rest is not ordered any more, and what is left of it goes
to a bulk buyer as for any dropped shoe (level_shelves.py). Some owners pack it all away for next
year. A place that becomes empty like that is room for a new shoe.

It goes by what the owner sees: what sold since the season began, and what is left. That owners
clear a season, and sell what is left in bulk, a founder heard from shops in the US and Canada.
Every number here is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/SEASON-ENDS.md says why each is what it is.
"""

from dataclasses import dataclass
from random import Random
from typing import Final

PACKS_AWAY: Final = 0.3  # of owners
# After the season's last day: the last cut needs its time. Least, most, likeliest.
LOOKS_AFTER_DAYS: Final = (14, 70, 35)
# How much of what was there has to be sold for a shoe to stay. Each owner has a line of their own.
SOLD_WELL: Final = (0.5, 0.8)


@dataclass(frozen=True, slots=True)
class SeasonEnds:
    """One owner's way with what is left of a season. Hidden, like every habit."""

    packs_away: bool
    after_days: int
    sold_well: float

    def __post_init__(self) -> None:
        if (
            type(self.packs_away) is not bool
            or type(self.after_days) is not int
            or self.after_days < 0
            or not 0 < self.sold_well <= 1
        ):
            raise ValueError(f"impossible way to end a season: {self!r}")

    def stays(self, sold: int, left: int) -> bool:
        """Whether the owner keeps this shoe for its next season."""
        if min(sold, left) < 0:
            raise ValueError("nobody sells or has fewer than no pairs")
        return self.packs_away or not left or sold >= self.sold_well * (sold + left)


def season_ends(seed: int, store_id: str) -> SeasonEnds:
    """One owner's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"season-ends-v1/{seed}/{store_id}/{name}")

    return SeasonEnds(
        packs_away=draw("packs-away").random() < PACKS_AWAY,
        after_days=round(draw("after").triangular(*LOOKS_AFTER_DAYS)),
        sold_well=draw("sold-well").uniform(*SOLD_WELL),
    )
