"""Owners who try to save a shop that is running out of money.

Off by default. Without it an owner whose shop loses money goes on as before until the landlord or
the staff have waited too long.

An owner sees two things, and both are the store's own: how many weeks of its usual bills the cash
in the bank still covers, and what the books say since the last look. Never the cause. Some act on
one bad month, most when the cash is short, and some when a bill is late already. Each tries a few
things and nobody tries all. What the shop can decide is left to the shop: a sale on everything
fails because it sells at a loss, and not by a throw of dice. Only what others answer is drawn.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset.
docs/world/RESCUES.md says why each is what it is.
"""

from collections.abc import Collection, Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import date, timedelta
from math import ceil, inf, isfinite
from random import Random
from types import MappingProxyType
from typing import Final, Literal, get_args

from .buying import Line
from .fixed_costs import FixedCosts
from .markdown_steps import Tagged, as_one_shoe
from .owner_types import OwnerType, stream
from .promotions import Campaign
from .range_drops import KEEPS, NEW_DAYS, RangeItem

Temper = Literal["paranoid", "early", "when they must", "late"]
Quick = Literal["own pay", "loan", "sale"]
Hard = Literal["freeze", "clear", "narrow", "light season", "ask for time", "win back"]
Effort = Literal[Quick, Hard, "close"]
QUICK: Final[tuple[Quick, ...]] = get_args(Quick)
HARD: Final[tuple[Hard, ...]] = get_args(Hard)
# What goes on until the owner stops it. The others are done in one evening or end by themselves.
LASTING: Final = frozenset({"own pay", "freeze", "clear", "light season", "win back"})


@dataclass(frozen=True, slots=True)
class _Way:
    """The ranges that owners of one temper draw from."""

    share: float  # of owners, on average over many runs
    look_every_days: tuple[int, int]
    # They act when the cash covers fewer weeks of bills than this.
    short_weeks: tuple[float, float]
    # Or when the books were bad at every look for so many months. None: they do not go by them.
    bad_months: tuple[float, float] | None
    at_once: tuple[int, int]  # efforts on the first evening
    waits_days: tuple[int, int]  # before the next effort


WAYS: Final[Mapping[Temper, _Way]] = MappingProxyType(
    {
        "paranoid": _Way(0.08, (7, 14), (8.0, 20.0), (0.0, 0.0), (2, 3), (7, 28)),
        "early": _Way(0.20, (7, 28), (4.0, 10.0), (2.0, 3.0), (1, 2), (28, 63)),
        "when they must": _Way(0.57, (28, 35), (1.0, 4.0), (3.0, 6.0), (1, 1), (28, 91)),
        "late": _Way(0.15, (28, 91), (0.0, 0.0), None, (1, 1), (28, 91)),
    }
)
# How far the share of one temper goes in one run, times its usual one, before all add up to 1.
SHARES_DIFFER: Final = (0.5, 1.5)
# Where a careful owner's draw goes when owners come as types (owner_types.py): to an early temper.
LEANS: Final = {"temper": -1}
A_MONTH: Final = 365 / 12
QUICK_EFFORTS: Final = (1, 2)
HARD_EFFORTS: Final = (1, 3)
AGAIN_AFTER_DAYS: Final = 182  # nobody tries the same thing again before that, but for a sale
CALM_LOOKS: Final = 2  # good looks in a row, and the owner stops what can be stopped
# A bank says yes to this many who ask. To a shop with a late bill it says yes less often.
BANK_SAYS_YES: Final = 0.55
BANK_SAYS_YES_LATE: Final = 0.2
LOAN_MONTHS: Final = (1.0, 4.0)  # of rent and wages
LOAN_PAYMENTS: Final = (12, 36)  # months to pay it back
LOAN_INTEREST: Final = (0.05, 0.2)  # a year, on all of it for as long as it runs
SALE_PCT: Final = (15, 35)
SALE_DAYS: Final = (3, 14)
MOST_SALES: Final = 3  # in a year
OWN_PAY: Final = (0.0, 0.7)  # of what the owner paid themselves before
CLEARS_AFTER_DAYS: Final = (14, 60)  # without a sale of any size
CLEARING_PCT: Final = (30, 70)
NARROWS_BY: Final = (0.1, 0.3)  # of the shoes
SEASON_CUT: Final = (0.4, 0.7)  # of what they would have bought for a season
CLOSES_ON_PURPOSE: Final = 0.2  # of owners, once nothing on their list has helped
# And not before they have tried for so long, and only while money is short.
TRIES_FOR_DAYS: Final = 182
CLOSING_PCT: Final = (30, 60)
CLOSING_DAYS: Final = (28, 56)


