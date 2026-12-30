"""What an owner takes out of the shop to live on, with owner_pay (ml/docs/world/OWNER-PAY.md).

Without it no owner is ever paid, and every cent that a shop earns stays in its bank for stock. With
it the bank is as full on the first day as this owner likes it, most owners pay themselves something
every month once the bills are paid, and take home what is over once or twice a year. The world says
who takes what and when. These tests hold the runtime to its part: the owner is told what the
store's own records say, what they take leaves the bank, it is no cost of the shop wherever somebody
asks what the shop earns, nothing a store can show says what kind of owner it has, and with the
setting off nothing moves.
"""

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import asdict, dataclass, field, fields, replace
from datetime import date, datetime, timedelta
from functools import lru_cache
from pathlib import Path

import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import WrittenView, days_from, rows_of, small_office

from jambo_ml.simulate import assembly, assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import BookPosting, Evening
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies, table_markdown
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, make_dataset, parse
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.observed import ObservedSale
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_observed, run_fingerprint
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Line, Plan
from jambo_ml.simulate.world.catalog import Variant
from jambo_ml.simulate.world.core_styles import SeasonBuy
from jambo_ml.simulate.world.cuts_hours import Books, CutsHours
from jambo_ml.simulate.world.fixed_costs import FixedCosts, bills
from jambo_ml.simulate.world.other_costs import OtherCosts
from jambo_ml.simulate.world.owner_pay import (
    OwnerPay,
    goes_home,
    opening_cents,
    over_cents,
    owner_pay,
    pay_tonight,
    shelves_short_cents,
    takes_nothing,
    weekly_spending,
)
from jambo_ml.simulate.world.rescues import Rescues, Trouble, look, weekly_cents
from jambo_ml.simulate.world.shopper import preferences

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)

OFF = WorldOptions(fixed_costs=True)
ON = replace(OFF, owner_pay=True)
# Every setting that is wired, but not owner_pay. The audit's list can have it in it one day, so it
# is switched off here and not left to the list.
# The stores below were chosen by their numbers and by when they run short of money, so none of them
# is drawn again or gets other bills. The last two cannot be on without costs_of_sales.
NOT_AGAIN = {
    "smallest_shop": False,
    "largest_shop": False,
    "costs_of_sales": False,
    "new_openings": False,
    "wrong_boxes": False,
    # It asks how much the shop sells in a week by the same sum as the owner's pay.
    "season_orders": False,
}
ALL_BUT = replace(EVERYTHING, **NOT_AGAIN, fair_beliefs=True, rescues=True, owner_pay=False)
ALL = replace(ALL_BUT, owner_pay=True)


def store_at(index: int, options: WorldOptions = ALL, days: int = 1) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, days, options).source["resolved"]


def live(index: int, options: WorldOptions = ALL, days: int = 90) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=16)(live)

# With seed 42, all small shops. In a world with these settings and no other, the owner of store 0
# has a steady pay and takes home what is over in January, the one of store 1 does so at the end of
# May, and the one of store 56 takes money as it comes. Store 1 loses money from January on, and its
# owner looks at the books.
TAKES_IT_EARLY, TAKES_IT_LATE, AS_IT_COMES = 0, 1, 56
# With every setting on, the owners of these two put what is over into stock. The one of store 312
# also cuts their own pay from day 26 until day 78, and the one of store 388 begins nothing.
CUTS_THEIR_PAY, BUYS_DEEPER = 312, 388


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().owner_pay is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD


def test_switched_off_nobody_draws_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked what this owner takes home")

    for name in ("owner_pay", "opening_cents"):
        monkeypatch.setattr(assembly, name, never)
    asked = ("pay_tonight", "weekly_spending", "shelves_short_cents", "over_cents", "goes_home")
    for name in (*asked, "takes_nothing", "more_for_a_season"):
        monkeypatch.setattr(assembly_back_office, name, never)
    for options in (WorldOptions(), OFF, ALL_BUT):
        assert "owner_pay" not in store_at(0, options)
    live(0, ALL_BUT, 60)


def test_it_is_refused_without_rent_and_wages() -> None:
    with pytest.raises(ValueError, match="owner_pay is about .* It needs fixed_costs"):
        WorldOptions(owner_pay=True)
    with pytest.raises(ValueError, match="needs the bills"):
        small_office(MONDAY, owner_pay=STEADY)


def test_without_an_owner_it_changes_nothing() -> None:
    nobody = replace(ALL_BUT, buying=False)
    on = replace(nobody, owner_pay=True)
    assert rows_of(live(0, on, 60), "store-0") == rows_of(live(0, nobody, 60), "store-0")
    assert store_at(0, on) == store_at(0, nobody)


