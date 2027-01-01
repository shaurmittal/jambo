"""V2 hidden style demand weights, never POS fields. Experimental scenarios only."""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date
from functools import lru_cache
from math import cos, exp, isfinite, log, tau
from random import Random
from typing import Final, Literal

from .business import Store
from .catalog import Variant
from .demand_habits import USUAL, DemandHabits
from .product import Mix
from .spells import spell

Shape = Literal["basic", "fad", "slow_start", "seasonal"]


@dataclass(frozen=True, slots=True)
class Lifecycle:
    shape: Shape
    appeal: float
    scale_days: int
    peak_day: int

    def __post_init__(self) -> None:
        if self.shape not in ("basic", "fad", "slow_start", "seasonal"):
            raise ValueError("unknown shape")
        if (
            not isfinite(self.appeal)
            or self.appeal <= 0
            or self.scale_days < 1
            or not 1 <= self.peak_day <= 366
        ):
            raise ValueError("invalid lifecycle")

    def weight(self, launch: date, day: date, *, habits: DemandHabits = USUAL) -> float:
        age = (day - launch).days
        if age < 0:
            return 0.0
        if self.shape == "fad":
            return self.appeal * (
                habits.fad_floor + habits.fad_boost * 2 ** (-age / self.scale_days)
            )
        if self.shape == "slow_start":
            return self.appeal * (
                habits.slow_start + (1 - habits.slow_start) * (1 - exp(-age / self.scale_days))
            )
        if self.shape == "seasonal":
            return self.appeal * (
                1
                + habits.season_swing
                * cos(tau * (day.timetuple().tm_yday - self.peak_day) / 365.2425)
            )
        return self.appeal


@lru_cache(maxsize=8192)
def lifecycle(
    seed: int,
    store_id: str,
    style_id: str,
    color: str,
    *,
    spread: float = USUAL.appeal_spread,
    pace: float = USUAL.ageing_pace,
) -> Lifecycle:
    """Same style and colour share a profile across sizes, independent of opening stock.

    spread and pace are a store's habits. They stretch today's draws, so the best style stays
    the best, and the clip at both ends moves with them: no more styles meet it than today.
    """
    rng = Random(f"life-v2/{seed}/{store_id}/{style_id}/{color}")
    profile = Lifecycle(
        rng.choice(("basic", "fad", "slow_start", "seasonal")),
        min(15, max(0.05, rng.lognormvariate(0, 1.1))),
        rng.randint(7, 90),
        rng.randint(1, 365),
    )
    if spread == USUAL.appeal_spread and pace == USUAL.ageing_pace:
        return profile
    return replace(
        profile,
        appeal=profile.appeal ** (spread / USUAL.appeal_spread),
        scale_days=max(1, round(profile.scale_days * pace)),
    )


@dataclass(frozen=True, slots=True)
class Market:
    """Latent economic state affecting relative price preferences across a region."""

    price_pressure: float
    trend_group: int
    trend_factor: float

    def __post_init__(self) -> None:
        if (
            not -1 <= self.price_pressure <= 1
            or not 0 <= self.trend_group < 8
            or not 0 < self.trend_factor <= 20
        ):
            raise ValueError("invalid market")


# With drawn_spells a trend and a mood last this many days, short ones being commoner, and a trend
# is this many times as strong (or as weak) as no trend. OUR ASSUMPTIONS, from no real store. They
# hold the one length and the one size that every region has without: 14 and 91 days, 5 times.
TREND_DAYS: Final = (7, 42)
ECONOMY_DAYS: Final = (45, 180)
TREND_SIZE: Final = (1.5, 8.0)
_SPELL_DAYS: Final[Mapping[str, tuple[int, int]]] = {"trend": TREND_DAYS, "economy": ECONOMY_DAYS}


def spell_start(kind: str, seed: int, region: str, day: int) -> int:
    """The day number on which this day's spell began. kind is "trend" or "economy"."""
    return spell(kind, seed, region, _SPELL_DAYS[kind], day)[0]


def _drawn_market(seed: int, region: str, day: date, trends: bool) -> Market:
    """The market whose spells begin on no grid, each with a size of its own."""
    number = day.toordinal()
    mood = spell_start("economy", seed, region, number)
    economy = Random(f"economy-spell-v1/{seed}/{region}/{mood}")
    begun = spell_start("trend", seed, region, number)
    trend = Random(f"trend-spell-v1/{seed}/{region}/{begun}")
    group = trend.randrange(8)
    # As often as without: half of them no trend, a third up and a sixth down.
    power = trend.choice((0, 0, 0, -1, 1, 1))
    size = exp(trend.uniform(log(TREND_SIZE[0]), log(TREND_SIZE[1])))
    return Market(
        economy.uniform(-0.5, 1.0) if economy.random() < 0.6 else 0.0,
        group,
        size**power if trends and power else 1.0,
    )


