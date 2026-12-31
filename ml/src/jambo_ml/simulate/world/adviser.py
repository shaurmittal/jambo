"""An adviser with a short list each evening, and an owner who does with it as they like.

The benchmarks used to be buying rules that ran the shop: what they said was done, at once and to
the letter. No shop works so. Here an adviser puts a few refills and a few "do not buy this"s
before the owner on an evening on which they have time. The owner approves, changes, puts off or
skips each one. They follow more of it when earlier advice turned out well by their own records,
and less when it did not (looks_back.py).

The adviser is a plain rule and no model: the pace of a size over the days on which it was there,
with the shop's request notes read as thin as they are (paces), and stock for the wait and two
weeks more. It stands for "advice of this kind", so that good and
bad information can be compared in the same shop with the same owner. It is not what Jambo will be.

What it knows is one of KNOWS. "all-requests" is a diagnosis and no method: no shop writes down
everybody. It says how much this rule would win by hearing of them all, and never belongs in a
comparison of methods.

How much advice owners follow is not known for shops like these. 25 to 75% is an estimate from other
fields (docs/rebuild/evidence/money.md, EM-036, EM-037). All else is OUR ASSUMPTION.
"""

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from math import ceil
from random import Random
from typing import Final, Literal

from .buying import Line
from .looks_back import Memory
from .merchant import Snapshot

# The one that is told what no shop knows. A run with it is a diagnosis.
DIAGNOSIS: Final = "all-requests"
KNOWS: Final = ("sales", "notes", DIAGNOSIS)
Answer = Literal["approve", "edit", "put off", "skip"]

A_LIST: Final = 5  # suggestions an evening
FOLLOWS: Final = (0.25, 0.75)  # of the suggestions, at the start
EDITS: Final = 0.25  # of those they do not skip
PUTS_OFF: Final = 0.2
WAITS_DAYS: Final = 5  # before a skipped suggestion may come back
# How long an owner's yes or no to one size stands. When it comes back sooner they say the same,
# unless their trust has moved past it. Our choice and no measurement: about a round of buying.
STANDS_DAYS: Final = 28
TRUST_UP, TRUST_DOWN = 0.03, 0.06  # a disappointment weighs twice as much
LEAST_TRUST, MOST_TRUST = 0.05, 0.95
SPARE_DAYS: Final = 14
TOO_LONG_DAYS: Final = 150  # with this much on the shelf nothing more is needed
STYLE_WEIGHT: Final = 1.0  # sales of the size that its shoe's pace counts for
# The least share of what was asked for in vain that notes are taken to hold. With less, one line
# would stand for more than fifty people.
LEAST_WRITTEN: Final = 0.02


@dataclass(frozen=True, slots=True)
class Advice:
    """One suggestion and what the owner made of it."""

    variant_id: str
    units: int  # that the adviser suggests. 0: do not buy
    why: str
    answer: Answer
    ordered: int  # what the owner orders tonight in the end


@dataclass(frozen=True, slots=True)
class Suggestion:
    variant_id: str
    units: int
    why: str
    worth: float  # what the adviser thinks is lost without it, in cents


def _begun_at(units: float, days: float, usual: float) -> float:
    """Units a day, begun at the usual pace as if one unit had been seen sold at it already.

    What was hardly there says little by itself, and the more it sold and was there the less the
    usual pace says.
    """
    if usual > 0:
        units, days = units + STYLE_WEIGHT, days + STYLE_WEIGHT / usual
    return units / days if days > 0 else 0.0


def share_written(noted: int, came: float) -> float:
    """Of those who came for a size that was gone, the share that is in the notes.

    came is how many that were by the paces of the till. Nobody in the shop knows the share, and
    this is the shop's own records and nothing else. It begins at a half, as if one of two people
    had been written down, so a shop with little to go on is not taken at its word.
    """
    return min(1.0, max(LEAST_WRITTEN, (noted + 1) / (came + 2)))


def paces(
    seen: Sequence[Snapshot],
    *,
    on_offer: Mapping[str, int],
    noted: Mapping[str, int] | None = None,
    all_noted: bool = False,
) -> dict[str, float]:
    """The units a day that each size would sell if it were always there, as an adviser reckons.

    A day with the size in stock shows all who wanted it, by the till. A day without shows the
    share c of them that is written down, so it is worth c of a day:

        pace = (sold + noted) / (days in stock + c x days out of stock)

    and each size begins at the pace of its shoe, and each shoe at the shop's (_begun_at). Without
    notes c is 0 and this is what sold over the days in stock. on_offer is for how many of the days
    looked back on the size was for sale and somebody kept the records. noted None: this adviser
    reads no notes. With all_noted everybody who asked is in them, which is a diagnosis, and c is 1.
    """
    size = {one.variant_id: one for one in seen}
    days_in, days_out = {}, {}
    by_shoe: dict[str, list[int]] = {}
    for name, one in size.items():
        # Also the days on which the last one went. None: the owner cannot tell, and takes it for
        # there all the time.
        there = one.in_stock_days_28d
        days_in[name] = on_offer[name] if there is None else there
        days_out[name] = max(0, on_offer[name] - days_in[name])
        shoe = by_shoe.setdefault(_shoe(name), [0, 0])
        shoe[0] += one.sold_28d
        shoe[1] += days_in[name]
    all_days = sum(days_in.values())
    in_the_shop = sum(one.sold_28d for one in seen) / all_days if all_days else 0.0
    of_shoe = {shoe: _begun_at(*sales, in_the_shop) for shoe, sales in by_shoe.items()}
    usual = {name: of_shoe[_shoe(name)] for name in size}
    by_the_till = {
        name: _begun_at(one.sold_28d, days_in[name], usual[name]) for name, one in size.items()
    }
    if noted is None:
        return by_the_till
    came = sum(pace * days_out[name] for name, pace in by_the_till.items())
    written = 1.0 if all_noted else share_written(sum(noted.get(n, 0) for n in size), came)
    return {
        name: _begun_at(
            one.sold_28d + noted.get(name, 0),
            days_in[name] + written * days_out[name],
            usual[name],
        )
        for name, one in size.items()
    }


