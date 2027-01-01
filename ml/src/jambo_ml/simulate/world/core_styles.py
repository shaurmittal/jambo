"""Core styles are refilled all year. Seasonal ones are mostly bought once, before their season.

Off by default. Without it every style is refilled by the same rule until the owner drops it.

Ishnoor's answers of 28 December 2026: "the core (evergreen) shoe reordering is different from
seasonal ordering", "out of 10 styles, ~40% are core. exceptions are always there", and on seasonal
ones "mostly bought once before the season, exceptions are always there".

The 40% are his, and so are the 30 to 40% of the seasonal hits that are ordered again. Every other
number is OUR ASSUMPTION, also how far stores are from his. None was measured in a store or taken
from a dataset. docs/world/CORE-STYLES.md says why each is what it is.

Which styles are core is hidden, and what the owner calls them is a private judgement. Both
belong in the private manifest and never among a model's features.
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
# A style that sells steadily has this many times the odds of being core of one that does not.
STEADY_ODDS: Final = 4.0
# How often an owner takes a core style for a seasonal one, or the other way round.
MISTAKEN: Final = (0.0, 0.2)
# How wanted a seasonal style still is once its season is over, against its season. Low is likelier.
WANTED_AFTER: Final = (0.03, 0.3)
# Over so many days the wish for it goes, and comes back before the next season.
FADES_DAYS: Final = 21
# How long a season is, in days.
SEASON_DAYS: Final = (90, 210)
# How much of what a season is thought to take the owner buys. Some would rather sell out.
DEPTH: Final = (0.5, 1.1)
# This share of the seasonal items that sell fast is refilled after all: least, most and likeliest.
# Ishnoor: "30-40% of the seasonal shoes that are hit are then reordered according to then how those
# shoes are selling". How far owners are from that is OUR ASSUMPTION.
REFILLED: Final = (0.05, 0.75, 0.3)
# How well an owner remembers what a style they had before sold in its last season: the eye of
# believed_appeal, where 1 is exactly. The size of a buy for a style they never had goes by the
# owner's own eye, which is much worse.
REMEMBERS: Final = (0.7, 0.97)
# Nobody buys for the last two weeks of a season.
LEAST_DAYS: Final = 14
# An owner judges what a style sells out of its season once it would have sold so many units in it,
# and calls it core when it sold at least this share of them.
JUDGES_FROM: Final = 8
STILL_SELLS: Final = 0.5
_STEADY: Final[Mapping[Shape, int]] = {"basic": 1, "slow_start": 0, "fad": -1, "seasonal": -1}


@dataclass(frozen=True, slots=True)
class CoreRule:
    """How one owner goes about core and seasonal styles. Hidden, like every habit."""

    core_share: float
    mistaken: float
    wanted_after: float  # as a part of how wanted it is in its season
    season_days: int
    depth: float
    refilled_share: float  # of the seasonal items that sell fast in their season
    remembers: float  # how a style sold last season. 1 is exactly

    def __post_init__(self) -> None:
        numbers = (
            *(self.core_share, self.mistaken, self.wanted_after),
            *(self.depth, self.refilled_share, self.remembers),
        )
        if (
            any(type(number) not in (int, float) or not isfinite(number) for number in numbers)
            or not 0 <= self.core_share <= 1
            or not 0 <= self.mistaken <= 1
            or not 0 <= self.wanted_after <= 1
            or self.depth <= 0
            or not 0 <= self.refilled_share <= 1
            or not 0 <= self.remembers <= 1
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
        mistaken=draw("mistaken").uniform(*MISTAKEN),
        wanted_after=exp(draw("wanted-after").uniform(*(log(part) for part in WANTED_AFTER))),
        season_days=draw("season-days").randint(*SEASON_DAYS),
        depth=draw("depth").uniform(*DEPTH),
        refilled_share=draw("refilled").triangular(*REFILLED),
        remembers=draw("remembers").uniform(*REMEMBERS),
    )


def core_styles(
    seed: int,
    store_id: str,
    rule: CoreRule,
    shapes: Mapping[str, Sequence[Shape]],
    opening: frozenset[str],
) -> frozenset[str]:
    """The styles that are core. shapes has those of a style's colours, for every style.

    Of the styles of the opening range it is the store's share, to the nearest whole style. A style
    that comes later is held to the same mark as those were.
    """

    def steady(style: str) -> float:
        chance = Random(f"core-style-v1/{seed}/{store_id}/{style}").random()
        chance = min(max(chance, 1e-9), 1 - 1e-9)
        lean = sum(_STEADY[shape] for shape in shapes[style]) / len(shapes[style])
        return log(STEADY_ODDS) / 2 * lean + log(chance / (1 - chance))

    scores = {style: steady(style) for style in shapes}
    best = sorted((scores[style] for style in opening), reverse=True)
    core = round(rule.core_share * len(best))
    least = best[core - 1] if core else inf
    return frozenset(style for style, score in scores.items() if score >= least)


def is_refilled(seed: int, store_id: str, rule: CoreRule, style: str, color: str) -> bool:
    """Whether a seasonal item is one of the exceptions, refilled in its season if it sells fast."""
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


def in_year(begins: date, year: int) -> date:
    """The day on which the season begins in this year, for the owner and for the shoppers."""
    try:
        return begins.replace(year=year)
    except ValueError:  # February 29
        return date(year, 2, 28)


def season_of(begins: date, length: int, today: date) -> tuple[date, date]:
    """The season that is on, or the next one: its first day and its last."""
    for year in range(max(begins.year, today.year - 1), max(begins.year, today.year) + 2):
        start = in_year(begins, year)
        end = start + timedelta(days=length - 1)
        if end >= today:
            return start, end
    raise AssertionError("a season is never longer than a year")


def is_out_of_season(begins: date, length: int, today: date) -> bool:
    """Whether the season is long over and the next one far off, so nobody expects it to sell."""
    fades = timedelta(days=FADES_DAYS)
    return season_of(begins, length, today - fades)[0] > today + fades


def sells_all_year(sold: int, in_season: float) -> bool | None:
    """What an owner makes of a style they took for seasonal, by its sales out of its season.

    in_season is what it would have sold in the same time in its season. None: too little to tell.
    """
    if sold < 0 or not 0 <= in_season < inf:
        raise ValueError("impossible sales")
    return None if in_season < JUDGES_FROM else sold >= STILL_SELLS * in_season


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


def wanted_now(rule: CoreRule, begins: date, today: date) -> float:
    """How wanted a seasonal item is today, against its season. 1 on every day of the season."""
    outside = []
    for year in range(today.year - 1, today.year + 2):
        start = in_year(begins, year)
        end = start + timedelta(days=rule.season_days - 1)
        outside.append(max(0, (start - today).days, (today - end).days))
    faded = min(1.0, min(outside) / FADES_DAYS)
    return 1 - (1 - rule.wanted_after) * faded


@dataclass(frozen=True, slots=True)
class StyleSeasons:
    """What of a store's range is core, what its owner calls so, and when seasons begin. Hidden."""

    rule: CoreRule
    core: frozenset[str]
    called_core: frozenset[str]
    begins: Mapping[tuple[str, str], date]  # of every item, also one that is core

    def wishes(self, today: date) -> dict[tuple[str, str], float]:
        """How wanted each item that is not core is today, against its season."""
        return {
            item: wanted_now(self.rule, begins, today)
            for item, begins in self.begins.items()
            if item[0] not in self.core
        }


