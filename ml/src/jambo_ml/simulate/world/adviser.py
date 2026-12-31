"""An adviser with a short list each evening, and an owner who does with it as they like.

The benchmarks used to be buying rules that ran the shop: what they said was done, at once and to
the letter. No shop works so. Here an adviser puts a few refills and a few "do not buy this"s
before the owner on an evening on which they have time. The owner approves, changes, puts off or
skips each one. They follow more of it when earlier advice sold, and less when it did not.

The adviser is a plain rule and no model: the pace of a size over the days on which it was there,
and stock for the wait and two weeks more. It stands for "advice of this kind", so that good and
bad information can be compared in the same shop with the same owner. It is not what Jambo will be.

What it knows is one of KNOWS. "all-requests" is a diagnosis and no method: no shop writes down
everybody. It says how much there is to win and never belongs in a comparison of methods.

How much advice owners follow is not known for shops like these. 25 to 75% is an estimate from other
fields (docs/rebuild/evidence/money.md, EM-036, EM-037). All else is OUR ASSUMPTION.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from datetime import date
from math import ceil
from random import Random
from typing import Final, Literal

from .buying import Line
from .hears import as_sales
from .merchant import Snapshot

KNOWS: Final = ("sales", "notes", "all-requests")
Answer = Literal["approve", "edit", "put off", "skip"]

A_LIST: Final = 5  # suggestions an evening
FOLLOWS: Final = (0.25, 0.75)  # of the suggestions, at the start
EDITS: Final = 0.25  # of those they do not skip
PUTS_OFF: Final = 0.2
WAITS_DAYS: Final = 5  # before a skipped suggestion may come back
AFTER_DAYS: Final = 35  # the owner looks at what became of it
TRUST_UP, TRUST_DOWN = 0.03, 0.06  # a disappointment weighs twice as much
# Of what they ordered on the adviser's word, so much has to have sold when they look back for it
# to count as good advice. With "one unit" nearly every order did, and every owner came to trust
# the adviser as far as anybody can. OUR ASSUMPTION. In experiments one error that is seen lowers
# reliance by 0.11 to 0.27 of 1 at once (docs/realism-rebuild/evidence, R7-013), which is more
# than TRUST_DOWN, but there the error is plain and here a slow shoe is one of many.
SOLD_ENOUGH: Final = 0.5
LEAST_TRUST, MOST_TRUST = 0.05, 0.95
SPARE_DAYS: Final = 14
TOO_LONG_DAYS: Final = 150  # with this much on the shelf nothing more is needed
STYLE_WEIGHT: Final = 1.0  # sales of the size that its shoe's pace counts for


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


def _wanted(seen: Snapshot, heard: Mapping[str, int]) -> int:
    """What sold, and what was asked for in vain, as units over the days it was on the shelf."""
    asked = heard.get(seen.variant_id, 0)
    if not asked:
        return seen.sold_28d
    days = max(1, seen.exposure_days)
    return seen.sold_28d + as_sales(seen.sold_28d, asked, days, max(days, seen.look_back_days))


def suggest(
    lines: Sequence[Line],
    *,
    owner_orders: Mapping[str, int],
    heard: Mapping[str, int],
    days_left: Mapping[str, int],
    prices: Mapping[str, int],
    at_most: int = A_LIST,
) -> list[Suggestion]:
    """Tonight's list. It sees what the owner sees, and of heard what the shop wrote down.

    heard is the requests of the days looked back on. days_left is until an item's season ends, for
    those that have one.
    """
    looks = [
        line
        for line in lines
        if not (line.dropped or line.out_of_season or line.season is not None)
        and (line.announced_launch is None or line.launch_ordered)
        and not line.marked_bps
    ]
    pace, by_shoe = {}, {}
    for line in looks:
        seen = line.visible
        shoe = seen.variant_id.rpartition("/")[0]
        wanted = _wanted(seen, heard)
        total = by_shoe.setdefault(shoe, [0, 0])
        total[0] += wanted
        total[1] += max(1, seen.exposure_days)
    for line in looks:
        seen = line.visible
        sold, days = by_shoe[seen.variant_id.rpartition("/")[0]]
        usual = sold / days
        wanted = _wanted(seen, heard)
        # A size that was hardly there says little by itself, so its shoe says some of it.
        own_days = max(1, seen.exposure_days)
        weight = STYLE_WEIGHT / usual if usual else 0.0
        pace[seen.variant_id] = (wanted + usual * weight) / (own_days + weight)
    found = []
    for line in looks:
        seen, name = line.visible, line.visible.variant_id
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
        self._watched: list[tuple[date, str, int]] = []

    def wants_to_hear(self, variant_id: str, today: date) -> bool:
        until = self._rests.get(variant_id)
        return until is None or today >= until

    def answers(self, one: Suggestion, today: date, own: int) -> Advice:
        if self.always:
            return Advice(one.variant_id, one.units, one.why, "approve", one.units)
        dice = Random(f"{self.key}/{today}/{one.variant_id}")
        if dice.random() >= self.trust:
            self._rests[one.variant_id] = date.fromordinal(today.toordinal() + WAITS_DAYS)
            return Advice(one.variant_id, one.units, one.why, "skip", own)
        what = dice.random()
        if what < PUTS_OFF:
            days = dice.randint(1, 2 * WAITS_DAYS)
            self._rests[one.variant_id] = date.fromordinal(today.toordinal() + days)
            return Advice(one.variant_id, one.units, one.why, "put off", own)
        if what < PUTS_OFF + EDITS and one.units > 1:
            return Advice(one.variant_id, one.units, one.why, "edit", max(own, one.units // 2))
        return Advice(one.variant_id, one.units, one.why, "approve", one.units)

    def ordered(self, variant_id: str, units: int, today: date) -> None:
        """They ordered this on the adviser's word, and will remember."""
        if units:
            self._watched.append((today, variant_id, units))

    def looks_back(self, today: date, sold_since: Mapping[tuple[str, date], int]) -> None:
        """What was ordered long enough ago sold, or not enough of it did."""
        for when, name, units in self.due(today):
            enough = max(1, ceil(SOLD_ENOUGH * units))
            moved = TRUST_UP if sold_since[name, when] >= enough else -TRUST_DOWN
            self.trust = min(MOST_TRUST, max(LEAST_TRUST, self.trust + moved))
        self._watched = [one for one in self._watched if (today - one[0]).days < AFTER_DAYS]

    def due(self, today: date) -> list[tuple[date, str, int]]:
        return [one for one in self._watched if (today - one[0]).days >= AFTER_DAYS]
