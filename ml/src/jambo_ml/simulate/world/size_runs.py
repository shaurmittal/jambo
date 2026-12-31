"""The sizes in which shoes and clothes really come.

Off by default. Without it a shoe comes in seven whole sizes on one scale, clothes come in five, and
in a third of the shops every size is wanted equally. So each size sells more often than in life,
and a broken run is milder.

Here a style is made for men, women or children, and each of them has a run of sizes of its own.
Shoes have half sizes. Some styles come in whole sizes only, and some shops carry some styles in
a wide fit too. In every run the middle sells most and the ends least. How steeply, and where the
middle is, differs by shop.

All sizes of a shop make one long list, one run after the other, with an empty place between two of
them. Nobody wants the empty place. So the next size of a men's 13 is never a women's 5, and
whatever knows a size by its place in the list goes on as before.

The shares and shapes are hidden. The sizes that a style comes in are in the shop's own catalog.
Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/SIZE-RUNS.md says why each is what it is.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from functools import lru_cache
from math import isclose, isfinite
from random import Random
from types import MappingProxyType
from typing import Final

from .business import Store


def _halves(first: int, last: int) -> tuple[str, ...]:
    """All sizes from first to last, with the half ones."""
    sizes = range(2 * first, 2 * last + 1)
    return tuple(f"{size // 2}.5" if size % 2 else f"{size // 2}" for size in sizes)


# The sizes of a run, the smallest first. Men's 13 has no half size after 12, as the trade has it.
SIZES: Final[Mapping[str, Mapping[str, tuple[str, ...]]]] = MappingProxyType(
    {
        "footwear": MappingProxyType(
            {
                "mens": (*_halves(7, 12), "13", "14"),
                "womens": (*_halves(5, 10), "11"),
                "kids": (*_halves(11, 13), "13.5", *_halves(1, 3)),
            }
        ),
        "apparel": MappingProxyType(
            {"mens": ("S", "M", "L", "XL", "XXL"), "womens": ("XS", "S", "M", "L", "XL")}
        ),
    }
)
# The size in the middle of what people wear, and how far a shop's own middle can lie from it, in
# places of the run.
MIDDLE: Final[Mapping[tuple[str, str], tuple[str, float]]] = MappingProxyType(
    {
        ("footwear", "mens"): ("10", 1.5),
        ("footwear", "womens"): ("8", 1.5),
        ("footwear", "kids"): ("13.5", 2.0),
        ("apparel", "mens"): ("L", 0.6),
        ("apparel", "womens"): ("M", 0.6),
    }
)
# So many places from the middle a size is wanted half as much. By shop and run.
HALF_AS_MUCH: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {"footwear": (2.5, 4.0), "apparel": (1.1, 1.8)}
)
# A half size is wanted by so many, beside the whole sizes around it. By shop.
HALF_SIZES: Final = (0.6, 1.0)
# For whom a shop sells, and how often a shop is like that.
FOR_WHOM: Final[Mapping[str, Mapping[tuple[str, ...], float]]] = MappingProxyType(
    {
        "footwear": MappingProxyType(
            {
                ("mens", "womens"): 0.45,
                ("mens", "womens", "kids"): 0.2,
                ("womens",): 0.2,
                ("mens",): 0.1,
                ("kids",): 0.05,
            }
        ),
        "apparel": MappingProxyType({("mens", "womens"): 0.45, ("womens",): 0.4, ("mens",): 0.15}),
    }
)
# How much of a shop's trade is for whom, where it sells for more than one. Each is drawn, and then
# all of them are made to add up to 1.
TRADE: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {"mens": (0.5, 1.5), "womens": (0.8, 2.0), "kids": (0.2, 0.8)}
)
WHOLE_ONLY: Final = 0.2  # of styles come without half sizes
WIDE_SHOPS: Final = 0.25  # of shoe shops carry wide fits, for grown-ups
WIDE_STYLES: Final = (0.2, 0.6)  # of the styles in such a shop. By shop
WIDE_FEET: Final = (0.1, 0.3)  # of the shoppers of such a shop. By shop
# An owner who opens a shop has a picture of their sizes. It lies so far off, in places of the run.
# One spread.
OFF_BY: Final = 1.2
# So many sizes of a style are there on the first day in any case, where a shop has one of each. It
# is as many as a style has without these runs. So the same money lies in other sizes, not more.
ALWAYS_THERE: Final[Mapping[str, int]] = MappingProxyType({"footwear": 7, "apparel": 5})
WIDE: Final = "-wide"


@dataclass(frozen=True, slots=True)
class SizeRun:
    """The sizes of one kind of shoe or clothes, and how many of its shoppers want each."""

    name: str
    sizes: tuple[str, ...]
    wanted: tuple[float, ...]  # adds up to 1

    def __post_init__(self) -> None:
        if (
            not self.name
            or len(self.sizes) != len(self.wanted)
            or len(set(self.sizes)) != len(self.sizes)
            or not all(isfinite(share) and share > 0 for share in self.wanted)
            or not isclose(sum(self.wanted), 1)
        ):
            raise ValueError(f"impossible run of sizes: {self!r}")

    @property
    def labels(self) -> tuple[str, ...]:
        base = self.name.removesuffix(WIDE)
        wide = WIDE if self.name.endswith(WIDE) else ""
        return tuple(f"{base}-{size}{wide}" for size in self.sizes)


@dataclass(frozen=True, slots=True)
class SizeRuns:
    """All the runs of one shop, and how much of its trade is in each. Hidden."""

    runs: tuple[SizeRun, ...]
    trade: tuple[float, ...]  # adds up to 1
    wide_styles: float = 0.0  # of the styles for men and women

    def __post_init__(self) -> None:
        if (
            not self.runs
            or len(self.runs) != len(self.trade)
            or len({run.name for run in self.runs}) != len(self.runs)
            or not all(isfinite(share) and share > 0 for share in self.trade)
            or not isclose(sum(self.trade), 1)
            or not 0 <= self.wide_styles <= 1
        ):
            raise ValueError(f"impossible runs: {self!r}")

    @property
    def labels(self) -> tuple[str, ...]:
        """The one long list. The empty place between two runs has no label."""
        found: list[str] = []
        for run in self.runs:
            found += ([""] if found else []) + list(run.labels)
        return tuple(found)

    @property
    def weights(self) -> tuple[float, ...]:
        """How many of all shoppers want each place of the list. Nobody wants an empty one."""
        found: list[float] = []
        for run, share in zip(self.runs, self.trade, strict=True):
            found += ([0.0] if found else []) + [share * wanted for wanted in run.wanted]
        return tuple(found)

    def places(self, name: str) -> range:
        """Where a run stands in the list."""
        first = 0
        for run in self.runs:
            if run.name == name:
                return range(first, first + len(run.sizes))
            first += len(run.sizes) + 1
        raise ValueError(f"this shop has no {name}")


def _run(seed: int, store: Store, name: str) -> SizeRun:
    def draw(what: str) -> Random:
        return Random(f"size-runs-v1/{seed}/{store.store_id}/{name}/{what}")

    sizes = SIZES[store.segment][name]
    size, off = MIDDLE[store.segment, name]
    middle = sizes.index(size) + draw("middle").uniform(-off, off)
    half_as_much = draw("half-as-much").uniform(*HALF_AS_MUCH[store.segment])
    # A habit of the shop's town and not of one run.
    half_sizes = Random(f"size-runs-v1/{seed}/{store.store_id}/half-sizes").uniform(*HALF_SIZES)
    wanted = [
        2 ** -(((place - middle) / half_as_much) ** 2) * (half_sizes if ".5" in size else 1.0)
        for place, size in enumerate(sizes)
    ]
    return SizeRun(name, sizes, tuple(share / sum(wanted) for share in wanted))


@lru_cache(maxsize=1024)
def size_runs(seed: int, store: Store) -> SizeRuns:
    """One shop's runs, the same for good. Each part has a stream of its own."""

    def draw(what: str) -> Random:
        return Random(f"size-runs-v1/{seed}/{store.store_id}/{what}")

    kinds = FOR_WHOM[store.segment]
    names = draw("for-whom").choices(list(kinds), weights=list(kinds.values()))[0]
    runs = [_run(seed, store, name) for name in names]
    trade = [draw(f"trade/{name}").uniform(*TRADE[name]) for name in names]
    wide_styles = 0.0
    wide = [run for run in runs if run.name != "kids"]
    if store.segment == "footwear" and wide and draw("wide").random() < WIDE_SHOPS:
        wide_styles, feet = (
            draw("wide-styles").uniform(*WIDE_STYLES),
            draw("wide-feet").uniform(*WIDE_FEET),
        )
        for run in wide:
            place = runs.index(run)
            trade.append(trade[place] * feet)
            trade[place] *= 1 - feet
            runs.append(SizeRun(run.name + WIDE, run.sizes, run.wanted))
    total = sum(trade)
    return SizeRuns(tuple(runs), tuple(share / total for share in trade), wide_styles)


