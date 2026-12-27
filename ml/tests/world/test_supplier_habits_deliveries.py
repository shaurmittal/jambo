"""Deliveries by a supplier's own habits (supply.py, network.py, suppliers.py)."""

from collections import Counter, defaultdict
from collections.abc import Callable, Iterator
from dataclasses import replace
from datetime import date, timedelta
from functools import cache
from statistics import fmean

import pytest

from jambo_ml.simulate.world.commitments import PurchaseLedger
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.network import Disruption, deliveries, disruption
from jambo_ml.simulate.world.supplier_habits import SupplierHabits, supplier_habits
from jambo_ml.simulate.world.suppliers import SupplierTerms, supplier_terms
from jambo_ml.simulate.world.supply import LONGEST_DELAY_DAYS, Fulfillment, Order, supply

MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
PLAIN = replace(
    supplier_habits(42, "plain"),
    late_probability=0.0,
    early_probability=0.0,
    split_probability=0.0,
    rest_never_probability=0.0,
    cancel_probability=0.0,
    trouble_probability=0.0,
)


def order(n: int, units: int = 12, lead_days: int = 14) -> Order:
    placed = MONDAY + n % 365 * DAY
    variant = f"s/v{n}"
    return Order(f"{placed}/{variant}", variant, placed, units, Terms(500, lead_days=lead_days))


def days_late(ordered: Order, events: tuple[Fulfillment, ...]) -> int:
    return (events[0].due - ordered.promised).days


@cache
def drawn() -> list[tuple[int, str, Order, SupplierHabits, tuple[Fulfillment, ...]]]:
    """Twelve thousand orders with 200 suppliers, each delivered by its supplier's habits."""
    rows = []
    for n in range(12_000):
        seed, name = n % 50, f"supplier-{n % 4}"
        habits = supplier_habits(seed, name)
        terms = supplier_terms(seed, name, habits=habits)
        ordered = order(n, terms.pack * (1 + n % 3), terms.lead_days)
        rows.append((seed, name, ordered, habits, deliveries(seed, name, ordered, habits=habits)))
    return rows


# --- What must always hold ---


def test_every_unit_comes_or_is_cancelled_after_the_day_of_the_order() -> None:
    for _, _, ordered, _, events in drawn():
        assert sum(e.received + e.cancelled for e in events) == ordered.units
        assert all(e.due > ordered.placed for e in events)
        assert all(type(e.received) is int and type(e.cancelled) is int for e in events)
        ids = [e.event_id.removeprefix(ordered.order_id) for e in events]
        assert ids in (["/final"], ["/partial", "/final"])
        if len(events) == 2:
            first, last = events
            assert first.received and not first.cancelled and first.due < last.due


def test_the_books_can_settle_every_delivery() -> None:
    for _, name, ordered, habits, events in drawn():
        book = PurchaseLedger("s", "USD")
        book.accept(ordered, name, net_days=habits.net_days)
        for event in events:
            book.settle(ordered.order_id, event, day=event.due)
        assert book.reserved_cents == book.on_order(ordered.variant_id) == 0


def test_an_order_gets_the_same_deliveries_whatever_was_asked_before() -> None:
    disruption.cache_clear()
    supplier_habits.cache_clear()
    for seed, name, ordered, _, events in reversed(drawn()):
        assert deliveries(seed, name, ordered, habits=supplier_habits(seed, name)) == events


@pytest.mark.parametrize("name", ["delay_probability", "split_probability", "cancel_probability"])
def test_habits_and_a_probability_of_the_callers_own_do_not_mix(name: str) -> None:
    with pytest.raises(ValueError, match="habits"):
        supply(1, order(1), habits=PLAIN, **{name: 0.9})
    with pytest.raises(ValueError, match="habits"):
        deliveries(1, "x", order(1), habits=PLAIN, **{name: 0.9})


# --- Each habit does what it says ---


def share(
    habits: SupplierHabits,
    happened: Callable[[Order, tuple[Fulfillment, ...]], object],
    units: int = 12,
) -> float:
    orders = [order(n, units) for n in range(4000)]
    return fmean(bool(happened(o, supply(3, o, habits=habits))) for o in orders)


def test_a_supplier_without_troubles_delivers_on_the_day() -> None:
    for n in range(500):
        o = order(n)
        whole = (Fulfillment(o.order_id + "/final", o.promised, 12, 0),)
        assert deliveries(3, "x", o, habits=PLAIN) == whole


