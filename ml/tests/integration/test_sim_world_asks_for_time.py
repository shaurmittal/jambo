"""Owners who ask the landlord and their suppliers for more time (ml/docs/world/ASKS-FOR-TIME.md).

When an owner does it belongs to the rescues (test_sim_world_rescue_efforts.py). The owners here do
not wait for that: they ask on every evening.
"""

from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import date, timedelta

import pytest
from test_sim_world_rescues import RULE
from test_sim_world_supplier_credit import OFF as CREDIT_OFF
from test_sim_world_supplier_credit import SEED, STRICT, poor

from jambo_ml.simulate import assembly, assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.asks_for_time import LANDLORD, asks_for_time

MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
# Its owner spends weeks of sales ahead, so suppliers and landlord wait for money again and again.
OFF = replace(CREDIT_OFF, supplier_credit=True)
OPTIONS = replace(OFF, rescues=True)
BOTH = replace(RULE, efforts=("ask for time", "win back"))
SHORT = 3  # a small store that is late with three suppliers and its landlord, and then closes
DAYS = 200


@dataclass
class Quiet(WorldBackOffice):
    """An owner who has both efforts on their list, and never comes to them."""

    def _look_at_trouble(self, *_: object) -> None:
        pass


@dataclass
class Asks(Quiet):
    """And one who asks on every evening on which somebody waits for money."""

    def _look_at_trouble(self, today: date, *_: object) -> None:
        self._ask_for_time(today)


class Answers:
    """Stands in for more_days: each party gives these days once, and says no ever after.

    They give them on the first evening on which a bill of theirs is late. With at_once they do so
    on the first evening on which they are asked at all.
    """

    def __init__(self, days: int | None, *, at_once: bool = False) -> None:
        self.days, self.at_once, self.calls, self.given = days, at_once, [], {}

    def __call__(self, seed, store_id, rule, who, day, *, late, last_asked):  # noqa: ANN001, ANN204
        self.calls.append((who, day, sorted(late), last_asked))
        if self.days is None or who in self.given or not (late or self.at_once):
            return None
        self.given[who] = day
        return self.days


def lived(
    patch: pytest.MonkeyPatch,
    owner: type[WorldBackOffice],
    answers: Answers | None = None,
    options: WorldOptions = OPTIONS,
    index: int = SHORT,
    days: int = DAYS,
) -> tuple:
    """One store with little money of its own, under this owner."""
    with patch.context() as m:
        poor(m)
        m.setattr(assembly, "WorldBackOffice", owner)
        m.setattr(assembly_back_office, "rescues", lambda *_: BOTH)
        m.setattr(assembly_back_office, "weeks_ahead", lambda *_: 12.0)
        m.setattr(assembly_back_office, "supplier_credit", lambda *_: STRICT)
        if answers is not None:
            m.setattr(assembly_back_office, "more_days", answers)
        scenario = world_store(SEED, index, MONDAY, days, options)
        ((observed, hidden),) = run_stores(run_id="synthetic-v1-test", scenarios=[scenario])
    return scenario.source["resolved"], observed, hidden


def party(reference: str) -> str | None:
    if reference.startswith("landlord/"):
        return LANDLORD
    return reference.split("/receipt/")[0] if "/receipt/" in reference else None


def bills_of(observed: object) -> dict[str, list[tuple[str, date, date | None]]]:
    """Of each party its bills: the name, the day on the bill, and the day it was paid."""
    paid = {p.reference: p.day for p in observed.postings if p.kind == "payment"}
    theirs = defaultdict(list)
    for p in observed.postings:
        if p.kind == "invoice" and party(p.reference):
            theirs[party(p.reference)].append((p.reference, p.due_day, paid.get(p.reference)))
    return theirs


# --- An owner who does not ask ---


