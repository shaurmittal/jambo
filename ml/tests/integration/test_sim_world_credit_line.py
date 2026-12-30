"""A shop's card or credit line, for a month or two (ml/docs/world/CREDIT-LINE.md).

Without it a shop that is short has its bank, the patience of its suppliers and its owner's savings.
The world has the rule (world/credit_line.py). These tests hold the runtime to its part: a bill that
is due and that the bank does not cover is paid with the line that evening, before the owner's
savings and the loan of rescues; what comes in pays it back; what is open is owed wherever an owner
thinks about money, and is never a cost of the shop; every cent of it is in the books; and with the
setting off nothing moves.
"""

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from itertools import accumulate, pairwise
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_owner_pay import COSTS, PLANNED, STEADY, TillView, nothing_to_buy, wages
from test_sim_world_quarter import days_from, rows_of, small_office
from test_sim_world_rescues import BORROWS
from test_sim_world_wrong_boxes import the_money_adds_up

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import StoreBooks, WorldBackOffice
from jambo_ml.simulate.audit import dice
from jambo_ml.simulate.audit.attacks import (
    the_cash_explains_itself,
    words_from_the_hidden_layer,
)
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.audit.tables import Export
from jambo_ml.simulate.core.interfaces import Evening, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.observed import ObservedSale
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Plan
from jambo_ml.simulate.world.credit_line import CreditLine, credit_line
from jambo_ml.simulate.world.finance import Posting
from jambo_ml.simulate.world.other_costs import OtherCosts
from jambo_ml.simulate.world.owner_pay import OwnerPay, over_cents, pay_tonight, weekly_spending
from jambo_ml.simulate.world.rescues import A_MONTH, loan

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)

OFF = WorldOptions(fixed_costs=True, owner_pay=True)
ON = replace(OFF, credit_line=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list. Its shop limits draw some stores again, so a store is asked
# for its id and never called by its place.
ALL_BUT = replace(EVERYTHING, steady_start=True, season_orders=True, credit_line=False)
ALL = replace(ALL_BUT, credit_line=True)
IDS = ["alone", "with everything"]


# With seed 42. The bank of the first is empty for the first time on day 86, and that of the second,
# with every setting on, on day 67. Both are billed for interest in the days they are run for.
USES = [(3, ON, 100), (22, ALL, 100)]


@lru_cache(maxsize=8)
def store_at(index: int, options: WorldOptions, days: int) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


def live(index: int, options: WorldOptions, days: int) -> RunResult:
    scenario = store_at(index, options, days)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=4)(live)


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().credit_line is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_switched_off_nobody_asks_for_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked about a credit line")

    asked = ("credit_line", "takes_cents", "pays_back_cents", "interest_cents", "orders_with_cents")
    for name in asked:
        monkeypatch.setattr(assembly_back_office, name, never)
    for options in (OFF, ALL_BUT):
        scenario = world_store(SEED, 1, MONDAY, 40, options)
        assert "credit_line" not in scenario.source["resolved"]
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def test_it_is_refused_without_the_plan_of_what_the_shop_pays() -> None:
    for options in ({}, {"fixed_costs": True}):
        with pytest.raises(ValueError, match=r"credit_line is about .* It needs owner_pay"):
            WorldOptions(credit_line=True, **options)
    with pytest.raises(ValueError, match="needs the plan"):
        small_office(MONDAY, credit_line=True, fixed_costs=COSTS, store=business(SEED, 1))


def test_without_an_owner_it_changes_nothing() -> None:
    nobody = replace(ALL_BUT, buying=False)
    on = replace(nobody, credit_line=True)
    name = world_store(SEED, 1, MONDAY, 1, nobody).store.store_id
    assert rows_of(live(1, on, 40), name) == rows_of(live(1, nobody, 40), name)


# --- Written down ---


@pytest.mark.parametrize("options", [ON, ALL], ids=IDS)
def test_the_manifest_has_the_draw_and_nothing_else_moves(options: WorldOptions) -> None:
    drawn = {"none": 0, "new": 0, "known": 0}
    for index in range(16):
        scenario = world_store(SEED, index, MONDAY, 1, options)
        says = dict(scenario.source["resolved"])
        is_new = says.get("new_openings") is not None
        a_month = scenario.back_office.planned_week_cents * A_MONTH / 7
        rule = credit_line(SEED, scenario.store.store_id, a_month, is_new=is_new)
        assert a_month > 0
        assert says.pop("credit_line") == (None if rule is None else asdict(rule))
        without = world_store(SEED, index, MONDAY, 1, replace(options, credit_line=False))
        assert says == without.source["resolved"]
        drawn["none" if rule is None else "new" if is_new else "known"] += 1
        json.dumps(scenario.source["resolved"])
    assert drawn["none"] and drawn["known"] and bool(drawn["new"]) == (options is ALL), drawn


