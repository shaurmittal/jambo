"""How well a store keeps its records: the same in every store, or a habit of its own.

The first part holds simulate/troubles.py to the answers it always gave. The second is about the
habits that a store draws with record_habits, in simulate/record_habits.py.
"""

import json
from collections.abc import Iterator
from hashlib import sha256

from sim_fixture import DAY_ONE, FixtureStore

from jambo_ml.simulate.core.clock import BusinessDay, business_days
from jambo_ml.simulate.core.interfaces import Delivery
from jambo_ml.simulate.troubles import DrawnTroubles

# What went wrong in 60 stores of two seeds over 120 days, before a store had habits of its own
# (code 9ee649e).
AS_IT_WAS = "33e96d797d9d7c098c23ddab64403f59b44d5b2505c862df068c82732aa99009"

STORES = [f"store-{n}" for n in range(60)]
SHELF = {f"v{n:02d}": n % 9 * 40 for n in range(40)}


def days(count: int) -> tuple[BusinessDay, ...]:
    return business_days(FixtureStore(), DAY_ONE, count)


def delivery(number: int, units: int) -> Delivery:
    return Delivery(f"po-{number}/final", f"po-{number}", "v01", units)


def said(troubles: DrawnTroubles) -> Iterator[object]:
    """Everything one store's troubles answer, as text that does not hide a change."""
    yield json.dumps(troubles.settings())
    for number, day in enumerate(days(120)):
        yield troubles.late_spell(day)
        yield troubles.losses_on(day, SHELF)
        yield troubles.return_visit(f"r{number}", day)
        yield [troubles.typed_units(delivery(10 * number + n, n)) for n in range(10)]


# --- Switched off ---


def test_without_habits_every_answer_is_the_one_it_was() -> None:
    whole = sha256()
    for seed in (42, 7):
        for store_id in STORES:
            for answer in said(DrawnTroubles(seed=seed, store_id=store_id)):
                whole.update(f"{answer!r}\n".encode())
    assert whole.hexdigest() == AS_IT_WAS