@dataclass(frozen=True, slots=True)
class Rescues:
    """What one owner does when the money runs out. Hidden, like every habit."""

    temper: Temper
    look_every_days: int
    short_weeks: float
    bad_looks: int | None  # in a row. None: they do not go by the books
    at_once: int
    waits_days: int
    efforts: tuple[Effort, ...]  # in the order in which they come to them. Each once
    own_pay: float
    loan_months: float
    loan_payments: int
    loan_interest: float
    sale_bps: int
    sale_days: int
    clears_after_days: int
    clearing_bps: int
    narrows_by: float
    season_cut: float
    closes_on_purpose: bool
    closing_bps: int
    closing_days: int

    def __post_init__(self) -> None:
        days = (
            self.look_every_days,
            self.at_once,
            self.waits_days,
            self.loan_payments,
            self.sale_days,
            self.clears_after_days,
            self.closing_days,
        )
        shares = (self.own_pay, self.loan_interest, self.narrows_by, self.season_cut)
        numbers = (self.short_weeks, self.loan_months, *shares)
        if (
            self.temper not in WAYS
            or any(type(n) is not int or n < 1 for n in days)
            or (self.bad_looks is not None and (type(self.bad_looks) is not int))
            or (self.bad_looks is not None and self.bad_looks < 1)
            or any(type(n) not in (int, float) or not isfinite(n) or n < 0 for n in numbers)
            or max(shares) > 1
            or any(
                type(bps) is not int or not 0 < bps < 10_000
                for bps in (self.sale_bps, self.clearing_bps, self.closing_bps)
            )
            or len(set(self.efforts)) < len(self.efforts)
            or not set(self.efforts) <= {*QUICK, *HARD}
            or type(self.closes_on_purpose) is not bool
        ):
            raise ValueError(f"impossible rescues: {self!r}")


@dataclass(frozen=True, slots=True)
class Trouble:
    """How bad the owner thinks it is, and what they have begun. The runtime keeps it."""

    bad_looks: int = 0  # in a row
    calm_looks: int = 0  # in a row
    acting: bool = False  # they began something, and it is not over yet
    acting_since: date | None = None
    begun: tuple[tuple[Effort, date], ...] = ()  # in the whole run, in order
    on: frozenset[Effort] = frozenset()  # of the lasting ones
    stopped: date | None = None  # the last evening on which they stopped all that was on
    closes: date | None = None  # the evening on which the shop closes on purpose

    def since(self, effort: Effort) -> tuple[date | None, date | None]:
        """The first day of the last time this was tried, and the first day after it.

        What an owner decides in the evening holds from the next morning on. None and None: never
        tried. The second is None while a lasting effort goes on, and for one that ends by itself.
        """
        began = max((day for name, day in self.begun if name == effort), default=None)
        if began is None:
            return None, None
        ends = effort in LASTING and self.stopped is not None and self.stopped > began
        morning = timedelta(days=1)
        return began + morning, self.stopped + morning if ends else None


def shares(seed: int) -> dict[Temper, float]:
    """How many of the owners of this run have each temper. No two runs have the same."""
    draw = Random(f"rescues-shares-v1/{seed}")
    drawn = {name: way.share * draw.uniform(*SHARES_DIFFER) for name, way in WAYS.items()}
    return {name: share / sum(drawn.values()) for name, share in drawn.items()}


