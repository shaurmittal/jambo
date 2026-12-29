"""When an owner marks a shoe down, and what they do with one that is marked down already.

Off by default. Without it an owner looks at the sizes one by one, and a shoe that sold a pair this
week is marked down because its other sizes were quiet. And it is marked down once, by one amount,
and stays so until its last pair is gone.

It goes by what the owner sees: the days since a size last sold, since its price tag last changed,
what is on the tag, and which sizes a box brought today. Every number is OUR ASSUMPTION. None was
measured in a store or taken from a dataset. docs/world/MARKDOWN-STEPS.md says why each is what it
is.
"""

from collections import Counter
from collections.abc import Sequence
from dataclasses import dataclass, replace
from datetime import date
from random import Random
from typing import Final, Literal, get_args

from .merchant import Snapshot

# What happens to the refills of a shoe that is marked down.
Refills = Literal[
    "tag stays",  # it is refilled, and the new pairs get the lower price too. As without this file
    "runs out",  # nobody orders more of it until the marked-down pairs are gone
    "full price",  # it is refilled, and goes back to the full price when many sizes come at once
]
REFILLS: Final[dict[Refills, float]] = {"tag stays": 0.3, "runs out": 0.5, "full price": 0.2}
BY_SHOE: Final = 0.8  # of owners ask when the shoe last sold, and not when each of its sizes did
NEVER_DEEPER: Final = 0.25  # of owners mark a shoe down once and no more
# The others take more off after so many days on which it did not sell at the lower price ...
AGAIN_AFTER_DAYS: Final = (14, 60)
STEP_PCT: Final = (10, 30)  # ... this much of the full price each time ...
DEEPEST_PCT: Final = (40, 80)  # ... and never more than this in all.


@dataclass(frozen=True, slots=True)
class MarkdownSteps:
    """One owner's way with a shoe that is on sale. Hidden, like every habit."""

    again_after_days: int | None  # None: they never take more off
    step_bps: int
    deepest_bps: int
    refills: Refills
    by_shoe: bool  # a shoe is quiet when none of its sizes sold. Else each size speaks for itself

    def __post_init__(self) -> None:
        days = self.again_after_days
        if (
            (days is not None and (type(days) is not int or days < 1))
            or any(type(bps) is not int for bps in (self.step_bps, self.deepest_bps))
            or self.step_bps < 1
            or not 1 <= self.deepest_bps < 10_000
            or self.refills not in get_args(Refills)
            or type(self.by_shoe) is not bool
        ):
            raise ValueError(f"impossible markdown steps: {self!r}")


@dataclass(frozen=True, slots=True)
class Tagged:
    """One size on sale, as the owner sees it tonight."""

    seen: Snapshot
    bps: int  # what is off its price now. 0: nothing
    tag_days: int | None  # since that last changed. None: it never did
    came_in: bool  # a box brought some of it today

    @property
    def quiet_days(self) -> int:
        """The days it did not sell at the price that it has now."""
        if self.tag_days is None:
            return self.seen.days_since_sale
        return min(self.seen.days_since_sale, self.tag_days)


def markdown_steps(seed: int, store_id: str) -> MarkdownSteps:
    """One owner's draw, the same for the whole run. Each part has a stream of its own."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"markdown-steps-v1/{seed}/{store_id}/{name}")

    never = draw("never-deeper").random() < NEVER_DEEPER
    return MarkdownSteps(
        again_after_days=None if never else draw("again-after").randint(*AGAIN_AFTER_DAYS),
        step_bps=100 * draw("step").randint(*STEP_PCT),
        deepest_bps=100 * draw("deepest").randint(*DEEPEST_PCT),
        refills=draw("refills").choices(tuple(REFILLS), tuple(REFILLS.values()))[0],
        by_shoe=draw("by-shoe").random() < BY_SHOE,
    )


def shoe_of(variant_id: str) -> str:
    """The style in a colour that this is a size of."""
    return variant_id.rpartition("/")[0]


def as_one_shoe(sizes: Sequence[Tagged]) -> list[Tagged]:
    """The same sizes, each as quiet as the shoe: the days since any size of it last sold.

    A size that is sold out counts too. It sold, and that is why it is gone.
    """
    last: dict[str, int] = {}
    for size in sizes:
        shoe, days = shoe_of(size.seen.variant_id), size.seen.days_since_sale
        last[shoe] = min(days, last.get(shoe, days))
    return [
        replace(size, seen=replace(size.seen, days_since_sale=last[shoe_of(size.seen.variant_id)]))
        for size in sizes
    ]


def back_to_full_price(sizes: Sequence[Tagged], rule: MarkdownSteps) -> frozenset[str]:
    """The shoes that get their full price back tonight, because so many of them are new again.

    At least half of the sizes that are there have to come in at once. One pair of one size is a
    refill of a shoe on sale, and no reason to change every tag.
    """
    if rule.refills != "full price":
        return frozenset()
    marked = {shoe_of(size.seen.variant_id) for size in sizes if size.bps}
    there, came = Counter[str](), Counter[str]()
    for size in sizes:
        shoe = shoe_of(size.seen.variant_id)
        if shoe in marked and size.seen.recorded > 0:
            there[shoe] += 1
            came[shoe] += size.came_in
    return frozenset(shoe for shoe, new in came.items() if 2 * new >= there[shoe])


def deeper(
    seed: int,
    day: date,
    sizes: Sequence[Tagged],
    rule: MarkdownSteps,
    *,
    quiet_share: float,
    review_days: int,
    skip_probability: float,
) -> dict[str, int]:
    """What the marked-down sizes cost less from tomorrow on, where more is taken off tonight.

    quiet_share is the owner's own (style_markdowns.py): how many of the sizes have to be quiet.
    The owner looks at a shoe on the evenings they look at it anyway.
    """
    if rule.again_after_days is None:
        return {}
    shoes: dict[str, list[Tagged]] = {}
    for size in sizes:
        if size.bps and size.seen.recorded > 0:
            shoes.setdefault(shoe_of(size.seen.variant_id), []).append(size)
    found = {}
    for shoe, left in shoes.items():
        key = f"style-markdown-v1/{seed}/{shoe}"
        phase = Random(f"{key}/phase").randrange(review_days)
        looks = (day.toordinal() + phase) % review_days == 0
        if not looks or Random(f"{key}/skip/{day}").random() < skip_probability:
            continue
        quiet = sum(size.quiet_days >= rule.again_after_days for size in left)
        now = max(size.bps for size in left)
        then = min(rule.deepest_bps, now + rule.step_bps)
        if quiet and quiet >= quiet_share * len(left) and then > now:
            found |= {size.seen.variant_id: then for size in left}
    return found