def _shoe(variant_id: str) -> str:
    """Every size of one style in one colour."""
    return variant_id.rpartition("/")[0]


def suggest(
    lines: Sequence[Line],
    *,
    owner_orders: Mapping[str, int],
    heard: Mapping[str, int] | None,
    on_offer: Mapping[str, int],
    days_left: Mapping[str, int],
    prices: Mapping[str, int],
    hears_all: bool = False,
    not_now: Collection[str] = (),
    at_most: int = A_LIST,
) -> list[Suggestion]:
    """Tonight's list. It sees what the owner sees, and of heard what the shop wrote down.

    heard, on_offer and hears_all are as in paces. days_left is until an item's season ends, for
    those that have one. It says nothing of what is in not_now, but goes by it like by the rest.
    """
    looks = [
        line
        for line in lines
        if not (line.dropped or line.out_of_season or line.season is not None)
        and (line.announced_launch is None or line.launch_ordered)
        and not line.marked_bps
        and on_offer[line.visible.variant_id] > 0
    ]
    pace = paces(
        [line.visible for line in looks], on_offer=on_offer, noted=heard, all_noted=hears_all
    )
    found = []
    for line in looks:
        seen, name = line.visible, line.visible.variant_id
        if name in not_now:
            continue
        there = max(0, seen.recorded) + seen.on_order
        lead = line.terms.lead_days
        until = days_left.get(name)
        cover = lead + SPARE_DAYS
        if until is not None:
            cover = min(cover, max(0, until))
            if until <= lead:
                cover = 0  # it would come when the season is over
        needs = ceil(pace[name] * cover - 0.35) - there
        mine = owner_orders.get(name, 0)
        margin = max(0, prices[name] - line.terms.unit_cents)
        if needs > mine and needs > 0:
            pack = line.terms.pack
            units = -(-max(needs, line.terms.minimum) // pack) * pack
            if units > 3 * needs and units * line.terms.unit_cents > needs * margin:
                continue  # the pack costs more than what it would save
            found.append(Suggestion(name, units, "will run out", needs * margin))
        elif mine and pace[name] * TOO_LONG_DAYS < there:
            found.append(Suggestion(name, 0, "enough for months", mine * line.terms.unit_cents / 2))
    found.sort(key=lambda one: (-one.worth, one.variant_id))
    return found[:at_most]


class Listener:
    """How one owner deals with an adviser, evening by evening."""

    def __init__(self, seed: int, store_id: str, always: bool = False) -> None:
        self.key, self.always = f"adviser-v1/{seed}/{store_id}", always
        self.trust = Random(f"{self.key}/trust").uniform(*FOLLOWS)
        self._rests: dict[str, date] = {}
        self.memory = Memory()

    def wants_to_hear(self, variant_id: str, today: date) -> bool:
        until = self._rests.get(variant_id)
        return until is None or today >= until

    def leaning(self, variant_id: str, today: date) -> float:
        """How hard this owner is to win for this size, from 0 to 1. They follow when it is under
        their trust.

        It is the same number for STANDS_DAYS, and each size's four weeks begin on a day of their
        own. With new dice on every evening a no was a delay of WAITS_DAYS and nothing else: an
        owner who took a quarter of what they were shown took half of it in the end, because the
        adviser asked again.
        """
        begins = Random(f"{self.key}/begins/{variant_id}").randrange(STANDS_DAYS)
        spell = (today.toordinal() + begins) // STANDS_DAYS
        return Random(f"{self.key}/stands/{variant_id}/{spell}").random()

    def answers(self, one: Suggestion, today: date, own: int) -> Advice:
        if self.always:
            return Advice(one.variant_id, one.units, one.why, "approve", one.units)
        dice = Random(f"{self.key}/{today}/{one.variant_id}")
        if self.leaning(one.variant_id, today) >= self.trust:
            self._rests[one.variant_id] = date.fromordinal(today.toordinal() + WAITS_DAYS)
            return Advice(one.variant_id, one.units, one.why, "skip", own)
        what = dice.random()
        if what < PUTS_OFF:
            days = dice.randint(1, 2 * WAITS_DAYS)
            self._rests[one.variant_id] = date.fromordinal(today.toordinal() + days)
            return Advice(one.variant_id, one.units, one.why, "put off", own)
        if what < PUTS_OFF + EDITS and one.units > 1:
            # They have said how many they want of it, and that stands too. Without this the rest
            # was suggested again within days and mostly taken, so that a cut was a short delay.
            self._rests[one.variant_id] = date.fromordinal(today.toordinal() + STANDS_DAYS)
            return Advice(one.variant_id, one.units, one.why, "edit", max(own, one.units // 2))
        return Advice(one.variant_id, one.units, one.why, "approve", one.units)

    def looks_back(self) -> None:
        """They trust the adviser more or less, by what became clear since they last had time."""
        for good in self.memory.verdicts():
            moved = TRUST_UP if good else -TRUST_DOWN
            self.trust = min(MOST_TRUST, max(LEAST_TRUST, self.trust + moved))