def rescues(seed: int, store_id: str, owner: OwnerType | None = None) -> Rescues:
    """One owner's draw, the same for the whole run. Each part has a stream of its own.

    With an owner's type a careful one is more often early, and a careless one more often late.
    """
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")

    def draw(name: str) -> Random:
        return stream(f"rescues-v1/{seed}/{store_id}/{name}", owner, LEANS.get(name, 0))

    left = draw("temper").random()
    temper: Temper = "late"
    for name, share in shares(seed).items():
        if left < share:
            temper = name
            break
        left -= share
    way = WAYS[temper]
    look_every = draw("look-every").randint(*way.look_every_days)
    bad_looks = None
    if way.bad_months is not None:
        months = draw("bad-months").uniform(*way.bad_months)
        bad_looks = max(1, ceil(months * A_MONTH / look_every))
    kinds = draw("efforts")
    quick = kinds.sample(QUICK, kinds.randint(*QUICK_EFFORTS))
    hard = kinds.sample(HARD, kinds.randint(*HARD_EFFORTS))
    return Rescues(
        temper=temper,
        look_every_days=look_every,
        short_weeks=draw("short-weeks").uniform(*way.short_weeks),
        bad_looks=bad_looks,
        at_once=draw("at-once").randint(*way.at_once),
        waits_days=draw("waits").randint(*way.waits_days),
        efforts=(*quick, *hard),
        own_pay=draw("own-pay").uniform(*OWN_PAY),
        loan_months=draw("loan-months").uniform(*LOAN_MONTHS),
        loan_payments=draw("loan-payments").randint(*LOAN_PAYMENTS),
        loan_interest=draw("loan-interest").uniform(*LOAN_INTEREST),
        sale_bps=100 * draw("sale").randint(*SALE_PCT),
        sale_days=draw("sale-days").randint(*SALE_DAYS),
        clears_after_days=draw("clears-after").randint(*CLEARS_AFTER_DAYS),
        clearing_bps=100 * draw("clearing").randint(*CLEARING_PCT),
        narrows_by=draw("narrows").uniform(*NARROWS_BY),
        season_cut=draw("season-cut").uniform(*SEASON_CUT),
        closes_on_purpose=draw("closes").random() < CLOSES_ON_PURPOSE,
        closing_bps=100 * draw("closing").randint(*CLOSING_PCT),
        closing_days=draw("closing-days").randint(*CLOSING_DAYS),
    )


# --- What the owner sees ---


def looks_at_the_bank(rule: Rescues, first_day: date, day: date) -> bool:
    """Whether the owner looks tonight. Never before one whole stretch of days."""
    days = (day - first_day).days
    return days > 0 and days % rule.look_every_days == 0


def weekly_cents(costs: FixedCosts, monthly_loans_cents: int = 0) -> float:
    """Rent, wages and what goes to the bank in a usual week."""
    a_month = costs.rent_cents + monthly_loans_cents
    return a_month / A_MONTH * 7 + costs.wages_cents * 7 / costs.pay_every


def weeks_left(*, cash_cents: int, late_cents: int, a_week_cents: float) -> float:
    """How many weeks of its usual bills the store can pay, once what is late is paid.

    late_cents is every bill that should have been paid by now, also those of suppliers.
    a_week_cents is weekly_cents. Below 0: not even what is late.
    """
    if late_cents < 0 or not 0 <= a_week_cents < inf:
        raise ValueError("impossible bills")
    left = cash_cents - late_cents
    if a_week_cents == 0:
        return inf if left >= 0 else -inf
    return left / a_week_cents


def look(
    rule: Rescues,
    was: Trouble,
    day: date,
    *,
    weeks: float,
    left_cents: int,
    cannot: Collection[Effort] = (),
) -> tuple[Trouble, tuple[Effort, ...]]:
    """What the owner makes of tonight's look, and the efforts that begin tonight.

    weeks is weeks_left. left_cents is what was earned since the last look, less what was owed.
    cannot is what would do nothing tonight: a smaller range when no shoe is old enough to go. The
    owner passes over it and may still come back to it.
    """
    if was.closes is not None:
        return was, ()
    bad = was.bad_looks + 1 if left_cents < 0 else 0
    if weeks >= rule.short_weeks and (rule.bad_looks is None or bad < rule.bad_looks):
        calm = was.calm_looks + 1 if left_cents >= 0 else 0
        if calm < CALM_LOOKS:
            return replace(was, bad_looks=bad, calm_looks=calm), ()
        # It is over. What was tried is not forgotten.
        stopped = day if was.on else was.stopped
        return Trouble(calm_looks=calm, begun=was.begun, stopped=stopped), ()
    begins = _next(rule, was, day, cannot, short=weeks < rule.short_weeks)
    return Trouble(
        bad_looks=bad,
        acting=was.acting or bool(begins),
        acting_since=was.acting_since or (day if begins else None),
        begun=(*was.begun, *((effort, day) for effort in begins)),
        on=was.on | (LASTING & set(begins)),
        stopped=was.stopped,
        closes=day + timedelta(days=rule.closing_days) if "close" in begins else None,
    ), begins


