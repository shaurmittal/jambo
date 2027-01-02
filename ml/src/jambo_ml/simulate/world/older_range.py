"""What an older shop has on its shelf on the first day: some of it is last year's model already.

One setting, older_range, off by default. Without it every shoe of every shop is new on the first
day of a run, also in a shop that has been there for years. So its range is the freshest that it
will ever be. A year later some of it is last year's, new shoes make up for about that, and the
range is still worth less than on that first day. Fewer visitors ask for anything then, in nearly
every shop at once, and it looks as if the shop was losing ground.

With it some of the shoes that go with a season came one, two or three years before the first day,
as many as the shop's own way of taking in new ones leaves (keeps_up.py). What goes on selling
stays, so most of the old ones are classics. How many ask goes by the range against that of the
first day, with its old shoes in it. A new opening has nothing old, and nothing changes there.

Nothing is drawn that is not hidden, and no number is new but OLDEST, which is our assumption. None
was measured in a store or taken from a dataset. docs/world/OLDER-RANGE.md says what it changes.
"""

from collections.abc import Mapping
from dataclasses import replace
from datetime import date
from random import Random
from typing import Final

from .carry_over import AgeingSeasons, Item
from .core_styles import in_year

# No owner has a seasonal shoe on the shelf for longer than that.
OLDEST: Final = 3


def years_there(
    seed: int, store_id: str, keeps: Mapping[Item, float], new_each_year: float
) -> dict[Item, int]:
    """How many years before its last season each seasonal shoe came. Who came for that is out.

    keeps is what is left of the wish for it each time its season comes back. new_each_year is the
    share of the seasonal range that is new in a year. A shoe stays another year as often as it is
    still wanted.
    """
    if not store_id.strip() or not 0 <= new_each_year <= 1:
        raise ValueError("missing store identity or impossible share")
    found = {}
    for item, kept in keeps.items():
        stays = (1 - new_each_year) * kept
        older = stays / (new_each_year + stays) if stays else 0.0
        draw = Random(f"older-range-v1/{seed}/{store_id}/{'/'.join(item)}")
        years = 0
        while years < OLDEST and draw.random() < older:
            years += 1
        if years:
            found[item] = years
    return found


def _before(day: date, years: int) -> date:
    return in_year(day, day.year - years)


def with_older_ones(seasons: AgeingSeasons, years: Mapping[Item, int]) -> AgeingSeasons:
    """The same seasons, with these shoes new in one so many years earlier."""
    return replace(
        seasons,
        begins={i: _before(day, years.get(i, 0)) for i, day in seasons.begins.items()},
        new_in={i: _before(day, years.get(i, 0)) for i, day in seasons.new_in.items()},
    )
