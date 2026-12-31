"""What a shop comes to know of the people who asked for something and did not get it.

Off by default. Without it the owner knows of a missed request only when the record said there was
a unit and the shelf had none (found_empty_on). Somebody who asks for a size that the record says is
gone is told no, and nothing of it reaches anybody: not the owner's head, and no piece of paper.

A real shop is between the two. The person on the floor heard every one of those requests, because
it was said to them. Some of it reaches the owner, who is often that person. A few shops write some
of it down: a want book, a missed-sale list beside the till. Most write nothing.

    told     the owner knows of it for some days, and no record has it.
    written  it is in the shop's book, with the day and the item. The owner knows it for as long
             as they look back, and whoever is given the book can read it.

Both get rarer on a day that is busier than the shop's usual one: who has three people waiting
does not stop to write.

Only a wish that was said aloud can be heard. Who saw that their shoe was not on the wall and
left, or took another without a word, is in neither (the hidden tables not_on_the_wall and
unspoken_wishes have them).

What is measured and what is not (docs/world/HEARING.md has the sources):

    measured-adjacent  Of about 150 motorcycle dealers, whose software has a lost-sale button and
                       whose trade body asks for it, 86% logged none or fewer than one for every
                       100 counter invoices. Untrained car parts counters logged about a fifth of
                       what their trainer expects.
    negative result    33 episodes of a podcast for independent shoe shop owners never mention
                       writing down what people asked for.
    practice           A trade deck for outdoor shops teaches a missed-sale list.
    anecdote           One owner acts on three requests for an item in a week or two. Parts
                       software waits for demand in two or three different months.

So the share of shops with a book is small, and what a book holds is a small part. Every other
number here is OUR ASSUMPTION: how much is told, how long it is remembered, and how much a busy
day takes away. None was measured in a shoe or clothes shop. The ranges are wide on purpose.
"""

from dataclasses import dataclass
from math import exp, isfinite, log
from random import Random
from typing import Final

KEEPS_A_BOOK: Final = 0.15  # of shops write any of it down
WRITES: Final = (0.03, 0.3)  # of what was said and missed, in a shop with a book. By ratio.
TELLS: Final = (0.1, 0.8, 0.4)  # of the rest, what the owner comes to know: least, most, usual
BUSY_POWER: Final = (0.5, 1.5)  # twice as busy takes this power of a half of both
REMEMBERS_DAYS: Final = (7, 28)  # how long the owner keeps in mind what was only said
ACTS_FROM: Final = (1, 3)  # how many requests for one item the owner needs before they count


@dataclass(frozen=True)
class Hearing:
    """One shop's way with what people asked for and did not get. For good."""

    tells: float
    writes: float  # 0: the shop keeps no book
    busy_power: float
    remembers_days: int
    acts_from: int = 1

    def __post_init__(self) -> None:
        if not (
            all(isfinite(x) for x in (self.tells, self.writes, self.busy_power))
            and 0 <= self.tells <= 1
            and 0 <= self.writes <= 1
            and self.busy_power >= 0
            and type(self.remembers_days) is int
            and self.remembers_days >= 1
            and type(self.acts_from) is int
            and self.acts_from >= 1
        ):
            raise ValueError("impossible hearing")

    def on_a_day(self, busy: float) -> tuple[float, float]:
        """The chance that a missed request is written, and that one not written is told.

        busy is today's number of requests over the shop's usual one. A quiet day adds nothing:
        nobody hears more than what was said.
        """
        if not isfinite(busy) or busy < 0:
            raise ValueError("impossible busy day")
        less = 1.0 if busy <= 1 else busy**-self.busy_power
        return self.writes * less, self.tells * less


def hearing(seed: int, store_id: str, *, books: float | None = None) -> Hearing:
    """The hearing of one shop. books: the share of shops that keep a book, in place of ours."""
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    share = KEEPS_A_BOOK if books is None else books
    if not (isfinite(share) and 0 <= share <= 1):
        raise ValueError("books is a share of shops, from 0 to 1")

    def draw(name: str) -> Random:
        return Random(f"hearing-v1/{seed}/{store_id}/{name}")

    low, high = WRITES
    writes = exp(draw("writes").uniform(log(low), log(high)))
    least, most, usual = TELLS
    return Hearing(
        tells=draw("tells").triangular(least, most, usual),
        # The same shop keeps a book at every share above its own draw, so that a run with more
        # books has all the books of a run with fewer.
        writes=writes if draw("book").random() < share else 0.0,
        busy_power=draw("busy").uniform(*BUSY_POWER),
        remembers_days=draw("remembers").randint(*REMEMBERS_DAYS),
        acts_from=draw("acts").randint(*ACTS_FROM),
    )


def heard(way: Hearing, seed: int, store_id: str, ask: str, busy: float) -> str | None:
    """What becomes of one request that was said and not met: "written", "told" or None.

    ask names the request for good, so the same request meets the same luck in every run.
    """
    writes, tells = way.on_a_day(busy)
    luck = Random(f"heard-v1/{seed}/{store_id}/{ask}")
    written, told = luck.random(), luck.random()
    if written < writes:
        return "written"
    return "told" if told < tells else None
