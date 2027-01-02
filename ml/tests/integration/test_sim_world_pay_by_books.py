"""The runtime gives the owner the pay that the shop's own books allow (PAY-BY-BOOKS.md)."""

from collections import defaultdict
from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.core.run import run_stores
from jambo_ml.simulate.world.owner_pay import LOOKS_BACK_DAYS, lives_on_cents

SEED, FIRST, DAYS = 42, date(2026, 1, 5), 130
ON = replace(REBUILT, pay_by_books=True)
OFF = replace(REBUILT, pay_by_books=False)
SHOPS = (3, 5, 6, 8)  # small ones, which take a pay and are quick to run


def pays(observed: object) -> dict[date, int]:
    """What the owner paid themselves, by day. What is over goes home under another name."""
    found: dict[date, int] = defaultdict(int)
    for line in observed.postings:
        if line.reference.startswith("owner/pay"):
            found[line.day] += line.cents
    return dict(found)


@pytest.fixture(scope="module")
def runs() -> dict[bool, list]:
    found = {}
    for on, options in ((False, OFF), (True, ON)):
        found[on] = []
        for index in SHOPS:
            scenario = world_store(SEED, index, FIRST, DAYS, options)
            ((observed, _),) = run_stores(run_id="x", scenarios=[scenario])
            found[on].append((scenario, observed))
    return found


def test_it_is_off_and_needs_an_owner_who_takes_a_pay() -> None:
    assert not WorldOptions().pay_by_books
    with pytest.raises(ValueError, match="pay_by_books is about"):
        WorldOptions(pay_by_books=True)


def test_the_first_day_is_the_same(runs: dict[bool, list]) -> None:
    for (was, _), (now, _) in zip(runs[False], runs[True], strict=True):
        assert was.back_office.owner_pay == now.back_office.owner_pay
        assert was.back_office.pay_plan is None and now.back_office.pay_plan is not None
        assert "pay_by_books" in now.source["resolved"]
        assert "pay_by_books" not in was.source["resolved"]


def test_nobody_takes_more_than_they_live_on(runs: dict[bool, list]) -> None:
    some = 0
    for scenario, result in runs[True]:
        if scenario.back_office.owner_pay.kind == "as it comes":
            continue
        most = lives_on_cents(SEED, scenario.store.store_id)
        taken = pays(result)
        assert all(cents <= most for cents in taken.values())
        some += len(taken)
    assert some


def test_the_pay_is_another_one_once_the_books_say_so(runs: dict[bool, list]) -> None:
    changed = 0
    for (scenario, was), (_, now) in zip(runs[False], runs[True], strict=True):
        before, after = pays(was), pays(now)
        if scenario.back_office.owner_pay.kind == "as it comes":
            assert before == after
            continue
        late = {day for day in before | after if (day - FIRST).days >= LOOKS_BACK_DAYS}
        changed += any(before.get(day) != after.get(day) for day in late)
    assert changed >= 2
