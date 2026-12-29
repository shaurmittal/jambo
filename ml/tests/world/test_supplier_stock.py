"""Suppliers who have none of a size for a while, or stop making a shoe."""

from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.catalog import Variant
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.spells import forget
from jambo_ml.simulate.world.supplier_stock import (
    NoneLeft,
    SupplierStock,
    none_left,
    refused,
    still_wanted,
    stops_on,
    supplier_stock,
)
from jambo_ml.simulate.world.supply import Order

D = date(2026, 1, 5)
DAY = timedelta(days=1)
ROW = Variant("store-0", "style-1", "black", 2, "8", "supplier-3", D, 4000, 9000, 4)
RUNS_OUT = SupplierStock(runs_out=1.0, stops_a_year=0.0, half_life_days=100.0)
STOPS = SupplierStock(runs_out=0.0, stops_a_year=0.4, half_life_days=100.0)


def shoes(count: int) -> list[Variant]:
    return [replace(ROW, style_id=f"style-{n}") for n in range(count)]


def test_a_size_is_gone_at_the_end_of_a_run_and_back_on_the_day_that_was_said() -> None:
    parts = []
    for row in shoes(40):
        said = [none_left(42, RUNS_OUT, row, D + n * DAY) for n in range(700)]
        n = next(n for n in range(700) if said[n] is None)  # begin with a run that has some
        while (gone := next((m for m in range(n, 700) if said[m]), None)) is not None:
            back = said[gone].back
            until = (back - D).days
            if until >= 700:
                break
            # The same answer on each day of the gap, and some on the day that was said.
            assert set(said[gone:until]) == {NoneLeft(back)}
            assert said[until] is None
            parts.append(until - gone)
            n = until
    assert len(parts) > 100
    assert 2 <= min(parts) < 8
    assert 60 < max(parts) <= 91


def test_each_run_has_luck_of_its_own() -> None:
    """A size that was sold out once is not one that always is."""
    half = SupplierStock(0.5, 0.0, 100.0)
    for row in shoes(5):
        backs = {none_left(42, half, row, D + n * DAY) for n in range(9000)} - {None}
        assert 25 < len(backs) < 65  # of about 90 runs


def test_the_sizes_of_a_shoe_run_out_each_by_itself() -> None:
    other = replace(ROW, size="9", size_index=3)
    days = [D + n * DAY for n in range(2000)]
    one, two = ([bool(none_left(42, RUNS_OUT, row, day)) for day in days] for row in (ROW, other))
    assert one != two
    assert mean(a and b for a, b in zip(one, two, strict=True)) < 0.2


def test_how_much_of_the_time_there_is_none_goes_by_the_supplier() -> None:
    def share(rule: SupplierStock) -> float:
        return mean(
            none_left(7, rule, row, D + n * DAY) is not None
            for row in shoes(300)
            for n in range(0, 400, 40)
        )

    assert share(SupplierStock(0.0, 0.0, 100.0)) == 0
    assert share(SupplierStock(0.6, 0.0, 100.0)) == pytest.approx(0.6 * 0.275, abs=0.03)
    assert share(RUNS_OUT) == pytest.approx(0.275, abs=0.03)


def test_a_stopped_shoe_is_gone_in_every_size_and_for_good() -> None:
    row = next(row for row in shoes(50) if (stops_on(42, STOPS, row) - D).days in range(30, 400))
    stops = stops_on(42, STOPS, row)
    for size in ("8", "9", "10"):
        same = replace(row, size=size)
        assert none_left(42, STOPS, same, stops - DAY) is None
        for n in (0, 1, 500, 5000):
            assert none_left(42, STOPS, same, stops + n * DAY) == NoneLeft(None)


def test_as_many_stop_in_a_year_as_the_rule_says_and_none_on_the_first_day() -> None:
    days = [(stops_on(42, STOPS, row) - D).days for row in shoes(2000)]
    assert min(days) >= 1
    assert mean(day <= 365 for day in days) == pytest.approx(0.4, abs=0.03)
    # Of those that are still made after a year, as many stop in the next.
    left = [day for day in days if day > 365]
    assert mean(day <= 730 for day in left) == pytest.approx(0.4, abs=0.04)
    # A shoe that comes later begins later.
    later = replace(ROW, launch=D + 100 * DAY)
    assert stops_on(42, STOPS, later) == stops_on(42, STOPS, ROW) + 100 * DAY
    assert stops_on(42, SupplierStock(1.0, 0.0, 100.0), ROW) is None
    # So late that no calendar has the day.
    assert stops_on(42, SupplierStock(0.0, 1e-9, 100.0), ROW) is None


