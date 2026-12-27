"""Bills and credits by a supplier's own habits (billing.py)."""

from collections import Counter, defaultdict
from collections.abc import Iterator
from dataclasses import dataclass, replace
from datetime import date, timedelta
from functools import cache
from statistics import fmean

import pytest

from jambo_ml.simulate.world.billing import (
    BillingRules,
    BillLine,
    InvoiceMatch,
    bill_for_receipt,
    billing_rules,
    scheduled_credit,
)
from jambo_ml.simulate.world.commitments import PurchaseLedger
from jambo_ml.simulate.world.finance import Posting
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.supplier_habits import SupplierHabits, supplier_habits
from jambo_ml.simulate.world.supply import Fulfillment, Order

MONDAY = date(2026, 1, 5)
HABITS = supplier_habits(42, "maker")
# Always wrong and always credited, so that each habit can be looked at by itself.
WRONG = BillingRules("mixed", 1, 1, 14)


@dataclass(frozen=True)
class Billed:
    supplier: str
    order: Order
    event: Fulfillment
    bill: BillLine
    match: InvoiceMatch
    invoice: Posting
    credit: Posting | None
    book: PurchaseLedger


def billed(
    name: str,
    n: int,
    rules: BillingRules,
    habits: SupplierHabits | None,
    *,
    units: int = 0,
    cost: int = 0,
) -> Billed:
    """One box with its bill, settled in books of its own."""
    units, cost = units or 1 + n % 24, cost or 500 + n * 37 % 11_500
    order = Order(f"po-{name}-{n}", "s/boot", MONDAY, units, Terms(cost))
    event = Fulfillment(f"{order.order_id}/final", order.promised, units, 0)
    bill = bill_for_receipt(42, name, order, event, rules=rules, habits=habits)
    assert bill is not None
    book = PurchaseLedger("s", "USD")
    book.accept(order, name, net_days=30)
    invoice = book.settle(order.order_id, event, day=event.due, bill=bill)
    assert invoice is not None
    match = book.invoice_match(invoice.reference)
    credit = scheduled_credit(42, invoice, match, rules=rules, habits=habits)
    return Billed(name, order, event, bill, match, invoice, credit, book)


def a_year(own_habits: bool) -> Iterator[Billed]:
    """150 bills from each of 200 suppliers."""
    for supplier in range(200):
        name = f"supplier-{supplier}"
        habits = supplier_habits(42, name) if own_habits else None
        rules = billing_rules(42, name, habits=habits)
        for n in range(150):
            yield billed(name, n, rules, habits)


@cache
def with_habits() -> list[Billed]:
    return list(a_year(own_habits=True))


@cache
def without_habits() -> list[Billed]:
    return list(a_year(own_habits=False))


def many(habits: SupplierHabits, rules: BillingRules = WRONG, **box: int) -> list[Billed]:
    return [billed("maker", n, rules, habits, **box) for n in range(3000)]


# --- What must always hold ---


def test_the_books_add_up_after_every_bill_and_credit() -> None:
    for row in with_habits():
        cents = (row.bill.units, row.bill.unit_cents, row.match.billed_cents)
        assert all(type(value) is int and value >= 1 for value in cents)
        too_much = row.match.difference_cents
        assert row.book.held_cents(row.invoice.reference) == max(0, too_much)
        # The part that is not disputed is always something, so it can always be paid.
        due = row.book.payable_cents(row.invoice.reference)
        assert due == min(row.match.billed_cents, row.match.expected_cents) > 0
        assert row.book.on_order("s/boot") == 0
        if row.credit is None:
            continue
        assert type(row.credit.cents) is int and 1 <= row.credit.cents <= too_much
        assert row.credit.day >= row.invoice.day


def test_a_credit_can_be_posted_and_leaves_what_was_not_credited() -> None:
    for n in range(500):
        row = billed("maker", n, WRONG, HABITS)
        if row.credit is None:
            continue
        row.book.post(row.credit)
        left = row.match.difference_cents - row.credit.cents
        assert row.book.held_cents(row.invoice.reference) == left
        assert row.book.payable_cents(row.invoice.reference) == row.match.expected_cents


def test_a_bill_that_is_too_low_gets_no_credit() -> None:
    low = many(replace(HABITS, undercharge_share=1.0))
    assert all(row.match.difference_cents < 0 and row.credit is None for row in low)


def test_the_smallest_box_at_the_smallest_price_still_has_a_bill() -> None:
    for under in (0.0, 1.0):
        habits = replace(HABITS, undercharge_share=under)
        for units, cost in ((1, 1), (1, 2), (2, 1), (1, 500)):
            for row in many(habits, units=units, cost=cost)[:300]:
                assert row.bill.units >= 1 and row.bill.unit_cents >= 1
                assert (row.match.difference_cents > 0) == (under == 0)


def test_a_bill_is_the_same_whatever_was_asked_before() -> None:
    supplier_habits.cache_clear()
    for row in reversed(with_habits()):
        habits = supplier_habits(42, row.supplier)
        rules = billing_rules(42, row.supplier, habits=habits)
        bill = bill_for_receipt(42, row.supplier, row.order, row.event, rules=rules, habits=habits)
        credit = scheduled_credit(42, row.invoice, row.match, rules=rules, habits=habits)
        assert (bill, credit) == (row.bill, row.credit)


