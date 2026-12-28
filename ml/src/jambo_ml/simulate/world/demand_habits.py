"""A store's own demand habits: how unequal its styles are, how they age, how unlucky it is.

Off by default. USUAL is what every store had before this file, and the functions that take
habits (lifecycle, weight, trend_factor, prepare, conditions, return_delay) give the same answers
for it as they always did.

Every range here is OUR ASSUMPTION. None was measured in a store or taken from a dataset. Each
one holds the value (or the few) that every store has today, and is as wide as we could make it
without an end that nobody would believe of an independent shop. docs/world/DEMAND-HABITS.md says
why each range is what it is.

The habits are hidden. They belong in the private manifest and never among a model's features.
What a whole region shares, the trends and the mood for cheap or dear goods, is in lifecycle.py.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from math import exp, isfinite, log
from random import Random
from types import MappingProxyType
from typing import Final

# Nobody brings anything back later than this many days after buying it. An assumption.
LATEST_RETURN_DAYS: Final = 120

# The lowest and the highest value a store can draw. A whole number has whole ends.
RANGES: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {
        "appeal_spread": (0.4, 1.8),
        "ageing_pace": (0.5, 2.0),
        "fad_boost": (1.2, 6.0),
        "fad_floor": (0.01, 0.25),
        "slow_start": (0.02, 0.5),
        "season_swing": (0.4, 0.97),
        "trend_pull": (0.2, 1.3),
        "closed_chance": (0.0, 0.02),
        "shock_chance": (0.0, 0.06),
        "shock_least": (0.05, 0.6),
        "shock_most": (2.0, 8.0),
        "holiday_factor": (0.3, 4.0),
        "weather_reach": (-0.5, 0.9),
        "return_days_most": (14, 45),
        "return_skew": (1.0, 2.5),
        "late_return_share": (0.0, 0.15),
        "late_return_days": (10.0, 40.0),
        "sellable_share": (0.5, 1.0),
        "size_lean": (0.0, 0.6),
        "range_pull": (0.0, 0.6),
    }
)
# Sizes and lengths of time are drawn by ratio: half as much is as likely as twice as much. The
# others are drawn evenly.
_BY_RATIO: Final = frozenset(
    (
        "ageing_pace",
        "fad_boost",
        "fad_floor",
        "slow_start",
        "shock_least",
        "shock_most",
        "holiday_factor",
        "late_return_days",
    )
)
# What a habit can be at all, so that no weight or factor below 0 can follow from it. Wider than
# what is drawn.
_POSSIBLE: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {
        "appeal_spread": (0, 3),
        "ageing_pace": (0.01, 100),
        "fad_boost": (0, 100),
        "fad_floor": (0.001, 1),
        "slow_start": (0.001, 1),
        "season_swing": (0, 0.99),
        "trend_pull": (0, 3),
        "closed_chance": (0, 0.5),
        "shock_chance": (0, 1),
        "shock_least": (0.001, 100),
        "shock_most": (0.001, 100),
        "holiday_factor": (0, 100),
        "weather_reach": (-1, 1),
        "return_days_most": (1, LATEST_RETURN_DAYS - 1),
        "return_skew": (0.1, 10),
        "late_return_share": (0, 1),
        "late_return_days": (0.1, 1000),
        "sellable_share": (0, 1),
        "size_lean": (0, 3),
        "range_pull": (0, 1),
    }
)
# None in these means: today's short list, one draw from it per store or per shock.
_MAY_BE_NONE: Final = frozenset(("shock_least", "shock_most", "holiday_factor", "weather_reach"))


@dataclass(frozen=True, slots=True)
class DemandHabits:
    """What makes one store's demand its own. The defaults are what every store has today."""

    # How unequal styles are: the spread of how wanted a style is, on a log scale.
    appeal_spread: float = 1.1
    # How long everything takes in the life of a style, as a multiple of today's 7 to 90 days.
    ageing_pace: float = 1.0
    # A fad starts at this much on top of its floor, and falls to the floor ...
    fad_boost: float = 3.0
    fad_floor: float = 0.04
    # ... a slow start begins at this share of what it grows to ...
    slow_start: float = 0.08
    # ... and a season goes this far above and below the middle of the year.
    season_swing: float = 0.88
    # The region's trend counts with this power here: 0 not at all, 1 in full.
    trend_pull: float = 1.0
    # The chance of a closed day, and of a day with a shock.
    closed_chance: float = 0.008
    shock_chance: float = 0.025
    # The least and the most a shock multiplies a day's visits with. None: 0.1, 2 or 6 times.
    shock_least: float | None = None
    shock_most: float | None = None
    # Visits on a holiday, as a multiple. None: a draw from 0.55, 1, 1.8 and 3.5 per store.
    holiday_factor: float | None = None
    # How far the weather moves the visits, below 0 the other way. None: -0.35, 0, 0.5 or 0.9.
    weather_reach: float | None = None
    # Most returns come within this many days. 1 spreads them evenly, more makes them earlier.
    return_days_most: int = 30
    return_skew: float = 1.0
    # The others come later: their share, and how many days later on average.
    late_return_share: float = 0.0
    late_return_days: float = 25.0
    # Returns that can be sold again. Drawn here, used by the runtime.
    sellable_share: float = 0.9
    # How far styles run small or large, or draw other feet. 0: all sell in the store's one mix.
    size_lean: float = 0.0
    # How much a wider range makes more visitors ask for something. 0: not at all, 1: in step.
    range_pull: float = 0.0

    def __post_init__(self) -> None:
        for name, (least, most) in _POSSIBLE.items():
            value = getattr(self, name)
            if value is None and name in _MAY_BE_NONE:
                continue
            kinds = (int,) if name == "return_days_most" else (int, float)
            if type(value) not in kinds or not isfinite(value) or not least <= value <= most:
                raise ValueError(f"impossible demand habit: {name} {value!r}")
        if (self.shock_least is None) != (self.shock_most is None):
            raise ValueError("a shock needs both its least and its most, or neither")
        if (
            self.shock_least is not None
            and self.shock_most is not None
            and self.shock_least > self.shock_most
        ):
            raise ValueError("the least a shock does is more than the most")


USUAL: Final = DemandHabits()


def demand_habits(seed: int, store_id: str) -> DemandHabits:
    """One store's habits, the same for the whole run.

    Each habit has a random stream of its own, so one more habit later changes none of these,
    and none of them changes a draw made anywhere else.
    """
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> float:
        low, high = RANGES[name]
        rng = Random(f"demand-habits-v1/{seed}/{store_id}/{name}")
        if name in _BY_RATIO:
            # The ends can come out a last bit too far.
            return min(high, max(low, exp(rng.uniform(log(low), log(high)))))
        if isinstance(low, int) and isinstance(high, int):
            return rng.randint(low, high)
        return rng.uniform(low, high)

    return DemandHabits(**{name: draw(name) for name in RANGES})  # type: ignore[arg-type]