def with_size_runs(seed: int, store: Store) -> Store:
    """The same shop, whose shoppers want the sizes of these runs."""
    return replace(store, size_weights=size_runs(seed, store).weights)


def comes_in(seed: int, store_id: str, runs: SizeRuns, number: int) -> tuple[int, ...]:
    """The places of the list that one style is made in, the smallest first.

    number counts the styles of a shop from 0. The first ones see to it that every run has a style,
    and the others fall on the runs as the shop's trade does.
    """
    if type(number) is not int or number < 0:
        raise ValueError("styles count from 0")
    trade: dict[str, float] = {}
    for run, share in zip(runs.runs, runs.trade, strict=True):
        base = run.name.removesuffix(WIDE)
        trade[base] = trade.get(base, 0.0) + share
    draw = Random(f"size-runs-style-v1/{seed}/{store_id}/{number}")
    names = list(trade)
    name = draw.choices(names, weights=list(trade.values()))[0]
    whole_only, wide = draw.random() < WHOLE_ONLY, draw.random() < runs.wide_styles
    if number < len(names):
        # Whoever sells shoes for men has at least one of them, in every size and width there is.
        name, whole_only, wide = names[number], False, True
    found: list[int] = []
    for run in runs.runs:
        if run.name == name or (wide and run.name == name + WIDE):
            found += [
                place
                for place, size in zip(runs.places(run.name), run.sizes, strict=True)
                if not (whole_only and ".5" in size)
            ]
    return tuple(found)