def test_a_box_with_nothing_in_it_has_no_bill() -> None:
    order = Order("po", "s/boot", MONDAY, 10, Terms(500))
    nothing = Fulfillment("po/final", order.promised, 0, 10)
    assert bill_for_receipt(42, "maker", order, nothing, rules=WRONG, habits=HABITS) is None


# --- Each habit does what it says ---


def test_the_rules_are_the_suppliers_own() -> None:
    for n in range(200):
        habits = supplier_habits(42, f"supplier-{n}")
        rules = billing_rules(42, f"supplier-{n}", habits=habits)
        assert rules.error == "mixed"
        assert rules.error_probability == habits.bill_error_probability
        assert rules.credit_probability == habits.credit_probability
        assert abs(rules.credit_days - habits.credit_days) <= 0.5


@pytest.mark.parametrize("p", [0.2, 0.7])
def test_each_thing_happens_as_often_as_the_habit_says(p: float) -> None:
    def share(rows: list[Billed], happened: str) -> float:
        return fmean(bool(getattr(row.match, happened)) for row in rows)

    exact = replace(WRONG, error_probability=p)
    assert share(many(HABITS, exact), "needs_review") == pytest.approx(p, abs=0.03)
    units = many(replace(HABITS, unit_error_share=p, undercharge_share=0.0))
    assert share(units, "quantity_difference") == pytest.approx(p, abs=0.03)
    low = many(replace(HABITS, undercharge_share=p))
    assert fmean(row.match.difference_cents < 0 for row in low) == pytest.approx(p, abs=0.03)
    dear = replace(HABITS, undercharge_share=0.0)
    credited = many(dear, replace(WRONG, credit_probability=p))
    assert fmean(row.credit is not None for row in credited) == pytest.approx(p, abs=0.03)
    part = many(replace(dear, part_credit_probability=p))
    less = [row.credit and row.credit.cents < row.match.difference_cents for row in part]
    assert fmean(map(bool, less)) == pytest.approx(p, abs=0.03)


def test_wrong_units_and_prices_stay_within_the_suppliers_most() -> None:
    habits = replace(HABITS, wrong_units_most=4, wrong_price_most_bps=1000)
    units = {row.match.quantity_difference for row in many(habits, units=12)}
    assert units == {-4, -3, -2, -1, 0, 1, 2, 3, 4}
    # Never more extra units than came, and always at least one unit on the bill.
    small = {row.match.quantity_difference for row in many(habits, units=2)}
    assert small == {-1, 0, 1, 2}
    prices = {row.match.price_difference_cents for row in many(habits, cost=10_000)}
    assert len(prices) > 500
    assert min(prices) >= -1000 and max(prices) <= 1000
    assert all(abs(cents) >= 50 for cents in prices if cents)


def test_a_supplier_that_never_errs_sends_exact_bills() -> None:
    for rules in (replace(WRONG, error="none"), replace(WRONG, error_probability=0)):
        assert not any(row.match.needs_review for row in many(HABITS, rules))


def test_a_credit_comes_around_the_usual_day() -> None:
    habits = replace(HABITS, undercharge_share=0.0, credit_spread_days=4.0)
    rules = replace(WRONG, credit_days=30)
    waits = [(row.credit.day - row.invoice.day).days for row in many(habits, rules) if row.credit]
    assert fmean(waits) == pytest.approx(30, abs=0.5)
    assert len(set(waits)) > 15
    assert fmean(abs(wait - 30) <= 4 for wait in waits) > 0.6
    # Without any spread it is today's exact wait.
    exact = many(replace(habits, credit_spread_days=0.0), rules)
    assert {row.credit.day - row.invoice.day for row in exact if row.credit} == {timedelta(days=30)}


# --- The habits the audit found (docs/leak-audit-2026-12-28.md, D and E) ---


def known_after_the_first(rows: list[Billed]) -> float:
    """How often a credit takes exactly as long as its supplier's first one did."""
    waits = defaultdict(list)
    for row in rows:
        if row.credit:
            waits[row.supplier].append((row.credit.day - row.invoice.day).days)
    return fmean(wait == all_[0] for all_ in waits.values() for wait in all_[1:])


def test_the_first_credit_does_not_give_away_the_wait_of_the_next() -> None:
    assert known_after_the_first(without_habits()) == 1.0
    assert known_after_the_first(with_habits()) < 0.15


def test_a_wrong_bill_is_not_one_unit_or_five_percent() -> None:
    def usual(row: Billed) -> bool:
        cost = row.order.terms.unit_cents
        return row.match.difference_cents in (cost, row.event.received * max(1, (cost + 10) // 20))

    before = [row for row in without_habits() if row.match.needs_review]
    after = [row for row in with_habits() if row.match.needs_review]
    assert len(before) > 500 and len(after) > 500
    assert all(usual(row) for row in before)
    assert fmean(usual(row) for row in after) < 0.25
    assert 0.1 < fmean(row.match.difference_cents < 0 for row in after) < 0.4


def test_a_credit_is_not_always_the_whole_overcharge() -> None:
    def in_full(rows: list[Billed]) -> Counter[bool]:
        return Counter(r.credit.cents == r.match.difference_cents for r in rows if r.credit)

    assert in_full(without_habits())[False] == 0
    after = in_full(with_habits())
    assert 0.1 < after[False] / after.total() < 0.35
    parts = {
        round(row.credit.cents / row.match.difference_cents, 2)
        for row in with_habits()
        if row.credit
    }
    assert len(parts) > 40
