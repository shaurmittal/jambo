"""Suppliers whose bills can be wrong (ml/docs/world/COMMITMENTS.md).

Without supplier_bills every bill is for exactly what came at the price agreed. With it, each
supplier has a habit of its own: now and then a bill has a unit too many or a price too high. The
store owes the whole bill, pays only the part it does not dispute, and waits for a credit that may
never come.
"""

import json
from collections import Counter, defaultdict
from dataclasses import asdict, dataclass, fields, replace
from datetime import date, timedelta
from functools import cache
from pathlib import Path

import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import (
    WrittenView,
    days_from,
    rows_of,
    sends_everything,
    small_office,
    units_that_came,
)

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import NET_DAYS
from jambo_ml.simulate.core.clock import local_day
from jambo_ml.simulate.core.interfaces import Evening
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.observed import (
    ObservedLog,
    ObservedOrder,
    ObservedPosting,
    ObservedReceipt,
)
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.billing import BillingRules, billing_rules
from jambo_ml.simulate.world.buying import Buyer
from jambo_ml.simulate.world.fixed_costs import COMES_FIRST
from jambo_ml.simulate.world.receiving import review_receipts

SEED = 42
MONDAY = date(2026, 1, 5)
HALF_YEAR = 180
DAY = timedelta(days=1)
# With seed 42: store 2 orders a lot, and store 10 also takes a carton in January.
STORES = (2, 10)

COMMON = WorldOptions()
BILLS = WorldOptions(supplier_bills=True)
BOTH = WorldOptions(supplier_bills=True, cartons=True)


@cache
def lived(index: int, options: WorldOptions = BILLS, days: int = HALF_YEAR) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


@dataclass(frozen=True)
class Bill:
    """One bill next to what it should have been, with all that was posted about it."""

    invoice: ObservedPosting
    order: ObservedOrder
    receipt: ObservedReceipt
    came: int
    payments: list[ObservedPosting]
    credits: list[ObservedPosting]

    @property
    def agreed_cents(self) -> int:
        return self.came * self.order.unit_cost_cents

    @property
    def too_much(self) -> int:
        return self.invoice.cents - self.agreed_cents


def bills_of(result: RunResult) -> list[Bill]:
    """Every bill of a one-store run. A delivery that brought nothing has none."""
    observed = result.observed
    orders = {row.order_id: row for row in observed.purchase_orders}
    came = units_that_came(result, observed.stores[0].store_id)
    about: dict[tuple[str, str], list[ObservedPosting]] = defaultdict(list)
    for row in observed.postings:
        about[row.kind, row.reference].append(row)
    bills = []
    for receipt in observed.receipts:
        order = orders[receipt.order_id]
        reference = f"{order.supplier_id}/receipt/{receipt.delivery_id}"
        invoices = about.pop(("invoice", reference), [])
        assert len(invoices) == (came[receipt.delivery_id] > 0)
        for invoice in invoices:
            payments, credits = (about.pop((k, reference), []) for k in ("payment", "credit"))
            bills.append(
                Bill(invoice, order, receipt, came[receipt.delivery_id], payments, credits)
            )
    # Nothing was posted about a bill that does not exist. Rent and wages are of no supplier.
    others = [key for key in about if not key[1].startswith(COMES_FIRST)]
    assert not [key for key in others if key[0] in ("invoice", "payment", "credit")]
    return bills


# --- Switched off ---


def test_switched_off_a_small_world_is_the_one_it_was(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody made a bill")

    for name in ("billing_rules", "bill_for_receipt", "scheduled_credit"):
        monkeypatch.setattr(assembly_back_office, name, never)
    assert COMMON.supplier_bills is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, COMMON), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    assert "billing_rules" not in world_store(SEED, 0, MONDAY, 1).source["resolved"]


# --- Switched on: the bills ---


