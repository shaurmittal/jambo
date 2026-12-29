"""Owners who ask the landlord and their suppliers for more time (ml/docs/world/ASKS-FOR-TIME.md).

When an owner does it belongs to the rescues, which are not wired yet. So the owners here ask on
every evening on which a bill is late, through the same method that the rescues will use.
"""

from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from datetime import date, timedelta

import pytest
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
OPTIONS = replace(CREDIT_OFF, supplier_credit=True)
SHORT = 3  # a small store that is late with its landlord and with three suppliers
CLOSES = 274  # and one that closes, because its rent stays unpaid
DAYS = 200


@dataclass
class Quiet(WorldBackOffice):
    """An owner who may try to save the shop, and does nothing yet."""

    rescues: bool = True


@dataclass
class Asks(Quiet):
    """And one who asks on every evening on which somebody waits for money."""

    def _look_at_trouble(self, today: date) -> None:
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
    before, observed, hidden = lived(monkeypatch, WorldBackOffice)
    drawn, same, also = lived(monkeypatch, Quiet)
    assert (observed, hidden) == (same, also)
    assert "asks_for_time" not in before
    rule = drawn.pop("asks_for_time")
    assert set(rule) == set(asks_for_time(SEED, f"store-{SHORT}").__slots__)
    assert {name: drawn[name] for name in before} == before


def test_an_owner_who_only_hears_no_pays_as_before(monkeypatch: pytest.MonkeyPatch) -> None:
    _, before, _ = lived(monkeypatch, WorldBackOffice)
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
    no, yes = Answers(None), Answers(45)
    (_, _, closed), (_, _, later) = (lived(monkeypatch, Asks, a, index=CLOSES) for a in (no, yes))
    (closed,) = closed.closings
    assert not later.closings or later.closings[0].day > closed.day


def test_a_supplier_who_agreed_to_wait_does_not_stop_sending_for_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def evenings(answers: Answers) -> tuple[list, dict[str, list]]:
        """Each evening with the suppliers who send nothing any more, and all bills by party."""
        stood = []

        @dataclass
        class Looked(Asks):
            def _ask_who_gives_credit(self, today: date) -> None:
                super()._ask_who_gives_credit(today)
                stopped = {who for who, how in self._standing.items() if how == "stopped"}
                stood.append((today, stopped, [bill.reference for bill in self._unpaid]))

        _, observed, _ = lived(monkeypatch, Looked, answers)
        return stood, bills_of(observed)

    yes = Answers(30)
    stood, theirs = evenings(yes)
    late_on = {who: day for who, day in yes.given.items() if who != LANDLORD}
    days_of = {name: due for bills in theirs.values() for name, due, _ in bills}

    def only_the_old_ones(who: str, unpaid: list[str], day: date) -> bool:
        """Whether every bill of theirs that is due by now was put off."""
        due = [n for n in unpaid if party(n) == who and days_of[n] <= day]
        return bool(due) and all(days_of[name] <= late_on[who] for name in due)

    waited = [
        (who, who in stopped)
        for day, stopped, unpaid in stood
        for who, asked in late_on.items()
        if asked <= day < asked + 30 * DAY and only_the_old_ones(who, unpaid, day)
    ]
    assert waited and not any(stopped for _, stopped in waited)
    # And without a yes the same suppliers do stop within those days.
    without, _ = evenings(Answers(None))
    assert any(
        who in stopped
        for day, stopped, _ in without
        for who, asked in late_on.items()
        if asked <= day < asked + 30 * DAY
    )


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

        def _look_at_trouble(self, today: date) -> None:
            super()._look_at_trouble(today)
            names = [bill.reference for bill in self._unpaid]
            assert len(names) == len(set(names))

    # In this store it happens. In most it does not, because few bills are both.
    lived(monkeypatch, Kept, Answers(40), options, index=53)
    assert proved


def test_an_owner_who_owes_no_rent_and_no_wages_has_nothing_to_save(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    with pytest.raises(ValueError, match="nothing to save"):
        lived(monkeypatch, Quiet, options=replace(CREDIT_OFF, fixed_costs=False), days=1)
