"""Suppliers who end it with a shop that does not pay, in a run (world/ends_it.py)."""

from dataclasses import asdict, replace
from datetime import date, timedelta
from pathlib import Path

import pytest
from test_sim_world_pays_first import DEAR, OWNER, PICKS, SEVERAL_BRANDS, TRUST
from test_sim_world_supplier_credit import MONDAY, lived, poor, rows

from jambo_ml.simulate import assembly, assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.core.run import run_batch
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, write_run
from jambo_ml.simulate.world.ends_it import EndsIt, ends_it
from jambo_ml.simulate.world.fixed_costs import FixedCosts

DAY = timedelta(days=1)
ENDS = replace(PICKS, supplier_ends_it=True)
DAYS = 240
LETS_GO = EndsIt(after_days=40, does="lets go", worth_cents=0, court_days=30)
COLLECTS = replace(LETS_GO, does="collector")
SUES = replace(LETS_GO, after_days=20, does="court", court_days=3)


def a_poor_shop(
    rule: EndsIt | None, *, own_months: float = 0.0, chased: list[frozenset[str]] | None = None
) -> tuple:
    """A shop that owes its suppliers, and whose landlord and staff wait for ever.

    chased: gets, for each evening, the brands that the owner pays before the others.
    """
    with pytest.MonkeyPatch.context() as patch:
        poor(patch)
        usual = assembly.fixed_costs

        def dear(*args: object, **more: object) -> FixedCosts:
            costs = usual(*args, **more)
            rent, wages = (round(one * DEAR) for one in (costs.rent_cents, costs.wages_cents))
            return replace(
                costs,
                rent_cents=rent,
                wages_cents=wages,
                set_aside=0.0,
                patience_days=900,
                own_money_months=own_months,
            )

        patch.setattr(assembly, "fixed_costs", dear)
        patch.setattr(assembly_back_office, "weeks_ahead", lambda *_: 12.0)
        patch.setattr(assembly_back_office, "pays_first", lambda *_: OWNER)
        patch.setattr(assembly_back_office, "trust_of_its_kind", lambda *_: TRUST)
        patch.setattr(assembly_back_office, "ends_it", lambda *_: rule)
        if chased is not None:
            decide = assembly_back_office.waits_tonight

            def noted(*args: object, **more: object) -> frozenset[str]:
                chased.append(more["on_time"])
                return decide(*args, **more)

            patch.setattr(assembly_back_office, "waits_tonight", noted)
        scenario = world_store(42, SEVERAL_BRANDS, MONDAY, DAYS, ENDS if rule else PICKS)
        result = run_batch(run_id="run-1", seed=42, scenarios=[scenario], code_revision="test")
    return result, result.observed, result.hidden


@pytest.fixture(scope="module")
def lets_go() -> tuple:
    return a_poor_shop(LETS_GO)


@pytest.fixture(scope="module")
def sues() -> tuple:
    return a_poor_shop(SUES)


def owed_on(observed: object, supplier_id: str, day: date) -> int:
    """What is past its day with this supplier after the close, by the store's own books."""
    paid = {
        p.reference for p in observed.postings if p.kind in ("payment", "credit") and p.day <= day
    }
    return sum(
        p.cents
        for p in observed.postings
        if p.kind == "invoice"
        and p.reference.startswith(f"{supplier_id}/receipt/")
        and p.due_day < day
        and p.reference not in paid
    )


@pytest.mark.parametrize("missing", ["supplier_credit", "fixed_costs"])
def test_it_is_off_and_needs_credit_and_rent(missing: str) -> None:
    assert not WorldOptions().supplier_ends_it
    needs = {"supplier_credit": True, "fixed_costs": True} | {missing: False}
    with pytest.raises(ValueError, match="supplier_ends_it is about"):
        WorldOptions(supplier_ends_it=True, **needs)


def test_the_manifest_says_what_was_drawn() -> None:
    plain, drawn = (world_store(42, 3, MONDAY, 1, one).source["resolved"] for one in (PICKS, ENDS))
    assert set(drawn) - set(plain) == {"supplier_ends_it"}
    rules = drawn["supplier_ends_it"]
    assert set(rules) == set(drawn["supplier_credit"]["rules"])
    kinds = {name: one["kind"] for name, one in drawn["supplier_kinds"].items()}
    assert len(set(kinds.values())) > 1
    assert rules == {name: asdict(ends_it(42, name, kinds[name])) for name in rules}


