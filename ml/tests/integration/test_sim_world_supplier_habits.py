"""Suppliers with habits of their own, with supplier_habits (ml/docs/world/SUPPLIER-HABITS.md).

Without it every supplier is late equally often, splits orders equally often, gives 30 days to pay
and makes the same two mistakes on its bills. With it each supplier draws its own. The world draws
them and uses most of them. These tests hold the runtime to its part: it asks for them everywhere,
pays by them, and keeps the books right when a bill is too low or a credit covers only a part.
"""

import json
from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import asdict, fields, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import pytest
from test_sim_world_cartons import lines_of
from test_sim_world_cartons import lived as lived_with_cartons
from test_sim_world_collections import PROPOSED
from test_sim_world_quarter import (
    WrittenView,
    days_from,
    rows_of,
    small_office,
)
from test_sim_world_supplier_bills import bills_of

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_buying_rules import BUYING_RULES
from jambo_ml.simulate.core.clock import local_day
from jambo_ml.simulate.core.interfaces import Evening
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import EXPORTED
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.observed import ObservedLog
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.billing import billing_rules
from jambo_ml.simulate.world.buying import Buyer
from jambo_ml.simulate.world.cartons import carton_offer
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.network import deliveries
from jambo_ml.simulate.world.supplier_habits import SupplierHabits, supplier_habits
from jambo_ml.simulate.world.supply import Order

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
HALF_YEAR = 180

OFF = WorldOptions()
ON = WorldOptions(supplier_habits=True)
BILLS = WorldOptions(supplier_habits=True, supplier_bills=True)
WITH_CARTONS = WorldOptions(supplier_habits=True, supplier_bills=True, cartons=True)
ALL = replace(PROPOSED, owner_habits=True, supplier_habits=True)
# With seed 42: store 2 orders a lot, and store 12 also takes two cartons in its first half year.
STORES = (2, 12)
CARTON_STORES = (0, 6, 12, 20)


def source(index: int, options: WorldOptions = ON) -> Mapping[str, object]:
    return world_store(SEED, index, MONDAY, 1, options).source


@lru_cache(maxsize=8)  # a run of half a year is large
def lived(index: int, options: WorldOptions = BILLS, days: int = HALF_YEAR) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


# --- Switched off ---


def test_switched_off_nobody_draws_a_suppliers_habits(monkeypatch: pytest.MonkeyPatch) -> None:
    # That the rows are the ones they were is in test_sim_world_owner_habits.py.
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked about a supplier's habits")

    monkeypatch.setattr(assembly_back_office, "supplier_habits", never)
    assert OFF.supplier_habits is False
    says = source(0, replace(PROPOSED, collections=True))
    assert "supplier_habits" not in says["resolved"]
    assert says["interim"]["net_days"] == 30


def test_switched_off_a_carton_is_promised_when_it_always_was() -> None:
    compared = 0
    for index in range(20):
        office = world_store(SEED, index, MONDAY, 1, PROPOSED).back_office
        for offer in set(office.carton_offers.values()):
            sizes = {variant for variant, _ in offer.contents}
            rows = [row for row in office.rows if row.variant_id in sizes]
            assert offer == carton_offer(SEED, rows)
            compared += 1
    assert compared > 200


# --- Written down ---


@pytest.mark.parametrize("options", [ON, BILLS, ALL], ids=["alone", "bills", "with everything"])
def test_the_manifest_has_every_number_the_suppliers_drew(options: WorldOptions) -> None:
    for index in range(12):
        says = source(index, options)
        resolved = says["resolved"]
        habits = resolved["supplier_habits"]
        assert habits == {
            name: asdict(supplier_habits(SEED, name)) for name in resolved["supplier_terms"]
        }
        assert json.loads(json.dumps(habits)) == habits
        for name, terms in resolved["supplier_terms"].items():
            assert terms["lead_days"] == habits[name]["lead_days"]
            # A small store still gets the pack split into equal parts.
            assert habits[name]["pack"] % terms["pack"] == 0
        assert says["interim"]["net_days"] == {
            name: drawn["net_days"] for name, drawn in habits.items()
        }
        if options.supplier_bills:
            assert resolved["billing_rules"] == {
                name: asdict(billing_rules(SEED, name, habits=supplier_habits(SEED, name)))
                for name in habits
            }
        assert ("low_bill_rule" in says["interim"]) is options.supplier_bills