def test_the_draws_change_nothing_until_an_owner_does_something(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    before, observed, hidden = lived(monkeypatch, WorldBackOffice, options=OFF)
    drawn, same, also = lived(monkeypatch, Quiet)
    assert (observed, hidden) == (same, also)
    assert "asks_for_time" not in before
    assert drawn.pop("rescues")["efforts"] == list(BOTH.efforts)
    rule = drawn.pop("asks_for_time")
    assert set(rule) == set(asks_for_time(SEED, f"store-{SHORT}").__slots__)
    assert {name: drawn[name] for name in before} == before


def test_an_owner_who_only_hears_no_pays_as_before(monkeypatch: pytest.MonkeyPatch) -> None:
    _, before, _ = lived(monkeypatch, WorldBackOffice, options=OFF)
    answers = Answers(None)
    _, after, _ = lived(monkeypatch, Asks, answers)
    assert answers.calls
    assert before == after


# --- Whom they ask, and what those know ---


def test_they_ask_whoever_waits_for_money_and_each_knows_only_its_own_late_bills(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Worked out again from the store's books alone. Nobody gives time, so the days stay."""
    answers = Answers(None)
    _, observed, _ = lived(monkeypatch, Asks, answers)
    theirs = bills_of(observed)
    last_day = max(row.day for row in observed.store_days)  # the store closes on it
    expected = {}
    for who, bills in theirs.items():
        asked = None
        for day in (MONDAY + n * DAY for n in range((last_day - MONDAY).days + 1)):
            waits = any(due <= day and (paid is None or paid > day) for _, due, paid in bills)
            if waits or who == LANDLORD:  # the landlord is asked in any case
                # A bill that is due today and not paid is no late one yet.
                late = [d for _, d, paid in bills if d < day and (paid is None or paid > d)]
                expected[who, day] = (sorted(late), asked)
                asked = day
    assert {(who, day): (late, last) for who, day, late, last in answers.calls} == expected
    assert len(answers.calls) == len(expected)
    assert LANDLORD in {who for who, _ in expected} and len({who for who, _ in expected}) > 1


def test_whoever_waits_longest_is_asked_first(monkeypatch: pytest.MonkeyPatch) -> None:
    answers = Answers(None)
    _, observed, _ = lived(monkeypatch, Asks, answers)
    theirs = bills_of(observed)
    evenings = defaultdict(list)
    for who, day, _, _ in answers.calls:
        open_since = [d for _, d, paid in theirs[who] if d <= day and (paid is None or paid > day)]
        assert open_since or who == LANDLORD
        evenings[day].append(min(open_since, default=date.max))
    assert any(len(set(oldest)) > 1 for oldest in evenings.values())
    assert all(oldest == sorted(oldest) for oldest in evenings.values())


# --- A yes ---


def test_after_a_yes_the_bill_waits_for_the_new_day_and_is_not_lower(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    answers = Answers(20)
    _, observed, _ = lived(monkeypatch, Asks, answers)
    put_off = 0
    for who, bills in bills_of(observed).items():
        asked = answers.given.get(who)
        for reference, due, paid in bills:
            posted = next(
                p.day for p in observed.postings if p.reference == reference and p.kind == "invoice"
            )
            if asked is None or posted > asked or (paid is not None and paid <= asked):
                continue
            put_off += 1
            # From the day of asking on when it was late by then, and else from its own day on.
            assert paid is None or paid >= max(due, asked) + 20 * DAY
    assert put_off > 1
    # Nobody lets the store off a cent. Only a credit for a wrong bill makes a payment smaller.
    cents = {
        kind: Counter({p.reference: p.cents for p in observed.postings if p.kind == kind})
        for kind in ("invoice", "payment", "credit")
    }
    for name, paid in cents["payment"].items():
        assert paid == cents["invoice"][name] - cents["credit"][name]


def test_a_bill_that_was_put_off_is_late_again_when_the_new_day_is_over(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    answers = Answers(20)
    lived(monkeypatch, Asks, answers)
    asked = answers.given
    before = {who: late for who, day, late, _ in answers.calls if asked.get(who) == day}
    again = 0
    for who, day, late, _ in answers.calls:
        if who in asked and day > asked[who]:
            new_day = asked[who] + 20 * DAY
            # What was late before the asking stays so, and nobody forgets it for a yes.
            assert set(before[who]) <= set(late)
            assert day > new_day or new_day not in late
            again += new_day in late
    assert again


def test_the_landlord_can_say_yes_to_the_next_rent(monkeypatch: pytest.MonkeyPatch) -> None:
    """The run begins after the first of January, so nothing is owed on the first evening."""
    days = 20
    _, observed, _ = lived(monkeypatch, Asks, Answers(days, at_once=True))
    _, as_ever, _ = lived(monkeypatch, Asks, Answers(None))
    first, second, *_ = bills_of(observed)[LANDLORD]
    then, _, *_ = bills_of(as_ever)[LANDLORD]
    assert then[1:] == (date(2026, 2, 1), date(2026, 2, 1))
    # The day on the bill is the old one. The store has the money, and pays on the new day.
    assert first[1:] == (date(2026, 2, 1), date(2026, 2, 1) + days * DAY)
    # It was for one rent only.
    assert second[1:] == (date(2026, 3, 1), date(2026, 3, 1))


def test_an_owner_without_a_landlord_asks_none(monkeypatch: pytest.MonkeyPatch) -> None:
    free = next(
        n
        for n in range(60)
        if not world_store(SEED, n, MONDAY, 1, OPTIONS).source["resolved"]["fixed_costs"][
            "rent_cents"
        ]
    )
    answers = Answers(None)
    lived(monkeypatch, Asks, answers, index=free, days=60)
    assert LANDLORD not in {who for who, *_ in answers.calls}


def test_a_landlord_who_waits_does_not_close_the_shop_meanwhile(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Only the landlord says yes, so the store has no more money for the rent than without it."""

    class OnlyTheLandlord(Answers):
        def __call__(self, seed, store_id, rule, who, day, **known):  # noqa: ANN001, ANN003, ANN204
            days = super().__call__(seed, store_id, rule, who, day, **known)
            return days if who == LANDLORD else None

    (_, _, no), (_, _, yes) = (
        lived(monkeypatch, Asks, answers) for answers in (Answers(None), OnlyTheLandlord(60))
    )
    assert no.closings[0].day == date(2026, 6, 5)
    assert yes.closings[0].day == date(2026, 7, 5)  # a month later


def test_an_owner_can_pay_a_rent_that_was_put_off_with_their_own_money(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The help is in the books on the evening it is given, and not on the day of the bill."""

    @dataclass
    class HelpsOut(Asks):
        def _pay_bills(self, today: date) -> None:
            if any(party(name) == LANDLORD for name in self._put_off):
                self._own_money = 10**9
            super()._pay_bills(today)

    _, observed, _ = lived(monkeypatch, HelpsOut, Answers(20))
    due = {p.reference: p.due_day for p in observed.postings if p.kind == "invoice"}
    helped = [p for p in observed.postings if p.kind == "credit" and party(p.reference) == LANDLORD]
    assert any(p.day > due[p.reference] for p in helped)
    assert [p.day for p in observed.postings] == sorted(p.day for p in observed.postings)


def test_a_supplier_who_agreed_to_wait_does_not_stop_sending_for_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stood = []

    @dataclass
    class Looked(Asks):
        def _ask_who_gives_credit(self, today: date) -> None:
            super()._ask_who_gives_credit(today)
            theirs = defaultdict(list)
            for bill in self._unpaid:
                theirs[party(bill.reference)].append(bill)
            for who in self._credit_rules:
                unpaid = theirs[who]
                stands_open = max(((today - bill.due).days for bill in unpaid), default=0)
                agreed = all(self._put_off.get(b.reference, b.due) >= today for b in unpaid)
                if stands_open >= STRICT.stop_after:
                    stood.append((agreed, self._standing.get(who)))

    lived(monkeypatch, Looked, Answers(30))
    # They stop for a bill that has been open for as long, and not when it was put off. Once the
    # new day is over it takes them as long again, so then some only want cash for now.
    assert "stopped" in {how for agreed, how in stood if not agreed}
    agreed = [how for agreed, how in stood if agreed]
    assert len(agreed) > 10 and "stopped" not in agreed


def test_no_bill_is_ever_on_the_list_twice(monkeypatch: pytest.MonkeyPatch) -> None:
    """A supplier can prove that a bill was right after it was put off. It is still one bill."""
    options = replace(OPTIONS, supplier_bills=True, pays_by_record=True, record_habits=True)
    proved = []

    @dataclass
    class Kept(Asks):
        def _hear_from_suppliers(self, today: date) -> tuple[str, ...]:
            names = [proof.invoice.reference for proof in self._proofs.get(today, ())]
            proved.extend(name for name in names if name in self._put_off)
            return super()._hear_from_suppliers(today)

        def _look_at_trouble(self, today: date, *_: object) -> None:
            super()._look_at_trouble(today)
            names = [bill.reference for bill in self._unpaid]
            assert len(names) == len(set(names))

    # In this store it happens. In most it does not, because few bills are both.
    lived(monkeypatch, Kept, Answers(40), options, index=53)
    assert proved
