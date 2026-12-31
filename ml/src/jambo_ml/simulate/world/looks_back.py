"""What an owner can tell, from their own records, of advice they followed some weeks ago.

They look at two things. Of units they ordered on the adviser's word: did those units sell? And of
units they did not order on its word: were they missed? (ml/docs/world/ADVISER.md)

**Units that were ordered.** The clock starts on the morning they came in, because an empty size
cannot sell before its box is there. A sale is served by what lies in the shop, the oldest order
first: what was there on the evening of the advice, then what was ordered before it, then this
order. Of that the owner's own part goes first, then the adviser's, and last what was only put on
top to make the order large enough for the brand. So three sold beside forty that were there
already are no sale of the adviser's six, and no sale counts for two orders.

**Units that were left out.** The time looked at starts on the day they would have come. A size that
never ran out in it did not need them. For one that did run out the owner reckons how many they
missed: those they were told of, or what the size sells in a day times the days without it,
whichever is more. Is that not enough either way, they cannot tell, and learn nothing.

All of it is in the shop's records, or was said to the owner. Nothing here knows who asked for a
size and said nothing. How long they wait and how much is enough is OUR ASSUMPTION.
"""

from collections.abc import Mapping
from dataclasses import dataclass, field
from datetime import date, timedelta
from math import ceil
from typing import Final

AFTER_DAYS: Final = 35  # the owner looks at what became of it
# So much of what they ordered on the adviser's word has to have sold for it to count as good
# advice, and so much of what they left out has to have been missed for it to count as bad. With
# "one unit" nearly every order was good. In experiments one error that is seen lowers reliance by
# 0.11 to 0.27 of 1 at once (docs/realism-rebuild/evidence, R7-013), which is more than TRUST_DOWN,
# but there the error is plain and here a slow shoe is one of many.
SOLD_ENOUGH: Final = 0.5
LEAST_DAYS: Final = 7  # that a pace is worked out over, as in merchant.py


_WANTED, _ADVISED, _FILLED_UP = range(3)


def enough_of(units: int) -> int:
    return max(1, ceil(SOLD_ENOUGH * units))


@dataclass(frozen=True, slots=True)
class Tonight:
    """What the records say of one size this evening."""

    recorded: int
    sold: int  # since the evening it was first looked at, that evening left out
    came: tuple[tuple[str, int, int], ...] = ()  # boxes: the order, units typed in, called off
    heard: int = 0  # people the owner was told of today who wanted it and did not get it
    given_up: bool = False  # the owner sells it no more


@dataclass(slots=True)
class _Ordered:
    """Units ordered on the adviser's word, in one order with units the owner wanted anyway.

    More can come than the two together, when an order was filled up for the brand's sake.
    """

    order_id: str
    own: int
    advised: int
    came: int = 0
    sold: int = 0
    last_box: date | None = None
    over: bool = False  # nothing more of it comes

    @property
    def advised_came(self) -> int:
        """The owner's own part comes first: that much would have come without the adviser."""
        return min(self.advised, max(0, self.came - self.own))


@dataclass(slots=True)
class _LeftOut:
    """Units not ordered on the adviser's word, and how the size did without them."""

    units: int
    begins: date  # when they would have been there
    there: int = 0  # evenings with some on the record, since the advice
    sold: int = 0
    empty: int = 0  # evenings without, since they would have been there
    heard: int = 0

    def verdict(self) -> bool | None:
        if not self.empty:
            return True
        reckoned = self.empty * self.sold / max(LEAST_DAYS, self.there)
        return False if max(self.heard, reckoned) >= enough_of(self.units) else None


@dataclass(slots=True)
class _Pile:
    """Units of one order that lie in the shop. The oldest order is sold first."""

    ordered_on: date
    turn: int  # within the order: _WANTED, _ADVISED and then _FILLED_UP
    units: int
    of: _Ordered | None = None  # only of what was advised


@dataclass(slots=True)
class _Size:
    since: date
    piles: list[_Pile]
    sold: int = 0
    placed: dict[str, date] = field(default_factory=dict)  # orders since then
    ordered: list[_Ordered] = field(default_factory=list)
    left_out: _LeftOut | None = None


