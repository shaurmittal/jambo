"""What waiting costs: a seasonal shoe left over is last year's model when its season comes back.

Two settings, carry_over and next_versions, both off by default. Without them a seasonal shoe is
wanted in its second season as much as in its first, and in its tenth, and a core shoe never meets
its next version. So a pair that is left over loses nothing but time (register issues RB-006, RB-005
and RB-102).

carry_over: each time its season comes back, a seasonal shoe is wanted a part of what it was the
season before. Every item draws its own part. A classic comes back nearly as it was, and the colour
of a year is hardly asked for again. A fad is left alone: it fades by the day already
(lifecycle.py), and nobody counts the same loss twice. So is a core shoe: there is no blanket decay.

next_versions: some core shoes that a collection brings are the next version of one the shop has,
from the same brand. From that day on the old one is wanted much less.

It moves shoppers from one shoe to another, like the seasons of core_styles.py. How many people come
in and want something stays what it was. With goods (goods.py), which has an ageing of its own, an
item has the larger of the two losses and never both, and fewer people ask at all.

Nobody has measured any of this for shoes. docs/world/CARRY-OVER.md says where each number comes
from. How well a shoe carries over is hidden: the owner has a rule of thumb about last year's shoes
in general, and sees the rest in what they sell.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, timedelta
from math import isfinite
from random import Random
from typing import Final

from .core_styles import FADES_DAYS, StyleSeasons, in_year, season_of
from .lifecycle import Shape

Item = tuple[str, str]  # a style in a colour

# How many of a shop's seasonal items are classics: the least, the most and the likeliest.
CLASSICS: Final = (0.1, 0.7, 0.35)
# What is left of the wish for a classic each time its season comes back, and for any other item.
CLASSIC_KEEPS: Final = (0.75, 1.0)
FASHION_KEEPS: Final = (0.1, 0.6)
# What an owner reckons last year's shoe sells, against the season before, when they buy for it.
OWNER_RECKONS: Final = (0.4, 1.0)
# How many of the core styles that collections bring are the next version of one that is there.
REPLACES: Final = (0.0, 0.6)
# No brand replaces a model sooner than this after it came out.
LIVES_DAYS: Final = 300
# What is left of the wish for the old model once the next version is on sale.
OLD_KEEPS: Final = (0.25, 0.75)


def _is_part(*numbers: float) -> bool:
    return all(type(n) in (int, float) and isfinite(n) and 0 < n <= 1 for n in numbers)


@dataclass(frozen=True, slots=True)
class CarryRule:
    """How last year's shoes fare in one shop. Hidden, and the second is the owner's own idea."""

    classics: float  # of the seasonal items
    owner_reckons: float  # not the truth: a rule of thumb, for every shoe the same

    def __post_init__(self) -> None:
        if not _is_part(self.classics, self.owner_reckons):
            raise ValueError(f"impossible way to carry over: {self!r}")


@dataclass(frozen=True, slots=True)
class Replaced:
    """The next version of a core style: from this day on the old one is last year's model."""

    day: date
    by: str  # the style that takes its place
    keeps: float

    def __post_init__(self) -> None:
        if not _is_part(self.keeps):
            raise ValueError(f"impossible next version: {self!r}")


def _shop(store_id: str) -> str:
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    return store_id


def carry_rule(seed: int, store_id: str) -> CarryRule:
    """One shop's draw, the same for the whole run. Each part has a stream of its own."""

    def draw(name: str) -> Random:
        return Random(f"carry-over-v1/{seed}/{_shop(store_id)}/{name}")

    return CarryRule(
        classics=draw("classics").triangular(*CLASSICS),
        owner_reckons=draw("owner-reckons").uniform(*OWNER_RECKONS),
    )


def keeps(seed: int, store_id: str, rule: CarryRule, item: Item, shape: Shape) -> float:
    """What is left of the wish for this item each time its season comes back."""
    if shape == "fad":
        return 1.0  # its own decline goes on by the day, and is mostly the larger of the two
    luck = Random(f"carry-over-item-v1/{seed}/{_shop(store_id)}/{'/'.join(item)}")
    classic = luck.random() < rule.classics
    return luck.uniform(*(CLASSIC_KEEPS if classic else FASHION_KEEPS))


