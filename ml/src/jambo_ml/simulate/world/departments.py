"""The department that the till files a style under, and the goods that sell before school begins.

Off by default. Without it nothing in a store's records says what a style is: a boot, a sandal or a
running shoe. The world knows what is for the cold and what for the warmth (goods.py), and the shop
that ordered it did not.

Every style gets a department when it is listed. For goods of a season it follows from the season,
and for the others it is drawn by what sort of shop it is. The clerk who lists a style files some
under nothing at all and some under the wrong one, in some shops more than in others. So what the
records say is what the shop typed, and the true one is hidden.

Some departments sell more in the weeks before school begins, and less in the weeks after it. Over a
year nobody buys more for it.

Every number is OUR ASSUMPTION, and none is fitted. docs/world/DEPARTMENTS.md says why.
"""

from collections.abc import Mapping
from dataclasses import dataclass
from datetime import date
from functools import lru_cache
from math import exp, isclose, isfinite
from random import Random
from types import MappingProxyType
from typing import Final, Literal

from .business import Store
from .climate import school_begins

Kind = Literal["cold", "warm", "all_year"]

# For goods of a season, by what the shop sells.
OF_A_SEASON: Final[Mapping[tuple[str, str], str]] = MappingProxyType(
    {
        ("footwear", "cold"): "boots",
        ("footwear", "warm"): "sandals",
        ("apparel", "cold"): "outerwear",
        ("apparel", "warm"): "summer",
    }
)
# For the others, with the least and the most that a shop has of each beside the others.
ALL_YEAR: Final[Mapping[str, Mapping[str, tuple[float, float]]]] = MappingProxyType(
    {
        "footwear": MappingProxyType(
            {"casual": (0.5, 2.0), "athletic": (0.2, 2.0), "dress": (0.1, 1.0)}
        ),
        "apparel": MappingProxyType(
            {"tops": (0.6, 1.5), "bottoms": (0.5, 1.5), "basics": (0.1, 0.8)}
        ),
    }
)
# How many times as many ask at the height of the weeks before school, by department. By shop, from
# the first number to the second.
FOR_SCHOOL: Final[Mapping[str, tuple[float, float]]] = MappingProxyType(
    {
        "athletic": (1.2, 2.2),
        "casual": (1.0, 1.4),
        "bottoms": (1.0, 1.4),
        "tops": (1.0, 1.25),
    }
)
# For children's shoes and clothes, whatever the department (size_runs.py says which those are).
FOR_CHILDREN: Final = (1.8, 3.5)
# The height is so many days before the first day of school. It comes slowly and goes fast.
HEIGHT_BEFORE: Final = 10
COMES_IN: Final = 21.0  # days, one spread
GOES_IN: Final = 7.0
NO_DEPARTMENT: Final = ""
# Of the styles, by shop: filed under nothing, and under a wrong one.
UNFILED: Final = (0.0, 0.15)
MISFILED: Final = (0.0, 0.08)


@dataclass(frozen=True, slots=True)
class Departments:
    """The departments of one shop. Hidden, all but what the clerk typed."""

    mix: Mapping[str, float]  # of the styles for all year. It adds up to 1
    for_school: Mapping[str, float]
    for_children: float
    unfiled: float
    misfiled: float

    def __post_init__(self) -> None:
        shares = [*self.mix.values(), self.unfiled, self.misfiled]
        if (
            not all(isfinite(share) and share >= 0 for share in shares)
            or not isclose(sum(self.mix.values()), 1)
            or self.unfiled + self.misfiled > 1
            or not isfinite(sum(self.for_school.values()) + self.for_children)
            or any(times < 1 for times in (*self.for_school.values(), self.for_children))
        ):
            raise ValueError(f"impossible departments: {self!r}")


def departments(seed: int, store: Store) -> Departments:
    """One shop's draw, the same for good. Each part has a stream of its own."""

    def draw(what: str, between: tuple[float, float]) -> float:
        return Random(f"departments-v1/{seed}/{store.store_id}/{what}").uniform(*between)

    found = {name: draw(name, between) for name, between in ALL_YEAR[store.segment].items()}
    total = sum(found.values())
    return Departments(
        mix=MappingProxyType({name: share / total for name, share in found.items()}),
        for_school=MappingProxyType(
            {name: draw(f"school/{name}", FOR_SCHOOL[name]) for name in found if name in FOR_SCHOOL}
        ),
        for_children=draw("school/children", FOR_CHILDREN),
        unfiled=draw("unfiled", UNFILED),
        misfiled=draw("misfiled", MISFILED),
    )


def department_of(seed: int, store: Store, rule: Departments, style_id: str, kind: Kind) -> str:
    """What a style truly is."""
    if kind != "all_year":
        return OF_A_SEASON[store.segment, kind]
    draw = Random(f"department-v1/{seed}/{store.store_id}/{style_id}")
    return draw.choices(list(rule.mix), weights=list(rule.mix.values()))[0]


def filed_under(seed: int, store: Store, rule: Departments, style_id: str, truly: str) -> str:
    """What the store's catalog says a style is. It is typed once and nobody corrects it."""
    draw = Random(f"filed-under-v1/{seed}/{store.store_id}/{style_id}")
    luck = draw.random()
    if luck < rule.unfiled:
        return NO_DEPARTMENT
    if luck < rule.unfiled + rule.misfiled:
        seasons = (OF_A_SEASON[store.segment, kind] for kind in ("cold", "warm"))
        return draw.choice([name for name in (*rule.mix, *seasons) if name != truly])
    return truly


def _bump(days_after_the_height: float) -> float:
    spread = COMES_IN if days_after_the_height < 0 else GOES_IN
    return exp(-0.5 * (days_after_the_height / spread) ** 2)


# The bump, added up over all days of a year. It is far from both ends of one.
_A_YEAR_OF_IT: Final = sum(_bump(day) for day in range(-182, 183)) / 365


@lru_cache(maxsize=65536)
def _before_school(seed: int, store: Store, day: date) -> float:
    """From 0, no school in sight, to 1, the height of it."""
    height = school_begins(seed, store, day.year).toordinal() - HEIGHT_BEFORE
    return _bump(day.toordinal() - height)


def school_draw(
    seed: int,
    store: Store,
    rule: Departments,
    department: str,
    day: date,
    *,
    for_children: bool = False,
) -> float:
    """How many times as many ask for a style today because of school, by its true department.

    Below 1 on most days, since over a year it brings nobody.
    """
    times = rule.for_children if for_children else rule.for_school.get(department, 1.0)
    more = times - 1
    return (1 + more * _before_school(seed, store, day)) / (1 + more * _A_YEAR_OF_IT)