def test_a_shop_that_pays_is_as_before() -> None:
    (_, before, _), (_, after, hidden) = lived(PICKS, 3), lived(ENDS, 3)
    assert hidden.supplier_endings == ()
    assert rows(before) == rows(after)


def test_a_supplier_ends_it_when_the_bill_is_that_late(lets_go: tuple) -> None:
    _, observed, hidden = lets_go
    assert len(hidden.supplier_endings) >= 1
    names = [row.supplier_id for row in hidden.supplier_endings]
    assert len(names) == len(set(names))  # once, and for good
    for row in hidden.supplier_endings:
        assert (row.does, row.court_day) == ("lets go", None)
        # What a credit took off a bill is not owed, and that is under one part in fifty.
        owed = owed_on(observed, row.supplier_id, row.day)
        assert row.late_cents == pytest.approx(owed, rel=0.02)
        before = owed_on(observed, row.supplier_id, row.day - LETS_GO.after_days * DAY + DAY)
        assert before > 0
    assert not hidden.closings
    assert reconcile(observed, hidden) == ()


def test_it_never_gives_credit_again(monkeypatch: pytest.MonkeyPatch) -> None:
    usual, seen = WorldBackOffice._ask_who_gives_credit, []

    def noted(self: WorldBackOffice, today: date) -> None:
        usual(self, today)
        for name, ended in self._ended.items():
            owes = bool(self._late_with(name, today))
            seen.append(((today - ended.day).days, self._standing.get(name), owes))

    monkeypatch.setattr(WorldBackOffice, "_ask_who_gives_credit", noted)
    # After three days late, which TRUST alone would not mind. The court gets it paid.
    a_poor_shop(replace(SUES, after_days=3), own_months=4.0)
    assert {(standing, owes) for _, standing, owes in seen} == {("stopped", True), ("cash", False)}


@pytest.mark.parametrize("does", ["collector", "lets go"])
def test_only_whoever_is_chased_is_paid_like_a_main_brand(does: str) -> None:
    before_others: list[frozenset[str]] = []
    # After three days late. A brand keeps its boxes, and is paid early for that, only after eight.
    rule = replace(LETS_GO, after_days=3, does=does)
    result, _, hidden = a_poor_shop(rule, chased=before_others)
    main = set.intersection(*map(set, before_others))
    others = [row for row in hidden.supplier_endings if row.supplier_id not in main]
    assert others
    for row in others:
        next_evening = before_others[(row.day - MONDAY).days + 1]
        assert (row.supplier_id in next_evening) is (does == "collector")
    assert not hidden.closings


def test_a_shop_without_the_money_closes_on_the_day_of_the_court(sues: tuple) -> None:
    _, observed, hidden = sues
    (closing,) = hidden.closings
    first = min(hidden.supplier_endings, key=lambda one: one.day)
    assert closing.day == first.court_day == first.day + SUES.court_days * DAY
    assert max(row.day for row in observed.store_days) == closing.day
    assert reconcile(observed, hidden) == ()


def test_the_court_takes_what_it_asked_for_before_anything_else(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    usual, paid = WorldBackOffice._court_takes, []

    def noted(self: WorldBackOffice, today: date) -> None:
        before = self.book.cash_cents, len(self._unpaid)
        usual(self, today)
        if before != (after := (self.book.cash_cents, len(self._unpaid))):
            paid.append((today, before[0] - after[0], before[1] - after[1]))

    monkeypatch.setattr(WorldBackOffice, "_court_takes", noted)
    _, observed, hidden = a_poor_shop(SUES, own_months=4.0)
    assert not hidden.closings
    first = min(hidden.supplier_endings, key=lambda one: one.day)
    claimed = {
        p.reference: p.cents
        for p in observed.postings
        if p.kind == "invoice"
        and p.reference.startswith(f"{first.supplier_id}/receipt/")
        and p.due_day < first.day
    }
    settled = {p.reference: p.day for p in observed.postings if p.kind in ("payment", "credit")}
    assert all(settled[name] <= first.court_day for name in claimed)
    day, cash, bills = paid[0]
    assert day == first.court_day
    left = [cents for name, cents in claimed.items() if settled[name] == day]
    assert (cash, bills) == (pytest.approx(sum(left), rel=0.05), len(left))
    assert cash > 0


def test_it_is_saved_and_read_back(sues: tuple, tmp_path: Path) -> None:
    result, _, hidden = sues
    run_dir = write_run(result, tmp_path)
    assert read_hidden(run_dir).supplier_endings == hidden.supplier_endings != ()
