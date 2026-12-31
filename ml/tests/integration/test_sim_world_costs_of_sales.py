"""Rent and staff as shares of what a shop sells, with costs_of_sales (COSTS-OF-SALES.md).

Without it both are shares of what the owner hopes to keep, and the middle shop paid a quarter of
all it sold for rent. With it the world draws them again, by what a shop like this one sells, or by
what the owner of a new opening hopes to sell. The world says how much. These tests hold the
runtime to its part: the world gets the costs as fixed_costs drew them, everything that comes after
takes what it answers, the manifest says which shops are new openings, and off nothing moves.
"""

from collections import Counter
from dataclasses import asdict, replace
from datetime import date

import pytest

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.generate import default_run_id, parse
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.world.costs_of_sales import is_new_opening
from jambo_ml.simulate.world.fixed_costs import FixedCosts
from jambo_ml.simulate.world.new_openings import new_opening, what_the_owner_knows
from jambo_ml.simulate.world.owner_pay import owner_pay
from jambo_ml.simulate.world.rescues import A_MONTH, weekly_cents

SEED = 42
MONDAY = date(2026, 1, 5)
ON = WorldOptions(fixed_costs=True)
WITH = replace(ON, costs_of_sales=True)
# What the world is made to answer in the tests that ask what the runtime does with it.
MORE_RENT, MORE_WAGES = 123_000, 45_600


def test_it_is_off_unless_asked_for_and_refused_without_rent_and_wages() -> None:
    assert WorldOptions().costs_of_sales is False
    with pytest.raises(ValueError, match="It needs fixed_costs"):
        WorldOptions(costs_of_sales=True)


