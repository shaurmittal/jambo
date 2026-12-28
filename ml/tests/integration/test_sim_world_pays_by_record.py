"""An owner who pays by the stock record and the bill, and not by what really came.

Without pays_by_record the owner always pays for the exact number of units that came, also when
someone typed in another number and the record stays wrong. Nobody in the store knows that number.
With it the owner lays the bill beside what was typed in:

- They agree, or the bill asks for less: it is paid as it is.
- The bill asks for more: the difference is held back. If the supplier was right it says so after
  its usual wait. Then the rest is paid and the item is counted, which puts the record right.
"""

from dataclasses import dataclass, replace
from datetime import UTC, date, datetime, timedelta
from functools import cache
from pathlib import Path

import pytest
from test_sim_world_quarter import (
    WrittenView,
    days_from,
    rows_of,
    sends_everything,
    small_office,
)
from test_sim_world_supplier_bills import Bill, bills_of

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import NET_DAYS, WorldBackOffice
from jambo_ml.simulate.audit.dice import WITH_SHOPS
from jambo_ml.simulate.core.interfaces import Evening, Morning, Visible
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.generate import Settings, make_dataset, parse
from jambo_ml.simulate.observations.observed import ObservedReceipt
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.billing import BillingRules
from jambo_ml.simulate.world.buying import Buyer
from jambo_ml.simulate.world.fixed_costs import COMES_FIRST
from jambo_ml.simulate.world.supplier_credit import SupplierCredit

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
DAYS = 180
STORES = (2, 10)

BILLS = WorldOptions(supplier_bills=True)
ON = replace(BILLS, pays_by_record=True)
WIDE_OFF = WITH_SHOPS
WIDE = replace(WITH_SHOPS, pays_by_record=True)
HONEST = BillingRules("none", 0, 0, 7)  # every bill is right, and it answers after a week
CASES = [(index, ON) for index in STORES] + [(2, WIDE)]


@cache
def lived(index: int, options: WorldOptions, days: int = DAYS) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


def held_back(bill: Bill) -> int:
    """What the bill asks above the units on the record, at the price agreed."""
    return max(0, bill.invoice.cents - bill.receipt.received_units * bill.order.unit_cost_cents)


# --- One delivery at a time ---


@dataclass
class Seen(WrittenView):
    """What the owner sees, with one delivery that someone typed in."""

    receipts: tuple[ObservedReceipt, ...] = ()

    def receipts_on(self, day: date) -> tuple[ObservedReceipt, ...]:
        return tuple(row for row in self.receipts if row.day == day)


@dataclass(frozen=True)
class Story:
    mornings: list[Morning]
    evenings: list[Evening]
    # How the supplier treats the store, evening by evening. Always "credit" without its rule.
    standings: list[str]

    @property
    def came(self) -> int:
        (day,) = [n for n, row in enumerate(self.mornings) if row.deliveries]
        return day

    def money(self) -> list[tuple[int, str, int]]:
        """What was posted about the bill, by the number of days since it came."""
        return [
            (n - self.came, p.kind, p.cents)
            for n, evening in enumerate(self.evenings)
            for p in evening.postings
        ]

    def counts(self) -> list[int]:
        return [n - self.came for n, row in enumerate(self.mornings) if row.recounts]


