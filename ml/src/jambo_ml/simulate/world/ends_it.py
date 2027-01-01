"""The end of a supplier's patience: who writes a late bill off, who sends a collector, who sues.

Off by default. Without it only the landlord and the staff can close a shop. A supplier who is not
paid sends nothing any more and waits for ever, so a shop that owes them months of bills stays open
with an empty till.

With it a supplier ends it after some months. It gives no credit again. What it does about the money
is its habit: most small brands let it go, a large one hands it to a collector or goes to court. An
owner who is chased pays that one before the others. On the day of the court what was claimed is
taken from the bank before anything else, and a shop that does not have it closes for good.

Ishnoor (1 Jan 2027) has said how long small suppliers wait and that large ones wait less. What
they do in the end nobody has told us yet. Every number here is OUR ASSUMPTION, and none comes from
a real store. docs/world/ENDS-IT.md says why each is what it is.
"""

from dataclasses import dataclass
from datetime import date, timedelta
from math import exp, log
from random import Random
from typing import Final, Literal

What = Literal["lets go", "collector", "court"]

# Days that the oldest bill is late, until the supplier ends it.
AFTER_DAYS: Final = {"established": (60, 120), "small": (90, 240)}
# What it does then, of 100: lets it go, sends a collector, goes to court.
DOES: Final[dict[str, tuple[tuple[What, int], ...]]] = {
    "established": (("lets go", 20), ("collector", 50), ("court", 30)),
    "small": (("lets go", 60), ("collector", 30), ("court", 10)),
}
# Below this much a court is not worth it, and it is left to a collector.
WORTH_CENTS: Final = (50_000, 500_000)
COURT_DAYS: Final = (45, 180)  # from the day it sues until the money is taken


@dataclass(frozen=True, slots=True)
class EndsIt:
    """How one supplier ends it with a shop that does not pay. Hidden: a shop learns it then."""

    after_days: int
    does: What
    worth_cents: int
    court_days: int

    def __post_init__(self) -> None:
        if (
            any(type(v) is not int for v in (self.after_days, self.worth_cents, self.court_days))
            or min(self.after_days, self.court_days) < 1
            or self.worth_cents < 0
            or self.does not in ("lets go", "collector", "court")
        ):
            raise ValueError(f"impossible end: {self!r}")


@dataclass(frozen=True, slots=True)
class Ended:
    """What one supplier has done: the evening, and the day of the court if it sued."""

    day: date
    does: What
    court_day: date | None = None

    @property
    def chases(self) -> bool:
        """Whether somebody is after the money, so that the owner pays this one first."""
        return self.does != "lets go"


def ends_it(seed: int, supplier_id: str, kind: str) -> EndsIt:
    """One supplier's habit. Each part has its own stream.

    kind is what sort of brand it is. Every kind but a large one is treated as a small brand.
    """

    def draw(name: str) -> Random:
        return Random(f"ends-it-v1/{seed}/{supplier_id}/{name}")

    size = "established" if kind == "established" else "small"
    what, weights = zip(*DOES[size], strict=True)
    low, high = WORTH_CENTS
    return EndsIt(
        after_days=draw("after").randint(*AFTER_DAYS[size]),
        does=draw("does").choices(what, weights)[0],
        worth_cents=round(exp(draw("worth").uniform(log(low), log(high)))),
        court_days=draw("court").randint(*COURT_DAYS),
    )


def ends_tonight(
    rule: EndsIt, today: date, *, oldest_due: date | None, late_cents: int
) -> Ended | None:
    """What this supplier does tonight, if tonight is the evening on which it has had enough.

    oldest_due is when its oldest bill that is still not paid fell due, and late_cents what is late
    with it in all. Whoever has ended it already is not asked again.
    """
    if late_cents < 0:
        raise ValueError("impossible debt")
    if oldest_due is None or not late_cents or (today - oldest_due).days < rule.after_days:
        return None
    if rule.does != "court":
        return Ended(today, rule.does)
    if late_cents < rule.worth_cents:
        return Ended(today, "collector")
    return Ended(today, "court", today + timedelta(days=rule.court_days))