@pytest.mark.parametrize("p", [0.1, 0.45])
def test_each_thing_happens_as_often_as_the_habit_says(p: float) -> None:
    late = replace(PLAIN, late_probability=p)
    assert share(late, lambda o, e: days_late(o, e) > 0) == pytest.approx(p, abs=0.03)
    early = replace(PLAIN, early_probability=p)
    assert share(early, lambda o, e: days_late(o, e) < 0) == pytest.approx(p, abs=0.03)
    both = replace(PLAIN, early_probability=p, late_probability=p)
    assert share(both, lambda o, e: days_late(o, e) != 0) == pytest.approx(2 * p, abs=0.03)
    split = replace(PLAIN, split_probability=p)
    assert share(split, lambda _, e: len(e) == 2) == pytest.approx(p, abs=0.03)
    assert share(split, lambda _, e: len(e) == 2, units=1) == 0
    cancels = replace(PLAIN, cancel_probability=p)
    assert share(cancels, lambda _, e: e[-1].cancelled) == pytest.approx(p, abs=0.03)


def test_the_rest_of_a_split_order_sometimes_never_comes() -> None:
    habits = replace(PLAIN, split_probability=1, rest_never_probability=0.3)
    assert share(habits, lambda _, e: e[0].received and not e[1].received) == pytest.approx(
        0.3, abs=0.03
    )
    # It is about the rest only. An order that comes in one box is not cancelled by it.
    whole = replace(habits, split_probability=0)
    assert share(whole, lambda _, e: e[-1].cancelled) == 0


