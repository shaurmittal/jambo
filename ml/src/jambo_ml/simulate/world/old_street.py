"""What happens to the street of a shop that has been there for years.

Off by default. lasting_loss.py takes people away from 30 of 100 shops, and always between the 60th
and the 730th day of a run. So an older shop begins with a past in which nothing ever happened, then
everything happens at once, and after that nothing does any more. On average its street loses 5 of
100 people in the second year, and nobody ever comes in their place.

Here the same things happen at the same pace in every year, the years before the first day too. What
began before it is part of what the shop knows as usual: who begins with the road dug up gets people
back. And for everybody who is gone for good somebody comes for good, on average: a house full of
flats, a tram stop, a shop next door that draws.

That as many come as go is OUR ASSUMPTION, and so is every other number. None was measured in a
store or taken from a dataset. A new opening keeps lasting_loss.py for now. More in
docs/world/OLD-STREET.md.
"""

from datetime import date, timedelta
from functools import lru_cache
from random import Random
from typing import Final

from .lasting_loss import (
    BEGINS_AFTER,
    FOR_GOOD,
    HAPPENS,
    LASTS,
    SETS_IN,
    SHARE_LOST,
    SUDDEN,
    LastingLoss,
    share_that_comes,
)

# The same pace as there: so many of 100 shops are hit within so many days.
STRETCH_DAYS: Final = BEGINS_AFTER[1] - BEGINS_AFTER[0] + 1
WON: Final = HAPPENS * FOR_GOOD  # of shops win people for good in a stretch, as many as lose them


@lru_cache(maxsize=4096)
def changes(
    seed: int, store_id: str, first_day: date, stretch: int
) -> tuple[LastingLoss | None, LastingLoss | None]:
    """What one stretch of days takes from the street, and what it brings.

    Stretch 0 begins on the first day and -1 ends on the day before. What is brought is written like
    a loss without an end: its share is how many more come.
    """

    def draw(name: str) -> Random:
        return Random(f"old-street-v1/{seed}/{store_id}/{stretch}/{name}")

    def one(name: str, chance: float, for_good: float) -> LastingLoss | None:
        if draw(f"{name}/happens").random() >= chance:
            return None
        begins = first_day + timedelta(
            days=STRETCH_DAYS * stretch + draw(f"{name}/begins").randrange(STRETCH_DAYS)
        )
        sudden, ending = draw(f"{name}/sets-in"), draw(f"{name}/ends")
        return LastingLoss(
            begins=begins,
            share_lost=draw(f"{name}/share").uniform(*SHARE_LOST),
            sets_in_days=0 if sudden.random() < SUDDEN else sudden.randint(*SETS_IN),
            ends=None
            if ending.random() < for_good
            else begins + timedelta(days=ending.randint(*LASTS)),
        )

    return one("lost", HAPPENS, FOR_GOOD), one("won", WON, 1.0)


def people_by(seed: int, store_id: str, first_day: date, day: date) -> float:
    """How many come on this day for everyone who came on the first one, by the street alone."""
    if day < first_day:
        raise ValueError("a street is asked from the first day on")
    there = now = 1.0
    for stretch in range(-1, (day - first_day).days // STRETCH_DAYS + 1):
        lost, won = changes(seed, store_id, first_day, stretch)
        there *= share_that_comes(lost, first_day) * (2 - share_that_comes(won, first_day))
        now *= share_that_comes(lost, day) * (2 - share_that_comes(won, day))
    return now / there
