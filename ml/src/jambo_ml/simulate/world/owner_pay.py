"""What an owner takes out of the shop to live on, and how much money there is on the first day.

Off by default. Without it no owner is ever paid, every cent a shop earns stays in its bank for
stock, and most shops have more money there than they know what to do with.

Most owners pay themselves a steady sum a month to live on, which hardly depends on how large the
shop is. It comes last: only from what is not owed and not needed for the next month's bills, so in
a shop that loses money it falls to nothing by itself. And most take nothing at all once their books
have shown a loss for some months. What is over they take home once or twice a year. Some put what
is over into more stock for a season. And some take money whenever they need it, look at the balance
and forget the bills that are still to come.
No pay is a bill: with nothing in the bank there is none, and nobody closes a shop over it.

Every number is OUR ASSUMPTION. None was measured in a store or taken from a dataset. A founder who
knows shoe shops was asked how much they keep, and the ranges are wide around that answer.
docs/world/OWNER-PAY.md says why each is what it is.
"""

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, replace
from datetime import date
from math import exp, isfinite, log
from random import Random
from types import MappingProxyType
from typing import Final, Literal

from .buying import Line
from .catalog import Variant

Kind = Literal["steady", "into stock", "as it comes"]
KINDS: Final[Mapping[Kind, float]] = MappingProxyType(  # of owners
    {"steady": 0.6, "into stock": 0.2, "as it comes": 0.2}
)
NO_PAY: Final = 0.1  # of owners live on something else
# A month, in the shop's own dollars. Half as much is as likely as twice as much. Never more than
# the owner's own plan leaves of the margin once rent, wages and the loan are paid.
PAY_DOLLARS: Final = (1_000, 15_000)
LAST_PAY_DAY: Final = 28  # a day that every month has
# Who takes it as it comes does so on one day in so many, and each time another part of the pay.
AS_IT_COMES_DAYS: Final = 30
AS_IT_COMES: Final = (0.3, 2.5)
# What is over goes home after the holidays, once taxes are paid, or on both. First and last day.
HOME_DAYS: Final = (((1, 10), (2, 28)), ((4, 16), (5, 31)))
HOME_WHEN: Final[Mapping[tuple[int, ...], float]] = MappingProxyType(
    {(0,): 0.5, (1,): 0.25, (0, 1): 0.25}
)
# What an owner likes to have in the bank, in weeks of all that the shop pays: goods, rent, wages
# and the rest. Half as many is as likely as twice as many.
CUSHION_WEEKS: Final = (1.0, 16.0)
STOPS_IN_A_LOSS: Final = 0.75  # of owners, but for those who take it as it comes
MORE_STOCK: Final = (1.1, 1.6)  # of a usual buy for a season, from what is over
LOOKS_BACK_DAYS: Final = 91  # over which the owner sees what the shop pays, and what it leaves
JUDGES_AFTER_DAYS: Final = 56  # of a shop. Before that a loss may be a slow start of the year
# After the holidays the bank is fuller than on a usual day, and the next bills are still to come.
FULLER: Final = 1.7
FULLER_FROM: Final = (12, 26)
FULLER_UNTIL: Final = (2, 15)
# Who has less on the shelf than this on the first day has the money for it.
SHELF_WEEKS: Final = 20.0
# An owner thinks so many days ahead when they ask what the goods of the coming season will cost.
SEASON_AHEAD_DAYS: Final = 182


@dataclass(frozen=True, slots=True)
class OwnerPay:
    """What one owner takes for themselves. The owner knows all of it."""

    kind: Kind
    pay_cents: int  # a month. 0: none
    pay_day: int  # of the month
    home_on: tuple[tuple[int, int], ...]  # month and day. None: what is over stays in the shop
    cushion_weeks: float
    more_stock: float  # times a usual buy for a season. 1: what is over buys nothing more
    stops_in_a_loss: bool = False  # takes nothing while the last months lost money

    def __post_init__(self) -> None:
        if (
            self.kind not in KINDS
            or type(self.pay_cents) is not int
            or self.pay_cents < 0
            or type(self.pay_day) is not int
            or not 1 <= self.pay_day <= LAST_PAY_DAY
            or any(not 1 <= month <= 12 or not 1 <= day <= 31 for month, day in self.home_on)
            or any(type(n) not in (int, float) for n in (self.cushion_weeks, self.more_stock))
            or not 0 <= self.cushion_weeks <= 104
            or not 1 <= self.more_stock <= 5
            or type(self.stops_in_a_loss) is not bool
        ):
            raise ValueError(f"impossible pay: {self!r}")


def lives_on_cents(seed: int, store_id: str) -> float:
    """What this owner takes a month if the shop leaves enough. 0: they live on something else."""
    draw = f"owner-pay-v1/{seed}/{store_id}"
    if Random(f"{draw}/no-pay").random() < NO_PAY:
        return 0.0
    least, most = PAY_DOLLARS
    return exp(Random(f"{draw}/pay").uniform(log(least), log(most))) * 100


