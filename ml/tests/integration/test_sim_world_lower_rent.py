"""Landlords who take less rent for a time (ml/docs/world/LOWER-RENT.md).

An owner asks for it on the evening on which they ask for time, with the setting rescues.
"""

from collections.abc import Collection, Mapping
from dataclasses import dataclass, field, replace
from datetime import date, timedelta

import pytest
from test_sim_world_rescues import COSTS, MONDAY, ON, RULE, SEED, by_hand, live, source, steps_of

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.core.interfaces import Evening
from jambo_ml.simulate.core.run import RunResult
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world import lower_rent as world_lower_rent
from jambo_ml.simulate.world.lower_rent import LowerRent, lower_rent, rent_due, yes_per_late
from jambo_ml.simulate.world.other_costs import OtherCosts
from jambo_ml.simulate.world.rescues import rescues, weekly_cents

DAY = timedelta(days=1)
RENT = 100_000
# Only a rent on the first of the month: days 27, 55, 86, 116, 147 and 177 of the run.
RENTS = replace(COSTS, rent_cents=RENT, wages_cents=0)
FEB, MAR, APR, MAY, JUN = (date(2026, month, 1) for month in range(2, 7))
# The books are bad for the first time at the look of day 30, three days after the first rent.
ASKS = replace(RULE, short_weeks=0.0, bad_looks=1, efforts=("ask for time",))
ASKED = MONDAY + 30 * DAY
RICH, POOR = 10_000_000, 5000


@dataclass
class Landlord:
    """Stands in for lower_rent, notes what it was told, and answers what is written."""

    says: LowerRent | None
    told: list[tuple] = field(default_factory=list)

    def __call__(
        self,
        seed: int,
        store_id: str,
        day: date,
        *,
        late: Collection[date],
        last_asked: date | None,
        was: LowerRent | None,
    ) -> LowerRent | None:
        self.told.append((day, sorted(late), last_asked, was))
        return self.says


def meets(
    monkeypatch: pytest.MonkeyPatch,
    says: LowerRent | None,
    days: int = 140,
    *,
    time: int | None = None,
    **changes: object,
) -> tuple[Landlord, list, dict[date, Evening]]:
    """What becomes of a shop whose landlord gives this answer, and so many days to pay."""
    landlord = Landlord(says)
    monkeypatch.setattr(assembly_back_office, "lower_rent", landlord)
    monkeypatch.setattr(assembly_back_office, "more_days", lambda *_, **__: time)
    settings = {"fixed_costs": RENTS, "opening_cash": RICH, **changes}
    seen, evenings = by_hand(monkeypatch, ASKS, days, **settings)
    return landlord, seen, evenings


def rents(evenings: Mapping[date, Evening], kind: str = "invoice") -> dict[date, int]:
    """Every line about the rent, by the day it was booked."""
    return {
        day: line.cents
        for day, evening in evenings.items()
        for line in evening.postings
        if line.kind == kind and line.reference.startswith("landlord/rent/")
    }


HALF = LowerRent(ASKED + DAY, MAY, 0.5)