# --- The evenings, by hand ---

# The shop has about 1,000 dollars of wages every Monday and no rent, and its owner plans with
# 1,500 dollars a week. The interest is 2 of 100 a month, and day 10 is the 15th of January.
RULE = CreditLine(
    limit_cents=1_000_000,
    counts_on=0.0,
    most_days=60,
    yearly_interest=0.24,
    keeps_weeks=1.0,
    billing_day=15,
)
CUSHION = round(PLANNED)
LEFT = 5000
# Enough for the wages of day 0 and 50 dollars, so those of day 7 are the first it cannot pay.
SHORT_OF_MONEY = wages(0, 0) + LEFT


def by_hand(
    monkeypatch: pytest.MonkeyPatch,
    days: int,
    rule: CreditLine | None = RULE,
    *,
    sells: Mapping[int, int] | None = None,
    **changes: object,
) -> tuple[WorldBackOffice, dict[int, Evening]]:
    """The evenings of a shop with one shoe, whose owner orders nothing, by the number of the day.

    sells has what somebody paid for one pair, in cents, by the number of the day.
    """
    monkeypatch.setattr(assembly_back_office, "credit_line", lambda *_, **__: rule)
    if "plan" not in changes:
        monkeypatch.setattr(assembly_back_office, "plan", nothing_to_buy)
    else:
        monkeypatch.setattr(assembly_back_office, "plan", changes.pop("plan"))
    settings = {
        "fixed_costs": COSTS,
        "opening_cash": SHORT_OF_MONEY,
        "owner_pay": STEADY,
        "planned_week_cents": PLANNED,
        "credit_line": True,
        **changes,
    }
    office, row = small_office(MONDAY, store=business(SEED, 1), **settings)
    evenings = {}
    for number, day in enumerate(days_from(MONDAY, days)):
        lines = {}
        if paid := (sells or {}).get(number):
            at = day.closes_at - timedelta(hours=1)
            sale = ObservedSale(
                "r", row.variant_id.partition("/")[0], f"sale-{number}", number, at, at,
                day.day, row.variant_id, paid, paid, "USD",
            )  # fmt: skip
            lines[day.day] = (sale,)
        view = TillView({row.variant_id: 50}, lines=lines)
        office.morning(day, view)
        evenings[number] = office.evening(day, view)
    return office, evenings


def of_the_bank(evenings: Mapping[int, Evening]) -> list[tuple[int, str, str, int]]:
    """Every line of the books about the bank, by the number of the day."""
    return [
        (number, line.kind, line.reference, line.cents)
        for number, evening in evenings.items()
        for line in evening.postings
        if line.reference.startswith("bank/")
    ]