def one_delivery(
    monkeypatch: pytest.MonkeyPatch,
    typed: int,
    rules: BillingRules = HONEST,
    cash: dict[int, int] | None = None,
    **changes: object,
) -> Story:
    """A store orders 4 units at 1000 cents once. They come on time, and someone types a number.

    cash puts the bank at an amount before the close of a day, by the days since the delivery.
    """
    monkeypatch.setattr(assembly_back_office, "deliveries", sends_everything)
    monkeypatch.setattr(assembly_back_office, "buyer", lambda *_, **__: Buyer(1, 0, 4, 0))
    monkeypatch.setattr(assembly_back_office, "billing_rules", lambda *_, **__: rules)
    office, row = small_office(
        launch=MONDAY + 5 * DAY, pack_limit=1, supplier_bills=True, pays_by_record=True, **changes
    )
    # The launch buy is the only one: the record says that the shelf is full from then on. A unit
    # sells every fifth day, because what stops selling is counted for that reason alone.
    view, mornings, evenings, standings, came = Seen(), [], [], [], None
    for number, day in enumerate(days_from(MONDAY, 100)):
        morning = office.morning(day, view)
        for box in morning.deliveries:
            assert came is None and box.received == 4
            came = number
            at = datetime(2026, 1, 5, tzinfo=UTC)
            receipt = ObservedReceipt(
                "run-1", "s", "obs-1", 1, at, at, day.day, box.event_id, box.order_id,
                box.variant_id, typed, 0,
            )  # fmt: skip
            sold = {(row.variant_id, day.day + n * DAY): 1 for n in range(0, 100, 5)}
            view = Seen(recorded={row.variant_id: 50}, sold=sold, receipts=(receipt,))
        if came is not None and number - came in (cash or {}):
            office.book.cash_cents = cash[number - came]
        mornings.append(morning)
        evenings.append(office.evening(day, view))
        standings.append(office._standing.get(row.supplier_id, "credit"))
    return Story(mornings, evenings, standings)


def test_a_bill_that_agrees_with_the_record_is_paid(monkeypatch: pytest.MonkeyPatch) -> None:
    story = one_delivery(monkeypatch, typed=4)
    assert story.money() == [(0, "invoice", 4000), (NET_DAYS, "payment", 4000)]
    assert story.counts() == []


