"""Small fixtures calling the seasonal owner methods at 97aa2cc."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from types import SimpleNamespace
from unittest.mock import Mock

from jambo_ml.simulate.world.core_styles import core_rule

from jambo_ml.simulate.assembly_back_office import WorldBackOffice
from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.supply import Fulfillment, Order

DAY = timedelta(days=1)


def check(lead: int, early: int) -> None:
    owner = object.__new__(WorldBackOffice)
    owner.seed = 42
    owner._careful = object()  # Only presence is consulted on the fast core path.
    owner.store_id = "store-0"
    row = SimpleNamespace(style_id="runner", color="blue", variant_id="size8")
    item = row.style_id, row.color
    launch = date(2026, 11, 15)
    owner._core_rule = replace(core_rule(42, owner.store_id), season_days=90, refilled_share=1)
    owner._core = set()
    owner._seasons_begin = {item: launch}
    owner._dropped = set()
    owner._marked_down = {}
    owner._season_due = {}
    owner._season_bought = {}
    owner.terms = {row.variant_id: SimpleNamespace(lead_days=lead)}
    owner.policy = SimpleNamespace(launch_buffer_days=early)
    due = launch - (lead + early) * DAY
    assert owner._season_buy(row, due - DAY) is None
    assert owner._season_buy(row, due) is not None
    assert owner._season_due[row.variant_id] == launch
    owner._season_bought[row.variant_id] = (launch, "first")
    assert owner._season_buy(row, launch) is None
    assert row.variant_id not in owner._season_due
    assert owner._season_buy(row, launch.replace(year=2027)) is not None
    owner._season_bought.clear()
    owner._marked_down[row.variant_id] = 1000
    assert owner._season_buy(row, launch) is None
    assert owner._season_buy(row, due) is not None
    owner._marked_down.clear()
    owner._dropped.add(item)
    assert owner._season_buy(row, due) is None
    owner._dropped.clear()
    fast = frozenset([item])
    edge = launch + (90 - 14 - lead) * DAY
    assert owner._most_to_refill(row, launch - DAY, None, fast) == 0
    assert owner._most_to_refill(row, launch, None, frozenset()) == 0
    assert owner._most_to_refill(row, launch, None, fast) is None
    assert owner._most_to_refill(row, edge, None, fast) is None
    assert owner._most_to_refill(row, edge + DAY, None, fast) == 0
    owner._core_rule = replace(owner._core_rule, refilled_share=0)
    assert owner._most_to_refill(row, launch, None, fast) == 0
    owner._core.add(row.style_id)
    assert owner._most_to_refill(row, edge + DAY, None, fast) is None


def cancellation(qty: int, received: int, new: bool) -> None:
    start = date(2026, 1, 12)
    placed = start - 7 * DAY
    owner = object.__new__(WorldBackOffice)
    owner.first_day = placed
    row = SimpleNamespace(
        variant_id="v", style_id="a", color="blue", launch=start if new else placed, supplier_id="s"
    )
    owner._row = {"v": row}
    owner._core_rule = core_rule(42, "store-0")
    owner._seasons_begin = {("a", "blue"): start}
    owner._season_due = {}
    owner._season_bought = {}
    owner._marked_down = {}
    owner._dropped = set()
    owner._patience = None
    owner._first_buy = {}
    owner._refilled = Counter()
    owner._coming = {}
    owner.supplier_bills = False
    owner.book = Mock()
    owner.book.settle.return_value = None
    owner._received = Counter()
    owner._orders_seen = Counter()
    owner._days_waited = Counter()
    owner._goods_unbilled = 0
    owner.terms = {"v": SimpleNamespace(lead_days=7)}
    owner.policy = SimpleNamespace(launch_buffer_days=0)
    assert owner._season_buy(row, placed)
    order = Order("first", "v", placed, qty, Terms(100))
    events = []
    if received:
        events.append(Fulfillment("arrived", start, received, 0))
    if received < qty:
        events.append(Fulfillment("cancelled", start + DAY, 0, qty - received))
    owner._expect(order, events)
    assert owner._season_bought["v"] == (start, "first")
    for event in events:
        owner._settle(order, event, event.due)
    assert ("v" in owner._season_bought) == bool(received)
    assert bool(owner._season_buy(row, start + DAY)) == (received == 0)
    assert owner._refilled["v"] == (0 if new else received)


if __name__ == "__main__":
    for lead in (1, 7, 14, 28):
        for early in (0, 7):
            check(lead, early)
            print("Passed", lead, early)

    for qty in (1, 6, 12):
        for received in range(qty + 1):
            for new in (True, False):
                cancellation(qty, received, new)
    print("Season cancellation checks passed")