@pytest.mark.parametrize("options", [BILLS, BOTH])
def test_a_bill_is_right_or_wrong_in_the_way_of_its_supplier(options: WorldOptions) -> None:
    wrong: Counter[str] = Counter()
    for index in STORES:
        for bill in bills_of(lived(index, options)):
            cost = bill.order.unit_cost_cents
            a_unit_more, a_higher_price = cost, bill.came * max(1, (cost + 10) // 20)
            ways = {
                "none": set(),
                "quantity": {a_unit_more},
                "price": {a_higher_price},
                "mixed": {a_unit_more, a_higher_price},
            }
            kind = billing_rules(SEED, bill.order.supplier_id).error
            assert bill.too_much in {0} | ways[kind]
            wrong[kind] += bill.too_much > 0
            wrong["right"] += bill.too_much == 0
    assert wrong["right"] > 20 * sum(wrong[kind] for kind in ways) > 100


@pytest.mark.parametrize("options", [BILLS, BOTH])
def test_a_credit_is_for_the_whole_mistake_and_comes_when_the_supplier_is_ready(
    options: WorldOptions,
) -> None:
    credited = disputed = 0
    for index in STORES:
        last_day = MONDAY + (HALF_YEAR - 1) * DAY
        for bill in bills_of(lived(index, options)):
            rules = billing_rules(SEED, bill.order.supplier_id)
            ready = bill.invoice.day + rules.credit_days * DAY
            if not bill.too_much:
                assert not bill.credits
                continue
            assert [(row.cents, row.day) for row in bill.credits] in (
                [],
                [(bill.too_much, ready)],
            )
            if rules.credit_probability == 1 and ready <= last_day:
                assert bill.credits
            credited += len(bill.credits)
            disputed += not bill.credits
    assert credited > 5 and disputed > 0


@pytest.mark.parametrize("options", [BILLS, BOTH])
def test_only_the_part_that_is_not_disputed_is_paid_and_not_before_it_is_due(
    options: WorldOptions,
) -> None:
    paid = 0
    for index in STORES:
        for bill in bills_of(lived(index, options)):
            assert [row.cents for row in bill.payments] in ([], [bill.agreed_cents])
            assert all(row.day >= bill.invoice.due_day for row in bill.payments)
            paid += bool(bill.payments and bill.too_much)
    assert paid > 5


@pytest.mark.parametrize("options", [BILLS, BOTH])
@pytest.mark.parametrize("index", STORES)
def test_the_money_and_the_stock_add_up_at_every_close(index: int, options: WorldOptions) -> None:
    result = lived(index, options)
    assert reconcile(result.observed, result.hidden) == ()
    (settings,) = result.manifest.scenario["stores"]
    cash, owed = settings["source"]["resolved"]["opening_cash_cents"], 0
    sold: Counter[date] = Counter()
    for sale in result.observed.sales:
        sold[local_day(sale.available_at, settings["timezone"])] += sale.paid_cents
    posted: dict[str, Counter[date]] = defaultdict(Counter)
    for row in result.observed.postings:
        posted[row.kind][row.day] += row.cents
    assert posted["credit"]
    for row in result.observed.cash:
        assert posted["sale"][row.day] == sold[row.day]
        cash += sold[row.day] - posted["refund"][row.day] - posted["payment"][row.day]
        owed += posted["invoice"][row.day]
        owed -= posted["payment"][row.day] + posted["credit"][row.day]
        assert (row.cash_cents, row.payable_cents) == (cash, owed)
        assert owed >= 0

    # What is owed at the end is what is not paid yet, and what no supplier has credited.
    bills = bills_of(result)
    unpaid = sum(bill.agreed_cents for bill in bills if not bill.payments)
    held = sum(bill.too_much for bill in bills if not bill.credits)
    assert held > 0
    assert owed == unpaid + held


@pytest.mark.parametrize("index", STORES)
def test_until_the_first_wrong_bill_nothing_is_different(index: int) -> None:
    result, usual = lived(index), lived(index, COMMON)
    before = min(bill.invoice.day for bill in bills_of(result) if bill.too_much) - DAY
    name = f"store-{index}"
    rows = rows_of(result, name, before)
    assert rows == rows_of(usual, name, before)
    assert rows["sales"] and rows["purchase_orders"]
    assert not any(bill.too_much for bill in bills_of(usual))


def test_a_wrong_bill_is_not_a_wrong_delivery() -> None:
    """Whatever the bill says, the units on the shelf and on the record are those that came."""
    result = lived(2)
    wrong = {bill.receipt.event_id for bill in bills_of(result) if bill.too_much}
    typed_wrong = {row.observed_event_id for row in result.hidden.receipt_errors}
    assert wrong - typed_wrong
    planned = {row.delivery_id: row.units_to_receive for row in result.hidden.delivery_plans}
    for bill in bills_of(result):
        assert bill.came == planned[bill.receipt.delivery_id]


# --- Switched on: one bill at a time ---


def office_with(
    monkeypatch: pytest.MonkeyPatch, rules: BillingRules, days: int, cash: dict[int, int]
) -> list[Evening]:
    """Evenings of a store with one item. It orders one pack, which all comes on time.

    cash puts the bank at an amount before the close of a day, by the number of the day.
    """
    monkeypatch.setattr(assembly_back_office, "deliveries", sends_everything)
    monkeypatch.setattr(assembly_back_office, "buyer", lambda *_, **__: Buyer(1, 0, 1, 0))
    monkeypatch.setattr(assembly_back_office, "billing_rules", lambda *_, **__: rules)
    office, _ = small_office(launch=MONDAY + 5 * DAY, pack_limit=1, supplier_bills=True)
    evenings = []
    for number, day in enumerate(days_from(MONDAY, days)):
        office.morning(day, WrittenView())
        if number in cash:
            office.book.cash_cents = cash[number]
        evenings.append(office.evening(day, WrittenView()))
    return evenings


def lead_of(evenings: list[Evening]) -> int:
    """The number of the day on which the one bill came."""
    (day,) = [
        n for n, evening in enumerate(evenings) for p in evening.postings if p.kind == "invoice"
    ]
    return day


def test_a_mistake_that_is_never_credited_stays_owed_and_is_never_paid(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # One unit at 1000 cents came, and the bill says two.
    evenings = office_with(monkeypatch, BillingRules("quantity", 1, 0, 0), 80, {})
    came = lead_of(evenings)
    due = came + NET_DAYS
    assert [e.payable_cents for e in evenings[came : due + 5]] == [2000] * NET_DAYS + [1000] * 5
    assert evenings[-1].payable_cents == 1000
    kinds = [(n, p.kind, p.cents) for n, e in enumerate(evenings) for p in e.postings]
    assert kinds == [(came, "invoice", 2000), (due, "payment", 1000)]


@pytest.mark.parametrize("wait", [0, 7, 45])
def test_a_credit_clears_the_mistake_before_or_after_the_bill_is_paid(
    monkeypatch: pytest.MonkeyPatch, wait: int
) -> None:
    evenings = office_with(monkeypatch, BillingRules("price", 1, 1, wait), 80, {})
    came = lead_of(evenings)
    postings = {
        (n, p.kind, p.cents, p.reference) for n, e in enumerate(evenings) for p in e.postings
    }
    ((_, _, _, reference),) = [row for row in postings if row[1] == "invoice"]
    assert postings == {
        (came, "invoice", 1050, reference),
        (came + wait, "credit", 50, reference),
        (came + NET_DAYS, "payment", 1000, reference),
    }
    assert evenings[-1].payable_cents == 0
    # A credit is no money. Only the payment leaves the bank.
    assert evenings[-1].cash_cents == evenings[0].cash_cents - 1000


def test_the_cash_has_to_cover_the_undisputed_part_and_no_more(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    rules = BillingRules("quantity", 1, 0, 0)
    due = lead_of(office_with(monkeypatch, rules, 40, {})) + NET_DAYS
    short_then_enough = {due: 999, due + 2: 1000}
    evenings = office_with(monkeypatch, rules, due + 4, short_then_enough)
    assert [e.cash_cents for e in evenings[due:]] == [999, 999, 0, 0]


# --- What is hidden and what is not ---


@pytest.mark.parametrize("options", [BILLS, BOTH])
def test_a_credit_that_is_still_to_come_does_not_show(options: WorldOptions) -> None:
    for index in STORES:
        name, short = f"store-{index}", lived(index, options, 60)
        assert rows_of(short, name) == rows_of(lived(index, options), name, MONDAY + 59 * DAY)


def test_the_store_can_find_every_wrong_bill_in_its_own_records() -> None:
    """The bill, the order and the receipt are all visible. Comparing them is enough."""
    result = lived(2)
    observed = result.observed
    flagged = {
        flag.delivery_id: flag
        for flag in review_receipts(
            observed.purchase_orders,
            observed.receipts,
            observed.postings,
            as_of=observed.cash[-1].available_at,
        )
    }
    typed_right = {
        bill.receipt.delivery_id: bill.too_much
        for bill in bills_of(result)
        if bill.receipt.received_units == bill.came
    }
    assert sum(cents > 0 for cents in typed_right.values()) > 5
    for delivery, cents in typed_right.items():
        assert (delivery in flagged) == (cents > 0)
        if cents:
            assert flagged[delivery].difference_cents == cents


def test_the_suppliers_habits_are_in_the_manifest_and_not_in_what_the_store_sees() -> None:
    result = lived(2)
    (settings,) = result.manifest.scenario["stores"]
    source = settings["source"]
    assert source["options"]["supplier_bills"] is True
    rules = source["resolved"]["billing_rules"]
    assert rules == {
        name: asdict(billing_rules(SEED, name)) for name in source["resolved"]["supplier_terms"]
    }
    assert json.loads(json.dumps(rules)) == rules
    assert "undisputed" in source["interim"]["payment_rule"]
    assert "undisputed" not in world_store(SEED, 2, MONDAY, 1).source["interim"]["payment_rule"]

    columns = {column for table in EXPORTED.values() for column in table}
    usual = lived(2, COMMON).observed
    for table in fields(ObservedLog):
        rows = [row for log in (usual, result.observed) for row in getattr(log, table.name)]
        # Without supplier_stock no supplier says why it calls off an order, and without
        # owner_hears or an adviser there is no request book and no advice. Without staff_roster
        # there are no shifts.
        may_be_empty = ("supplier_answers", "price_list_changes", "write_offs")
        may_be_empty += ("request_notes", "advice_given")
        assert len({type(row) for row in rows}) == (
            table.name
            not in (*may_be_empty, "shifts", "supplier_offers", "brand_deals", "passed_over")
        )
        columns |= {column.name for row in rows[:1] for column in fields(row)}
    assert not columns & {field.name for field in fields(BillingRules)}
    assert {row.kind for row in result.observed.postings} - {
        row.kind for row in usual.postings
    } == {"credit"}


def test_a_store_without_an_owner_has_no_bills() -> None:
    source = world_store(SEED, 0, MONDAY, 1, replace(BILLS, buying=False)).source
    assert "billing_rules" not in source["resolved"]


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_alone_and_with_cartons() -> None:
    usual = default_run_id(parse(SMALL_RUN).settings)
    alone, both = (parse([*SMALL_RUN, "--supplier-bills", *more]) for more in ([], ["--cartons"]))
    assert (alone.settings.options, both.settings.options) == (BILLS, BOTH)
    assert alone.run_id == f"{usual}-with-supplier-bills"
    assert both.run_id == f"{usual}-with-cartons-with-supplier-bills"


@pytest.mark.parametrize("more", [[], ["--cartons"]])
def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path, more: list[str]) -> None:
    # --check-repeat makes the second one in a fresh Python.
    arguments = [*SMALL_RUN, "--supplier-bills", *more, "--check-repeat", "--out", str(tmp_path)]
    assert main(arguments) == 0