def test_a_bill_for_less_than_the_record_is_paid_and_nobody_counts(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    story = one_delivery(monkeypatch, typed=6)
    assert story.money() == [(0, "invoice", 4000), (NET_DAYS, "payment", 4000)]
    assert story.counts() == []


@pytest.mark.parametrize("wait", [0, 7, 30])
def test_the_supplier_answers_before_the_bill_is_due(
    monkeypatch: pytest.MonkeyPatch, wait: int
) -> None:
    """One payment for the whole bill, and a count on the morning after the answer."""
    story = one_delivery(monkeypatch, typed=3, rules=BillingRules("none", 0, 0, wait))
    assert story.money() == [(0, "invoice", 4000), (NET_DAYS, "payment", 4000)]
    assert story.counts() == [wait + 1]


def test_an_answer_after_the_payment_brings_a_second_payment(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    story = one_delivery(monkeypatch, typed=3, rules=BillingRules("none", 0, 0, 45))
    assert story.money() == [
        (0, "invoice", 4000),
        (NET_DAYS, "payment", 3000),
        (45, "payment", 1000),
    ]
    assert story.counts() == [46]
    assert story.evenings[-1].payable_cents == 0


def test_a_box_nobody_typed_in_is_not_paid_until_the_supplier_answers(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    story = one_delivery(monkeypatch, typed=0, rules=BillingRules("none", 0, 0, 45))
    assert story.money() == [(0, "invoice", 4000), (45, "payment", 4000)]


def test_a_second_payment_waits_for_the_cash(monkeypatch: pytest.MonkeyPatch) -> None:
    rules = BillingRules("none", 0, 0, 45)
    story = one_delivery(monkeypatch, typed=3, rules=rules, cash={45: 999, 48: 1000})
    assert story.money()[-1] == (48, "payment", 1000)


def test_a_mistake_that_the_record_shows_is_held_back_and_credited(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The bill says 5, and 4 came and were typed in. That is as without the setting."""
    story = one_delivery(monkeypatch, typed=4, rules=BillingRules("quantity", 1, 1, 7))
    assert story.money() == [
        (0, "invoice", 5000),
        (7, "credit", 1000),
        (NET_DAYS, "payment", 4000),
    ]
    assert story.counts() == []


def test_a_mistake_that_the_record_repeats_is_paid_and_never_comes_back(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The bill says 5, and 5 were typed in. Nobody asks the supplier for anything."""
    story = one_delivery(monkeypatch, typed=5, rules=BillingRules("quantity", 1, 1, 7))
    assert story.money() == [(0, "invoice", 5000), (NET_DAYS, "payment", 5000)]
    assert story.counts() == []


def test_the_supplier_is_right_about_one_unit_and_wrong_about_another(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The bill says 5, 4 came and 3 were typed in: one unit is credited and one is paid."""
    story = one_delivery(monkeypatch, typed=3, rules=BillingRules("quantity", 1, 1, 45))
    assert story.money() == [
        (0, "invoice", 5000),
        (NET_DAYS, "payment", 3000),
        (45, "credit", 1000),
        (45, "payment", 1000),
    ]
    assert story.counts() == [46]


def test_a_mistake_that_is_never_credited_stays_owed(monkeypatch: pytest.MonkeyPatch) -> None:
    story = one_delivery(monkeypatch, typed=3, rules=BillingRules("quantity", 1, 0, 7))
    assert story.money() == [(0, "invoice", 5000), (NET_DAYS, "payment", 4000)]
    assert story.evenings[-1].payable_cents == 1000


def test_what_leaves_the_store_in_the_morning_is_not_counted_too(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """With level_shelves an item can be cleared out on the morning after the supplier's answer."""

    def everything(self: WorldBackOffice, today: date, visible: Visible) -> tuple[str, ...]:
        return tuple(row.variant_id for row in self.rows)

    monkeypatch.setattr(WorldBackOffice, "_leftovers", everything)
    story = one_delivery(monkeypatch, typed=3)
    assert all(row.clearings for row in story.mornings[1:])
    assert story.counts() == []


def on_credit(monkeypatch: pytest.MonkeyPatch, typed: int, cash: dict[int, int]) -> list[str]:
    """How a supplier treats the store who answers after 45 days and waits 5 days for its money,
    evening by evening from the delivery on.
    """
    rule = SupplierCredit(limit_weeks=4.0, cash_after=5, stop_after=10, trust_days=30)
    monkeypatch.setattr(assembly_back_office, "supplier_credit", lambda *_: rule)
    supplier_id = small_office(launch=MONDAY)[1].supplier_id
    late = BillingRules("none", 0, 0, 45)
    story = one_delivery(monkeypatch, typed, late, cash, expected_buying={supplier_id: 1000})
    return story.standings[story.came :]


def test_the_supplier_waits_from_its_answer_on_and_not_from_the_day_the_bill_was_due(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    standings = on_credit(monkeypatch, typed=3, cash={45: 999, 52: 1000})
    assert set(standings[:50]) == {"credit"}
    assert set(standings[50:60]) == {"cash"}


def test_an_answer_does_not_undo_how_late_the_rest_of_the_bill_is(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The 3 units that nobody disputes are not paid either. The answer after 45 days, about the
    fourth, does not give the store new credit.
    """
    standings = on_credit(monkeypatch, typed=3, cash=dict.fromkeys(range(100), 0))
    assert set(standings[: NET_DAYS + 5]) == {"credit"}
    assert set(standings[NET_DAYS + 5 : NET_DAYS + 10]) == {"cash"}
    assert set(standings[NET_DAYS + 10 :]) == {"stopped"}


def test_a_bill_of_which_nothing_is_left_to_pay_is_not_late(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Nobody typed the box in, and refunds have taken the bank below 0 when the bill is due."""
    standings = on_credit(monkeypatch, typed=0, cash={NET_DAYS - 1: -5, 45: 4000})
    assert set(standings) == {"credit"}


# --- Whole stores ---


@pytest.mark.parametrize(("index", "options"), CASES)
def test_every_bill_is_paid_by_what_the_store_can_see(index: int, options: WorldOptions) -> None:
    """The first payment follows from the bill and the record. A later one only adds to it."""
    result = lived(index, options)
    assert reconcile(result.observed, result.hidden) == ()
    wrong = later = 0
    for bill in bills_of(result):
        held, came = held_back(bill), bill.came * bill.order.unit_cost_cents
        justly = min(held, max(0, bill.invoice.cents - came))
        paid = sum(row.cents for row in bill.payments)
        assert all(row.day >= bill.invoice.due_day for row in bill.payments)
        assert paid in {0, bill.invoice.cents - held, bill.invoice.cents - justly}
        assert sum(row.cents for row in bill.credits) <= justly
        assert len(bill.payments) <= 1 + (held > justly)
        wrong += bill.receipt.received_units != bill.came and paid > 0
        later += len(bill.payments) > 1
    assert wrong > 5


@pytest.mark.parametrize(("index", "options"), CASES)
def test_what_the_books_owe_is_what_is_not_paid_or_credited(
    index: int, options: WorldOptions
) -> None:
    result = lived(index, options)
    bills = bills_of(result)
    owed = sum(b.invoice.cents - sum(row.cents for row in [*b.payments, *b.credits]) for b in bills)
    # And the rent, the wages and the like that are not paid yet.
    signs = {"invoice": 1, "payment": -1}
    others = [r for r in result.observed.postings if r.reference.startswith(COMES_FIRST)]
    owed += sum(signs[row.kind] * row.cents for row in others)
    assert bool(others) == options.fixed_costs
    assert result.observed.cash[-1].payable_cents == owed


def counted_after_the_answer(options: WorldOptions) -> list[bool]:
    """Of the deliveries typed in too low: whether the item is counted in the three days after the
    supplier's answer. Those that a usual count had put right before the answer are left out.
    """
    result = lived(2, options)
    resolved = result.manifest.scenario["stores"][0]["source"]["resolved"]
    counted = []
    for bill in bills_of(result):
        wait = resolved["billing_rules"][bill.order.supplier_id]["credit_days"]
        came, answer = bill.receipt.day, bill.receipt.day + wait * DAY
        if bill.receipt.received_units >= bill.came or answer >= MONDAY + (DAYS - 4) * DAY:
            continue
        counts = [
            row
            for row in result.observed.adjustments
            if row.variant_id == bill.receipt.variant_id and came <= row.day <= answer + 3 * DAY
        ]
        if not any(row.delta_units > 0 and row.day <= answer for row in counts):
            counted.append(any(row.day > answer for row in counts))
    return counted


def test_an_owner_who_was_wrong_counts_the_item_and_finds_the_rest() -> None:
    counted, usual = counted_after_the_answer(WIDE), counted_after_the_answer(WIDE_OFF)
    assert len(counted) > 5
    assert all(counted)
    assert not any(usual)


@pytest.mark.parametrize(("index", "options"), [(2, ON), (2, WIDE)])
def test_a_short_run_is_the_beginning_of_a_longer_one(index: int, options: WorldOptions) -> None:
    name, short = f"store-{index}", lived(index, options, 70)
    assert rows_of(short, name) == rows_of(lived(index, options), name, MONDAY + 69 * DAY)


@pytest.mark.parametrize(("index", "options"), [(2, ON), (2, WIDE)])
def test_until_the_first_difference_nothing_is_different(index: int, options: WorldOptions) -> None:
    """Up to the first delivery that was typed in wrong the two owners do the same."""
    result = lived(index, options)
    usual = lived(index, replace(options, pays_by_record=False))
    first = min(b.receipt.day for b in bills_of(result) if b.receipt.received_units != b.came)
    name = f"store-{index}"
    rows = rows_of(result, name, first - DAY)
    assert rows == rows_of(usual, name, first - DAY)
    assert rows["sales"]


# --- Off, and what the manifest says ---


def test_switched_off_and_without_bills_it_changes_nothing(tmp_path: Path) -> None:
    """Without supplier_bills nobody sends a bill of their own, so there is none to compare."""
    alone = WorldOptions(pays_by_record=True)
    assert WorldOptions().pays_by_record is False
    prints = [
        run_fingerprint(make_dataset(Settings(SEED, 2, 60, MONDAY, options), name, tmp_path / name))
        for name, options in (("none", WorldOptions()), ("alone", alone))
    ]
    assert prints[0] == prints[1]


def test_the_manifest_says_how_this_owner_pays() -> None:
    def interim(options: WorldOptions) -> dict[str, object]:
        return world_store(SEED, 2, MONDAY, 1, options).source["interim"]

    assert "stock record" in interim(ON)["wrong_record_rule"]
    for options in (WorldOptions(), BILLS, WorldOptions(pays_by_record=True)):
        assert "wrong_record_rule" not in interim(options)


def test_the_command_takes_it() -> None:
    small = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]
    given = parse([*small, "--supplier-bills", "--pays-by-record"])
    assert given.settings.options == ON