def test_a_bill_the_bank_does_not_cover_is_paid_with_the_line_that_evening(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The owner has savings of their own, and the line comes before them.
    costs = replace(COSTS, own_money_months=1.0)
    _, evenings = by_hand(monkeypatch, 8, fixed_costs=costs)
    missing = wages(7, 7) - LEFT
    assert of_the_bank(evenings) == [(7, "loan", "bank/line-taken/2026-01-12", missing)]
    assert (evenings[7].cash_cents, evenings[7].payable_cents) == (0, 0)
    kinds = [line.kind for line in evenings[7].postings]
    assert sorted(kinds) == ["invoice", "loan", "payment"]
    # Nobody else in the store's records hears of a sale.
    assert not [line for e in evenings.values() for line in e.postings if line.kind == "sale"]


def test_a_line_that_is_too_small_is_not_used_and_the_owner_helps_out(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    costs = replace(COSTS, own_money_months=1.0)
    enough = wages(7, 7) - LEFT
    for limit, kinds in (
        (enough, ["invoice", "loan", "payment"]),
        (enough - 1, ["credit", "invoice"]),
    ):
        rule = replace(RULE, limit_cents=limit)
        _, evenings = by_hand(monkeypatch, 8, rule, fixed_costs=costs)
        assert sorted(line.kind for line in evenings[7].postings) == kinds
        assert evenings[7].payable_cents == 0


def test_a_shop_without_a_line_has_its_bills_wait(monkeypatch: pytest.MonkeyPatch) -> None:
    _, evenings = by_hand(monkeypatch, 12, None)
    assert of_the_bank(evenings) == []
    assert (evenings[11].cash_cents, evenings[11].payable_cents) == (LEFT, wages(7, 7))


def test_two_bills_of_one_evening_are_one_transfer_and_a_large_one_can_wait(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    owes_the_bank = OtherCosts(0, 0, 40_000, 12, 6, 0, 1)
    _, evenings = by_hand(monkeypatch, 11, other_costs=owes_the_bank)
    both, name = wages(7, 7) - LEFT + 40_000, "bank/line-taken/2026-01-12"
    rows = [row for row in of_the_bank(evenings) if row[0] == 7]
    assert [row for row in rows if row[1] == "loan"] == [(7, "loan", name, both)]
    # Each bill is still paid on its own, and the interest is on all of what is open.
    paid = [line.cents for line in evenings[7].postings if line.kind == "payment"]
    assert paid == [wages(7, 7), 40_000]
    assert (evenings[7].cash_cents, evenings[7].payable_cents) == (0, 0)
    assert (10, "invoice", "bank/line/2026-01-15", round(both * 0.02)) in of_the_bank(evenings)
    # Too small for the wages, and large enough for the loan. No bill is paid in part.
    small = replace(RULE, limit_cents=50_000)
    _, evenings = by_hand(monkeypatch, 8, small, other_costs=owes_the_bank)
    lent = [row for row in of_the_bank(evenings) if row[1] == "loan"]
    assert lent == [(7, "loan", name, 40_000 - LEFT)]
    assert (evenings[7].cash_cents, evenings[7].payable_cents) == (0, wages(7, 7))


def test_what_the_bank_pays_first_is_not_there_for_the_next_bill(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The bank covers the wages alone and the loan alone, and not both."""
    owes_the_bank = OtherCosts(0, 0, 40_000, 12, 6, 0, 1)
    enough = SHORT_OF_MONEY + wages(7, 7)
    _, evenings = by_hand(monkeypatch, 8, opening_cash=enough, other_costs=owes_the_bank)
    lent = [row for row in of_the_bank(evenings) if row[1] == "loan"]
    assert lent == [(7, "loan", "bank/line-taken/2026-01-12", 40_000 - LEFT)]
    assert (evenings[7].cash_cents, evenings[7].payable_cents) == (0, 0)


@pytest.mark.parametrize("opening", [SHORT_OF_MONEY, -LEFT])
def test_the_transfer_is_there_before_the_bills_are_paid(
    opening: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The bank never pays with money that it does not have. If it is below zero, it stays there."""
    seen, usual = [], StoreBooks.post

    def watched(book: StoreBooks, line: Posting) -> None:
        usual(book, line)
        seen.append((line.day, line.kind, book.cash_cents))

    monkeypatch.setattr(StoreBooks, "post", watched)
    owes_the_bank = OtherCosts(0, 0, 40_000, 12, 6, 0, 1)
    by_hand(monkeypatch, 8, opening_cash=opening, other_costs=owes_the_bank)
    kinds = [kind for day, kind, _ in seen if day == MONDAY + 7 * DAY]
    assert kinds == ["invoice", "invoice", "sale", "payment", "payment"]
    assert min(cash for *_, cash in seen) == min(0, opening)


def test_a_bank_below_zero_stays_there_and_the_bill_is_paid(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """A refund can do that. What the shop is below 0 is no bill, and the line does not fill it."""
    _, evenings = by_hand(monkeypatch, 1, opening_cash=-LEFT)
    assert [row[-1] for row in of_the_bank(evenings)] == [wages(0, 0)]
    assert (evenings[0].cash_cents, evenings[0].payable_cents) == (-LEFT, 0)


def test_a_bill_that_waits_is_paid_with_the_line_once_the_rest_is_little_enough(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    small = replace(RULE, limit_cents=30_000)
    lacks = wages(7, 7) - LEFT
    _, evenings = by_hand(monkeypatch, 10, small, sells={8: 2000, 9: lacks - 22_000})
    assert evenings[8].payable_cents == wages(7, 7)
    assert of_the_bank(evenings) == [(9, "loan", "bank/line-taken/2026-01-14", 20_000)]
    assert (evenings[9].cash_cents, evenings[9].payable_cents) == (0, 0)


def test_interest_is_a_bill_once_a_month_and_a_cost_of_the_shop(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    office, evenings = by_hand(monkeypatch, 42)
    since = wages(7, 7) - LEFT
    first = round(since * 0.02)
    by_february = since + first + wages(14, 41)
    second = round(by_february * 0.02)
    bills = [row for row in of_the_bank(evenings) if row[1] == "invoice"]
    assert bills == [
        (10, "invoice", "bank/line/2026-01-15", first),
        (41, "invoice", "bank/line/2026-02-15", second),
    ]
    # Due that evening, and paid with the line as well: the shop has nothing else.
    (due,) = [line.due_day for line in evenings[10].postings if line.kind == "invoice"]
    assert due == MONDAY + 10 * DAY
    assert {evening.payable_cents for evening in evenings.values()} == {0}
    taken = sum(cents for _, kind, _, cents in of_the_bank(evenings) if kind == "loan")
    assert taken == by_february + second
    assert office.books_so_far().owed_cents == wages(0, 41) + first + second


def test_what_comes_in_pays_it_back_down_to_the_cushion_and_is_no_cost(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    told = []

    def spending(paid_out: int, days: int, *, planned_cents: float) -> float:
        told.append((paid_out, planned_cents))
        return weekly_spending(paid_out, days, planned_cents=planned_cents)

    monkeypatch.setattr(assembly_back_office, "weekly_spending", spending)
    since = wages(7, 7) - LEFT
    office, evenings = by_hand(monkeypatch, 14, sells={8: CUSHION + 30_000, 9: 500_000})
    lines = [row for row in of_the_bank(evenings) if row[1] != "loan"]
    assert lines == [
        (day, kind, f"bank/line-back/{MONDAY + day * DAY}", cents)
        for day, cents in ((8, 30_000), (9, since - 30_000))
        for kind in ("invoice", "payment")
    ]
    # Nothing is open on the 15th, so there is no interest. And nobody is owed anything.
    assert evenings[8].cash_cents == CUSHION
    assert evenings[9].cash_cents == CUSHION + 500_000 - (since - 30_000)
    assert {evening.payable_cents for evening in evenings.values()} == {0}
    # The wages are the cost, and they are counted once.
    assert office.books_so_far().owed_cents == wages(0, 13)
    assert [paid for paid, planned in told if planned == PLANNED][-1] == wages(0, 13)


def test_money_for_a_bill_that_is_late_does_not_go_back(monkeypatch: pytest.MonkeyPatch) -> None:
    """It is too little for the wages of day 14, and the line is used up. So it waits for them."""
    used_up = replace(RULE, limit_cents=wages(7, 7) - LEFT, keeps_weeks=0.0, billing_day=28)
    _, evenings = by_hand(monkeypatch, 17, used_up, sells={15: 50_000, 16: wages(14, 14)})
    assert (evenings[15].cash_cents, evenings[15].payable_cents) == (50_000, wages(14, 14))
    back = [row for row in of_the_bank(evenings) if row[1] == "payment"]
    assert back == [(16, "payment", "bank/line-back/2026-01-21", 50_000)]


def test_who_is_in_debt_for_too_long_takes_no_more_until_it_is_paid_back(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rule = replace(RULE, most_days=14, billing_day=28, keeps_weeks=0.0)
    _, evenings = by_hand(monkeypatch, 36, rule, sells={24: 400_000})
    lent = [row[0] for row in of_the_bank(evenings) if row[1] == "loan"]
    # Since day 7, so day 21 is too late: its wages wait until the money comes. By then all of it is
    # paid back, and the next time the bank is empty the owner takes it again.
    assert lent[:2] == [7, 14]
    assert evenings[21].payable_cents == wages(21, 21)
    assert evenings[24].payable_cents == 0
    back = [row for row in of_the_bank(evenings) if "line-back" in row[2] and row[1] == "payment"]
    assert back[0] == (24, "payment", "bank/line-back/2026-01-29", wages(7, 14) - LEFT)
    assert lent[2:] == [35]


@pytest.mark.parametrize("credit", [0, 7000], ids=["alone", "with supplier_credit"])
def test_the_owner_orders_with_their_part_of_it_less_what_is_open(
    credit: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    told: list[int] = []

    def asked(*_: object, cash_cents: int, **__: object) -> Plan:
        told.append(cash_cents)
        return nothing_to_buy(cash_cents=cash_cents)

    more = {}
    if credit:
        monkeypatch.setattr(assembly_back_office, "credit_cents", lambda *_: credit)
        more["expected_buying"] = {}
    rule = replace(RULE, limit_cents=400_000, counts_on=0.5, most_days=14, billing_day=28)
    _, evenings = by_hand(monkeypatch, 22, rule, plan=asked, **more)
    assert len(told) == 22
    open_then = wages(7, 7) - LEFT
    assert told[0] == LEFT + 200_000 + credit
    # A bill that was paid with the line makes no room for more orders.
    assert told[7] == 200_000 - open_then + credit
    # Too long in debt: they count on nothing, and what is open is still taken off.
    assert told[21] == evenings[21].cash_cents - (wages(7, 14) - LEFT) + credit
    assert told[21] < 0


def test_what_the_line_adds_to_a_loan_is_in_the_one_transfer_of_that_evening(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The bills are paid a second time once a loan came in, and the line can be used again."""
    monkeypatch.setattr(assembly_back_office, "rescues", lambda *_, **__: BORROWS)
    monkeypatch.setattr(assembly_back_office, "bank_says_yes", lambda *_, **__: True)
    lent = wages(7, 7) - 10_000
    monkeypatch.setattr(assembly_back_office, "loan", lambda *_: (lent, 5_000))
    small = replace(RULE, limit_cents=50_000)
    owes_the_bank = OtherCosts(0, 0, 40_000, 12, 6, 0, 1)
    office, evenings = by_hand(monkeypatch, 11, small, other_costs=owes_the_bank, rescues=True)
    interest = round((40_000 - LEFT) * 0.02)
    rows = [row for row in of_the_bank(evenings) if row[0] == 10 and row[1] == "loan"]
    assert sorted(rows) == [
        (10, "loan", "bank/line-taken/2026-01-15", interest + 10_000),
        (10, "loan", "bank/new-loan/2026-01-15", lent),
    ]
    assert (evenings[10].cash_cents, evenings[10].payable_cents) == (0, 0)
    assert office.book.cash_cents == 0


def test_what_is_open_is_owed_for_the_owners_pay_and_for_what_goes_home(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    pay, over = [], []

    def paying(*about: object, **sums: float) -> int:
        pay.append((sums["owed_cents"], sums["late_cents"]))
        return pay_tonight(*about, **sums)

    def left_over(rule: OwnerPay, **sums: float) -> int:
        over.append((sums["owed_cents"], sums["late_cents"]))
        return over_cents(rule, **sums)

    monkeypatch.setattr(assembly_back_office, "pay_tonight", paying)
    monkeypatch.setattr(assembly_back_office, "over_cents", left_over)
    by_hand(monkeypatch, 10, sells={9: CUSHION + 30_000})
    since = wages(7, 7) - LEFT
    # It is not late: the bank asks for nothing but the interest.
    assert pay == over
    assert pay[6:] == [(0, 0), (since, 0), (since, 0), (since - 30_000, 0)]


def test_a_loan_of_the_same_evening_pays_what_the_line_could_not(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The line is used when a bill is due. The loan is asked for days later, and pays it back."""
    monkeypatch.setattr(assembly_back_office, "rescues", lambda *_, **__: BORROWS)
    monkeypatch.setattr(assembly_back_office, "bank_says_yes", lambda *_, **__: True)
    small = replace(RULE, limit_cents=50_000)
    owes_the_bank = OtherCosts(0, 0, 40_000, 12, 6, 0, 1)
    _, evenings = by_hand(monkeypatch, 12, small, other_costs=owes_the_bank, rescues=True)
    lent, _ = loan(BORROWS, 100_000 / 7 * A_MONTH)
    interest = round((40_000 - LEFT) * 0.02)
    rows = [row for row in of_the_bank(evenings) if row[1] == "loan"]
    assert rows == [
        (7, "loan", "bank/line-taken/2026-01-12", 40_000 - LEFT),
        (10, "loan", "bank/line-taken/2026-01-15", interest),
        (10, "loan", "bank/new-loan/2026-01-15", lent),
    ]
    assert evenings[9].payable_cents == wages(7, 7)
    assert evenings[10].payable_cents == 0
    assert evenings[10].cash_cents == lent - wages(7, 7)
    back = [row for row in of_the_bank(evenings) if "line-back" in row[2] and row[1] == "payment"]
    open_then = 40_000 - LEFT + interest
    assert lent - wages(7, 7) - CUSHION > open_then
    assert back == [(11, "payment", "bank/line-back/2026-01-16", open_then)]


# --- A run with it is a run like any other ---


TAKEN = "bank/line-taken/"


def open_by_the_records(result: RunResult) -> list[int]:
    """What is open on the line each evening, by the lines that the store's records show."""
    by_day: Counter[date] = Counter()
    for row in result.observed.postings:
        if row.reference.startswith(TAKEN):
            by_day[row.day] += row.cents
        elif row.reference.startswith("bank/line-back/") and row.kind == "payment":
            by_day[row.day] -= row.cents
    return list(accumulate(by_day[row.day] for row in result.observed.cash))


def everything_adds_up(scenario: StoreScenario, result: RunResult, rule: CreditLine) -> list[int]:
    """The books, the bank and what is owed on every evening. Says what is open on each."""
    assert reconcile(result.observed, result.hidden) == ()
    the_money_adds_up(result, scenario.source["resolved"]["opening_cash_cents"])
    # The money is moved once an evening.
    names = [r.reference for r in result.observed.postings if r.reference.startswith(TAKEN)]
    moved = [row.day for row in result.observed.postings if row.reference.startswith(TAKEN)]
    assert names == [f"{TAKEN}{day}" for day in moved] and len(set(moved)) == len(moved)
    still_open = open_by_the_records(result)
    assert 0 <= min(still_open) and 0 < max(still_open) <= rule.limit_cents
    # What is owed is all bills less all that was paid of them. What is open on the line is none.
    signs = {"invoice": 1, "payment": -1, "credit": -1}
    owed: Counter[date] = Counter()
    for row in result.observed.postings:
        owed[row.day] += signs.get(row.kind, 0) * row.cents
    evenings = result.observed.cash
    assert [row.payable_cents for row in evenings] == list(
        accumulate(owed[row.day] for row in evenings)
    )
    # And no bill is paid before its day: the line is for what is due.
    due = {row.reference: row.due_day for row in result.observed.postings if row.kind == "invoice"}
    assert all(
        row.day >= due[row.reference] for row in result.observed.postings if row.kind == "payment"
    )
    # The interest is billed on what was open that morning, on one day of the month.
    before = zip((row.day for row in evenings), [0, *still_open], strict=False)
    billed = {
        row.day: row.cents
        for row in result.observed.postings
        if row.kind == "invoice" and row.reference.startswith("bank/line/")
    }
    assert billed == {
        day: cents
        for day, was in before
        if day.day == rule.billing_day and (cents := round(was * rule.yearly_interest / 12))
    }
    assert billed
    return still_open


@pytest.mark.parametrize(("index", "options", "days"), USES, ids=IDS)
def test_the_books_the_bank_and_what_is_owed_agree_every_evening(
    index: int, options: WorldOptions, days: int
) -> None:
    scenario = store_at(index, options, days)
    rule = CreditLine(**scenario.source["resolved"]["credit_line"])
    everything_adds_up(scenario, lived(index, options, days), rule)


@pytest.mark.parametrize(("index", "options", "days"), USES, ids=IDS)
def test_they_agree_too_when_much_goes_back(
    index: int, options: WorldOptions, days: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    """These two shops never have their cushion again once they are short. An owner who keeps
    nothing pays back whatever the till brings."""
    says = store_at(index, options, days).source["resolved"]["credit_line"]
    rule = CreditLine(**(says | {"keeps_weeks": 0.0}))
    monkeypatch.setattr(assembly_back_office, "credit_line", lambda *_, **__: rule)
    scenario = world_store(SEED, index, MONDAY, days, options)
    result = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    still_open = everything_adds_up(scenario, result, rule)
    assert any(now < was for was, now in pairwise(still_open))


@pytest.mark.parametrize(("index", "options", "days"), USES, ids=IDS)
def test_the_same_run_twice_is_the_same_and_a_shorter_one_is_its_start(
    index: int, options: WorldOptions, days: int
) -> None:
    result, less = lived(index, options, days), days - 7
    one, two = (live(index, options, less) for _ in range(2))
    assert one == two and any(open_by_the_records(one))
    name, last = store_at(index, options, days).store.store_id, MONDAY + (less - 1) * DAY
    rows = [rows_of(run, name, last) for run in (one, result)]
    # A run can only say who came back for a markdown while it lasted.
    for part in rows:
        part["waiting_shoppers"] = [
            replace(row, came_back_day=None) for row in part["waiting_shoppers"]
        ]
    assert rows[0] == rows[1]


def test_no_two_stores_and_no_two_effects_share_its_dice() -> None:
    # Without season_orders: the shops of a brand share the days of its book on purpose, and the
    # audit's list of what is shared does not have that yet.
    made = dice.dice_of_stores(SEED, 5, 40, MONDAY, replace(ALL, season_orders=False))
    assert dice.shared_by_stores(made, SEED) == {}
    assert dice.used_in_two_places(made) == {}
    assert all(any(name.startswith("credit-line-v1/") for name in names) for names in made)


# --- What is hidden ---


# The name of the setting, and of each number that it draws.
SAYS_IT = ("credit_line", "credit-line", *(field.name for field in fields(CreditLine)))


def test_a_store_shows_what_its_bank_would_and_nothing_about_the_line(tmp_path: Path) -> None:
    """The limit, the habit and who has a line are in the manifest alone. With it a store's records
    have more lines of kinds that they had before, all of them about the bank."""
    schemas, bank_lines = [], []
    for number, (name, options) in enumerate((("one", ON), ("two", OFF))):
        run_dir = make_dataset(Settings(SEED, 4, 100, MONDAY, options), name, tmp_path)
        exported = export_run(run_dir, tmp_path / f"export-{number}")
        # A clean export of a run is what a store could give us, and the audit's own look agrees.
        seen = Export(exported)
        for look in (words_from_the_hidden_layer, the_cash_explains_itself):
            assert look(seen).verdict == "holds"
        manifest = json.loads((run_dir / "manifest.json").read_text("utf-8"))
        stores = [store["source"] for store in manifest["scenario"]["stores"]]
        assert {store["options"]["credit_line"] for store in stores} == {options.credit_line}
        rules = [store["resolved"].get("credit_line") for store in stores]
        assert any(rules) is options.credit_line
        limits = [rule["limit_cents"] for rule in rules if rule]
        tables = {}
        for path in sorted(p for top in (run_dir / "observed", exported) for p in top.rglob("*")):
            if path.is_dir():
                continue
            if path.suffix != ".parquet":
                text = path.read_text(encoding="utf-8")
                assert not any(word in text for word in SAYS_IT), path
                assert not any(str(limit) in text for limit in limits), path
                continue
            table = pl.read_parquet(path)
            for column in table.columns:
                assert not any(word in column for word in SAYS_IT), (path, column)
            for column in table.select(pl.col(pl.String)).columns:
                texts = table[column].drop_nulls()
                assert not any(texts.str.contains(word).any() for word in SAYS_IT), (path, column)
            for column in table.select(pl.selectors.integer()).columns:
                assert not table[column].is_in(limits).any(), (path, column)
            tables[f"{path.is_relative_to(exported)}/{path.name}"] = table.schema
        schemas.append(tables)
        lines = pl.read_parquet(run_dir / "observed" / "synthetic_observed_postings.parquet")
        about = pl.col("reference").str.extract(r"^(bank/line[a-z-]*)/")
        bank_lines.append(
            set(lines.with_columns(about=about).drop_nulls("about")["kind", "about"].rows())
        )
    assert schemas[0] == schemas[1] and schemas[0]
    assert bank_lines == [
        {
            ("loan", "bank/line-taken"),
            ("invoice", "bank/line"),
            ("payment", "bank/line"),
        },
        set(),
    ]
    assert not [name for name in FEATURE_ALLOWLIST if "credit_line" in name]


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]
WITH_IT = [*SMALL_RUN, "--fixed-costs", "--owner-pay", "--credit-line"]


def test_the_command_takes_it_and_makes_the_same_files_twice(tmp_path: Path) -> None:
    on = parse(WITH_IT)
    assert on.settings.options == ON
    assert on.run_id == default_run_id(on.settings) and "credit-line" in on.run_id
    # --check-repeat makes the second one in a fresh Python.
    assert main([*WITH_IT, "--check-repeat", "--out", str(tmp_path)]) == 0