@pytest.mark.parametrize(
    ("never", "idle"),
    [
        ({"late_probability": 0}, {"late_days"}),
        ({"early_probability": 0}, {"early_days_most"}),
        ({"split_probability": 0}, {"rest_days", "rest_never_probability"}),
        ({"trouble_probability": 0}, {"trouble_cancel_probability"}),
        ({"unit_error_share": 0}, {"wrong_units_most"}),
        (
            {"credit_probability": 0},
            {"part_credit_probability", "credit_days", "credit_spread_days"},
        ),
        (
            {"bill_error_probability": 0},
            {
                "unit_error_share",
                "undercharge_share",
                "wrong_units_most",
                "wrong_price_most_bps",
                "credit_probability",
                "part_credit_probability",
                "credit_days",
                "credit_spread_days",
            },
        ),
    ],
)
def test_the_manifest_leaves_out_what_a_supplier_can_never_do(
    never: Mapping[str, float], idle: set[str], monkeypatch: pytest.MonkeyPatch
) -> None:
    # Nobody draws a chance of exactly 0 from today's ranges, so it is given here.
    own = replace(supplier_habits(SEED, "supplier-1"), **never)
    monkeypatch.setattr(assembly_back_office, "supplier_habits", lambda *_: own)
    for says in source(0, BILLS)["resolved"]["supplier_habits"].values():
        assert {name for name, value in says.items() if value is None} == idle
        assert says == asdict(own) | dict.fromkeys(idle)


def test_a_store_without_an_owner_has_no_suppliers() -> None:
    assert "supplier_habits" not in source(0, replace(BILLS, buying=False))["resolved"]


# --- The habits are used in a run ---


@pytest.mark.parametrize("index", STORES)
def test_what_a_supplier_does_with_an_order_follows_from_its_own_habits(index: int) -> None:
    result = lived(index, ON)
    sent = defaultdict(list)
    for row in result.hidden.delivery_plans:
        sent[row.order_id].append(
            (row.delivery_id, row.arrives_day, row.units_to_receive, row.units_to_cancel)
        )
    terms = source(index)["resolved"]["supplier_terms"]
    early = 0
    for row in result.observed.purchase_orders:
        habits = supplier_habits(SEED, row.supplier_id)
        assert row.promised_day == row.day + habits.lead_days * DAY
        agreed = Terms(row.unit_cost_cents, **terms[row.supplier_id])
        order = Order(row.order_id, row.variant_id, row.day, row.units, agreed)
        events = deliveries(SEED, row.supplier_id, order, habits=habits)
        assert sent[row.order_id] == [
            (event.event_id, event.due, event.received, event.cancelled) for event in events
        ]
        early += events[0].due < row.promised_day
    assert early > 0  # nobody was ever early without habits


@pytest.mark.parametrize("options", [ON, BILLS], ids=["right bills", "bills of its own"])
def test_a_bill_is_due_after_the_suppliers_own_days(options: WorldOptions) -> None:
    given = set()
    for index in STORES:
        for bill in bills_of(lived(index, options)):
            net = supplier_habits(SEED, bill.order.supplier_id).net_days
            assert bill.invoice.due_day == bill.invoice.day + net * DAY
            assert all(row.day >= bill.invoice.due_day for row in bill.payments)
            given.add(net)
    assert len(given) > 1


def test_a_carton_follows_the_suppliers_habits_and_keeps_payment_days_of_its_own() -> None:
    taken_orders = 0
    for index in CARTON_STORES:
        result, orders = lived_with_cartons(index, WITH_CARTONS, HALF_YEAR)
        plans = defaultdict(list)
        for row in result.hidden.delivery_plans:
            plans[row.order_id].append(
                (
                    row.delivery_id.removeprefix(row.order_id),
                    row.arrives_day,
                    row.units_to_receive,
                    row.units_to_cancel,
                )
            )
        due = {b.order.order_id: b.invoice.due_day - b.invoice.day for b in bills_of(result)}
        for taken in orders:
            offer = taken.quote.offer
            habits = supplier_habits(SEED, offer.supplier_id)
            assert offer.lead_days == habits.lead_days
            first = offer.contents[0][0]
            box = Order(
                f"carton/{taken.day}/{offer.supplier_id}/{first}",
                first,
                taken.day,
                taken.quote.cartons,
                Terms(1, 1, offer.minimum_cartons, offer.lead_days),
            )
            events = deliveries(SEED, offer.supplier_id, box, habits=habits)
            each = dict(offer.contents)
            for variant, line in lines_of(result, taken).items():
                assert plans[line.order_id] == [
                    (
                        event.event_id.removeprefix(box.order_id),
                        event.due,
                        event.received * each[variant],
                        event.cancelled * each[variant],
                    )
                    for event in events
                ]
                if line.order_id in due:
                    assert due[line.order_id] == offer.net_days * DAY
            taken_orders += 1
    assert taken_orders > 3


# --- One bill at a time ---