@pytest.mark.parametrize("average", [3.0, 14.5, 25.0])
def test_most_late_boxes_are_a_little_late_and_a_few_very(average: float) -> None:
    habits = replace(PLAIN, late_probability=1, late_days=average)
    late = sorted(days_late(o, supply(3, o, habits=habits)) for o in map(order, range(4000)))
    assert late[0] == 1 and late[-1] <= 120
    assert fmean(late) == pytest.approx(average, rel=0.1)
    assert late[len(late) // 2] < average
    assert late[-1] > 4 * average
    # No day at the end of the range collects what would have been later.
    assert late.count(late[-1]) <= 3


def test_an_early_box_is_a_few_days_early_and_never_on_the_day_of_the_order() -> None:
    habits = replace(PLAIN, early_probability=1, early_days_most=5)
    early = Counter(days_late(o, supply(3, o, habits=habits)) for o in map(order, range(2000)))
    assert set(early) == {-5, -4, -3, -2, -1}
    for lead_days in (1, 2, 3):
        for n in range(300):
            o = order(n, lead_days=lead_days)
            (only,) = supply(3, o, habits=habits)
            assert o.placed < only.due <= o.promised


def test_a_bad_fortnight_cancels_as_often_as_the_supplier_does() -> None:
    habits = replace(PLAIN, trouble_probability=1, trouble_cancel_probability=0.3)
    runs = [deliveries(3, "x", o, habits=habits) for o in map(order, range(3000))]
    assert fmean(not any(e.received for e in run) for run in runs) == pytest.approx(0.3, abs=0.03)


def test_nothing_comes_later_than_the_longest_delay_also_in_a_bad_fortnight() -> None:
    """A supplier's own delay, the trouble and the wait for the rest add up, but only so far."""
    # The latest supplier there can be, and every fortnight is a bad one.
    worst = replace(
        PLAIN,
        late_probability=0.5,
        late_days=25.0,
        split_probability=0.5,
        rest_days=25.0,
        trouble_probability=1.0,
        trouble_cancel_probability=0.1,
    )
    of_the_worst = [(o, deliveries(3, "x", o, habits=worst)) for o in map(order, range(40_000))]
    as_drawn = [(o, events) for _, _, o, _, events in drawn()]
    reached = []
    for runs in (of_the_worst, as_drawn):
        latest = []
        for o, events in runs:
            days = [(event.due - o.promised).days for event in events]
            assert days == sorted(days) and days[-1] <= LONGEST_DELAY_DAYS
            latest.append(days[-1] == LONGEST_DELAY_DAYS)
        reached.append(fmean(latest))
    # Some boxes of the worst supplier would have been later still. For suppliers as they are
    # drawn the limit is hardly ever reached, so it leaves no heap of orders on one day.
    assert reached[0] > 0
    assert reached[1] < 0.002


def test_the_limit_leaves_every_other_order_as_it_was() -> None:
    habits = replace(PLAIN, late_probability=1, late_days=25.0, split_probability=0.5)
    for o in map(order, range(5000)):
        held = deliveries(3, "x", o, override=Disruption(20), habits=habits)
        own = supply(3, o, habits=habits)
        waits = {(after.due - before.due).days for after, before in zip(held, own, strict=True)}
        if (held[-1].due - o.promised).days < LONGEST_DELAY_DAYS:
            assert len(waits) == 1  # both boxes of an order sit out the same trouble


def test_a_shutdown_still_cancels_everything() -> None:
    (only,) = deliveries(4, "x", order(1), override=Disruption(7, True), habits=PLAIN)
    assert only.received == 0 and only.cancelled == 12 and only.due > order(1).promised


def test_a_given_disruption_takes_the_place_of_the_drawn_one() -> None:
    habits = replace(PLAIN, trouble_probability=1)
    for o in map(order, range(200)):
        shock = disruption(3, "x", o.promised, habits=habits)
        assert 3 <= shock.hold_days <= 35
        assert shock.cancellation_risk == habits.trouble_cancel_probability
        usual = deliveries(3, "x", o, habits=habits)
        assert deliveries(3, "x", o, override=shock, habits=habits) == usual
        assert deliveries(3, "x", o, override=Disruption(), habits=habits) == supply(
            3, o, habits=habits
        )


# --- The terms ---


def test_the_terms_are_the_suppliers_own() -> None:
    for seed in range(50):
        for name in ("a", "b"):
            habits = supplier_habits(seed, name)
            terms = supplier_terms(seed, name, habits=habits)
            assert terms == SupplierTerms(habits.lead_days, habits.pack, habits.pack)
            for limit in range(1, 14):
                cut = supplier_terms(seed, name, pack_limit=limit, habits=habits)
                assert cut.lead_days == habits.lead_days and cut.pack == cut.minimum
                assert cut.pack <= limit and habits.pack % cut.pack == 0
                assert cut.at_cost(500).valid(3 * cut.pack)


# --- The habits the reviews found (docs/leak-audit-2026-12-28.md) ---


def late_neighbours(own_habits: bool) -> Iterator[tuple[int, int]]:
    """For each order of a bad fortnight: its lateness, and the commonest of the other orders
    that this supplier had promised for the same day. This is how the audit guessed it."""
    for supplier in range(300):
        name = f"supplier-{supplier}"
        habits = supplier_habits(42, name) if own_habits else None
        promised = MONDAY + 14 * DAY
        if not disruption(42, name, promised, habits=habits).hold_days:
            continue
        late = []
        for n in range(20):
            o = Order(f"{MONDAY}/{name}/{n}", f"s/{n}", MONDAY, 12, Terms(500, lead_days=14))
            events = deliveries(42, name, o, habits=habits)
            late.append((events[0].due - o.promised).days)
        for n, days in enumerate(late):
            others = Counter(late[:n] + late[n + 1 :])
            yield days, others.most_common(1)[0][0]


def test_one_late_box_does_not_give_away_the_others() -> None:
    before = [mine == guess for mine, guess in late_neighbours(own_habits=False)]
    after = [mine == guess for mine, guess in late_neighbours(own_habits=True)]
    assert len(before) > 200 and len(after) > 200
    assert fmean(before) > 0.7  # the habit the audit found
    assert fmean(after) < 0.15


def test_a_bad_fortnight_still_shows_in_all_of_a_suppliers_orders() -> None:
    """The trouble is shared, only its exact number of days is not."""
    late = [mine for mine, _ in late_neighbours(own_habits=True)]
    assert fmean(days > 0 for days in late) > 0.9


def test_a_first_box_is_not_always_followed_by_the_rest_within_a_fortnight() -> None:
    gaps, never, boxes = [], 0, Counter()
    for _, _, _, _, events in drawn():
        boxes[len(events)] += 1
        if len(events) == 2:
            gaps.append((events[1].due - events[0].due).days)
            never += events[1].received == 0
    assert boxes[1] > 1000 and boxes[2] > 1000
    assert 0.05 < never / boxes[2] < 0.4
    assert 0.1 < fmean(gap > 14 for gap in gaps) < 0.6
    assert min(gaps) == 1 and max(gaps) <= 90


def test_suppliers_are_not_late_equally_often() -> None:
    by_supplier = defaultdict(list)
    for seed, name, ordered, _, events in drawn():
        by_supplier[seed, name].append(days_late(ordered, events) > 0)
    rates = sorted(fmean(late) for late in by_supplier.values())
    assert rates[10] < 0.2 and rates[-10] > 0.5
    assert any(days_late(o, e) < 0 for _, _, o, _, e in drawn())


def test_a_suppliers_trouble_is_not_one_of_three_levels() -> None:
    names = [f"supplier-{n}" for n in range(200)]
    fortnights = [MONDAY + 14 * n * DAY for n in range(200)]
    rates = []
    for name in names:
        habits = supplier_habits(42, name)
        hit = fmean(disruption(42, name, d, habits=habits).hold_days > 0 for d in fortnights)
        assert hit == pytest.approx(habits.trouble_probability, abs=0.13)
        rates.append(hit)
    tenths = Counter(int(rate * 100) // 3 for rate in rates)
    assert len(tenths) >= 9 and max(tenths.values()) < 60