def owner_pay(seed: int, store_id: str, left_by_plan_cents: float) -> OwnerPay:
    """One owner's draw, the same for the whole run. Each part has a stream of its own.

    left_by_plan_cents is what a month leaves by the owner's plan: the margin they expect
    (fixed_costs.expected_margin), less rent, wages and the loan. Below 0 there is no pay.
    """
    if not isinstance(store_id, str) or not store_id.strip():
        raise ValueError("missing store identity")
    if not isfinite(left_by_plan_cents):
        raise ValueError("a sum in cents is needed")

    def draw(name: str) -> Random:
        return Random(f"owner-pay-v1/{seed}/{store_id}/{name}")

    kind = draw("kind").choices(tuple(KINDS), tuple(KINDS.values()))[0]
    lives_on = lives_on_cents(seed, store_id)
    when = draw("home-when").choices(tuple(HOME_WHEN), tuple(HOME_WHEN.values()))[0]
    low, high = CUSHION_WEEKS
    more = draw("more-stock").uniform(*MORE_STOCK)
    return OwnerPay(
        kind=kind,
        # In whole tens, as rents are.
        pay_cents=int(min(lives_on, max(0.0, left_by_plan_cents)) / 1000) * 1000,
        pay_day=draw("pay-day").randint(1, LAST_PAY_DAY),
        home_on=()
        if kind == "into stock"
        else tuple(_a_day(draw(f"home-day-{n}"), *HOME_DAYS[n]) for n in when),
        cushion_weeks=exp(draw("cushion").uniform(log(low), log(high))),
        more_stock=more if kind == "into stock" else 1.0,
        stops_in_a_loss=kind != "as it comes" and draw("stops").random() < STOPS_IN_A_LOSS,
    )


def _a_day(luck: Random, first: tuple[int, int], last: tuple[int, int]) -> tuple[int, int]:
    start, end = date(2001, *first).toordinal(), date(2001, *last).toordinal()
    day = date.fromordinal(luck.randint(start, end))
    return day.month, day.day


def shelves_short_cents(*, goods_cents: float, stock_cents: int) -> int:
    """The money that full shelves would still take. Below that an owner does not call it over.

    goods_cents is what the goods cost that the owner expects to sell in a week, and stock_cents
    what the stock cost that is there and on order.
    """
    if not 0 <= goods_cents < float("inf") or type(stock_cents) is not int:
        raise ValueError("a week costs something from 0")
    return round(max(0.0, SHELF_WEEKS * goods_cents - stock_cents))


def goods_to_come(
    rows: Iterable[Variant],
    today: date,
    *,
    starts: Mapping[tuple[str, str], date],
    units: float,
    have: Mapping[str, int],
) -> list[tuple[int, int]]:
    """What the owner reckons to buy for the seasons to come: in how many days, and at what cost.

    It is a style that comes later, on its first day, and an item that is there but has its next
    season still before it, on the first day of that. starts has the season of each style and color
    that is on or comes next. units is how deep the owner buys a size, and have what is there or on
    order of each. An order that is placed already stands in the books, so it is left out here.
    """
    if not 0 <= units < float("inf"):
        raise ValueError("a size is bought some units deep, from 0")
    coming = []
    for row in rows:
        day = row.launch if row.launch > today else starts.get((row.style_id, row.color), today)
        short = round(units * row.cost_cents) - have.get(row.variant_id, 0) * row.cost_cents
        if day > today and short > 0:
            coming.append(((day - today).days, short))
    return coming


def season_cents(coming: Iterable[tuple[int, int]], *, goods_cents: float) -> int:
    """What the owner has to have saved for the goods that are still to come.

    Many shops buy a season in one go, and some a whole year. What sells until then brings back what
    it cost, and the rest of the bill has to be there already. coming has what the owner reckons to
    buy: in how many days it is there, and what it costs. It is what the shop bought at the same
    time a year ago, or about that. goods_cents is what the goods cost that the owner expects to
    sell in a week. Nobody looks further ahead than half a year.
    """
    if not 0 <= goods_cents < float("inf"):
        raise ValueError("a week costs something from 0")
    bills = sorted(coming)
    if any(type(n) is not int or n < 0 for bill in bills for n in bill):
        raise ValueError("a bill is for a day from today, in cents from 0")
    due = most = 0.0
    for days, cents in bills:
        if days > SEASON_AHEAD_DAYS:
            break
        due += cents
        most = max(most, due - goods_cents * days / 7)
    return round(most)