class Memory:
    """The advice one owner followed and has not judged yet, by size."""

    def __init__(self) -> None:
        self._sizes: dict[str, _Size] = {}
        self._verdicts: list[bool] = []

    def watched(self) -> dict[str, date]:
        """The sizes to be told of every evening, with the evening from which each is watched."""
        return {name: size.since for name, size in self._sizes.items()}

    def ordered(
        self, name: str, order_id: str, today: date, *, own: int, advised: int, recorded: int
    ) -> None:
        """They ordered so many more than they wanted to, on the adviser's word."""
        size = self._watch(name, today, recorded)
        size.placed[order_id] = today
        size.ordered.append(_Ordered(order_id, own, advised))

    def left_out(self, name: str, today: date, *, units: int, due: date, recorded: int) -> None:
        """They ordered so many fewer than they wanted to. They ask one such thing at a time."""
        size = self._watch(name, today, recorded)
        if size.left_out is None:
            size.left_out = _LeftOut(units, due)

    def also_ordered(self, name: str, order_id: str, today: date) -> None:
        """An order without the adviser. It matters only for a size that is watched."""
        if name in self._sizes:
            self._sizes[name].placed.setdefault(order_id, today)

    def _watch(self, name: str, today: date, recorded: int) -> _Size:
        there = _Pile(date.min, _WANTED, max(0, recorded))
        return self._sizes.setdefault(name, _Size(today, [there]))

    def evening(self, today: date, seen: Mapping[str, Tonight]) -> None:
        """Bring what is watched up to date, and judge what has had its time."""
        for name, tonight in seen.items():
            size = self._sizes[name]
            _unpack(size, tonight, today)
            _sell(size, tonight)
            _as_the_record_says(size, max(0, tonight.recorded))
            self._look_at_the_shelf(size, tonight, today)
            self._judge(size, today)
            if not size.ordered and size.left_out is None:
                del self._sizes[name]

    def verdicts(self) -> list[bool]:
        """What became clear since this was last asked. True: the advice was good."""
        clear, self._verdicts = self._verdicts, []
        return clear

    def _look_at_the_shelf(self, size: _Size, tonight: Tonight, today: date) -> None:
        watch = size.left_out
        if watch is None:
            return
        if tonight.given_up:
            size.left_out = None  # it is empty because they want it to be
        elif tonight.recorded > 0:
            watch.there += 1
        elif today >= watch.begins:
            watch.empty += 1
            watch.heard += tonight.heard

    def _judge(self, size: _Size, today: date) -> None:
        waits = []
        for one in size.ordered:
            if one.last_box is not None and (today - one.last_box).days >= AFTER_DAYS:
                self._verdicts.append(one.sold >= enough_of(one.advised_came))
            elif one.last_box is not None or not one.over:
                waits.append(one)
            # What was called off before any of it came shows nothing.
        size.ordered = waits
        watch = size.left_out
        if watch is not None and today >= watch.begins + timedelta(days=AFTER_DAYS):
            size.left_out, verdict = None, watch.verdict()
            if verdict is not None:
                self._verdicts.append(verdict)


def _unpack(size: _Size, tonight: Tonight, today: date) -> None:
    """Put the boxes of the day on the shelf, each unit to the order it came with."""
    advised = {one.order_id: one for one in size.ordered}
    for order_id, units, called_off in tonight.came:
        # An order from before the size was watched is older than any that was placed since.
        ordered_on = size.placed.get(order_id, date.min)
        one = advised.get(order_id)
        if one is None:
            size.piles.append(_Pile(ordered_on, _WANTED, units))
            continue
        wanted, before = min(units, max(0, one.own - one.came)), one.advised_came
        one.came += units
        one.over = one.over or called_off > 0
        on_advice = one.advised_came - before
        size.piles.append(_Pile(ordered_on, _WANTED, wanted))
        size.piles.append(_Pile(ordered_on, _ADVISED, on_advice, one))
        size.piles.append(_Pile(ordered_on, _FILLED_UP, units - wanted - on_advice))
        if on_advice:
            one.last_box = today
    size.piles.sort(key=lambda pile: (pile.ordered_on, pile.turn))


def _sell(size: _Size, tonight: Tonight) -> None:
    left = tonight.sold - size.sold
    size.sold = tonight.sold
    if size.left_out is not None:
        size.left_out.sold += left
    for pile in size.piles:
        units = min(left, pile.units)
        pile.units -= units
        left -= units
        if pile.of is not None:
            pile.of.sold += units


def _as_the_record_says(size: _Size, recorded: int) -> None:
    """What came back, was counted or was lost. It is of no order: the oldest go first."""
    more = recorded - sum(pile.units for pile in size.piles)
    if more > 0:
        size.piles.insert(0, _Pile(date.min, _WANTED, more))
    for pile in size.piles:
        less = min(pile.units, max(0, -more))
        pile.units -= less
        more += less
    size.piles = [pile for pile in size.piles if pile.units]