def wanted_by_the_owner(
    seasons: StyleSeasons, today: date, *, just_opened: bool = False
) -> dict[tuple[str, str], float]:
    """How wanted its owner thinks each item is today. What they call core is always wanted.

    With just_opened, for a shop that opens today, what is out of season is not wanted at all. It
    has no leftovers, and nobody opens a shop in January with sandals (stock_in_season).
    """

    def wanted(item: tuple[str, str], begins: date) -> float:
        if item[0] in seasons.called_core:
            return 1.0
        if just_opened and is_out_of_season(begins, seasons.rule.season_days, today):
            return 0.0
        return wanted_now(seasons.rule, begins, today)

    return {item: wanted(item, begins) for item, begins in seasons.begins.items()}


def style_seasons(
    seed: int,
    store_id: str,
    profiles: Mapping[tuple[str, str], Lifecycle],
    launches: Mapping[tuple[str, str], date],
    first: date,
    opening_until: date,
) -> StyleSeasons:
    """Everything about core and seasonal styles that holds for one store all through a run.

    The opening range is what launches by opening_until.
    """
    rule = core_rule(seed, store_id)
    shapes: dict[str, list[Shape]] = {}
    for (style, _), profile in sorted(profiles.items()):
        shapes.setdefault(style, []).append(profile.shape)
    opening = frozenset(style for (style, _), day in launches.items() if day <= opening_until)
    core = core_styles(seed, store_id, rule, shapes, opening)
    wrong = frozenset(
        style
        for style in shapes
        if Random(f"core-mistake-v1/{seed}/{store_id}/{style}").random() < rule.mistaken
    )
    begins = {
        item: season_begins(seed, store_id, rule, item, day, first, profiles[item])
        for item, day in launches.items()
    }
    return StyleSeasons(rule, core, core ^ wrong, begins)