# A supplier that does nothing special: one unit comes after 7 days, on time, with a right bill.
PLAIN = SupplierHabits(
    lead_days=7,
    pack=1,
    net_days=30,
    late_probability=0,
    late_days=5,
    early_probability=0,
    early_days_most=1,
    split_probability=0,
    rest_days=5,
    rest_never_probability=0,
    cancel_probability=0,
    trouble_probability=0,
    trouble_cancel_probability=0,
    bill_error_probability=0,
    unit_error_share=0,
    undercharge_share=0,
    wrong_units_most=1,
    wrong_price_most_bps=2000,
    credit_probability=0,
    part_credit_probability=0,
    credit_days=0,
    credit_spread_days=0,
)
COST = 1000  # what small_office pays for the one unit it buys


def evenings_with(
    monkeypatch: pytest.MonkeyPatch, days: int = 120, cash: Mapping[int, int] = {}, **habits: object
) -> list[Evening]:
    """Evenings of a store that buys one unit from a supplier with these habits.

    cash puts the bank at an amount before the close of a day, by the number of the day.
    """
    monkeypatch.setattr(
        assembly_back_office, "supplier_habits", lambda *_: replace(PLAIN, **habits)
    )
    monkeypatch.setattr(assembly_back_office, "buyer", lambda *_, **__: Buyer(1, 0, 1, 0))
    office, _ = small_office(launch=MONDAY + 5 * DAY, supplier_bills=True, supplier_habits=True)
    evenings = []
    for number, day in enumerate(days_from(MONDAY, days)):
        office.morning(day, WrittenView())
        if number in cash:
            office.book.cash_cents = cash[number]
        evenings.append(office.evening(day, WrittenView()))
    return evenings


def booked(evenings: list[Evening]) -> list[tuple[int, str, int]]:
    return [(n, p.kind, p.cents) for n, evening in enumerate(evenings) for p in evening.postings]


@pytest.mark.parametrize("net_days", [0, 45])
def test_a_bill_is_paid_after_the_suppliers_own_days(
    net_days: int, monkeypatch: pytest.MonkeyPatch
) -> None:
    evenings = evenings_with(monkeypatch, net_days=net_days)
    assert booked(evenings) == [(7, "invoice", COST), (7 + net_days, "payment", COST)]
    # Cash on delivery is paid the same evening, so nothing is owed at any close.
    owed = [evening.payable_cents for evening in evenings]
    assert owed == [0] * 7 + [COST] * net_days + [0] * (113 - net_days)