def test_the_rent_is_lower_until_the_day_that_was_agreed(monkeypatch: pytest.MonkeyPatch) -> None:
    _, _, evenings = meets(monkeypatch, HALF)
    assert steps_of(evenings)[0] == (30, "ask for time", "begins")
    lower = {FEB: RENT, MAR: RENT // 2, APR: RENT // 2, MAY: RENT}
    assert rents(evenings) == lower
    assert rents(evenings, "payment") == lower


def test_a_rent_that_stays_lower_never_comes_back(monkeypatch: pytest.MonkeyPatch) -> None:
    _, _, evenings = meets(monkeypatch, replace(HALF, ends=None), days=180)
    assert list(rents(evenings).values()) == [RENT, *[RENT // 2] * 5]


def test_a_landlord_who_says_no_changes_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    _, _, evenings = meets(monkeypatch, None)
    assert set(rents(evenings).values()) == {RENT}


def test_what_was_owed_before_is_not_made_smaller(monkeypatch: pytest.MonkeyPatch) -> None:
    """The store never has the money for a rent, so the first one is owed when they agree."""
    _, _, evenings = meets(monkeypatch, HALF, days=60, opening_cash=POOR)
    assert rents(evenings) == {FEB: RENT, MAR: RENT // 2}
    assert evenings[FEB].payable_cents == RENT
    assert evenings[MAR].payable_cents == RENT + RENT // 2


def test_the_landlord_goes_by_the_late_rents_and_by_what_was_said_before(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # The money never comes, so the owner asks again after half a year.
    landlord, _, _ = meets(monkeypatch, HALF, days=230, opening_cash=POOR)
    first, second = landlord.told
    assert first == (ASKED, [FEB], None, None)
    day, late, last_asked, was = second
    assert (last_asked, was) == (ASKED, HALF)
    assert late == [date(2026, month, 1) for month in range(2, day.month + 1)]


def test_an_answer_of_no_does_not_undo_what_was_agreed(monkeypatch: pytest.MonkeyPatch) -> None:
    class Once(Landlord):
        def __call__(self, *who: object, **known: object) -> LowerRent | None:
            super().__call__(*who, **known)
            return self.says if len(self.told) == 1 else None

    once = Once(replace(HALF, ends=None))
    monkeypatch.setattr(assembly_back_office, "lower_rent", once)
    _, evenings = by_hand(monkeypatch, ASKS, 280, fixed_costs=RENTS, opening_cash=RICH)
    assert len(once.told) == 2
    assert list(rents(evenings).values())[1:] == [RENT // 2] * 8


def test_time_and_less_rent_can_both_be_given(monkeypatch: pytest.MonkeyPatch) -> None:
    """The days are for the next rent, because nothing is owed. That one is lower by then too."""
    _, _, evenings = meets(monkeypatch, HALF, days=80, time=15)
    assert rents(evenings) == {FEB: RENT, MAR: RENT // 2}
    assert rents(evenings, "payment") == {FEB: RENT, MAR + 15 * DAY: RENT // 2}


def test_a_careful_owner_still_reckons_with_the_old_rent(monkeypatch: pytest.MonkeyPatch) -> None:
    """INTERIM: at a look they lay the bank beside the rent that comes back one day."""
    _, seen, _ = meets(monkeypatch, HALF, days=61)
    weeks = {day: weeks for day, weeks, _ in seen}
    left = RICH - RENT - RENT // 2
    assert weeks[MONDAY + 60 * DAY] == left / weekly_cents(RENTS)


def test_it_is_a_part_of_the_rent_as_it_is_by_then(monkeypatch: pytest.MonkeyPatch) -> None:
    """The lease goes up by a tenth in March, and the landlord takes half of that."""
    others = OtherCosts(0, 0, 0, 1, 0, 1000, 3)
    _, _, evenings = meets(monkeypatch, HALF, other_costs=others)
    risen = RENT + RENT // 10
    half = rent_due(risen, MAR, HALF)
    assert half == 55_000
    assert rents(evenings) == {FEB: RENT, MAR: half, APR: half, MAY: risen}


def test_the_manifest_has_how_soon_the_landlord_gives_way() -> None:
    """Hidden, and only where an owner can come to ask and there is a landlord."""
    asks = 0
    for index in range(24):
        says = source(index, ON)["resolved"]
        can_ask = "ask for time" in rescues(SEED, f"store-{index}").efforts
        has_one = says["fixed_costs"]["rent_cents"] > 0
        assert ("lower_rent" in says) == (can_ask and has_one)
        if can_ask and has_one:
            asks += 1
            assert says["lower_rent"] == {"yes_per_late": yes_per_late(SEED, f"store-{index}")}
    assert asks
    assert "lower_rent" not in source(0, replace(ON, rescues=False))["resolved"]


def test_in_a_whole_store_an_easy_landlord_takes_less_and_the_books_still_add_up(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """With seed 42 the owner of store 47 pays one rent late and asks on October 4.

    Its own landlord says no. This one gives way as soon as a landlord can, and by the same dice.
    """
    options = replace(ON, other_costs=True, owner_pay=True)

    def lived() -> tuple[RunResult, dict[date, int]]:
        result = live(47, options, 365)
        return result, {
            row.day: row.cents
            for row in result.observed.postings
            if row.kind == "invoice" and row.reference.startswith("landlord/")
        }

    _, before = lived()
    monkeypatch.setattr(world_lower_rent, "yes_per_late", lambda *_: 1.0)
    result, after = lived()
    asked = date(2026, 10, 4)
    agreed = lower_rent(SEED, "store-47", asked, late=[asked], last_asked=None, was=None)
    assert (agreed.begins, agreed.ends) == (date(2026, 10, 5), date(2027, 3, 2))
    assert after == {day: rent_due(cents, day, agreed) for day, cents in before.items()}
    assert sum(after[day] < before[day] for day in after) == 3
    assert reconcile(result.observed, result.hidden) == ()
