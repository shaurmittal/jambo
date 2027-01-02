"""A store's own catalog habits: cheap or dear, how it prices, how deep and how well it buys.

Off by default. USUAL is what every store had before this file, and catalog() gives the same
rows for it as it always did.

Every range here is OUR ASSUMPTION. None was measured in a store or taken from a dataset. Each
one holds the value (or the few) that every store has today, and is as wide as we could make it
without an end that a shop owner would call impossible. docs/world/CATALOG-HABITS.md says why
each range is what it is.

The habits are hidden, and so is what an owner believes of a style. They belong in the private
manifest and never among a model's features.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from math import exp, isfinite, log, sqrt
from random import Random
from types import MappingProxyType
from typing import Final

from .demand_habits import USUAL as USUAL_DEMAND

# The lowest and the highest value a store can draw. A whole number has whole ends.
RANGES: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {
        # Half-way between the lowest and the highest cost of the store's styles, and how far
        # the two are from there, as a share of it. The same for the markup.
        "cost_middle_cents": (1000, 10_000),
        "cost_width": (0.2, 0.95),
        "markup_middle": (1.6, 3.2),
        "markup_width": (0.05, 0.5),
        "main_ending_share": (0.5, 0.95),
        "whole_from_cents": (6000, 30_000),
        "cover_weeks": (3.0, 40.0),
        "traffic_guess": (0.5, 2.0),
        "eye": (0.0, 0.9),
        "suppliers": (1, 6),
        "colors_most": (1, 5),
    }
)
# No store draws a cost or a markup outside these, however wide its own range is.
COST_LIMITS: Final = (300, 15_000)
MARKUP_LIMITS: Final = (1.2, 4.0)

# How a price ends, in cents, with how often a store has it as its main ending.
ENDINGS: Final = (99, 95, 0, 50)
_ENDING_WEIGHTS: Final = (4, 2, 3, 1)
# Of a hundred stores: how many keep prices as they come out, and how many have one ending only.
# The others have a main ending and at least one more.
RAW_PCT: Final = 20
ONE_ENDING_PCT: Final = 40
# Of the stores with endings, how many in a hundred have whole fives or tens for dear goods.
WHOLE_PCT: Final = 50

# The suppliers of a run. Enough that a run of 32 stores shows many, and few enough that two of
# those stores still share one now and then. The first four are the only ones without habits.
SUPPLIER_POOL: Final = 40
# With many_suppliers. A shop owner said 30 to 40 in a year (28 Dec 2026, through Ishnoor), and
# this is wider than one owner's answer. Half as many is as likely as twice as many.
MANY_SUPPLIERS: Final = (1, 60)
MANY_SUPPLIERS_POOL: Final = 400

COLORS: Final = (
    *("black", "blue", "sand", "white", "grey", "brown"),
    *("navy", "green", "red", "pink", "olive", "cream"),
)


@dataclass(frozen=True, slots=True)
class CatalogHabits:
    """What makes one store's catalog its own. The defaults are what every store has today."""

    # The lowest and the highest cost of a style, and by what its price is more than its cost.
    cost_cents: tuple[int, int] = (500, 12_000)
    markup: tuple[float, float] = (1.35, 3.5)
    # The cents its prices end in, the main one first. Empty: prices are left as they come out.
    endings: tuple[int, ...] = ()
    main_ending_share: float = 1.0
    # From this price on, a price is a whole number of steps. None: never.
    whole_from_cents: int | None = None
    whole_step_cents: int = 500
    # The weeks of stock it opens with. None: today's draw from 6 to 10.
    cover_weeks: float | None = None
    # The shoppers the owner expected when buying it, as a multiple of those that come.
    traffic_guess: float = 1.0
    # How well the owner judges a style before it has sold: the correlation of what the owner
    # believes with the truth. An opening moves this share of its units towards what the owner
    # believes in. None: today's rule, which moves half of them and knows the truth.
    eye: float | None = None
    # Of demand_habits.py: how unequal the styles are that the eye looks at.
    appeal_spread: float = USUAL_DEMAND.appeal_spread
    # Who it buys from, with the share of its styles. None: supplier-0 to supplier-3, evenly.
    suppliers: tuple[tuple[str, float], ...] | None = None
    # A style comes in one to this many of COLORS. None: the first one to three.
    colors_most: int | None = None

    def __post_init__(self) -> None:
        def number(value: object, least: float, most: float) -> bool:
            return type(value) in (int, float) and least <= value <= most  # type: ignore[operator]

        lowest, highest = self.cost_cents
        names = [name for name, _ in self.suppliers or ()]
        right = {
            "cost_cents": type(lowest) is int and type(highest) is int and 0 < lowest <= highest,
            "markup": number(self.markup[0], 1.01, self.markup[1]) and isfinite(self.markup[1]),
            "endings": len(set(self.endings)) == len(self.endings)
            and all(type(cents) is int and 0 <= cents < 100 for cents in self.endings),
            "main_ending_share": number(self.main_ending_share, 0, 1),
            "whole_from_cents": self.whole_from_cents is None
            or (type(self.whole_from_cents) is int and self.whole_from_cents > 0),
            "whole_step_cents": type(self.whole_step_cents) is int and self.whole_step_cents > 0,
            "cover_weeks": self.cover_weeks is None or number(self.cover_weeks, 0.01, 1000),
            "traffic_guess": number(self.traffic_guess, 0.01, 100),
            "eye": self.eye is None or number(self.eye, 0, 1),
            "appeal_spread": number(self.appeal_spread, 0, 3),
            "suppliers": self.suppliers is None
            or (
                all(isinstance(name, str) and name.strip() for name in names)
                and len(set(names)) == len(names) > 0
                and all(number(share, 0, 1) for _, share in self.suppliers)
                and any(share for _, share in self.suppliers)
            ),
            "colors_most": self.colors_most is None
            or (type(self.colors_most) is int and 1 <= self.colors_most <= len(COLORS)),
        }
        for name, fine in right.items():
            if not fine:
                raise ValueError(f"impossible catalog habit: {name} {getattr(self, name)!r}")

    def cost(self, usual: int) -> int:
        """The cost of a style that would cost this much today: as far up the store's own range."""
        (low, high), (today_low, today_high) = self.cost_cents, USUAL.cost_cents
        return low + round((usual - today_low) * (high - low) / (today_high - today_low))

    def list_price(self, key: str, cents: int, cost: int) -> int:
        """The store's nearest price to this one, and never one that is not above the cost."""
        if self.whole_from_cents is not None and cents >= self.whole_from_cents:
            step, ending = self.whole_step_cents, 0
        elif self.endings:
            step, ending = 100, self.endings[0]
            others = self.endings[1:]
            if others:
                rng = Random(f"{key}/price-ending")
                if rng.random() >= self.main_ending_share:
                    ending = rng.choice(others)
        else:
            return cents
        point = max(0, round((cents - ending) / step)) * step + ending
        # Points are a whole step apart, so the first one above the cost is found directly.
        return point if point > cost else ((cost - ending) // step + 1) * step + ending

    def supplier(self, key: str, usual: str) -> str:
        """Who sells the store this style."""
        if self.suppliers is None:
            return usual
        names, shares = zip(*self.suppliers, strict=True)
        return Random(f"{key}/supplier").choices(names, weights=shares)[0]

    def colors(self, key: str, usual: int) -> tuple[str, ...]:
        """The colours of a style that would have this many of today's three."""
        if self.colors_most is None:
            return COLORS[:usual]
        rng = Random(f"{key}/colors")
        return tuple(rng.sample(COLORS, rng.randint(1, self.colors_most)))

    @property
    def colors_on_average(self) -> float:
        return (1 + (self.colors_most or 3)) / 2


USUAL: Final = CatalogHabits()


def catalog_habits(
    seed: int,
    store_id: str,
    *,
    appeal_spread: float = USUAL.appeal_spread,
    many_suppliers: bool = False,
    markup_middle: float | None = None,
) -> CatalogHabits:
    """One store's habits, the same for the whole run.

    Each habit has a random stream of its own, so one more habit later changes none of these,
    and none of them changes a draw made anywhere else. appeal_spread is not drawn here: pass
    the one of the store's demand habits, if it has any.

    With many_suppliers a store buys from 1 to 60 of them, and not from 1 to 6. Nothing else of
    the store changes.

    With markup_middle it asks so many times its cost in the middle (price_levels.py), and how far
    its shoes lie apart is drawn as before.
    """
    if type(many_suppliers) is not bool:
        raise ValueError("many_suppliers must be a boolean")
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def rng(name: str) -> Random:
        return Random(f"catalog-habits-v1/{seed}/{store_id}/{name}")

    def evenly(name: str, most: float = float("inf")) -> float:
        low, high = RANGES[name]
        return rng(name).uniform(low, min(high, most))

    def whole(name: str) -> int:
        low, high = RANGES[name]
        return rng(name).randint(int(low), int(high))

    def by_ratio(name: str) -> float:
        """Half as much is as likely as twice as much."""
        low, high = RANGES[name]
        return min(high, max(low, exp(rng(name).uniform(log(low), log(high)))))

    def ends(name: str, middle: float, limits: tuple[float, float]) -> tuple[float, float]:
        """A range around its middle that is as wide as the store draws and stays in the limits.

        The limits bound the draw, and do not cut off what was drawn, so no end stands out.
        """
        width = evenly(name, min(1 - limits[0] / middle, limits[1] / middle - 1))
        return middle * (1 - width), middle * (1 + width)

    cost = ends("cost_width", by_ratio("cost_middle_cents"), COST_LIMITS)
    pricing = rng("pricing").random() * 100
    endings: tuple[int, ...] = ()
    if pricing >= RAW_PCT:
        draw = rng("endings")
        main = draw.choices(ENDINGS, weights=_ENDING_WEIGHTS)[0]
        others = [ending for ending in ENDINGS if ending != main]
        more = 0 if pricing < RAW_PCT + ONE_ENDING_PCT else draw.randint(1, len(others))
        endings = (main, *draw.sample(others, more))
    whole_prices = endings and rng("whole-prices").random() * 100 < WHOLE_PCT
    if many_suppliers:
        low, high = MANY_SUPPLIERS
        count = round(exp(rng("many-suppliers").uniform(log(low), log(high))))
        names = rng("many-suppliers-of-the-run").sample(range(MANY_SUPPLIERS_POOL), count)
    else:
        names = rng("suppliers-of-the-run").sample(range(SUPPLIER_POOL), whole("suppliers"))
    split = rng("supplier-shares")
    # Any split is as likely as any other, so there is often one large supplier and a few small.
    parts = [split.expovariate(1) for _ in names]
    return CatalogHabits(
        cost_cents=(round(cost[0]), round(cost[1])),
        markup=ends(
            "markup_width",
            by_ratio("markup_middle") if markup_middle is None else markup_middle,
            MARKUP_LIMITS,
        ),
        endings=endings,
        main_ending_share=evenly("main_ending_share") if len(endings) > 1 else 1.0,
        whole_from_cents=round(by_ratio("whole_from_cents")) if whole_prices else None,
        whole_step_cents=rng("whole-step").choice((500, 1000)) if whole_prices else 500,
        cover_weeks=by_ratio("cover_weeks"),
        traffic_guess=by_ratio("traffic_guess"),
        eye=evenly("eye"),
        appeal_spread=appeal_spread,
        suppliers=tuple(
            (f"supplier-{number}", part / sum(parts))
            for number, part in zip(names, parts, strict=True)
        ),
        colors_most=whole("colors_most"),
    )


def believed_appeal(
    seed: int,
    store_id: str,
    style_id: str,
    color: str,
    eye: float,
    *,
    spread: float = USUAL.appeal_spread,
) -> float:
    """What the owner thinks a style's appeal is, before it has sold. 1 is a usual style.

    On a log scale it is the hidden appeal, times the eye, and an error that is as far apart as
    the appeals of the store. So the eye is the correlation of the two, and at 0 the belief says
    nothing at all. The owner's error about a style is the same however good the eye is, only
    smaller, and beliefs are as far apart in every eye: a poor judge has opinions too.

    Hidden truth: it goes into orders and into the manifest, and never into a store's records.
    """
    # Import here because lifecycle uses Variant, and catalog.py uses this file.
    from .lifecycle import lifecycle

    if type(eye) not in (int, float) or not 0 <= eye <= 1:
        raise ValueError("eye must be a number from 0 to 1")
    appeal = lifecycle(seed, store_id, style_id, color, spread=spread).appeal
    rng = Random(f"believed-appeal-v1/{seed}/{store_id}/{style_id}/{color}")
    # Drawn like an appeal, with the same clip at both ends (lifecycle.py).
    error = min(15, max(0.05, rng.lognormvariate(0, 1.1))) ** (spread / 1.1)
    return appeal**eye * error ** sqrt(1 - eye**2)