# --- Written down, and the first day ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_manifest_has_the_draw_and_nothing_else_moves_but_the_bank(
    options: WorldOptions, monkeypatch: pytest.MonkeyPatch
) -> None:
    hopes = []
    margin_of = assembly.expected_margin

    def hoping(*about: object, **more: object) -> float:
        hopes.append(margin_of(*about, **more))
        return hopes[-1]

    monkeypatch.setattr(assembly, "expected_margin", hoping)
    kinds = set()
    for index in range(16):
        hopes.clear()
        says = dict(store_at(index, options))
        costs = FixedCosts(**says["fixed_costs"])
        loan = says["other_costs"]["loan_cents"] if options.other_costs else 0
        # What a month leaves by this owner's plan: a month has 365 / 84 weeks.
        (hope,) = set(hopes)
        by_plan = (hope - weekly_cents(costs, loan)) * 365 / 84
        drawn = owner_pay(SEED, f"store-{index}", by_plan)
        written = says.pop("owner_pay")
        kinds.add(drawn.kind)
        assert written.keys() == {field.name for field in fields(OwnerPay)}
        for name, value in asdict(drawn).items():
            assert written[name] in (value, None) or name == "home_on"
        assert written["home_on"] == [list(day) for day in drawn.home_on]
        # What does nothing for this owner is no number that somebody could go by.
        no_day = drawn.kind == "as it comes" or drawn.pay_cents == 0
        assert (written["pay_day"] is None) == no_day
        assert (written["more_stock"] is None) == (drawn.kind != "into stock")
        # Rent, wages, packs, terms and all else are as they are without it.
        without = dict(store_at(index, replace(options, owner_pay=False)))
        del says["opening_cash_cents"], without["opening_cash_cents"]
        assert says["opening_pack_limit"] == without["opening_pack_limit"]
        assert says["supplier_terms"] == without["supplier_terms"]
        assert says == without
    assert kinds == {"steady", "into stock", "as it comes"}
    json.dumps(store_at(0, options))


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_the_first_day_has_what_this_owner_likes_to_have_in_the_bank(
    options: WorldOptions, monkeypatch: pytest.MonkeyPatch
) -> None:
    drawn = []

    def drawing(*about: object) -> OwnerPay:
        drawn.append(owner_pay(*about))
        return drawn[-1]

    monkeypatch.setattr(assembly, "owner_pay", drawing)
    for index in range(8):
        scenario = world_store(SEED, index, MONDAY, 1, options)
        says, store = scenario.source["resolved"], scenario.store
        there = [row for row in scenario.back_office.rows if row.launch <= MONDAY]
        guess = says["catalog_habits"]["traffic_guess"] if options.catalog_habits else 1.0
        a_week = store.weekly_visits * preferences(SEED, store).conversion * guess
        loan = says["other_costs"]["loan_cents"] if options.other_costs else 0
        goods = a_week * sum(row.cost_cents for row in there) / len(there)
        assert scenario.back_office.planned_goods_cents == pytest.approx(goods)
        by_hand = opening_cents(
            drawn[-1],
            MONDAY,
            goods_cents=goods,
            bills_cents=weekly_cents(FixedCosts(**says["fixed_costs"]), loan),
            stock_cents=sum(row.opening_units * row.cost_cents for row in there),
        )
        assert says["opening_cash_cents"] == pytest.approx(by_hand, abs=1)


# --- The evenings, by hand ---

# 1,000 dollars of wages every Monday, less or more by chance. No rent, and no money of their own.
COSTS = FixedCosts(0, 1, 100_000, 7, 6, 0.0, 0.0, 0.0, 90)
A_MONTH = weekly_cents(COSTS) * 365 / 84
# 3,000 dollars on the 20th of each month: days 15, 46, 74 and 105 of the run. What is over goes
# home on the 10th of February, day 36.
STEADY = OwnerPay("steady", 300_000, 20, ((2, 10),), 4.0, 1.0)
ONLY_PAY = replace(STEADY, home_on=())
PLANNED = 150_000.0  # a week of goods and bills by the owner's plan


@dataclass
class TillView(WrittenView):
    """The same, with the lines that the till wrote on each day."""

    lines: Mapping[date, tuple[ObservedSale, ...]] = field(default_factory=dict)

    def sales_entered_since(self, moment: datetime) -> tuple[ObservedSale, ...]:
        return tuple(x for rows in self.lines.values() for x in rows if x.available_at >= moment)


def by_hand(
    days: int,
    *,
    recorded: int = 50,
    sells: Mapping[int, int] | None = None,
    paid_cents: int = 1,
    **changes: object,
) -> dict[int, Evening]:
    """The evenings of a store that has 50 of its one shoe and sells none, so that it only pays.

    sells has the units that somebody bought for paid_cents each, by the number of the day.
    """
    settings = {
        "fixed_costs": COSTS,
        "opening_cash": 10_000_000,
        "owner_pay": STEADY,
        "planned_week_cents": PLANNED,
        **changes,
    }
    office, row = small_office(MONDAY, store=business(SEED, 1), **settings)
    evenings = {}
    for number, day in enumerate(days_from(MONDAY, days)):
        lines = {}
        if sells and number in sells:
            at = day.closes_at - timedelta(hours=1)
            sale = ObservedSale(
                "r", row.variant_id.partition("/")[0], f"sale-{number}", number, at, at,
                day.day, row.variant_id, paid_cents, paid_cents, "USD",
            )  # fmt: skip
            lines[day.day] = tuple(
                replace(sale, event_id=f"{sale.event_id}-{n}") for n in range(sells[number])
            )
        view = TillView({row.variant_id: recorded}, lines=lines)
        office.morning(day, view)
        evenings[number] = office.evening(day, view)
    return evenings


def nothing_to_buy(*_: object, cash_cents: int, **__: object) -> Plan:
    return Plan(cash_cents, cash_cents, (), (), (), (), ())


def taken(evenings: Mapping[int, Evening]) -> list[tuple[int, str, int]]:
    """What the owner took, by the number of the day."""
    return [
        (number, line.reference, line.cents)
        for number, evening in evenings.items()
        for line in evening.postings
        if line.kind == "owner"
    ]


def wages(first: int, last: int) -> int:
    """All wages that fell due on these days of the run, both ends included."""
    days = [MONDAY + n * DAY for n in range(first, last + 1)]
    return sum(b.cents for d in days for b in bills(SEED, business(SEED, 1), COSTS, d))


def test_the_pay_is_a_line_of_its_own_and_leaves_the_bank() -> None:
    evenings = by_hand(80, owner_pay=ONLY_PAY)
    assert taken(evenings) == [
        (15, "owner/pay/2026-01-20", 300_000),
        (46, "owner/pay/2026-02-20", 300_000),
        (74, "owner/pay/2026-03-20", 300_000),
    ]
    assert evenings[15].postings == (BookPosting("owner", "owner/pay/2026-01-20", 300_000),)
    assert evenings[14].cash_cents == 10_000_000 - wages(0, 14)
    assert evenings[15].cash_cents == evenings[14].cash_cents - 300_000
    # It is no bill, so nobody is owed it, and no payment: what the shop pays has it nowhere.
    assert {evening.payable_cents for evening in evenings.values()} == {0}
    paid = [p.cents for e in evenings.values() for p in e.postings if p.kind == "payment"]
    assert sum(paid) == wages(0, 79)


