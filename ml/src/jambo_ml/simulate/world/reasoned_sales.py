"""Owners who mark down for a reason: the season is ending and too much is left.

Without it a sale falls on the whole shop, or on any one style, by chance, every few weeks, and a
classic that did not sell for a month is reduced like a boot in March. Half of all units went out
on offer, and never marking down was the best plan in 9 shops of 10. Here most owners clear what is
left of a season before it ends, hold a storewide sale at most twice a year, and leave classics
alone until they are truly dead. Some go on as before: they are always on sale.

It uses only what the owner knows: when they think a season ends, what the record says is there,
and what sold lately. It does not say that a markdown pays. That depends on what is left, on the
shoppers, and on what an old pair is worth later.

Trade advice names the end of the season and slow sellers as the reasons (EC-020 and suppliers.md,
section 6, in docs/rebuild/evidence). How many owners do so, and when, is OUR ASSUMPTION.

With sale_ladder the steps are those a founder heard from shops in the US and Canada on 1 January
2027: 20 to 30 percent first, 40 to 50 after 4 to 6 weeks more, 60 to 75 at the end. Many owners
hold on 3 to 6 weeks too long. And a seasonal shoe of which 1 to 3 odd pairs are left is cut in the
middle of its season. They are directions and no measurements, so each owner draws around them, and
how many hold on, and how many clear odd pairs, is OUR ASSUMPTION. docs/world/SALE-LADDER.md.
"""

from collections.abc import Iterable
from dataclasses import dataclass, replace
from datetime import date, timedelta
from random import Random
from typing import Final

ALWAYS_ON_SALE: Final = 0.2  # of owners go on as without this
WEEKS_BEFORE: Final = (1, 8)  # before the season's last day, the first cut
FIRST_BPS: Final = (15, 35)  # percent
STEP: Final = (10, 25)  # percent more, each time
STEP_DAYS: Final = (14, 35)
DEEPEST_BPS: Final = (40, 70)  # percent
TOO_MUCH: Final = (1.0, 2.0)  # times what would still sell at the pace of the last four weeks
CLASSIC_DEAD_DAYS: Final = (120, 365)
# With sale_ladder, in percent off the tag: least, most, likeliest.
RUNGS: Final = ((15, 35, 25), (35, 55, 45), (55, 80, 65))
RUNG_DAYS: Final = (21, 56, 35)
HOLDS_ON: Final = 0.5  # of owners
HOLDS_ON_WEEKS: Final = (3, 6)
CLEARS_ODD_PAIRS: Final = 0.7  # of owners
ODD_PAIRS: Final = (1, 3)  # that are left, at most
ODD_SHARE: Final = (0.2, 0.35)  # of the most there ever were, at most
STOREWIDE: Final = (0, 1, 1, 2)  # a year
STOREWIDE_PERCENT: Final = (10, 25)
STOREWIDE_DAYS: Final = (3, 10)
# One is at the Friday after Thanksgiving, whatever its date that year. Half of the owners begin on
# that day, and the rest up to a week before it or a day after. The other is in the summer, up to
# three weeks before or after 15 July. Each owner begins the same way every year.
ON_THE_FRIDAY: Final = 0.5
AROUND_THE_FRIDAY: Final = (-7, 1)
AROUND_MID_JULY: Final = (-21, 21)


@dataclass(frozen=True, slots=True)
class Shoe:
    """One item, all its sizes together, as the owner sees it tonight."""

    names: tuple[str, ...]
    units: int
    sold_28d: int
    quiet_days: int  # since any size of it last sold
    ends: date | None  # the last day of its season. None: a classic
    off_season: bool
    now_bps: int
    days: int = 28  # that sold_28d is of: an owner looks back two to eight weeks, not always four
    most: int = 0  # the most units of it that the record ever said. 0: nobody kept that


