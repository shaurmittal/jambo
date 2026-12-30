"""What a store orders from a supplier on one evening travels together."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from statistics import mean

import pytest

from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.network import Disruption, deliveries
from jambo_ml.simulate.world.shipments import (
    ALL_IN_ONE,
    APART,
    NO_BOX_ON,
    Ships,
    on_a_box_day,
    shipped,
    ships,
)
from jambo_ml.simulate.world.supplier_habits import supplier_habits
from jambo_ml.simulate.world.supply import LONGEST_DELAY_DAYS, Order

D = date(2026, 3, 2)  # a Monday
USUAL = replace(
    supplier_habits(1, "a"),
    lead_days=14,
    late_probability=0.3,
    late_days=10.0,
    early_probability=0.2,
    early_days_most=4,
    split_probability=0.3,
    rest_days=8.0,
    rest_never_probability=0.1,
    cancel_probability=0.1,
    trouble_probability=0.0,
)
SUPPLIERS = [f"supplier-{n}" for n in range(400)]


def one(apart: bool, days: tuple[int, ...]) -> str:
    """A supplier that sends a part of the sizes apart or not, and brings no box on these days."""
    return next(
        s for s in SUPPLIERS if bool(ships(1, s).apart) == apart and ships(1, s).no_box_on == days
    )


TOGETHER, SOME_APART, NO_WEEKENDS = one(False, ()), one(True, ()), one(False, (5, 6))


def order(n: int, placed: date = D, store: str = "s", units: int = 12) -> Order:
    name = f"{store}/shoe/black/{n}"
    return Order(f"{name}/{placed}", name, placed, units, Terms(100, 1, 1, 14))


def evening(supplier: str, placed: date = D, store: str = "s", lines: int = 12) -> set[date]:
    """The days on which the first box of each line of one evening comes."""
    return {shipped(1, supplier, order(n, placed, store), USUAL)[0].due for n in range(lines)}


EVENINGS = [D + timedelta(n) for n in range(300)]


def test_the_sizes_of_one_evening_come_together() -> None:
    assert all(len(evening(TOGETHER, day)) == 1 for day in EVENINGS)
    # What was missing in the first box comes in one box too.
    for day in EVENINGS:
        rests = {
            events[1].due
            for n in range(12)
            if len(events := shipped(1, TOGETHER, order(n, day), USUAL)) == 2
        }
        assert len(rests) <= 1 and all(rest > min(evening(TOGETHER, day)) for rest in rests)


def test_other_evenings_other_stores_and_other_suppliers_have_boxes_of_their_own() -> None:
    late = [(min(evening(TOGETHER, day)) - day).days for day in EVENINGS]
    assert len(set(late)) > 15
    stores = {min(evening(TOGETHER, store=f"s{n}", lines=1)) for n in range(40)}
    assert len(stores) > 5
    others = [s for s in SUPPLIERS if ships(1, s).no_box_on == ()]
    assert len({min(evening(s, lines=1)) for s in others}) > 5


def test_some_suppliers_send_a_part_of_the_sizes_apart() -> None:
    days = [evening(SOME_APART, day, lines=30) for day in EVENINGS[:60]]
    assert mean(len(some) for some in days) > 1.5
    alone = 0
    for day in EVENINGS[:60]:
        found = [shipped(1, SOME_APART, order(n, day), USUAL)[0].due for n in range(30)]
        alone += 30 - Counter(found).most_common(1)[0][1]
    # A line on its own can still come on the day of the big box.
    assert 0.3 * ships(1, SOME_APART).apart < alone / 1800 <= 1.2 * ships(1, SOME_APART).apart


@pytest.mark.parametrize("trouble", [None, Disruption(20, cancellation_risk=0.3)])
def test_the_odds_of_a_single_size_stay_what_they_were(trouble: Disruption | None) -> None:
    def odds(together: bool) -> dict[str, float]:
        """One line an evening, so that every one of them has its own luck."""
        n = 6000
        plans = [
            deliveries(
                1,
                TOGETHER,
                order(0, D + timedelta(i % 300), f"s{i}"),
                habits=USUAL,
                override=trouble,
                one_shipment=together,
            )
            for i in range(n)
        ]
        late = [(plan[0].due - D).days - i % 300 - 14 for i, plan in enumerate(plans)]
        two = [plan for plan in plans if len(plan) == 2]
        return {
            "late": sum(x > 0 for x in late) / n,
            "early": sum(x < 0 for x in late) / n,
            "very late": sum(x > 25 for x in late) / n,
            "days": mean(late) / 15,
            "two boxes": len(two) / n,
            "rest": mean((b.due - a.due).days for a, b in two) / 15,
            "never": sum(sum(e.received for e in plan) == 0 for plan in plans) / n,
            "units": mean(sum(e.received for e in plan) for plan in plans) / 12,
        }

    before, now = odds(False), odds(True)
    assert now == pytest.approx(before, abs=0.03)
    assert now != before


def test_nothing_gets_lost_and_the_last_box_is_the_final_one() -> None:
    for n in range(500):
        line = order(n % 12, EVENINGS[n % 300], units=1 + n % 7)
        plan = shipped(1, SOME_APART, line, USUAL)
        assert sum(e.received + e.cancelled for e in plan) == line.units
        assert [e.event_id.rpartition("/")[2] for e in plan] == ["partial", "final"][-len(plan) :]
        assert all(e.due > line.placed for e in plan)
        assert plan == tuple(sorted(plan, key=lambda e: e.due))
        assert plan == shipped(1, SOME_APART, line, USUAL)


def test_an_order_cut_in_two_has_something_in_both_boxes() -> None:
    cut = replace(USUAL, split_probability=1.0, cancel_probability=0.0, rest_never_probability=0.0)
    for n in range(400):
        line = order(n % 12, EVENINGS[n % 300], units=2 + n % 3)
        first, rest = shipped(1, NO_WEEKENDS, line, cut)
        assert first.received and rest.received and rest.due > first.due
        assert not any(e.due.weekday() in (5, 6) for e in (first, rest))
        # The rest of it can also never come, and that is told on the day it would have.
        never = shipped(1, NO_WEEKENDS, line, replace(cut, rest_never_probability=1.0))
        assert never == (first, replace(rest, received=0, cancelled=rest.received))
    assert len(shipped(1, TOGETHER, order(1, units=1), cut)) == 1


def test_an_early_box_can_come_on_any_day_after_the_order() -> None:
    early = replace(USUAL, late_probability=0.0, early_probability=1.0, early_days_most=30)
    days = Counter()
    for n in range(2000):
        line = replace(order(0, EVENINGS[n % 300], f"s{n}"), terms=Terms(100, 1, 1, 5))
        days[(shipped(1, TOGETHER, line, early)[0].due - line.placed).days] += 1
    assert set(days) == {1, 2, 3, 4} and min(days.values()) > 400


def test_a_bad_fortnight_holds_up_the_whole_box() -> None:
    held, lost = Disruption(20), Disruption(20, cancellation_risk=1.0)
    for day in EVENINGS[:50]:
        lines = [order(n, day) for n in range(8)]

        def plans(trouble: Disruption, lines: list[Order] = lines) -> list[tuple]:
            return [
                deliveries(1, TOGETHER, x, habits=USUAL, override=trouble, one_shipment=True)
                for x in lines
            ]

        (when,) = {plan[0].due for plan in plans(held)}
        assert 5 <= (when - min(evening(TOGETHER, day))).days <= 35
        # What it costs is told on the day of the box.
        assert {plan[0].due for plan in plans(lost)} == {when}
        assert all(plan[0].cancelled == 12 and len(plan) == 1 for plan in plans(lost))
        assert plans(Disruption(shutdown=True)) != plans(Disruption())


def test_no_box_comes_on_a_weekend_from_most_suppliers() -> None:
    days = Counter(
        event.due.weekday()
        for day in EVENINGS
        for n in range(4)
        for event in shipped(1, NO_WEEKENDS, order(n, day), USUAL)
    )
    assert set(days) == set(range(5))
    rule = ships(1, NO_WEEKENDS)
    friday, monday = D + timedelta(4), D + timedelta(7)
    assert on_a_box_day(rule, friday, D) == friday
    assert on_a_box_day(rule, friday + timedelta(1), D) == friday
    assert on_a_box_day(rule, friday + timedelta(2), D) == monday
    # Never on the evening of the order itself.
    assert on_a_box_day(rule, friday + timedelta(1), friday) == monday


def test_no_box_is_later_than_the_latest_there_was() -> None:
    slow = replace(USUAL, late_probability=0.8, late_days=60.0, rest_days=60.0)
    late = []
    for n in range(4000):
        line = order(n % 5, D + timedelta(n % 300), f"s{n % 50}")
        plan = shipped(1, TOGETHER, line, slow, hold_days=35)
        late.append((plan[-1].due - line.promised).days)
        assert len(plan) == 1 or plan[0].due < plan[1].due
    assert LONGEST_DELAY_DAYS - 3 < max(late) <= LONGEST_DELAY_DAYS + 1
    # And no single day stands out.
    assert max(Counter(x for x in late if x >= 90).values()) < 0.03 * len(late)


def test_each_supplier_ships_in_its_own_way() -> None:
    found = [ships(seed, s) for seed in range(10) for s in SUPPLIERS]
    some = [rule.apart for rule in found if rule.apart]
    assert 1 - len(some) / 4000 == pytest.approx(ALL_IN_ONE, abs=0.03)
    assert APART[0] <= min(some) < 0.03 and 0.38 < max(some) <= APART[1]
    days = Counter(rule.no_box_on for rule in found)
    for which, share in NO_BOX_ON.items():
        assert days[which] / 4000 == pytest.approx(share, abs=0.03)
    assert len({ships(seed, "a") for seed in range(30)}) > 5


def test_what_cannot_be_is_refused() -> None:
    for wrong in ((-0.1, ()), (1.1, ()), ("a", ()), (0, (7,)), (0, (5, 5)), (0, tuple(range(7)))):
        with pytest.raises(ValueError, match="impossible way to ship"):
            Ships(*wrong)
    with pytest.raises(ValueError, match="missing supplier"):
        ships(1, " ")
    with pytest.raises(ValueError, match="own habits"):
        deliveries(1, "a", order(1), one_shipment=True)
