"""A brand's trouble begins and ends on days of its own (network.disruption, own_spells)."""

from datetime import date, timedelta
from itertools import groupby
from statistics import mean

import pytest

from jambo_ml.simulate.world.carton_habits import carton_deliveries_by_habit
from jambo_ml.simulate.world.cartons import CartonOffer, CartonQuote
from jambo_ml.simulate.world.network import SPELL_DAYS, Disruption, deliveries, disruption
from jambo_ml.simulate.world.supplier_habits import supplier_habits
from jambo_ml.simulate.world.supply import Order, Terms

FIRST = date(2026, 1, 5)
BRANDS = [f"brand-{n}" for n in range(150)]
YEARS = 2


def days_of(brand: str, *, own: bool = True, seed: int = 42, first: date = FIRST) -> list:
    habits = supplier_habits(seed, brand)
    return [
        disruption(seed, brand, first + timedelta(days=n), habits=habits, own_spells=own)
        for n in range(365 * YEARS)
    ]


def lengths(days: list[Disruption]) -> list[int]:
    """How long each time of trouble lasts, without the two that the ends may cut."""
    runs = [(bad, len(list(run))) for bad, run in groupby(days, key=lambda day: day.hold_days)]
    return [length for bad, length in runs[1:-1] if bad]


@pytest.fixture(scope="module")
def lives() -> dict[bool, list[list[Disruption]]]:
    return {own: [days_of(brand, own=own) for brand in BRANDS] for own in (False, True)}


def test_trouble_has_no_fixed_length(lives: dict) -> None:
    before = {length for days in lives[False] for length in lengths(days)}
    now = [length for days in lives[True] for length in lengths(days)]
    assert {length % 14 for length in before} == {0}
    assert len(set(now)) > 25
    assert min(now) == SPELL_DAYS[0]
    assert max(now) <= SPELL_DAYS[1]
    assert mean(length < 14 for length in now) == pytest.approx(0.58, abs=0.06)


def test_it_begins_on_another_day_for_every_brand(lives: dict) -> None:
    def begins(own: bool) -> set[int]:
        return {
            n % 14
            for days in lives[own]
            for n in range(1, len(days))
            if days[n].hold_days and not days[n - 1].hold_days
        }

    assert len(begins(False)) == 1
    assert begins(True) == set(range(14))


def test_a_brand_is_in_trouble_as_much_and_as_often_as_before(lives: dict) -> None:
    share = {own: mean(bool(d.hold_days) for days in lives[own] for d in days) for own in lives}
    asked = mean(supplier_habits(42, brand).trouble_probability for brand in BRANDS)
    assert share[True] == pytest.approx(asked, abs=0.015)
    assert share[True] == pytest.approx(share[False], abs=0.02)
    times = {own: sum(len(lengths(days)) for days in lives[own]) for own in lives}
    assert times[True] == pytest.approx(times[False], rel=0.12)


def test_how_bad_it_is_stays_the_same(lives: dict) -> None:
    holds = {d.hold_days for days in lives[True] for d in days if d.hold_days}
    assert (min(holds), max(holds)) == (3, 35)
    for brand, days in zip(BRANDS[:20], lives[True], strict=False):
        risk = supplier_habits(42, brand).trouble_cancel_probability
        assert {d.cancellation_risk for d in days if d.hold_days} <= {risk}


def test_the_answer_goes_by_the_day_and_not_by_the_run() -> None:
    whole, later = days_of("brand-3"), days_of("brand-3", first=FIRST + timedelta(days=100))
    assert whole[100:] == later[: len(whole) - 100]
    assert days_of("brand-3", seed=7) != whole


def test_without_the_setting_the_calendar_s_fortnights_are_what_they_were() -> None:
    habits = supplier_habits(42, "brand-3")
    for n in range(200):
        day = FIRST + timedelta(days=n)
        assert disruption(42, "brand-3", day, habits=habits) == disruption(
            42, "brand-3", day, habits=habits, own_spells=False
        )


@pytest.mark.parametrize("together", [False, True])
def test_a_box_goes_by_the_spell_that_its_promise_is_in(together: bool) -> None:
    changed = 0
    for brand in BRANDS[:40]:
        habits = supplier_habits(42, brand)
        for n in range(0, 300, 20):
            day = FIRST + timedelta(days=n)
            order = Order(f"o/{n}", "boot-9", day - timedelta(days=10), 12, Terms(4000, 1, 1, 10))
            assert order.promised == day
            shock = disruption(42, brand, day, habits=habits, own_spells=True)
            asked = {"habits": habits, "one_shipment": together}
            got = deliveries(42, brand, order, own_spells=True, **asked)
            assert got == deliveries(42, brand, order, override=shock, **asked)
            changed += got != deliveries(42, brand, order, **asked)
    assert changed > 50


def test_it_needs_the_habits_of_the_brand() -> None:
    with pytest.raises(ValueError, match="habits"):
        disruption(42, "brand-1", FIRST, own_spells=True)
    with pytest.raises(ValueError, match="habits"):
        carton_deliveries_by_habit(42, carton_of("brand-1"), FIRST, own_spells=True)


def carton_of(brand: str) -> CartonQuote:
    sizes = (("s/a", 1), ("s/b", 2))
    return CartonQuote(CartonOffer("s", brand, sizes, 1005, 9, 30, 1), 2)


def test_a_carton_of_fixed_sizes_goes_by_them_too() -> None:
    changed = 0
    for brand in BRANDS[:60]:
        habits, quote = supplier_habits(42, brand), carton_of(brand)
        for n in range(0, 200, 20):
            day = FIRST + timedelta(days=n)
            promised = day + timedelta(days=quote.offer.lead_days)
            shock = disruption(42, brand, promised, habits=habits, own_spells=True)
            got = carton_deliveries_by_habit(42, quote, day, habits=habits, own_spells=True)
            assert got == carton_deliveries_by_habit(42, quote, day, habits=habits, override=shock)
            changed += got != carton_deliveries_by_habit(42, quote, day, habits=habits)
    assert changed > 30
