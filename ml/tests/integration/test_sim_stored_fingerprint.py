"""A small run still has the fingerprint it had when this file was written.

A fingerprint is one short code worked out from every row of a run, the hidden layer included.
Two are stored here: one of a run with no settings, and one of a run with the thirteen settings
proposed for the training data. A change to the generator that moves a single value in either run
makes a test below fail.

That is wanted when the change was meant to add something behind a setting that is off: it must
leave these rows alone. When a change is meant to alter these rows (a fix to an effect that is
already on), say so in docs/DECISIONS.md, make the run again and store the new fingerprint here in
the same commit. Never change a stored fingerprint to make a red test green without knowing which
rows moved and why.

The audit lane asked for this test on Dec 28, 2026 (ml/docs/audit/FINDINGS.md). Until then the
two fingerprints of a larger run were compared by hand at every merge.
"""

from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from jambo_ml.simulate.assembly import WorldOptions
from jambo_ml.simulate.generate import Settings, make_dataset
from jambo_ml.simulate.storage.parquet import run_fingerprint

SEED = 42
STORES = 3
DAYS = 120
MONDAY = date(2026, 1, 5)

# The settings proposed for the training data on Dec 28, 2026. The list is written out here and
# not read from the generator, so that a setting added there later does not join this run.
THIRTEEN = (
    "price_replay",
    "store_product_rules",
    "store_operation_rules",
    "store_traffic_rules",
    "cartons",
    "supplier_bills",
    "store_range",
    "low_traffic_floor",
    "cash_for_range",
    "flexible_launch",
    "partial_refills",
    "sold_is_established",
    "flat_weekends_27",
)

NO_SETTINGS = WorldOptions()
THIRTEEN_SETTINGS = replace(NO_SETTINGS, **dict.fromkeys(THIRTEEN, True))

STORED = {
    "no settings": "f5069f0c70ccb6d136c94836697a7ff11a7d9d6292d555ba5c59b6fc36672b73",
    "thirteen settings": "4ac17ec4d4c9f5dcbd9b4206ccf9467938d91de14450cededc964b802953793a",
}
OPTIONS = {"no settings": NO_SETTINGS, "thirteen settings": THIRTEEN_SETTINGS}


def test_the_thirteen_settings_are_thirteen_switches_that_are_off_by_default() -> None:
    assert len(set(THIRTEEN)) == 13
    for name in THIRTEEN:
        assert getattr(NO_SETTINGS, name) is False
        assert getattr(THIRTEEN_SETTINGS, name) is True


@pytest.mark.parametrize("name", list(STORED))
def test_a_small_run_has_its_stored_fingerprint(name: str, tmp_path: Path) -> None:
    settings = Settings(SEED, STORES, DAYS, MONDAY, OPTIONS[name])
    run_dir = make_dataset(settings, "stored", tmp_path)
    assert run_fingerprint(run_dir) == STORED[name], (
        f"A run of {STORES} stores and {DAYS} days with {name} no longer has the rows it had. "
        "Read the top of this file before changing the stored fingerprint."
    )
