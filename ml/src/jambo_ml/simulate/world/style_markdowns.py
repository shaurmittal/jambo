"""One markdown for a style in a colour, and not one for each of its sizes.

Off by default. Without it the owner looks at every size alone: size 8 can be 40% off while size 9
of the same shoe keeps its price, because each has a discount of its own.

It goes by what the owner sees: the days since each size last sold, what the records say is in
stock, and what is marked down already. Every number is OUR ASSUMPTION. None was measured in a
store or taken from a dataset. docs/world/STYLE-MARKDOWNS.md says why each is what it is.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from random import Random
from types import MappingProxyType
from typing import Final

from .habits import OwnerHabits
from .merchant import Snapshot, markdown_of

# The lowest and the highest value a store can draw, every value as likely as any other.
RANGES: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {"quiet_share": (0.3, 1.0), "whole_share": (0.5, 1.0)}
)


@dataclass(frozen=True, slots=True)
class StyleMarkdowns:
    """One owner's way of marking a shoe down."""

    # How many of the sizes in stock have to be quiet, as a share of them.
    quiet_share: float
    # The share of shoes that are then reduced in every size. For the others it is only the sizes
    # that are quiet, all by the same.
    whole_share: float

    def __post_init__(self) -> None:
        shares = (self.quiet_share, self.whole_share)
        if (
            any(type(share) not in (int, float) or not 0 <= share <= 1 for share in shares)
            or not self.quiet_share
        ):
            raise ValueError(f"impossible style markdowns: {self!r}")


def style_markdowns(seed: int, store_id: str) -> StyleMarkdowns:
    """One store's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    return StyleMarkdowns(
        **{
            name: Random(f"style-markdowns-v1/{seed}/{store_id}/{name}").uniform(*limits)
            for name, limits in RANGES.items()
        }
    )


def markdowns_by_shoe(
    seed: int,
    day: date,
    sizes: Sequence[tuple[Snapshot, int]],
    rule: StyleMarkdowns,
    habits: OwnerHabits,
    *,
    review_days: int,
    skip_probability: float,
) -> list[tuple[str, int]]:
    """What to mark down tonight, by variant, that is not marked down like this already.

    sizes is every item on sale, with what is taken off it now in basis points.
    """
    shoes: dict[str, list[tuple[Snapshot, int]]] = {}
    for seen, now in sizes:
        if seen.recorded > 0:
            shoes.setdefault(seen.variant_id.rpartition("/")[0], []).append((seen, now))
    found = []
    for shoe, left in shoes.items():
        key = f"style-markdown-v1/{seed}/{shoe}"
        marked = max(now for _, now in left)
        whole = Random(f"{key}/whole").random() < rule.whole_share
        quiet = [seen for seen, _ in left if seen.days_since_sale >= habits.markdown_after_days]
        if marked and whole:
            # Its price tag says so already. A size that came back gets the same tag at once.
            reduced = {seen.variant_id for seen, _ in left}
        else:
            phase = Random(f"{key}/phase").randrange(review_days)
            looks = (day.toordinal() + phase) % review_days == 0
            if not looks or Random(f"{key}/skip/{day}").random() < skip_probability:
                continue
            if not marked and len(quiet) < rule.quiet_share * len(left):
                continue
            reduced = {seen.variant_id for seen in ([s for s, _ in left] if whole else quiet)}
        # What is on the tag already, or the one discount this owner has for the shoe.
        bps = marked or markdown_of(key, habits)
        found += [
            (seen.variant_id, bps)
            for seen, now in left
            if bps and now != bps and seen.variant_id in reduced
        ]
    return found