@lru_cache(maxsize=4096, typed=True)
def market(
    seed: int,
    region: str,
    day: date,
    *,
    trends: bool = True,
    legacy_spikes: bool = False,
    drawn_spells: bool = False,
) -> Market:
    """Disable only fortnightly shifts in style mix, preserving regional price pressure.

    With drawn_spells a trend and a mood begin on no grid and have sizes of their own. All
    stores of a region still share them.
    """
    if any(type(switch) is not bool for switch in (trends, legacy_spikes, drawn_spells)):
        raise ValueError("trend switches must be boolean")
    if drawn_spells:
        if legacy_spikes:
            raise ValueError("legacy_spikes belongs to the fixed fortnights, not to drawn_spells")
        return _drawn_market(seed, region, day, trends)
    economy = Random(f"economy-v2/{seed}/{region}/{day.toordinal() // 91}")
    trend = Random(f"trend-v2/{seed}/{region}/{day.toordinal() // 14}")
    return Market(
        economy.choice((0.0, 0.0, -0.5, 0.6, 1.0)),
        trend.randrange(8),
        trend.choice((1.0, 1.0, 1.0, 0.2, 5.0, 12.0 if legacy_spikes else 5.0)) if trends else 1.0,
    )


@lru_cache(maxsize=8192)
def _trend_group(seed: int, store_id: str, style_id: str) -> int:
    """Style numbers are local. Only the regional shock is shared across stores."""
    return Random(f"group-local-v2/{seed}/{store_id}/{style_id}").randrange(8)


def trend_factor(seed: int, v: Variant, state: Market, *, habits: DemandHabits = USUAL) -> float:
    """Return the variant's multiplier given the market for its store's local day."""
    group = _trend_group(seed, v.store_id, v.style_id)
    if group != state.trend_group:
        return 1.0
    return state.trend_factor**habits.trend_pull


@lru_cache(maxsize=8192)
def product_lifecycle(
    seed: int,
    store_id: str,
    style_id: str,
    color: str,
    mix: Mix | None,
    *,
    spread: float = USUAL.appeal_spread,
    pace: float = USUAL.ageing_pace,
) -> Lifecycle:
    """Change shape only. Sizes within a colour keep a common profile."""
    initial = lifecycle(seed, store_id, style_id, color, spread=spread, pace=pace)
    if mix is None:
        return initial
    rng = Random(f"product-shape-v1/{seed}/{store_id}/{style_id}/{color}")
    shapes: tuple[Shape, ...] = ("basic", "fad", "slow_start", "seasonal")
    return replace(initial, shape=rng.choices(shapes, weights=mix)[0])


@lru_cache(maxsize=8192)
def _leans(seed: int, store_id: str, style_id: str, color: str, sizes: int) -> tuple[float, ...]:
    """How much better each size of a style and colour sells than the store's sizes do."""
    key = f"size-lean-v1/{seed}/{store_id}/{style_id}"
    own = Random(f"{key}/{color}")
    # Mostly the cut of the style, which all its colours share. The two add up to a spread of 1.
    shift = 0.8 * Random(key).gauss(0, 1) + 0.6 * own.gauss(0, 1)
    middle = (sizes - 1) / 2 or 1.0
    return tuple(shift * (i / middle - 1) + 0.3 * own.gauss(0, 1) for i in range(sizes))


def size_lean(seed: int, v: Variant, sizes: int, place: int | None = None) -> float:
    """On a log scale. Above 0, shoppers of this size want this style more than others do.

    A style that runs small sells its large sizes. sizes is how many sizes the store has. In a store
    with more than one run (size_runs.py) it is those of its run, and place is where v is in it.
    """
    leans = _leans(seed, v.store_id, v.style_id, v.color, sizes)
    return leans[v.size_index if place is None else place]


def range_appeal(
    seed: int,
    store: Store,
    rows: Sequence[Variant],
    day: date,
    habits: DemandHabits = USUAL,
    *,
    left: Mapping[tuple[str, str], float] | None = None,
) -> tuple[float, ...]:
    """How much there is to want in each size on this day: the appeal of all that has launched.

    It knows the range and never the stock. left is what is left of the wish for a shoe that is
    not new any more (worn_range.py). Without it an old shoe counts as much as a new one.
    """
    found = [0.0] * len(store.size_weights)
    for v in rows:
        if v.launch <= day:
            found[v.size_index] += lifecycle(
                seed,
                v.store_id,
                v.style_id,
                v.color,
                spread=habits.appeal_spread,
                pace=habits.ageing_pace,
            ).appeal * (1.0 if left is None else left.get((v.style_id, v.color), 1.0))
    return tuple(found)


def weight(
    seed: int,
    v: Variant,
    day: date,
    state: Market,
    *,
    mix: Mix | None = None,
    habits: DemandHabits = USUAL,
) -> float:
    key = seed, v.store_id, v.style_id, v.color, mix
    if habits is USUAL:
        profile = product_lifecycle(*key)
    else:  # Two numbers in the key of the cache, and not all of the habits.
        profile = product_lifecycle(*key, spread=habits.appeal_spread, pace=habits.ageing_pace)
    base = profile.weight(v.launch, day, habits=habits)
    factor = trend_factor(seed, v, state, habits=habits)
    return base * factor * (v.price_cents / 10000) ** (-state.price_pressure)