@dataclass(frozen=True, slots=True)
class ReasonedSales:
    """One owner's way. A few of them wait too long, and a few give it away too soon."""

    weeks_before: int
    first_bps: int
    step_bps: int
    step_days: int
    deepest_bps: int
    too_much: float
    classic_dead_days: int
    storewide: int
    storewide_bps: int
    storewide_days: int
    # In days, against the Friday after Thanksgiving and against 15 July.
    storewide_shifts: tuple[int, int] = (0, 0)
    # With sale_ladder: what comes after the first cut, and when a few odd pairs are cut too.
    rungs_bps: tuple[int, ...] = ()
    odd_pairs: int = 0
    odd_share: float = 0.0

    def cut(self, shoe: Shoe, today: date) -> int:
        """What is taken off this shoe from tomorrow on, at least what is off it already."""
        if shoe.units <= 0:
            return 0
        if shoe.days < 1:
            raise ValueError(f"a pace needs at least a day of sales: {shoe!r}")
        if shoe.ends is None:
            dead = shoe.quiet_days >= self.classic_dead_days
            return max(shoe.now_bps, self.first_bps if dead else 0)
        if shoe.now_bps == 0:
            left = (shoe.ends - today).days
            late = shoe.off_season or left <= 7 * self.weeks_before
            would_sell = 0.0 if shoe.off_season else shoe.sold_28d / shoe.days * max(left, 0)
            odd = shoe.units <= min(self.odd_pairs, self.odd_share * shoe.most)
            too_many = late and shoe.units > self.too_much * would_sell
            return self.first_bps if too_many or odd else 0
        return shoe.now_bps

    def deeper(self, bps: int) -> int:
        if self.rungs_bps:
            return min((rung for rung in self.rungs_bps if rung > bps), default=bps)
        return max(bps, min(self.deepest_bps, bps + self.step_bps))

    def storewide_today(self, today: date) -> tuple[date, int] | None:
        """The end and the discount of a sale of everything that begins today."""
        usual = friday_after_thanksgiving(today.year), date(today.year, 7, 15)
        for day, shift in list(zip(usual, self.storewide_shifts, strict=True))[: self.storewide]:
            if today == day + timedelta(days=shift):
                return today + timedelta(days=self.storewide_days), self.storewide_bps
        return None


def friday_after_thanksgiving(year: int) -> date:
    """The day after the fourth Thursday of November."""
    first = date(year, 11, 1)
    return first + timedelta(days=(3 - first.weekday()) % 7 + 22)


def reasoned_sales(seed: int, store_id: str, *, ladder: bool = False) -> ReasonedSales | None:
    """One owner's draw. None: this one is always on sale, as before."""
    if not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return Random(f"reasoned-sales-v1/{seed}/{store_id}/{name}")

    if draw("always").random() < ALWAYS_ON_SALE:
        return None
    around, friday = draw("storewide-winter"), 0
    if around.random() >= ON_THE_FRIDAY:
        friday = around.randint(*AROUND_THE_FRIDAY)
    first = draw("first").randint(*FIRST_BPS)
    rule = ReasonedSales(
        weeks_before=draw("weeks").randint(*WEEKS_BEFORE),
        first_bps=first * 100,
        step_bps=draw("step").randint(*STEP) * 100,
        step_days=draw("step-days").randint(*STEP_DAYS),
        deepest_bps=draw("deepest").randint(*DEEPEST_BPS) * 100,
        too_much=draw("too-much").uniform(*TOO_MUCH),
        classic_dead_days=draw("dead").randint(*CLASSIC_DEAD_DAYS),
        storewide=draw("storewide").choice(STOREWIDE),
        storewide_bps=draw("storewide-off").randint(*STOREWIDE_PERCENT) * 100,
        storewide_days=draw("storewide-days").randint(*STOREWIDE_DAYS),
        storewide_shifts=(friday, draw("storewide-summer").randint(*AROUND_MID_JULY)),
    )
    if not ladder:
        return rule
    rungs = [
        100 * round(draw(f"rung-{number}").triangular(*rung)) for number, rung in enumerate(RUNGS)
    ]
    holds_on, odd = draw("holds-on"), draw("odd-pairs")
    late = holds_on.randint(*HOLDS_ON_WEEKS) if holds_on.random() < HOLDS_ON else 0
    clears = odd.random() < CLEARS_ODD_PAIRS
    return replace(
        rule,
        weeks_before=max(0, rule.weeks_before - late),
        first_bps=rungs[0],
        rungs_bps=tuple(rungs),
        step_days=round(draw("rung-days").triangular(*RUNG_DAYS)),
        odd_pairs=odd.randint(*ODD_PAIRS) if clears else 0,
        odd_share=odd.uniform(*ODD_SHARE) if clears else 0.0,
    )


def tonight(
    rule: ReasonedSales, shoes: Iterable[Shoe], since: dict[str, date], today: date
) -> dict[str, int]:
    """The markdowns from tomorrow on, by variant. since is kept: when each was last cut."""
    found: dict[str, int] = {}
    for shoe in shoes:
        cut, key = rule.cut(shoe, today), shoe.names[0].rpartition("/")[0]
        if not cut:
            since.pop(key, None)
            continue
        if not shoe.now_bps:
            since[key] = today
        elif (today - since.setdefault(key, today)).days >= rule.step_days:
            cut, since[key] = rule.deeper(cut), today
        found |= dict.fromkeys(shoe.names, cut)
    return found