def test_nobody_promises_a_run_that_never_comes() -> None:
    """A shoe that stops before the next run is not coming back, and the supplier says so."""
    both = SupplierStock(1.0, 0.4, 100.0)
    never = again = 0
    for row in shoes(400):
        stops = stops_on(42, both, row)
        for n in range(0, 400, 5):
            day = D + n * DAY
            said = none_left(42, both, row, day)
            if said is None:
                assert day < stops
            elif said.back is None:
                never += day < stops
                expected = none_left(42, RUNS_OUT, row, day)
                assert stops <= day or expected.back >= stops
            else:
                again += 1
                assert day < said.back < stops
    assert never > 50
    assert again > 50


def test_a_stopped_shoe_is_wanted_less_and_less_and_no_other_is() -> None:
    row = next(row for row in shoes(50) if (stops_on(42, STOPS, row) - D).days in range(30, 400))
    stops = stops_on(42, STOPS, row)
    assert still_wanted(42, STOPS, row, D) == still_wanted(42, STOPS, row, stops) == 1
    assert still_wanted(42, STOPS, row, stops - DAY) == 1
    assert still_wanted(42, STOPS, row, stops + DAY) == pytest.approx(0.5**0.01)
    assert still_wanted(42, STOPS, row, stops + 100 * DAY) == pytest.approx(0.5)
    assert still_wanted(42, STOPS, row, stops + 300 * DAY) == pytest.approx(0.125)
    assert still_wanted(42, STOPS, replace(row, size="10"), stops + 100 * DAY) == 0.5
    # What is only sold out for a while is wanted as before.
    assert all(still_wanted(42, RUNS_OUT, ROW, D + n * DAY) == 1 for n in range(0, 2000, 50))


def test_the_answer_goes_by_nothing_but_the_day() -> None:
    days = [D + n * DAY for n in range(300)]
    rule = SupplierStock(0.5, 0.3, 100.0)
    said = [none_left(42, rule, ROW, day) for day in days]
    forget()
    assert [none_left(42, rule, ROW, day) for day in reversed(days)] == said[::-1]
    # What the store has and pays does not count.
    other = replace(ROW, opening_units=0, price_cents=20_000)
    assert [none_left(42, rule, other, day) for day in days] == said
    assert [none_left(7, rule, ROW, day) for day in days] != said


def test_a_refused_order_is_called_off_within_days_and_nothing_comes() -> None:
    terms = Terms(4000, 1, 1, 21)
    waits = set()
    for n in range(200):
        order = Order(f"order-{n}", ROW.variant_id, D, 6, terms)
        (event,) = refused(42, order)
        assert (event.event_id, event.received, event.cancelled) == (f"order-{n}/final", 0, 6)
        waits.add((event.due - D).days)
    assert waits == {1, 2, 3, 4, 5}


def test_a_supplier_has_one_answer_and_others_have_their_own() -> None:
    assert supplier_stock(42, "supplier-1") == supplier_stock(42, "supplier-1")
    rules = [supplier_stock(seed, f"supplier-{n}") for seed in (42, 7) for n in range(500)]
    assert len({rule.runs_out for rule in rules}) == 1000
    for name, high in (("runs_out", 0.6), ("stops_a_year", 0.4)):
        values = [getattr(rule, name) for rule in rules]
        assert 0 <= min(values) < 0.02
        assert high - 0.02 < max(values) <= high
        assert mean(values) == pytest.approx(high / 2, abs=0.02)
    lives = [rule.half_life_days for rule in rules]
    assert 60 <= min(lives) < 62
    assert 355 < max(lives) <= 365
    # Short ones are commoner: half are below the middle by ratio, which is 148.
    assert mean(life < 148 for life in lives) == pytest.approx(0.5, abs=0.05)
    long = [rule.half_life_days > 148 for rule in rules if rule.stops_a_year > 0.2]
    assert mean(long) == pytest.approx(0.5, abs=0.07)
    often = [rule.stops_a_year > 0.2 for rule in rules if rule.runs_out > 0.3]
    assert mean(often) == pytest.approx(0.5, abs=0.07)


def test_what_cannot_be_is_refused() -> None:
    for wrong in (
        {"runs_out": 1.1},
        {"runs_out": -0.1},
        {"stops_a_year": 1.0},
        {"runs_out": "1"},
        {"half_life_days": 0.0},
        {"half_life_days": float("nan")},
    ):
        with pytest.raises(ValueError, match="impossible supplier stock"):
            replace(RUNS_OUT, **wrong)
    with pytest.raises(ValueError, match="supplier identity"):
        supplier_stock(42, " ")
