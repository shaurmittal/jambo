"""Core styles are refilled all year. Seasonal ones are mostly bought once, before their season.

Off by default. Without it every style is refilled by the same rule until the owner drops it.

Ishnoor's answers of 28 December 2026: "the core (evergreen) shoe reordering is different from
seasonal ordering", "out of 10 styles, ~40% are core. exceptions are always there", and on seasonal
ones "mostly bought once before the season, exceptions are always there".

The 40% are his. Every other number is OUR ASSUMPTION, also how far stores are from the 40%. None
was measured in a store or taken from a dataset. docs/world/CORE-STYLES.md says why each is what it
is.

What the owner calls a style is a private judgement. It belongs in the private manifest and never
among a model's features.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date, timedelta
from math import exp, inf, isfinite, log
from random import Random
from typing import Final

from .lifecycle import Lifecycle, Shape

# How many of a store's styles its owner calls core: the least, the most and the likeliest.
CORE_SHARE: Final = (0.1, 0.8, 0.35)
# How well the owner tells them apart: the odds of a style that sells steadily, against one that
# does not, are up to this many times as good. 1 is a guess.
KNOWS: Final = (1.0, 6.0)
# How long a season is, in days.
SEASON_DAYS: Final = (90, 210)
# How much of what a season is thought to take the owner buys. Some would rather sell out.
DEPTH: Final = (0.5, 1.1)
# At most this share of the seasonal styles is refilled after all. Few is much likelier than many.
MOST_REFILLED: Final = 0.5
# Nobody buys for the last two weeks of a season.
LEAST_DAYS: Final = 14
_STEADY: Final[Mapping[Shape, int]] = {"basic": 1, "slow_start": 0, "fad": -1, "seasonal": -1}


@dataclass(frozen=True, slots=True)
class CoreRule:
    """How one owner goes about core and seasonal styles. Hidden, like every habit."""

    core_share: float
    knows: float
    season_days: int
    depth: float
    refilled_share: float  # of the seasonal styles

    def __post_init__(self) -> None:
        numbers = (self.core_share, self.knows, self.depth, self.refilled_share)
        if (
            any(type(number) not in (int, float) or not isfinite(number) for number in numbers)
            or not 0 <= self.core_share <= 1
            or self.knows < 1
            or self.depth <= 0
            or not 0 <= self.refilled_share <= 1
            or type(self.season_days) is not int
            or not LEAST_DAYS <= self.season_days <= 365
        ):
            raise ValueError(f"impossible way with core styles: {self!r}")


@dataclass(frozen=True, slots=True)
class SeasonBuy:
    """What one buy for a season has to last for, and how much of it the owner dares to buy."""

    starts: date  # the day from which it is sold
    days: int
    depth: float

    def __post_init__(self) -> None:
        if type(self.days) is not int or self.days < 1 or not 0 < self.depth < inf:
            raise ValueError(f"impossible buy for a season: {self!r}")


def core_rule(seed: int, store_id: str) -> CoreRule:
    """One owner's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"core-rule-v1/{seed}/{store_id}/{name}")

    return CoreRule(
        core_share=draw("core-share").triangular(*CORE_SHARE),
        knows=exp(draw("knows").uniform(*(log(times) for times in KNOWS))),
        season_days=draw("season-days").randint(*SEASON_DAYS),
        depth=draw("depth").uniform(*DEPTH),
        refilled_share=MOST_REFILLED * draw("refilled").random() ** 2,
    )


def core_styles(
    seed: int,
    store_id: str,
    rule: CoreRule,
    shapes: Mapping[str, Sequence[Shape]],
    opening: frozenset[str],
) -> frozenset[str]:
    """The styles this owner calls core. shapes has those of a style's colours, for every style.

    Of the styles of the opening range it is the owner's share, to the nearest whole style. A style
    that comes later is judged as strictly as those were.
    """

    def steady(style: str) -> float:
        chance = Random(f"core-style-v1/{seed}/{store_id}/{style}").random()
        chance = min(max(chance, 1e-9), 1 - 1e-9)
        lean = sum(_STEADY[shape] for shape in shapes[style]) / len(shapes[style])
        return log(rule.knows) / 2 * lean + log(chance / (1 - chance))

    scores = {style: steady(style) for style in shapes}
    best = sorted((scores[style] for style in opening), reverse=True)
    core = round(rule.core_share * len(best))
    least = best[core - 1] if core else inf
    return frozenset(style for style, score in scores.items() if score >= least)


def is_refilled(seed: int, store_id: str, rule: CoreRule, style: str, color: str) -> bool:
    """Whether a seasonal item is one of the exceptions, refilled during its season after all."""
    chance = Random(f"seasonal-refill-v1/{seed}/{store_id}/{style}/{color}").random()
    return chance < rule.refilled_share


def season_begins(
    seed: int,
    store_id: str,
    rule: CoreRule,
    item: tuple[str, str],
    launch: date,
    first: date,
    profile: Lifecycle,
) -> date:
    """The first day of one season of an item. The others are on the same date of other years.

    It is the day the item went on sale. An item that the store has had for longer than anybody
    remembers has it on sale on the run's first day. Its season lies around the time of the year
    when it sells best, or at any time if there is none.
    """
    if launch != first:
        return launch
    if profile.shape == "seasonal":
        day = profile.peak_day - rule.season_days // 2
    else:
        day = Random(f"season-begins-v1/{seed}/{store_id}/{'/'.join(item)}").randint(1, 365)
    return date(first.year - 1, 1, 1) + timedelta(days=(day - 1) % 365)


def season_of(begins: date, length: int, today: date) -> tuple[date, date]:
    """The season that is on, or the next one: its first day and its last."""
    for year in range(max(begins.year, today.year - 1), max(begins.year, today.year) + 2):
        try:
            start = begins.replace(year=year)
        except ValueError:  # February 29
            start = date(year, 2, 28)
        end = start + timedelta(days=length - 1)
        if end >= today:
            return start, end
    raise AssertionError("a season is never longer than a year")


def season_buy(
    rule: CoreRule, season: tuple[date, date], today: date, wait_days: int, early_days: int
) -> SeasonBuy | None:
    """The buy for this season, if tonight is the time for it. The caller knows if it was made.

    It is time from the evening on which a box that keeps its promise comes early_days before the
    season. Who is late buys for what is left of the season, and near its end not at all.
    """
    start, end = season
    if (start - today).days > wait_days + early_days:
        return None
    sold_from = max(start, today + timedelta(days=wait_days))
    days = (end - sold_from).days + 1
    return SeasonBuy(sold_from, days, rule.depth) if days >= LEAST_DAYS else None