def first_season(begins: date, length: int, launch: date, first: date) -> date:
    """The first day of the season in which an item was new.

    For what came during the run that is the day it went on sale. What was always there is new in
    the season that is on at the run's first day, or else in the one before it: what lies there out
    of its season is left over from that.
    """
    if launch != first:
        return begins
    start = season_of(begins, length, first)[0]
    return start if start <= first else in_year(begins, start.year - 1)


def times_back(new_in: date, today: date) -> int:
    """How often a season has come back since the one that began on this day.

    It counts from the day on which the wish for it begins to come back, three weeks ahead.
    """
    soon = today + timedelta(days=FADES_DAYS)
    return max(0, soon.year - new_in.year - (soon < in_year(new_in, soon.year)))


def next_versions(
    seed: int,
    store_id: str,
    core: frozenset[str],
    brands: Mapping[str, str],
    launches: Mapping[str, date],
    first: date,
    opening_until: date,
) -> dict[str, Replaced]:
    """The core styles that the next version takes the place of, by the style that is replaced.

    brands and launches are of every style. Only what a collection brings can be a next version. It
    goes by what came before it and never by what comes after, so a run is the beginning of any
    longer one.
    """
    share = Random(f"next-versions-v1/{seed}/{_shop(store_id)}/share").uniform(*REPLACES)
    found: dict[str, Replaced] = {}
    for style, day in sorted(launches.items(), key=lambda pair: (pair[1], pair[0])):
        if style not in core or day <= opening_until:
            continue
        luck = Random(f"next-version-v1/{seed}/{store_id}/{style}")
        if luck.random() >= share:
            continue
        old = [
            other
            for other in sorted(core)
            if brands[other] == brands[style]
            and other not in found
            # What was always there has been there long enough.
            and (launches[other] == first or (day - launches[other]).days >= LIVES_DAYS)
        ]
        if old:
            found[luck.choice(old)] = Replaced(day, style, luck.uniform(*OLD_KEEPS))
    return found


@dataclass(frozen=True, slots=True)
class AgeingSeasons(StyleSeasons):
    """The seasons of a shop's shoes, with what is left of the wish for one that is not new.

    For its shoppers only. The owner has the seasons without it (StyleSeasons).
    """

    keeps: Mapping[Item, float] = field(default_factory=dict)  # of the seasonal items
    new_in: Mapping[Item, date] = field(default_factory=dict)  # see first_season
    replaced: Mapping[str, Replaced] = field(default_factory=dict)

    def aged(self, today: date) -> dict[Item, float]:
        """What is left of the wish for each item that is not new any more. The others are out."""
        found = {}
        for item in self.begins:
            if item[0] in self.core:
                gone = self.replaced.get(item[0])
                left = 1.0 if gone is None or today < gone.day else gone.keeps
            elif item in self.keeps:
                left = self.keeps[item] ** times_back(self.new_in[item], today)
            else:
                left = 1.0
            if left < 1:
                found[item] = left
        return found

    def wishes(self, today: date) -> dict[Item, float]:
        """How wanted each item is today, against its first season, or its time before the next."""
        found = StyleSeasons.wishes(self, today)
        for item, left in self.aged(today).items():
            found[item] = found.get(item, 1.0) * left
        return found


def ageing_seasons(
    seed: int,
    store_id: str,
    seasons: StyleSeasons,
    shapes: Mapping[Item, Shape],
    launches: Mapping[Item, date],
    first: date,
    *,
    rule: CarryRule | None,
    replaced: Mapping[str, Replaced],
) -> AgeingSeasons:
    """The same seasons with what this shop drew. rule is None without carry_over."""
    seasonal = [] if rule is None else [i for i in seasons.begins if i[0] not in seasons.core]
    length = seasons.rule.season_days
    return AgeingSeasons(
        seasons.rule,
        seasons.core,
        seasons.called_core,
        seasons.begins,
        keeps={item: keeps(seed, store_id, rule, item, shapes[item]) for item in seasonal},
        new_in={
            item: first_season(seasons.begins[item], length, launches[item], first)
            for item in seasonal
        },
        replaced=replaced,
    )