def test_off_no_shop_is_drawn_again(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> FixedCosts:
        raise AssertionError("the world was asked for other costs")

    monkeypatch.setattr(assembly, "costs_of_sales", never)
    for options in (WorldOptions(), ON, replace(ON, other_costs=True, owner_pay=True)):
        assert "costs_of_sales" not in world_store(SEED, 0, MONDAY, 1, options).source["resolved"]


def answering(monkeypatch: pytest.MonkeyPatch) -> tuple[list[tuple], list[tuple]]:
    """Make the world answer a rent and wages that are easy to tell, and note what it is asked."""
    asked_first: list[tuple] = []
    asked_then: list[tuple] = []
    real = assembly.fixed_costs

    def first(seed: int, store: object, rows: object, shoppers: object, **more: object) -> object:
        asked_first.append((seed, store, tuple(rows), shoppers, more))
        return real(seed, store, rows, shoppers, **more)

    def then(
        seed: int, store: object, costs: FixedCosts, rows: object, shoppers: object, **more: object
    ) -> FixedCosts:
        asked_then.append((seed, store, costs, tuple(rows), shoppers, more))
        return replace(
            costs,
            rent_cents=costs.rent_cents + MORE_RENT,
            wages_cents=costs.wages_cents + MORE_WAGES,
        )

    monkeypatch.setattr(assembly, "fixed_costs", first)
    monkeypatch.setattr(assembly, "costs_of_sales", then)
    return asked_first, asked_then


# Without returns the shoppers that the world is asked about are not the store's own, and with
# catalog_habits the owner's habits are not the usual ones. Both have to reach the world.
@pytest.mark.parametrize("changes", [{}, {"returns": False}, {"catalog_habits": True}])
@pytest.mark.parametrize("index", [0, 3, 7])
def test_the_world_is_asked_with_the_costs_as_they_were_drawn(
    monkeypatch: pytest.MonkeyPatch, index: int, changes: dict[str, bool]
) -> None:
    asked_first, asked_then = answering(monkeypatch)
    off = world_store(SEED, index, MONDAY, 1, replace(ON, **changes))
    on = world_store(SEED, index, MONDAY, 1, replace(WITH, **changes))
    # Once for the store with the setting, and with the same store, range, shoppers and habits.
    (seed, store, costs, rows, shoppers, more) = asked_then[0]
    assert len(asked_then) == 1
    assert (seed, store, rows, shoppers, more) == asked_first[-1]
    assert costs == off.back_office.fixed_costs
    # Only the rent and the wages are the world's to change, and the store has what it answered.
    assert on.back_office.fixed_costs == replace(
        costs, rent_cents=costs.rent_cents + MORE_RENT, wages_cents=costs.wages_cents + MORE_WAGES
    )


@pytest.mark.parametrize("index", [0, 1, 3, 4])
def test_with_new_openings_the_world_is_asked_with_what_the_owner_knows(
    monkeypatch: pytest.MonkeyPatch, index: int
) -> None:
    """Rent goes by what an owner hopes to sell, and with new_openings they know more, or less.

    With seed 42 the stores 1 and 4 are new openings, and the stores 0 and 3 exist already.
    """
    options = replace(WITH, catalog_habits=True)
    drawn = world_store(SEED, index, MONDAY, 1, options).back_office.catalog_habits
    asked_first, asked_then = answering(monkeypatch)
    on = world_store(SEED, index, MONDAY, 1, replace(options, new_openings=True))
    knows = what_the_owner_knows(new_opening(SEED, on.store.store_id), drawn)
    assert knows != drawn
    # Both are asked once, with the same new habits and with the range that was bought by them.
    (first,), (then,) = asked_first, asked_then
    assert first[-1] == then[-1] == {"habits": knows}
    assert then[:2] + then[3:] == first
    assert tuple(first[2]) == tuple(on.back_office.rows)
    assert on.back_office.catalog_habits == knows


def test_the_money_of_the_first_day_goes_by_the_new_rent_and_wages(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    answering(monkeypatch)
    off = world_store(SEED, 3, MONDAY, 1, ON)
    on = world_store(SEED, 3, MONDAY, 1, WITH)
    was, now = off.back_office.fixed_costs, on.back_office.fixed_costs
    assert now.opening_reserve_cents != was.opening_reserve_cents
    more = (
        on.source["resolved"]["opening_cash_cents"] - off.source["resolved"]["opening_cash_cents"]
    )
    assert more == now.opening_reserve_cents - was.opening_reserve_cents


def test_the_owners_pay_goes_by_the_new_rent_and_wages(monkeypatch: pytest.MonkeyPatch) -> None:
    answering(monkeypatch)
    options = replace(WITH, other_costs=True, owner_pay=True)
    for index in (0, 3, 7):
        office = world_store(SEED, index, MONDAY, 1, options).back_office
        bills = weekly_cents(office.fixed_costs, office.other_costs.loan_cents)
        left = (office.expected_margin - bills) / 7 * A_MONTH
        assert office.owner_pay == owner_pay(SEED, office.store_id, left)
        assert office.planned_week_cents == pytest.approx(bills + office.planned_goods_cents)


def test_the_manifest_says_which_shops_are_new_openings_and_has_the_new_rent() -> None:
    new = 0
    for index in range(40):
        off = world_store(SEED, index, MONDAY, 1, ON)
        on = world_store(SEED, index, MONDAY, 1, WITH)
        says, was = on.source["resolved"], off.source["resolved"]
        opened_now = is_new_opening(SEED, on.store.store_id)
        new += opened_now
        assert says["costs_of_sales"] == {"new_opening": opened_now}
        assert says["fixed_costs"] == asdict(on.back_office.fixed_costs)
        # Nothing but the rent, the wages and the money that is kept back for them has moved.
        moved = {name for name in says if says[name] != was.get(name)}
        assert moved <= {"costs_of_sales", "fixed_costs", "opening_cash_cents"}
        same = {"rent_cents", "wages_cents"}
        assert {k: v for k, v in says["fixed_costs"].items() if k not in same} == {
            k: v for k, v in was["fixed_costs"].items() if k not in same
        }
    # Each run draws how many are new, 1 to 3 in 10. Both kinds are among forty.
    assert 0 < new < 40


def live(index: int, days: int) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, WITH)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


@pytest.mark.parametrize("index", [1, 5])
def test_a_whole_store_bills_the_new_rent_and_adds_up_and_twice_is_the_same(index: int) -> None:
    one, two = live(index, 100), live(index, 100)
    assert one == two
    assert reconcile(one.observed, one.hidden) == ()
    scenario = world_store(SEED, index, MONDAY, 100, WITH)
    costs = scenario.back_office.fixed_costs
    rents = [
        row.cents
        for row in one.observed.postings
        if row.kind == "invoice" and row.reference.startswith("landlord/")
    ]
    # Every month of the hundred days has the rent of the manifest, which is the world's new one.
    assert (
        costs.rent_cents
        != world_store(SEED, index, MONDAY, 1, ON).back_office.fixed_costs.rent_cents
    )
    assert len(rents) in (3, 4)
    assert set(rents) == {costs.rent_cents}
    # The bank is what the lines in the books say, on every evening.
    signs = {"sale": 1, "refund": -1, "payment": -1, "invoice": 0, "credit": 0}
    signs |= {"clearing": 1, "loan": 1, "owner": -1}
    cash: Counter[date] = Counter()
    for row in one.observed.postings:
        cash[row.day] += signs[row.kind] * row.cents
    bank = scenario.source["resolved"]["opening_cash_cents"]
    for row in one.observed.cash:
        bank += cash[row.day]
        assert row.cash_cents == bank


SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it(
    capsys: pytest.CaptureFixture[str],
) -> None:
    on = parse([*SMALL_RUN, "--fixed-costs", "--costs-of-sales"])
    assert on.settings.options == WITH
    assert on.run_id == default_run_id(on.settings)
    assert "with-costs-of-sales" in on.run_id
    with pytest.raises(SystemExit):
        parse([*SMALL_RUN, "--costs-of-sales"])
    assert "It needs fixed_costs" in capsys.readouterr().err
