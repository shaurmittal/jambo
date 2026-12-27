"""The catalog every store had before stores got catalog habits of their own, row for row.

The hashes were made with the code as it was at 0e0be75, before world/catalog_habits.py existed.
A change here means that the runs made so far cannot be made again.
"""

from collections.abc import Iterator
from datetime import date
from hashlib import sha256

import pytest

from jambo_ml.simulate.world.business import Store, business
from jambo_ml.simulate.world.catalog import catalog

MONDAY = date(2026, 1, 5)
QUIET = {"floor_requests": (4, 6), "flat_weekends_27": True}
OWN = {"styles": None, "own_range": True}
YEAR = {"days": 365, "collections": True}

# What a caller can ask for, and the code of all rows of 96 stores.
ASKED = [
    ({"styles": 24}, "220ff2b91bf7d68236db3e7a6aa59a8f149c91fbac6113ec44507a3b03bcab93"),
    (
        {"styles": 24, "informed_opening": True},
        "f6b4876ead00d6e467a4efdc81d9576be0a17af4d389f1a40fc1e7fce2aa3f99",
    ),
    ({"styles": None}, "7262dd9469fc5b1232ef50b1d8ae8adae340c24f9cd3d30cef21961a2cc2bf10"),
    (
        {"styles": None, "informed_opening": False},
        "e73ce5e7d001bfcf9547543b4ac0b5ae54986744f26da21a8bfee9c5c7791c1b",
    ),
    (OWN, "62a6f31b55f04789db1c794e432ca6a69dc1d8a0075b0c03bfa4fe375bac52a5"),
    (
        {"styles": 24} | YEAR,
        "9d61c32f267b54a61c09a94b4b4828e73c89c35c7a920c5e5bdd4a4b7904689c",
    ),
    (
        {"styles": None} | YEAR | {"days": 200},
        "feae685b936498ff2cc165306e71453fde570248eb5d63b4a2e2fb60b2085539",
    ),
    (
        OWN | YEAR | {"days": 730},
        "12ccdfabe75bf4fb5f245e473f203b342b633e418746cb039f453839440bd982",
    ),
]


def stores() -> Iterator[tuple[int, Store]]:
    """Every second store as the thirteen settings make it, with a lower floor under its traffic."""
    for seed in (0, 7, 42, 2**70 + 1):
        for index in range(24):
            yield seed, business(seed, index, **(QUIET if index % 2 else {}))


def test_both_kinds_of_store_are_in_the_cases() -> None:
    assert {store.segment for _, store in stores()} == {"footwear", "apparel"}


@pytest.mark.parametrize(("asked", "code"), ASKED)
def test_without_habits_every_row_is_the_one_it_was(asked: dict[str, object], code: str) -> None:
    total = sha256()
    for seed, store in stores():
        for row in catalog(seed, store, MONDAY, **asked):
            # Plain values only, so that a new field with a default does not change the code.
            values = (
                *(row.store_id, row.style_id, row.color, row.size_index, row.size),
                *(row.supplier_id, str(row.launch), row.cost_cents, row.price_cents),
                *(row.opening_units, str(row.announced)),
            )
            total.update(repr(values).encode() + b"\n")
    assert total.hexdigest() == code
