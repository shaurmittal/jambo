"""What the owner of one generated store has time for, from evening to evening.

The world says how long an evening is and how long each thing takes (world/owner_evenings.py). This
keeps what the owner has not got to: which shoes they would like to look at, and since when. The
back office asks it before it does something, and does only that much.

It hears only what an owner can see, and what the back office itself has in its books.
"""

from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, field
from datetime import date, timedelta
from random import Random

from jambo_ml.simulate.core.interfaces import TimeSpent, Visible
from jambo_ml.simulate.world.buying import Buyer, Line
from jambo_ml.simulate.world.order_days import days_until, phase_of
from jambo_ml.simulate.world.owner_evenings import (
    Due,
    OwnerEvenings,
    looked_at,
    minutes_tonight,
    order_of_tasks,
    quiet_minutes,
    shares,
)
from jambo_ml.simulate.world.people import OWNER, owner_away

# A shoe that sells this many of one size in the days an owner looks back is looked at every week.
# So an adaptive owner orders what sells fast (decide in world/merchant.py).
SELLS_FAST = 7
_A_WEEK = 7


@dataclass(frozen=True, slots=True)
class OnTheList:
    """One size as it stands on the owner's list, before they look at it."""

    variant_id: str
    supplier_id: str
    sold: int  # in the days this owner looks back on
    # Whether the store has it, or it is on its way, or the owner would still order it.
    is_carried: bool
    # Whether its first buy has to go out by now, or the one for its season.
    buy_is_due: bool


def shoe_of(variant_id: str) -> str:
    """The shoe that a variant is a size of."""
    return variant_id.rpartition("/")[0]


