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
    shares,
)
from jambo_ml.simulate.world.people import OWNER, owner_away

# A shoe that sells this many of one size in the days an owner looks back is looked at every week.
# So an adaptive owner orders what sells fast (decide in world/merchant.py).
SELLS_FAST = 7
_A_WEEK = 7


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
    # The evening on which the owner last looked at each shoe, or would have before the run began.
    _looked: dict[str, date] = field(default_factory=dict)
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
        self, today: date, visible: Visible, lines: Sequence[Line], *, checks: int, bills: int
    ) -> None:
        """Share out tonight's minutes. lines: all that could be looked at. checks: the bills that
        nobody has laid beside what came. bills: those that are due and that somebody has to pay."""
        rule = self.rule
        self._away = owner_away(self.seed, self.store_id, today)
        hours = sum(
            (one.ends_at - one.starts_at).total_seconds() / 3600
            for one in visible.shifts_on(today)
            if one.person_id == OWNER
        )
        sold = len(visible.sales_on(today))
        self._most_sold = max(self._most_sold, sold)
        self._minutes = minutes_tonight(
            rule,
            on_the_floor=hours,
            sold=sold,
            most_sold=self._most_sold,
            away=self._away is not None,
        )
        due = self._due(today, lines)
        needs = {
            "pay": bills * rule.pays,
            "check": checks * rule.checks,
            "stock": looked_at(rule, due, float("inf"))[1],
        }
        order = order_of_tasks(rule, self.seed, self.store_id, today)
        minutes = shares(self._minutes, needs, order)
        self._to_pay, self._to_check = minutes["pay"], minutes["check"]
        self._seen, self._used = looked_at(rule, due, minutes["stock"])
        self._looked |= dict.fromkeys(self._seen, today)
        self._left = {"shoes_due": len(due), "shoes_seen": len(self._seen)}
        brands = {one.brand for one in due.values()}
        self._left["orders_left"] = len(brands - {due[shoe].brand for shoe in self._seen})

    def _due(self, today: date, lines: Sequence[Line]) -> dict[str, Due]:
        """The shoes this owner would like to look at tonight, with how long each has waited."""
        shoes: dict[str, list[Line]] = {}
        for line in lines:
            shoes.setdefault(shoe_of(line.visible.variant_id), []).append(line)
        due = {}
        for shoe, sizes in shoes.items():
            brand = sizes[0].supplier_id or ""
            opens = min(
                (opens for one in sizes if (opens := self._opens(one, today))), default=None
            )
            if opens is None:
                continue
            wanted = max(opens, self._next_look(shoe, sizes, brand))
            if wanted <= today:
                sold = sum(one.visible.sold_28d for one in sizes)
                due[shoe] = Due(sold, (today - wanted).days, brand)
        return due

    def _opens(self, line: Line, today: date) -> date | None:
        """Since when there is anything to decide about this size. None: there is nothing yet.

        A shoe that is to come is looked at when its first order has to go out. One that is dropped
        and gone is not looked at any more.
        """
        launch = line.announced_launch
        if launch is not None and launch > today:
            wait = line.terms.lead_days + self.policy.launch_buffer_days
            opens = launch - timedelta(days=wait)
            return opens if opens <= today and not line.launch_ordered else None
        if line.dropped and line.visible.recorded == 0 and not line.visible.on_order:
            return None
        return self.first_day if launch is None else launch

    def _next_look(self, shoe: str, sizes: Sequence[Line], brand: str) -> date:
        """The evening for which this owner would like to look at it next."""
        every = self.policy.orders_every_days
        if self.policy.adaptive and max(one.visible.sold_28d for one in sizes) >= SELLS_FAST:
            every = min(every, _A_WEEK)
        rule = self.policy.order_days
        last = self._looked.get(shoe)
        if rule is not None and rule.on_fixed_days:
            # Every week is on the same weekday as every few weeks.
            from_day = self.first_day if last is None else last + timedelta(days=1)
            phase = phase_of(rule, self.seed, self.store_id, brand)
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

    def checks_now(self, waiting: int) -> int:
        """How many of these bills are laid beside what came tonight."""
        can = min(waiting, int(self._to_check / self.rule.checks + 1e-9))
        self._used += can * self.rule.checks
        self._left["checks_left"] = waiting - can
        return can

    def not_tonight(self, bills: Iterable[tuple[str, date]], today: date) -> frozenset[str]:
        """Which of these bills nobody gets to tonight. Each has the day it was due.

        Whoever has called about their money comes first, and is paid with any minute there is.
        """
        after = timedelta(days=self.rule.reminded_after)
        in_order = sorted(bills, key=lambda bill: (bill[1] + after > today, bill[1], bill[0]))
        reminded = sum(due + after <= today for _, due in in_order)
        free = max(0.0, self._minutes - self._used)
        minutes = max(self._to_pay, min(free, reminded * self.rule.pays))
        can = min(len(in_order), int(minutes / self.rule.pays + 1e-9))
        self._used += can * self.rule.pays
        self._left["bills_left"] = len(in_order) - can
        return frozenset(reference for reference, _ in in_order[can:])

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
