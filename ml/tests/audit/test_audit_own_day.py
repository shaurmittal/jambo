"""own_day.py has to tell trouble that is shared from a day that is shared."""

from datetime import date, timedelta

import polars as pl
import pytest

from jambo_ml.simulate.audit.own_day import own_day
from jambo_ml.simulate.world.network import deliveries, disruption
from jambo_ml.simulate.world.supplier_habits import supplier_habits
from jambo_ml.simulate.world.supplier_kinds import supplier_kind
from jambo_ml.simulate.world.supply import Order, Terms

SEED = 42
# With one_shipment or not, and with supplier_kinds, which needs it.
WAYS = [{}, {"one_shipment": True}, {"one_shipment": True, "supplier_kinds": True}]


def late_boxes(
    *, one_day: bool, one_shipment: bool = False, supplier_kinds: bool = False
) -> pl.DataFrame:
    """Boxes of suppliers in trouble. The guess is the day of another box in the same trouble."""
    rows = []
    # Most brands are seldom in trouble when each is of a kind, so more of them are asked.
    for n in range(4000 if supplier_kinds else 400):
        supplier, promised = f"supplier-{n}", date(2026, 3, 2)
        habits, short = supplier_habits(SEED, supplier), None
        if supplier_kinds:
            kind = supplier_kind(SEED, supplier, habits)
            habits, short = kind.habits, kind.short_boxes
        if not disruption(SEED, supplier, promised, habits=habits).hold_days:
            continue
        late = []
        for name in ("a", "b"):
            order = Order(
                f"{name}-{n}", f"{name}/any", promised - timedelta(days=9), 6, Terms(100, 1, 1, 9)
            )
            events = deliveries(
                SEED,
                supplier,
                order,
                habits=habits,
                one_shipment=one_shipment,
                short_boxes=short,
            )
            late += [(e.due - promised).days for e in events if e.received][:1]
        if len(late) == 2 and min(late) > 0:
            days, guess = late
            rows.append(("store-0", supplier, promised, f"a-{n}", days, days if one_day else guess))
    names = ["store_id", "supplier_id", "promised_day", "order_id", "days", "neighbours"]
    return pl.DataFrame(rows, schema=names, orient="row")


@pytest.mark.parametrize("way", WAYS)
def test_boxes_with_a_day_of_their_own_are_right_as_often_as_chance(way: dict[str, bool]) -> None:
    boxes = late_boxes(one_day=False, **way)
    found = own_day(boxes, SEED, **way)
    assert found.orders == boxes.height > 30
    assert found.by_chance[4] <= found.right <= found.by_chance[-4]


@pytest.mark.parametrize("way", WAYS)
def test_boxes_that_share_their_day_are_far_above_chance(way: dict[str, bool]) -> None:
    boxes = late_boxes(one_day=True, **way)
    found = own_day(boxes, SEED, **way)
    assert found.right == found.orders > 2 * found.by_chance[-1]
    assert "0% of them" in str(found)


def test_with_kinds_of_suppliers_the_habits_of_the_kind_give_the_days() -> None:
    """The same boxes, with the odds worked out from the habits before the kind was known."""
    way = {"one_shipment": True, "supplier_kinds": True}
    boxes = late_boxes(one_day=False, **way)
    known, before = own_day(boxes, SEED, **way), own_day(boxes, SEED, one_shipment=True)
    assert known.by_chance != before.by_chance