def _next(
    rule: Rescues, was: Trouble, day: date, cannot: Collection[Effort], *, short: bool
) -> tuple[Effort, ...]:
    """What comes next on this owner's list, if they have waited long enough for the last."""
    if was.begun and (day - was.begun[-1][1]).days < rule.waits_days:
        return ()
    last = dict(was.begun)
    sales = sum(effort == "sale" and (day - on).days < 365 for effort, on in was.begun)

    def can_begin(effort: Effort) -> bool:
        if effort in cannot or effort in was.on or (effort == "sale" and sales >= MOST_SALES):
            return False
        # Nobody asks a bank twice.
        again = effort != "loan" and (day - last.get(effort, day)).days >= AGAIN_AFTER_DAYS
        return effort not in last or again

    # What they never tried comes before what did not help the last time.
    todo = sorted(filter(can_begin, rule.efforts), key=last.__contains__)
    tried = was.acting_since is not None and (day - was.acting_since).days >= TRIES_FOR_DAYS
    if rule.closes_on_purpose and short and tried and all(effort in last for effort in todo):
        # They have been through the whole list, and do not begin it again.
        return ("close",)
    if todo:
        return tuple(todo[: 1 if was.acting else rule.at_once])
    if 0 < sales < MOST_SALES and "sale" not in cannot:
        return ("sale",)
    return ()


# --- What each effort does ---


def bank_says_yes(seed: int, store_id: str, day: date, *, late: bool) -> bool:
    """Whether the bank lends to a store that asks on this day. late: some bill is late."""
    chance = BANK_SAYS_YES_LATE if late else BANK_SAYS_YES
    return Random(f"rescues-bank-v1/{seed}/{store_id}/{day}").random() < chance


def loan(rule: Rescues, monthly_cents: float) -> tuple[int, int]:
    """What the bank lends, and what is due each month for loan_payments months.

    monthly_cents is the rent and the wages of a usual month. The interest is on all of it for the
    whole time, which is what a shop in trouble gets.
    """
    lent = round(monthly_cents * rule.loan_months)
    owed = lent * (1 + rule.loan_interest * rule.loan_payments / 12)
    return lent, ceil(owed / rule.loan_payments)


def sale_on_everything(rule: Rescues, store_id: str, tonight: date) -> Campaign:
    """The sale that begins tomorrow morning."""
    start = tonight + timedelta(days=1)
    return Campaign(store_id, tonight, start, start + timedelta(days=rule.sale_days), rule.sale_bps)


def closing_sale(rule: Rescues, store_id: str, tonight: date) -> Campaign:
    """The last sale, from tomorrow until the evening on which the shop closes on purpose."""
    start = tonight + timedelta(days=1)
    stop = start + timedelta(days=rule.closing_days)
    return Campaign(store_id, tonight, start, stop, rule.closing_bps)


def what_to_buy(rule: Rescues, on: frozenset[Effort], line: Line, *, closing: bool) -> Line:
    """The same line for an owner who has frozen the buying, or who buys less for a season.

    Frozen: nothing new, nothing for a season, and a refill only of what sold in the days that the
    owner looks back on. Who is closing buys nothing at all.
    """
    if closing:
        return replace(line, dropped=True, season=None)
    if "freeze" in on:
        # What is new has not sold yet.
        nothing = line.dropped or not line.visible.sold_28d
        return replace(line, dropped=nothing, season=None)
    if "light season" in on and line.season is not None:
        season = replace(line.season, depth=line.season.depth * rule.season_cut)
        return replace(line, season=season)
    return line


def narrowed(rule: Rescues, items: Sequence[RangeItem]) -> tuple[tuple[str, str], ...]:
    """The items that go tonight to make the range smaller, by style and colour.

    items is everything on sale that is not dropped yet, as for range_drops. What sold least a day
    goes first. What is new stays, and so do the last few.
    """
    old = sorted(
        (item for item in items if item.days_on_sale >= NEW_DAYS),
        key=lambda item: (item.pace, item.style_id, item.color),
    )
    count = max(0, min(round(rule.narrows_by * len(items)), len(items) - KEEPS))
    return tuple(sorted((item.style_id, item.color) for item in old[:count]))


def cleared(rule: Rescues, sizes: Sequence[Tagged]) -> dict[str, int]:
    """What is marked down to sell off old stock, by variant, that is not as cheap already.

    A shoe goes by all its sizes together. sizes is everything on sale, as for markdown_steps.
    """
    return {
        size.seen.variant_id: rule.clearing_bps
        for size in as_one_shoe(sizes)
        if size.seen.recorded > 0
        and size.seen.days_since_sale >= rule.clears_after_days
        and size.bps < rule.clearing_bps
    }