def owners_guess(seed: int, store_id: str, runs: SizeRuns) -> tuple[float, ...]:
    """How many shoppers the owner thinks want each place of the list, when they open.

    They know for whom they sell. In each run their middle lies a little off, and what they know
    of their own shop counts for a quarter to three quarters. That mistake stays the same for all
    styles, so it does not cancel out over many of them.
    """
    confidence = Random(f"size-runs-guess-v1/{seed}/{store_id}").choice((0.25, 0.5, 0.75))
    found: list[float] = []
    for run, share in zip(runs.runs, runs.trade, strict=True):
        draw = Random(f"size-runs-guess-v1/{seed}/{store_id}/{run.name}")
        best = max(range(len(run.sizes)), key=run.wanted.__getitem__)
        middle = best + draw.gauss(0, OFF_BY)
        width = draw.uniform(0.25, 0.45) * len(run.sizes)
        guess = [2 ** -(((place - middle) / width) ** 2) for place in range(len(run.sizes))]
        found += ([0.0] if found else []) + [
            share * (confidence * true + (1 - confidence) * thought / sum(guess))
            for true, thought in zip(run.wanted, guess, strict=True)
        ]
    return tuple(found)


def always_there(segment: str, guess: Sequence[float]) -> list[bool]:
    """Which sizes of a style an owner never opens without: those that they think sell best.

    guess is what the owner thinks of each size that the style comes in. A shop has the others only
    if it buys enough of the style.
    """
    best = sorted(range(len(guess)), key=lambda place: (-guess[place], place))
    sure = set(best[: ALWAYS_THERE[segment]])
    return [place in sure for place in range(len(guess))]


def in_its_run(weights: Sequence[float], place: int) -> tuple[int, int]:
    """Where a size stands in its own run, and how many sizes that run has.

    A place that nobody wants lies between two runs. A list without one is a single run.
    """
    if not 0 <= place < len(weights) or not weights[place] > 0:
        raise ValueError("no such size")
    first = last = place
    while first > 0 and weights[first - 1] > 0:
        first -= 1
    while last + 1 < len(weights) and weights[last + 1] > 0:
        last += 1
    return place - first, last - first + 1


def sizes_next_to(labels: Mapping[int, str]) -> dict[int, tuple[int | None, int | None]]:
    """The sizes that one shoe comes in, by their place, each with the next one down and up.

    A size that the shop leaves out stays left out: whoever wears 9 does not go to 11. In a shoe
    that comes in whole sizes only the next one lies two places away, and whoever wears 9 goes to
    10. Nobody goes from the largest usual size to the smallest wide one.
    """

    def run(place: int) -> tuple[str, bool]:
        name, _, rest = labels[place].partition("-")
        return (name, rest.endswith(WIDE)) if rest else ("", False)

    def number(place: int) -> str:
        return labels[place].partition("-")[2].removesuffix(WIDE)

    whole_only = all(number(place).isdigit() for place in labels)

    def beside(place: int, way: int) -> int | None:
        for steps in (1, 2) if whole_only else (1,):
            other = place + way * steps
            if other in labels:
                return other if run(other) == run(place) else None
        return None

    return {place: (beside(place, -1), beside(place, 1)) for place in labels}