@dataclass
class OwnersTime:
    """One owner's time. The back office has one with owner_evenings on, and none without."""

    rule: OwnerEvenings
    seed: int
    store_id: str
    policy: Buyer
    first_day: date
    # With quiet_hours: the part of the quiet time in the shop that this owner uses for it, and the
    # minutes that one shopper takes. None: everything waits for the evening.
    quiet: tuple[float, float] | None = None
    # The evening on which the owner last looked at each shoe, or would have before the run began.
    _looked: dict[str, date] = field(default_factory=dict)
    # Since when a first buy or the buy for a season is due, for each shoe that has one.
    _buy_since: dict[str, date] = field(default_factory=dict)
    _most_sold: int = 0
    # Tonight's: why the owner is away, the minutes there are, those for bills and for the stock,
    # and what became of them.
    _away: str | None = None
    _minutes: float = 0.0
    _used: float = 0.0
    _to_check: float = 0.0
    _to_pay: float = 0.0
    _seen: tuple[str, ...] = ()
    _left: dict[str, int] = field(default_factory=dict)

    # --- As the evening begins ---

    def sit_down(
        self,
        today: date,
        visible: Visible,
        sizes: Iterable[OnTheList],
        *,
        to_check: Iterable[str],
        bills: Iterable[tuple[str, date]],
    ) -> None:
        """Share out tonight's minutes.

        sizes: all that could be looked at. to_check: the supplier of each bill that nobody has laid
        beside what came. bills: those that are due by now, each with its supplier and its day.
        """
        rule = self.rule
        self._away = owner_away(self.seed, self.store_id, today)
        worked = [
            (one.person_id, (one.ends_at - one.starts_at).total_seconds() / 3600)
            for one in visible.shifts_on(today)
        ]
        hours = sum(each for who, each in worked if who == OWNER)
        sold = len(visible.sales_on(today))
        self._most_sold = max(self._most_sold, sold)
        self._minutes = minutes_tonight(
            rule,
            on_the_floor=hours,
            sold=sold,
            most_sold=self._most_sold,
            away=self._away is not None,
        )
        if self.quiet is not None and self._away is None:
            share, minutes_each = self.quiet
            self._minutes += quiet_minutes(
                share,
                on_the_floor=hours,
                all_hours=sum(each for _, each in worked),
                sold=sold,
                minutes_each=minutes_each,
            )
        due = self._due(today, sizes)
        # Whoever has called about their money goes before everything else.
        piles, oldest = len(set(to_check)), _oldest(bills)
        called = sum(self._has_called(day, today) for day in oldest.values()) * rule.pays
        first = min(called, self._minutes)
        needs = {
            "pay": len(oldest) * rule.pays - first,
            "check": piles * rule.checks,
            "stock": looked_at(rule, due, float("inf"))[1],
        }
        order = order_of_tasks(rule, self.seed, self.store_id, today)
        minutes = shares(rule, self._minutes - first, needs, order)
        self._to_pay, self._to_check = first + minutes["pay"], minutes["check"]
        self._seen, self._used = looked_at(rule, due, minutes["stock"])
        self._looked |= dict.fromkeys(self._seen, today)
        self._left = {"shoes_due": len(due), "shoes_seen": len(self._seen)}
        brands = {one.brand for one in due.values()}
        self._left["orders_left"] = len(brands - {due[shoe].brand for shoe in self._seen})

    def _due(self, today: date, sizes: Iterable[OnTheList]) -> dict[str, Due]:
        """The shoes this owner would like to look at tonight, with how long each has waited."""
        shoes: dict[str, list[OnTheList]] = {}
        for size in sizes:
            shoes.setdefault(shoe_of(size.variant_id), []).append(size)
        due = {}
        for shoe, run in shoes.items():
            wanted = self._next_look(shoe, run)
            if any(size.buy_is_due for size in run):
                # A first buy, or the one for a season, is on their mind from the day it is due.
                since = self._buy_since.setdefault(shoe, today)
                if shoe not in self._looked or self._looked[shoe] < since:
                    wanted = since
            else:
                self._buy_since.pop(shoe, None)
                if not any(size.is_carried for size in run):
                    continue
            if wanted <= today:
                due[shoe] = Due(
                    sum(size.sold for size in run), (today - wanted).days, run[0].supplier_id
                )
        return due

    def _next_look(self, shoe: str, sizes: Sequence[OnTheList]) -> date:
        """The evening for which this owner would like to look at it next."""
        every = self.policy.orders_every_days
        if self.policy.adaptive and max(size.sold for size in sizes) >= SELLS_FAST:
            every = min(every, _A_WEEK)
        rule = self.policy.order_days
        last = self._looked.get(shoe)
        if rule is not None and rule.on_fixed_days:
            # Every week is on the same weekday as every few weeks.
            from_day = self.first_day if last is None else last + timedelta(days=1)
            phase = phase_of(rule, self.seed, self.store_id, sizes[0].supplier_id)
            if every < rule.every_days:
                return from_day + timedelta(days=-(from_day.toordinal() + phase) % every)
            return from_day + timedelta(days=days_until(rule, phase, from_day))
        if last is None:
            luck = Random(f"owner-evenings-v1/{self.seed}/{self.store_id}/first/{shoe}")
            return self.first_day + timedelta(days=luck.randrange(every))
        return last + timedelta(days=every)

    # --- What there is time for ---

    def looks_at(self, line: Line) -> bool:
        """Whether the owner looks at this size tonight."""
        return shoe_of(line.visible.variant_id) in self._seen

    def checks_now(self, waiting: Sequence[str]) -> frozenset[str]:
        """Whose bills are laid beside what came tonight. waiting: the supplier of each, the one
        that has waited longest first. All that waits of one supplier is one pile of paper."""
        piles = list(dict.fromkeys(waiting))
        can = min(len(piles), int(self._to_check / self.rule.checks + 1e-9))
        self._used += can * self.rule.checks
        self._left["checks_left"] = len(piles) - can
        return frozenset(piles[:can])

    def not_tonight(self, bills: Iterable[tuple[str, date]], today: date) -> frozenset[str]:
        """Which of the suppliers with these bills are not paid tonight, for want of time.

        Each bill has whom it is from and the day it was due. All that is due to one supplier is
        paid in one go. Whoever has called about their money comes first, and then the oldest.
        """
        oldest = _oldest(bills)
        in_order = sorted(
            oldest, key=lambda who: (not self._has_called(oldest[who], today), oldest[who], who)
        )
        can = min(len(in_order), int(self._to_pay / self.rule.pays + 1e-9))
        self._used += can * self.rule.pays
        self._left["bills_left"] = len(in_order) - can
        return frozenset(in_order[can:])

    def _has_called(self, due: date, today: date) -> bool:
        """Whether the supplier of a bill with this day has called about it by now."""
        return due + timedelta(days=self.rule.reminded_after) <= today

    def tags_now(self, wanted: Mapping[str, int]) -> dict[str, int]:
        """Of these new discounts, those whose tags the owner gets to tonight, shoe by shoe."""
        shoes = list(dict.fromkeys(shoe_of(name) for name in wanted))
        can = self._with_the_rest(len(shoes), self.rule.tags)
        self._left["tags_left"] = len(shoes) - can
        done = set(shoes[:can])
        return {name: bps for name, bps in wanted.items() if shoe_of(name) in done}

    def counts_now(self, wanted: int) -> int:
        """How many odd sizes the owner has counted for the morning."""
        can = self._with_the_rest(wanted, self.rule.counts)
        self._left["counts_left"] = wanted - can
        return can

    def counts_best(self, wanted: int, minutes: float) -> int:
        """How many sizes of the shoes that sell best an owner without staff counts tonight."""
        return self._with_the_rest(wanted, minutes / wanted) if minutes else wanted

    def _with_the_rest(self, wanted: int, each: float) -> int:
        can = min(wanted, int(max(0.0, self._minutes - self._used) / each + 1e-9))
        self._used += can * each
        return can

    def spent(self) -> TimeSpent:
        """What became of tonight. For the hidden layer."""
        left = dict.fromkeys(
            ("shoes_due", "shoes_seen", "orders_left", "tags_left", "checks_left"), 0
        ) | {"bills_left": 0, "counts_left": 0}
        return TimeSpent(
            away=self._away,
            minutes=round(self._minutes, 3),
            minutes_used=round(self._used, 3),
            **(left | self._left),
        )


def _oldest(bills: Iterable[tuple[str, date]]) -> dict[str, date]:
    """The day on which the oldest bill of each supplier was due."""
    found: dict[str, date] = {}
    for who, due in bills:
        found[who] = min(due, found.get(who, due))
    return found