def opening_cents(
    rule: OwnerPay,
    first_day: date,
    *,
    goods_cents: float,
    bills_cents: float,
    stock_cents: int,
    is_new: bool = False,
    coming_cents: int = 0,
) -> int:
    """What is in the bank on the first day: the cushion, and what the goods to come will take.

    goods_cents is what the goods cost that the owner expects to sell in a week, and bills_cents
    what else falls due in one (rescues.weekly_cents). stock_cents is what the stock cost that is
    there on the first day, and coming_cents is season_cents. The first buys of a season fill the
    shelves too, so of the two only the larger counts, and what lies there after the holidays is
    already part of what was saved for them. An owner who takes money as it comes has taken it.
    A new opening (new_openings.py) has spent it on the opening stock, and had no holidays.
    """
    if not 0 <= goods_cents < float("inf") or not 0 <= bills_cents < float("inf"):
        raise ValueError("a week costs something from 0")
    if type(coming_cents) is not int or coming_cents < 0:
        raise ValueError("what is to come costs something from 0")
    on = first_day.month, first_day.day
    after_the_holidays = on >= FULLER_FROM or on <= FULLER_UNTIL
    times = FULLER if after_the_holidays and not is_new else 1.0
    a_week = rule.cushion_weeks * (goods_cents + bills_cents)
    if is_new or rule.kind == "as it comes":
        return round(a_week * times)
    short = shelves_short_cents(goods_cents=goods_cents, stock_cents=stock_cents)
    return round(a_week * times) + max(short, coming_cents - round(a_week * (times - 1)))


def weekly_spending(paid_out_cents: int, days: int, *, planned_cents: float) -> float:
    """What the shop pays in a week, as its owner sees it: goods, rent, wages and all else.

    paid_out_cents is what was paid in the last LOOKS_BACK_DAYS days without what the owner took,
    and days how many of them the shop has had. For the rest the owner goes by their plan.
    """
    if paid_out_cents < 0 or not 0 <= days <= LOOKS_BACK_DAYS:
        raise ValueError("impossible spending")
    planned = planned_cents / 7 * (LOOKS_BACK_DAYS - days)
    return (paid_out_cents + planned) * 7 / LOOKS_BACK_DAYS


def takes_nothing(rule: OwnerPay, days: int, left_cents: int) -> bool:
    """Whether the owner takes neither a pay nor what is over, since the shop loses money.

    days is how many of the last LOOKS_BACK_DAYS the shop has had, and left_cents what those days
    left by its own books: the margin of what was sold, less rent, wages and the other bills. What
    the owner took and what was spent on stock is in neither.
    """
    if not 0 <= days <= LOOKS_BACK_DAYS or type(left_cents) is not int:
        raise ValueError("impossible books")
    return rule.stops_in_a_loss and days >= JUDGES_AFTER_DAYS and left_cents < 0


def pay_tonight(
    rule: OwnerPay,
    seed: int,
    store_id: str,
    day: date,
    *,
    cash_cents: int,
    late_cents: int,
    owed_cents: int,
    a_month_cents: float,
    share: float = 1.0,
) -> int:
    """What the owner pays themselves tonight. On most days nothing.

    cash_cents is what is there once tonight's bills are paid. late_cents is every bill whose day
    has come and that is not paid, and owed_cents every bill there is, those included.
    a_month_cents is a usual month of rent, wages and the loan. share is below 1 for an owner who
    has cut their own pay (rescues.py).
    """
    if not 0 <= share <= 1 or not 0 <= late_cents <= owed_cents or not a_month_cents >= 0:
        raise ValueError("impossible pay or bills")
    if rule.kind == "as it comes":
        luck = Random(f"owner-pay-as-it-comes-v1/{seed}/{store_id}/{day}")
        if luck.random() * AS_IT_COMES_DAYS >= 1:
            return 0
        wanted, free = rule.pay_cents * luck.uniform(*AS_IT_COMES), cash_cents - late_cents
    elif day.day == rule.pay_day:
        wanted, free = rule.pay_cents, cash_cents - owed_cents - round(a_month_cents)
    else:
        return 0
    return max(0, min(int(wanted * share), free))


def over_cents(
    rule: OwnerPay,
    *,
    cash_cents: int,
    late_cents: int,
    owed_cents: int,
    on_order_cents: int,
    a_week_cents: float,
    shelves_cents: int = 0,
) -> int:
    """What is in the bank beyond this owner's cushion. Never below 0.

    Most owners take off all that is owed and on order, and what their shelves are short of. Who
    takes money as it comes only takes off what is late. a_week_cents is weekly_spending, and
    shelves_cents is shelves_short_cents.
    """
    if not 0 <= late_cents <= owed_cents or min(on_order_cents, a_week_cents, shelves_cents) < 0:
        raise ValueError("impossible bills")
    promised = owed_cents + on_order_cents + shelves_cents
    if rule.kind == "as it comes":
        promised = late_cents
    return max(0, cash_cents - promised - round(rule.cushion_weeks * a_week_cents))


def goes_home(rule: OwnerPay, day: date) -> bool:
    """Whether the owner takes home tonight what is over (over_cents)."""
    return (day.month, day.day) in rule.home_on


def more_for_a_season(rule: OwnerPay, line: Line, over: int) -> Line:
    """The same line for an owner who puts what is over into stock: a deeper buy for a season."""
    if over <= 0 or rule.more_stock == 1 or line.season is None:
        return line
    season = replace(line.season, depth=line.season.depth * rule.more_stock)
    return replace(line, season=season)