def test_the_pay_comes_last() -> None:
    """Only from what is not owed and not needed for the next month of bills."""
    cash = wages(0, 15) + round(A_MONTH)
    evenings = by_hand(16, owner_pay=ONLY_PAY, opening_cash=cash + 123_456)
    assert taken(evenings) == [(15, "owner/pay/2026-01-20", 123_456)]
    assert taken(by_hand(16, owner_pay=ONLY_PAY, opening_cash=cash)) == []


def test_the_owner_goes_by_the_bank_and_the_bills_after_tonights_payments(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    told = {}

    def asking(*about: object, **sums: float) -> int:
        told[(about[3] - MONDAY).days] = sums
        return pay_tonight(*about, **sums)

    monkeypatch.setattr(assembly_back_office, "pay_tonight", asking)
    # Two paydays are paid and the third, day 14, is not.
    by_hand(16, opening_cash=wages(0, 7) + 5000)
    assert told[7] == {
        "cash_cents": 5000,
        "late_cents": 0,
        "owed_cents": 0,
        "a_month_cents": pytest.approx(A_MONTH),
        "share": 1.0,
    }
    assert told[14]["cash_cents"] == 5000
    assert told[14]["late_cents"] == told[14]["owed_cents"] == wages(14, 14)
    # A loan is a bill of every month for as long as something is left to pay: once, on the 20th.
    by_hand(16, other_costs=OtherCosts(0, 0, 40_000, 20, 1, 0, 1))
    assert told[14]["a_month_cents"] == pytest.approx(weekly_cents(COSTS, 40_000) * 365 / 84)
    assert told[15]["a_month_cents"] == pytest.approx(A_MONTH)


def test_what_is_over_goes_home_and_the_cushion_stays() -> None:
    evenings = by_hand(40)
    pay, home = taken(evenings)
    assert pay == (15, "owner/pay/2026-01-20", 300_000)
    assert home[:2] == (36, "owner/home/2026-02-10")
    # Four weeks of what the shop pays, as the owner sees it: what it paid in the 37 days there
    # were, without the pay, and the plan for the rest of the 91.
    a_week = weekly_spending(wages(0, 36), 37, planned_cents=PLANNED)
    assert evenings[36].cash_cents == round(4 * a_week)
    assert home[2] == 10_000_000 - wages(0, 36) - 300_000 - round(4 * a_week)


def test_the_money_that_the_shelves_need_stays() -> None:
    """Or an owner with a day in January takes home what is there to fill the shelves with."""
    planned = {"planned_goods_cents": 100_000.0}
    before, now = taken(by_hand(40))[-1], taken(by_hand(40, **planned))[-1]
    # Nothing was sold in the 37 days there were, so only the plan for the rest of the 91 counts.
    # On the shelf are 50 at 10 dollars.
    needs = round(20 * 100_000 * (91 - 37) / 91) - 50 * 1000
    assert now == (*before[:2], before[2] - needs)
    # A shelf that is full enough takes nothing more. And a record below zero is an empty one.
    assert taken(by_hand(40, recorded=5000, **planned))[-1] == before
    assert taken(by_hand(40, recorded=-7, **planned))[-1][2] == now[2] - 50 * 1000


def test_who_takes_money_as_it_comes_does_not_think_of_the_shelves() -> None:
    pay = replace(STEADY, kind="as it comes")
    assert taken(by_hand(40, owner_pay=pay)) == taken(
        by_hand(40, owner_pay=pay, planned_goods_cents=100_000.0)
    )


def test_what_the_shelves_need_goes_by_what_the_goods_sold_had_cost(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    told = []

    def short(*, goods_cents: float, stock_cents: int) -> int:
        told.append((goods_cents, stock_cents))
        return shelves_short_cents(goods_cents=goods_cents, stock_cents=stock_cents)

    monkeypatch.setattr(assembly_back_office, "shelves_short_cents", short)
    # An owner who never orders, so that nothing is on its way.
    keeps_all = replace(ONLY_PAY, pay_cents=0)
    monkeypatch.setattr(assembly_back_office, "plan", nothing_to_buy)
    by_hand(110, owner_pay=keeps_all, sells={0: 3, 5: 4, 100: 2}, planned_goods_cents=9100.0)
    for day, units in ((0, 3), (4, 3), (5, 7), (90, 7), (91, 4), (95, 4), (96, 0), (100, 2)):
        sold = weekly_spending(1000 * units, min(day + 1, 91), planned_cents=9100.0)
        assert told[day] == (pytest.approx(sold), 50 * 1000), day


def test_the_owner_looks_back_91_days_and_no_further(monkeypatch: pytest.MonkeyPatch) -> None:
    told = []

    def spending(paid_out: int, days: int, *, planned_cents: float) -> float:
        told.append((paid_out, days, planned_cents))
        return weekly_spending(paid_out, days, planned_cents=planned_cents)

    monkeypatch.setattr(assembly_back_office, "weekly_spending", spending)
    by_hand(120, owner_pay=ONLY_PAY)
    # The other thing they ask each evening is about the goods, and here nobody planned any.
    told = [about for about in told if about[2]]
    assert told == [(wages(max(0, day - 90), day), min(day + 1, 91), PLANNED) for day in range(120)]


def test_what_was_paid_tonight_is_not_over_any_more(monkeypatch: pytest.MonkeyPatch) -> None:
    told = []

    def over(rule: OwnerPay, **sums: float) -> int:
        told.append((sums["cash_cents"], sums["on_order_cents"]))
        return over_cents(rule, **sums)

    monkeypatch.setattr(assembly_back_office, "over_cents", over)
    evenings = by_hand(17, owner_pay=ONLY_PAY)
    assert told[14] == (evenings[14].cash_cents, 0)
    assert told[15] == (evenings[14].cash_cents - 300_000, 0)


# --- An owner who takes nothing while the shop loses money ---

# The same owner, who also looks at the books. The shop has nothing but wages to pay.
LOOKS = replace(STEADY, home_on=(), stops_in_a_loss=True)
# One sale of 20,000 dollars more than the shoe had cost, on day 80. It is more than 13 paydays.
ONE_GOOD_DAY = {"sells": {80: 1}, "paid_cents": 2_001_000}


def pay_days(evenings: Mapping[int, Evening]) -> list[int]:
    return [day for day, name, _ in taken(evenings) if "/pay/" in name]


def test_who_looks_at_the_books_takes_no_pay_while_the_shop_loses_money() -> None:
    # The loss of the first 47 days is one too, but the owner does not judge the shop so early.
    assert pay_days(by_hand(200, owner_pay=ONLY_PAY)) == [15, 46, 74, 105, 135, 166, 196]
    assert pay_days(by_hand(200, owner_pay=LOOKS)) == [15, 46]
    # With the good day in the last 91 the books are right again, and after that they are not.
    evenings = by_hand(200, owner_pay=LOOKS, **ONE_GOOD_DAY)
    assert pay_days(evenings) == [15, 46, 105, 135, 166]
    assert {cents for _, _, cents in taken(evenings)} == {300_000}


def test_a_shop_is_judged_from_its_56th_evening_on() -> None:
    # Day 54 is the 28th of February and the 55th evening, and day 55 is the 56th.
    assert pay_days(by_hand(56, owner_pay=replace(LOOKS, pay_day=28))) == [23, 54]
    assert pay_days(by_hand(56, owner_pay=replace(LOOKS, pay_day=1))) == [27]


def test_a_good_day_counts_for_91_evenings() -> None:
    # From day 80 to day 170, the 24th of June.
    on_time, too_late = (
        by_hand(172, owner_pay=replace(LOOKS, pay_day=day), **ONE_GOOD_DAY) for day in (24, 25)
    )
    assert pay_days(on_time)[-1] == 170
    assert 171 not in pay_days(too_late)


def test_who_looks_at_the_books_takes_nothing_home_in_a_loss_either() -> None:
    # The 25th of March is day 79, and the 25th of May is day 140.
    home = {"pay_cents": 0, "home_on": ((3, 25), (5, 25))}
    looks, goes_on = replace(LOOKS, **home), replace(ONLY_PAY, **home)
    # On the second day nothing is over any more, for all of it went home on the first.
    assert [day for day, _, _ in taken(by_hand(145, owner_pay=goes_on))] == [79]
    assert taken(by_hand(145, owner_pay=looks)) == []
    # What they left in the bank is still over once the books are right, and goes home then.
    (now,) = taken(by_hand(145, owner_pay=looks, **ONE_GOOD_DAY))
    both = taken(by_hand(145, owner_pay=goes_on, **ONE_GOOD_DAY))
    assert now == (140, "owner/home/2026-05-25", sum(cents for _, _, cents in both))


@pytest.mark.parametrize("kind", ["steady", "into stock", "as it comes"])
def test_who_does_not_look_at_the_books_goes_on_as_before(
    kind: str, monkeypatch: pytest.MonkeyPatch
) -> None:
    rule = replace(ONLY_PAY, kind=kind)
    now = by_hand(120, owner_pay=rule)
    monkeypatch.setattr(assembly_back_office, "takes_nothing", lambda *_: False)
    assert now == by_hand(120, owner_pay=rule)
    assert any(day > 56 for day, _, _ in taken(now))


def test_the_owner_judges_by_the_stores_own_books(monkeypatch: pytest.MonkeyPatch) -> None:
    """By what was typed in and billed, and never by what they took themselves."""
    told = []

    def asking(rule: OwnerPay, days: int, left_cents: int) -> bool:
        told.append((days, left_cents))
        return takes_nothing(rule, days, left_cents)

    monkeypatch.setattr(assembly_back_office, "takes_nothing", asking)
    monkeypatch.setattr(assembly_back_office, "plan", nothing_to_buy)
    sells = {3: 2, 40: 5, 93: 1}
    # 2,600 cents for a shoe that had cost 1,000.
    evenings = by_hand(140, owner_pay=ONLY_PAY, sells=sells, paid_cents=2600)
    assert len(taken(evenings)) == 5
    for day, about in enumerate(told):
        first = max(0, day - 90)
        margin = 1600 * sum(units for sold_on, units in sells.items() if first <= sold_on <= day)
        assert about == (min(day + 1, 91), margin - wages(first, day)), day
    assert len(told) == 140


def test_what_is_over_still_buys_deeper_in_a_loss(monkeypatch: pytest.MonkeyPatch) -> None:
    """An owner of that kind takes no pay, and goes by what is over as before."""
    told = []

    def over(rule: OwnerPay, **sums: float) -> int:
        told.append(over_cents(rule, **sums))
        return told[-1]

    monkeypatch.setattr(assembly_back_office, "over_cents", over)
    rule = replace(LOOKS, kind="into stock", more_stock=1.5)
    office, row = small_office(
        MONDAY,
        store=business(SEED, 1),
        fixed_costs=COSTS,
        opening_cash=10_000_000,
        owner_pay=rule,
        planned_week_cents=PLANNED,
    )
    for day in days_from(MONDAY, 80):
        office.morning(day, WrittenView({row.variant_id: 50}))
        office.evening(day, WrittenView({row.variant_id: 50}))
    assert told[-1] > 0 and office._over == told[-1]


# --- No cost of the shop ---


def test_the_owners_looks_at_the_books_leave_it_out(monkeypatch: pytest.MonkeyPatch) -> None:
    """Or every owner who lives well would have a bad shop, cut the hours and close it."""
    looked, saw = [], []

    def hours(rule: CutsHours, now_bps: int, books: Books) -> int:
        looked.append(books)
        return now_bps

    def looking(*about: object, **sums: object) -> tuple[Trouble, tuple[str, ...]]:
        saw.append(sums["left_cents"])
        return look(*about, **sums)

    monkeypatch.setattr(assembly_back_office, "hours_from_now_on", hours)
    monkeypatch.setattr(assembly_back_office, "look", looking)
    monkeypatch.setattr(assembly_back_office, "cuts_hours", lambda *_: CutsHours(28, 1000, 5000))
    monkeypatch.setattr(assembly_back_office, "rescues", lambda *_: CALM)
    # An owner who likes a lot in the bank, so that the wages can be paid after some went home.
    keeps = replace(STEADY, cushion_weeks=40.0)
    both = {"cuts_hours": True, "rescues": True}
    # Three times the pay, and once what was over.
    assert len(taken(by_hand(90, owner_pay=keeps, **both))) == 4
    with_it = looked[:], saw[:]
    looked.clear()
    saw.clear()
    by_hand(90, owner_pay=None, **both)
    assert with_it == (looked, saw)
    assert len(looked) == 3 and len(saw) == 8
    assert saw[0] == -wages(0, 10)


# --- An owner who tries to save the shop ---

CALM = Rescues(
    temper="early",
    look_every_days=10,
    short_weeks=0.0,
    bad_looks=None,
    at_once=1,
    waits_days=20,
    efforts=("own pay",),
    own_pay=0.25,
    loan_months=2.0,
    loan_payments=3,
    loan_interest=0.12,
    sale_bps=2500,
    sale_days=5,
    clears_after_days=15,
    clearing_bps=5000,
    narrows_by=0.3,
    season_cut=0.5,
    closes_on_purpose=False,
    closing_bps=4000,
    closing_days=28,
)
# Bad from the third look on, on day 30, for a shop that only pays.
LOSES = replace(CALM, bad_looks=3)


def steps_of(evenings: Mapping[int, Evening]) -> list[tuple[int, str, str]]:
    return [(number, *step) for number, e in evenings.items() for step in e.rescue_steps]


def test_who_cuts_their_own_pay_takes_the_share_and_nothing_home(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(assembly_back_office, "rescues", lambda *_: LOSES)
    owed = assembly_back_office.bills

    def until_day_50(seed: int, store: object, costs: FixedCosts, day: date) -> tuple:
        return owed(seed, store, costs, day) if day <= MONDAY + 50 * DAY else ()

    monkeypatch.setattr(assembly_back_office, "bills", until_day_50)
    evenings = by_hand(110, rescues=True)
    # On days 60 and 70 the look is good, and the owner stops it.
    assert steps_of(evenings) == [(30, "own pay", "begins"), (70, "own pay", "ends")]
    # On day 36 what is over would have gone home.
    assert taken(evenings) == [
        (15, "owner/pay/2026-01-20", 300_000),
        (46, "owner/pay/2026-02-20", 75_000),
        (74, "owner/pay/2026-03-20", 300_000),
        (105, "owner/pay/2026-04-20", 300_000),
    ]


def test_a_pay_that_is_cut_tonight_is_already_less_tonight(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(assembly_back_office, "rescues", lambda *_: LOSES)
    # The look of day 30 is on the 4th of February.
    evenings = by_hand(31, owner_pay=replace(ONLY_PAY, pay_day=4), rescues=True)
    assert taken(evenings) == [(30, "owner/pay/2026-02-04", 75_000)]


def test_who_acts_in_any_other_way_takes_nothing_home_either(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rule = replace(LOSES, efforts=("freeze",))
    monkeypatch.setattr(assembly_back_office, "rescues", lambda *_: rule)
    evenings = by_hand(60, rescues=True)
    assert steps_of(evenings) == [(30, "freeze", "begins")]
    # The pay goes on, for they did not cut it.
    assert [(day, cents) for day, _, cents in taken(evenings)] == [(15, 300_000), (46, 300_000)]


@pytest.mark.parametrize("pay", [None, replace(STEADY, pay_cents=0)], ids=["off", "no pay"])
def test_who_has_no_pay_passes_over_cutting_it(
    monkeypatch: pytest.MonkeyPatch, pay: OwnerPay | None
) -> None:
    rule = replace(LOSES, efforts=("own pay", "freeze"))
    monkeypatch.setattr(assembly_back_office, "rescues", lambda *_: rule)
    assert steps_of(by_hand(41, rescues=True, owner_pay=pay)) == [(30, "freeze", "begins")]
    assert steps_of(by_hand(41, rescues=True)) == [(30, "own pay", "begins")]


def test_a_bill_that_was_put_off_is_not_late_for_the_pay_until_its_new_day(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Who takes money as it comes only takes off what is late, so they show the difference."""
    # A rent of 1,000 dollars from day 27 on, and never the money for it. The owner asks on day 30.
    costs = replace(COSTS, rent_cents=100_000, wages_cents=0)
    rule = replace(LOSES, bad_looks=None, efforts=("ask for time",))
    pay = replace(STEADY, kind="as it comes", pay_cents=20_000, home_on=())
    # The dice let this owner think of it on these days, and with nothing late they take this much.
    wanted = [(5, 9_821), (38, 21_565), (52, 44_127)]
    told = {}

    def asking(*about: object, **sums: float) -> int:
        told[(about[3] - MONDAY).days] = sums["late_cents"]
        return pay_tonight(*about, **sums)

    def took(more_days: int | None) -> list[tuple[int, int]]:
        monkeypatch.setattr(assembly_back_office, "more_days", lambda *_, **__: more_days)
        evenings = by_hand(55, fixed_costs=costs, rescues=True, owner_pay=pay, opening_cash=90_000)
        assert steps_of(evenings) == [(30, "ask for time", "begins")]
        return [(day, cents) for day, _, cents in taken(evenings)]

    monkeypatch.setattr(assembly_back_office, "rescues", lambda *_: rule)
    monkeypatch.setattr(assembly_back_office, "pay_tonight", asking)
    # The landlord waits until day 45. On day 38 the day on the bill is over and that one is not,
    # and on day 52 both are.
    assert took(15) == wanted[:2]
    assert [day for day, late in told.items() if late] == [27, 28, 29, *range(45, 55)]
    assert {told[day] for day in (27, 45)} == {100_000}
    # One who waits until day 60 is not in the way on day 52 either, and one who says no always is.
    assert took(30) == wanted
    assert took(None) == wanted[:1]


# --- In whole stores ---


def what_they_took(result: RunResult) -> list[tuple[date, str, int]]:
    rows = result.observed.postings
    return [(row.day, row.reference, row.cents) for row in rows if row.kind == "owner"]


@pytest.mark.parametrize("index", [TAKES_IT_EARLY, TAKES_IT_LATE, AS_IT_COMES])
def test_an_owner_takes_what_the_stores_own_tables_say(index: int) -> None:
    """What an owner takes, worked out again from the tables that a store can show."""
    scenario = world_store(SEED, index, MONDAY, 150, ON)
    rule, planned = scenario.back_office.owner_pay, scenario.back_office.planned_week_cents
    planned_goods = scenario.back_office.planned_goods_cents
    costs = scenario.back_office.fixed_costs
    log = lived(index, ON, 150).observed
    left, due, on_order, paid = Counter(), {}, 0, Counter()
    order_of = {row.order_id: row for row in log.purchase_orders}
    cost = {row.variant_id: row.cost_cents for row in log.catalog}
    launch = {row.variant_id: row.launch_day for row in log.catalog}
    variant_of = {row.event_id: row.variant_id for row in log.sales}
    sold, coming = Counter(), Counter()
    earned, stopped = Counter(), []
    found = []
    for evening in log.cash:
        day = evening.day
        for row in (row for row in log.postings if row.day == day):
            if row.kind == "sale":
                sold[day] += cost[variant_of[row.reference]]
                earned[day] += row.cents - cost[variant_of[row.reference]]
            if row.kind == "refund":
                earned[day] -= row.cents
            if row.kind == "invoice" and "/receipt/" not in row.reference:
                earned[day] -= row.cents
            if row.kind == "invoice":
                left[row.reference], due[row.reference] = row.cents, row.due_day
                # What came is as many units as the bill has, also when somebody typed in others.
                if "/receipt/" in row.reference:
                    order = order_of[row.reference.partition("/receipt/")[2].rpartition("/")[0]]
                    on_order -= row.cents
                    coming[order.variant_id] -= row.cents // order.unit_cost_cents
            elif row.kind in ("payment", "credit"):
                left[row.reference] -= row.cents
                paid[day] += row.cents * (row.kind == "payment")
        for row in (row for row in log.returns if row.day == day and row.restocked):
            earned[day] += cost[row.variant_id]
        for row in (row for row in log.receipts if row.day == day):
            on_order -= row.cancelled_units * order_of[row.order_id].unit_cost_cents
            coming[row.variant_id] -= row.cancelled_units
        bills_now = {
            "late_cents": sum(cents for name, cents in left.items() if due[name] <= day),
            "owed_cents": sum(left.values()),
        }
        cash = evening.cash_cents + sum(
            cents for row_day, _, cents in what_they_took(lived(index, ON, 150)) if row_day == day
        )
        pay = pay_tonight(
            rule,
            SEED,
            f"store-{index}",
            day,
            cash_cents=cash,
            a_month_cents=weekly_cents(costs) * 365 / 84,
            **bills_now,
        )
        days = min((day - MONDAY).days + 1, 91)
        # Of the last 91 days, by the lines in the books and what the catalog says the goods cost.
        left_over = sum(earned[day - ago * DAY] for ago in range(days))
        in_a_loss = takes_nothing(rule, days, left_over)
        if in_a_loss:
            stopped += [day] if pay else []
            pay = 0
        a_week = weekly_spending(
            sum(paid[day - ago * DAY] for ago in range(days)), days, planned_cents=planned
        )
        goods = sum(sold[day - ago * DAY] for ago in range(days))
        stock = sum(
            (max(0, row.recorded_units) + coming[row.variant_id]) * cost[row.variant_id]
            for row in log.snapshots
            if row.day == day and launch[row.variant_id] <= day
        )
        short = shelves_short_cents(
            goods_cents=weekly_spending(goods, days, planned_cents=planned_goods), stock_cents=stock
        )
        over = over_cents(
            rule,
            cash_cents=cash - pay,
            on_order_cents=on_order,
            a_week_cents=a_week,
            shelves_cents=short,
            **bills_now,
        )
        found += [(day, f"owner/pay/{day}", pay)] if pay else []
        if over and goes_home(rule, day):
            stopped += [day] if in_a_loss else []
            found += [] if in_a_loss else [(day, f"owner/home/{day}", over)]
        # What is ordered tonight is only promised after the owner took theirs.
        for row in (row for row in log.purchase_orders if row.day == day):
            on_order += row.units * row.unit_cost_cents
            coming[row.variant_id] += row.units
    assert found == what_they_took(lived(index, ON, 150))
    assert sum("/pay/" in name for _, name, _ in found) >= 2
    # Pays of March, April and May, and what was over at the end of May.
    assert len(stopped) == (4 if index == TAKES_IT_LATE else 0)
    assert any("/home/" in name for _, name, _ in found) == (index != TAKES_IT_LATE)


def test_an_owner_with_a_day_in_january_leaves_the_money_for_the_shelves(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The store in which this was found. It opens with money to fill its shelves with."""

    def in_january(result: RunResult) -> int:
        rows = what_they_took(result)
        return sum(c for d, name, c in rows if "/home/" in name and d.month == 1)

    now = in_january(live(TAKES_IT_EARLY, ON, 30))
    monkeypatch.setattr(assembly_back_office, "shelves_short_cents", lambda **_: 0)
    before = in_january(live(TAKES_IT_EARLY, ON, 30))
    opened = store_at(TAKES_IT_EARLY, ON)["opening_cash_cents"]
    assert before > opened / 2
    assert now < before / 2


def test_who_cuts_their_pay_takes_less_until_they_stop(monkeypatch: pytest.MonkeyPatch) -> None:
    # This owner looks at the books, and once the 56 days are over they take nothing in the loss.
    assert store_at(CUTS_THEIR_PAY)["owner_pay"]["stops_in_a_loss"] is True
    drawn = what_they_took(lived(CUTS_THEIR_PAY, ALL, 120))
    assert drawn and max(day for day, _, _ in drawn) < MONDAY + 55 * DAY
    # One of those who do not look takes the pay they cut, and all of it again afterwards.
    monkeypatch.setattr(
        assembly, "owner_pay", lambda *about: replace(owner_pay(*about), stops_in_a_loss=False)
    )
    result = live(CUTS_THEIR_PAY, ALL, 120)
    steps = {(row.effort, row.step): row.day for row in result.hidden.rescue_steps}
    begins, ends = steps["own pay", "begins"], steps["own pay", "ends"]
    says = store_at(CUTS_THEIR_PAY)
    pays = {day: cents for day, name, cents in what_they_took(result) if "/pay/" in name}
    less = int(says["owner_pay"]["pay_cents"] * says["rescues"]["own_pay"])
    cut = {day: cents for day, cents in pays.items() if begins <= day < ends}
    full = {day: cents for day, cents in pays.items() if day not in cut}
    assert cut and set(cut.values()) == {less}
    assert len(full) >= 2 and set(full.values()) == {says["owner_pay"]["pay_cents"]}


def test_what_is_over_buys_deeper_for_a_season(monkeypatch: pytest.MonkeyPatch) -> None:
    more = store_at(BUYS_DEEPER)["owner_pay"]["more_stock"]
    asked, wants, over = {}, {}, {}
    seasons, planned = (
        assembly_back_office.WorldBackOffice._season_buy,
        assembly_back_office.plan,
    )

    def season_buy(
        self: assembly_back_office.WorldBackOffice, row: Variant, today: date
    ) -> SeasonBuy | None:
        asked[today, row.variant_id] = seasons(self, row, today)
        return asked[today, row.variant_id]

    def plan(
        seed: int, name: str, day: date, lines: list[Line], *rest: object, **cents: int
    ) -> Plan:
        wants.update({(day, line.visible.variant_id): line.season for line in lines})
        return planned(seed, name, day, lines, *rest, **cents)

    def beyond(rule: OwnerPay, **sums: float) -> int:
        over[MONDAY + len(over) * DAY] = over_cents(rule, **sums)
        return over[MONDAY + (len(over) - 1) * DAY]

    monkeypatch.setattr(assembly_back_office.WorldBackOffice, "_season_buy", season_buy)
    monkeypatch.setattr(assembly_back_office, "plan", plan)
    monkeypatch.setattr(assembly_back_office, "over_cents", beyond)
    result = live(BUYS_DEEPER, ALL, 150)
    assert result.hidden.rescue_steps == ()
    due = {key: season for key, season in asked.items() if season is not None}
    assert {over[day] > 0 for day, _ in due} == {True, False}
    for (day, name), season in due.items():
        times = more if over[day] > 0 else 1
        assert wants[day, name] == replace(season, depth=season.depth * times)


def the_money_adds_up(result: RunResult, opening_cents: int) -> None:
    """The bank and the unpaid bills, on every evening, from the lines in the books alone."""
    assert reconcile(result.observed, result.hidden) == ()
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0}
    signs |= {"clearing": 1, "loan": 1, "owner": -1}
    cash, owed = Counter(), Counter()
    for row in result.observed.postings:
        cash[row.day] += signs[row.kind] * row.cents
        owed[row.day] += {"invoice": 1, "payment": -1, "credit": -1}.get(row.kind, 0) * row.cents
    bank, payable = opening_cents, 0
    for row in result.observed.cash:
        bank += cash[row.day]
        payable += owed[row.day]
        assert (row.cash_cents, row.payable_cents) == (bank, payable)


@pytest.mark.parametrize(
    ("index", "options"),
    [
        (TAKES_IT_EARLY, ON),
        (AS_IT_COMES, ON),
        (AS_IT_COMES, ALL),
        (CUTS_THEIR_PAY, ALL),
    ],
)
def test_stock_and_money_add_up(index: int, options: WorldOptions) -> None:
    result = lived(index, options, 150 if options == ON else 120)
    assert what_they_took(result)
    the_money_adds_up(result, store_at(index, options)["opening_cash_cents"])


# Two small shops of seed 7 whose owners try to save them and take their pay. In the first the
# landlord waits 22 days for the rent of March, and the owner writes to the shoppers. In the second
# the bank lends and the owner writes to the shoppers too, and nobody gives them time.
@pytest.mark.parametrize(("index", "lent", "waited"), [(109, 0, 22), (332, 1, 0)])
def test_with_all_that_an_owner_tries_the_money_adds_up_and_twice_is_the_same(
    index: int, lent: int, waited: int
) -> None:
    options = replace(ON, rescues=True)
    scenario = world_store(7, index, MONDAY, 110, options)
    one, two = (
        run_batch(run_id="run-1", seed=7, scenarios=[scenario], code_revision="test")
        for _ in range(2)
    )
    assert one == two
    the_money_adds_up(one, scenario.source["resolved"]["opening_cash_cents"])
    rows = one.observed.postings
    assert {"ask for time", "win back"} <= {row.effort for row in one.hidden.rescue_steps}
    assert what_they_took(one)
    assert sum(row.kind == "loan" for row in rows) == lent
    # Writing to the shoppers is a bill like any other, and it is paid.
    letters = [row for row in rows if row.reference.startswith("events/win-back/")]
    assert {row.kind for row in letters} == {"invoice", "payment"}
    due = {row.reference: row.due_day for row in rows if row.kind == "invoice"}
    rents = [r for r in rows if r.kind == "payment" and r.reference.startswith("landlord/")]
    assert max((row.day - due[row.reference]).days for row in rents) == waited


def test_one_scenario_run_twice_is_the_same_both_times() -> None:
    scenario = world_store(SEED, CUTS_THEIR_PAY, MONDAY, 60, ALL)
    one, two = (
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
        for _ in range(2)
    )
    assert len(what_they_took(one)) >= 2
    assert one == two


# --- Reports, exports and the policy table ---


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Four stores with owner_pay, one of them with an owner who takes money as it comes."""
    settings = Settings(SEED, 4, 60, MONDAY, ON)
    return make_dataset(settings, "takes", tmp_path_factory.mktemp("runs"))


def in_the_books(run_dir: Path) -> int:
    rows = read_observed(run_dir).postings
    return sum(row.cents for row in rows if row.reference.startswith("owner/"))


def test_the_report_says_what_the_owners_took(run_dir: Path, tmp_path: Path) -> None:
    """The bank is emptier for it, and nobody should take that for a loss."""
    measures = measure_run(run_dir)
    assert sum(measures.observed.owner_took_cents.values()) == in_the_books(run_dir) > 0
    text = measures.to_markdown()
    for currency in measures.observed.owner_took_cents:
        assert f"| Taken out by the owners, {currency} |" in text
    off = measure_run(make_dataset(Settings(SEED, 1, 30, MONDAY, OFF), "off", tmp_path))
    assert "owner_took" not in off.to_json()
    assert "Taken out" not in off.to_markdown()


def test_the_policy_table_never_takes_it_off_what_a_rule_earns(tmp_path: Path) -> None:
    """A rule that earns more leaves its owner more to take, and would look poorer for it."""

    def run(options: WorldOptions, rule: str) -> Path:
        settings = Settings(SEED, 2, 60, MONDAY, replace(options, buying_rule=rule))
        return make_dataset(settings, f"{rule}-{options.owner_pay}", tmp_path)

    off = [run(OFF, "owner"), run(OFF, "last_month")]
    assert "owner_took" not in compare_policies(off).to_json()
    on = [run(ON, "owner"), run(ON, "last_month")]
    table = compare_policies(on)
    assert table.settings == ("owner_pay",)
    for at, run_dir in enumerate(on):
        rows = [money[at] for money in table.currencies.values()]
        assert sum(row.owner_took_cents for row in rows) == in_the_books(run_dir) > 0
        # The margin is what the till and the goods say, and what the owner took is not off it.
        log = read_observed(run_dir)
        cost = {(row.store_id, row.variant_id): row.cost_cents for row in log.catalog}
        margin = sum(row.paid_cents - cost[row.store_id, row.variant_id] for row in log.sales)
        margin -= sum(row.refund_cents for row in log.returns)
        margin += sum(cost[row.store_id, row.variant_id] for row in log.returns if row.restocked)
        assert sum(row.gross_margin_cents for row in rows) == margin
    text = table_markdown(table)
    assert "| Taken out by the owner |" in text and "- **`owner_pay`.**" in text
    with pytest.raises(ValueError, match="same world.*owner_pay is on in"):
        compare_policies([off[0], on[1]])


def test_nothing_the_store_can_show_says_what_kind_of_owner_it_has(
    run_dir: Path, tmp_path: Path
) -> None:
    names = {field.name for field in fields(OwnerPay)} - {"kind"}  # a line of the books has one
    columns = {column for table in EXPORTED.values() for column in table} | set(FEATURE_ALLOWLIST)
    assert not columns & names
    manifest = (run_dir / "manifest.json").read_text(encoding="utf-8")
    said = {*names, "steady", "into stock", "as it comes", "owner_pay", "owner-pay"}
    assert all(name in manifest for name in (*names, "steady", "as it comes"))
    observed = [file for file in (run_dir / "observed").rglob("*") if file.is_file()]
    exported = [f for f in export_run(run_dir, tmp_path / "export").rglob("*") if f.is_file()]
    for file in [*observed, *exported]:
        content = file.read_bytes()
        for name in said:
            assert name.encode() not in content, (file.name, name)
    # The lines themselves are the store's own.
    assert {row.kind for row in read_observed(run_dir).postings} >= {"owner"}


# --- The command ---


def test_the_command_takes_it_and_names_the_run_after_it(
    capsys: pytest.CaptureFixture[str],
) -> None:
    small = ["--seed", "42", "--stores", "3", "--days", "100", "--first-day", "2026-01-05"]
    on = parse([*small, "--fixed-costs", "--owner-pay"])
    assert on.settings.options == ON
    assert on.run_id == default_run_id(on.settings)
    assert "owner-pay" in on.run_id
    with pytest.raises(SystemExit):
        parse([*small, "--owner-pay"])
    assert "It needs fixed_costs" in capsys.readouterr().err