def test_a_bill_that_is_too_low_is_paid_as_it_is_and_never_comes_back(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    evenings = evenings_with(
        monkeypatch, bill_error_probability=1, undercharge_share=1, credit_probability=1
    )
    ((_, kind, billed), *later) = booked(evenings)
    assert kind == "invoice" and COST * 0.8 <= billed < COST
    # No credit, no second bill, and nothing is left over in what the store owes.
    assert later == [(37, "payment", billed)]
    assert evenings[-1].payable_cents == 0
    assert evenings[-1].cash_cents == evenings[0].cash_cents - billed


def test_a_bill_that_is_too_low_needs_only_its_own_cents_in_the_bank(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    habits = {"bill_error_probability": 1, "undercharge_share": 1}
    ((_, _, billed), *_) = booked(evenings_with(monkeypatch, **habits))
    evenings = evenings_with(monkeypatch, 41, {37: billed - 1, 39: billed}, **habits)
    assert [evening.cash_cents for evening in evenings[37:]] == [billed - 1, billed - 1, 0, 0]


def test_a_credit_can_come_long_after_the_bill_was_paid(monkeypatch: pytest.MonkeyPatch) -> None:
    evenings = evenings_with(
        monkeypatch, bill_error_probability=1, credit_probability=1, credit_days=45
    )
    (invoice, payment, credit) = booked(evenings)
    too_much = invoice[2] - COST
    assert 0 < too_much <= COST * 0.2
    assert payment == (37, "payment", COST)
    assert credit == (52, "credit", too_much)
    # Only the part the owner disputes stays owed until then.
    owed = [evening.payable_cents for evening in evenings]
    assert owed[37:] == [too_much] * 15 + [0] * 68


def test_a_credit_for_a_part_leaves_the_rest_owed_and_unpaid(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    evenings = evenings_with(
        monkeypatch,
        bill_error_probability=1,
        credit_probability=1,
        part_credit_probability=1,
        credit_days=10,
    )
    (invoice, credit, payment) = booked(evenings)
    too_much = invoice[2] - COST
    assert credit[:2] == (17, "credit") and 0 < credit[2] < too_much
    # The owner still pays what the goods cost and not a cent of the rest.
    assert payment == (37, "payment", COST)
    assert evenings[-1].payable_cents == too_much - credit[2]


# --- The books of whole runs ---


@pytest.mark.parametrize("options", [BILLS, WITH_CARTONS, ALL], ids=["bills", "cartons", "all"])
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
    for row in result.observed.cash:
        assert posted["sale"][row.day] == sold[row.day]
        cash += sold[row.day] - posted["refund"][row.day] - posted["payment"][row.day]
        owed += posted["invoice"][row.day]
        owed -= posted["payment"][row.day] + posted["credit"][row.day]
        assert (row.cash_cents, row.payable_cents) == (cash, owed)
        assert owed >= 0

    # What is owed at the end follows from the bills one by one.
    left = 0
    for bill in bills_of(result):
        owner_pays = min(bill.invoice.cents, bill.agreed_cents)
        assert [row.cents for row in bill.payments] in ([], [owner_pays])
        credited = sum(row.cents for row in bill.credits)
        assert 0 <= credited <= max(0, bill.too_much)
        left += (0 if bill.payments else owner_pays) + max(0, bill.too_much) - credited
    assert owed == left


def test_bills_go_wrong_both_ways_and_credits_can_be_for_a_part() -> None:
    seen: Counter[str] = Counter()
    for index in STORES:
        for bill in bills_of(lived(index)):
            seen["too low"] += bill.too_much < 0
            seen["too high"] += bill.too_much > 0
            for row in bill.credits:
                seen["whole" if row.cents == bill.too_much else "part"] += 1
    assert min(seen[kind] for kind in ("too low", "too high", "whole", "part")) > 0


@pytest.mark.parametrize("rule", BUYING_RULES)
def test_a_year_with_suppliers_habits_alone_adds_up_under_every_rule(rule: str) -> None:
    for index in STORES:
        result = lived.__wrapped__(index, replace(BILLS, buying_rule=rule), 365)
        assert reconcile(result.observed, result.hidden) == ()
        assert min(row.cash_cents for row in result.observed.cash) >= 0


# --- What is hidden and what is not ---


@pytest.mark.parametrize("options", [BILLS, ALL], ids=["bills", "all"])
def test_no_habit_is_in_what_the_store_sees(options: WorldOptions) -> None:
    result = lived(2, options)
    columns = {column for table in EXPORTED.values() for column in table} | set(FEATURE_ALLOWLIST)
    values: set[object] = set()
    for table in fields(ObservedLog):
        rows = getattr(result.observed, table.name)
        columns |= {column.name for row in rows[:1] for column in fields(row)}
        values |= {value for row in rows for value in vars(row).values()}
    assert not columns & {field.name for field in fields(SupplierHabits)}
    text = " ".join(value for value in values if isinstance(value, str))
    assert not any(word in text for word in ("habit", "undercharge", "trouble", "too low"))
    drawn = {
        number
        for habits in source(2, options)["resolved"]["supplier_habits"].values()
        for number in habits.values()
        if isinstance(number, float)
    }
    assert len(drawn) > 30 and not drawn & values


def test_what_a_supplier_will_do_later_does_not_show() -> None:
    for index in STORES:
        name = f"store-{index}"
        for options in (BILLS, ALL):
            # Not 60 days: in store 12 that evening's sales are keyed in late, and a run that ends
            # there numbers them before the rows of the next morning, habits or not.
            short = lived(index, options, 61)
            assert rows_of(short, name) == rows_of(lived(index, options), name, MONDAY + 60 * DAY)


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_alone_and_with_the_owners() -> None:
    usual = default_run_id(parse(SMALL_RUN).settings)
    alone = parse([*SMALL_RUN, "--supplier-habits"])
    both = parse([*SMALL_RUN, "--supplier-habits", "--owner-habits"])
    assert alone.settings.options == ON
    assert alone.run_id == f"{usual}-with-supplier-habits"
    assert both.settings.options == replace(ON, owner_habits=True)
    assert both.run_id == f"{usual}-with-owner-habits-with-supplier-habits"


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    # --check-repeat makes the second one in a fresh Python.
    arguments = [*SMALL_RUN, "--supplier-habits", "--check-repeat", "--out", str(tmp_path)]
    assert main(arguments) == 0


def test_the_files_do_not_depend_on_how_many_stores_are_made_at_a_time(tmp_path: Path) -> None:
    settings = Settings(SEED, 5, 30, MONDAY, WITH_CARTONS)
    one = make_dataset(settings, "one", tmp_path, jobs=1)
    four = make_dataset(settings, "four", tmp_path, jobs=4)
    assert run_fingerprint(one) == run_fingerprint(four)
