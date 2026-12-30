"""No shop smaller or larger than the founders' lines (ml/docs/world/SHOP-LIMITS.md).

The world says which shop is beyond a line (world/shop_limits.py). These tests hold the runtime to
its part: a shop beyond a line is drawn again as another shop, its new number is in the manifest and
in its id, a shop between the lines is to the row the one it was, and with the settings off nothing
moves.
"""

import json
from dataclasses import replace
from datetime import date
from functools import cache
from pathlib import Path

import pytest
from test_sim_world_cartons import SMALL_WORLD

from jambo_ml.simulate.assembly import WorldOptions, world_store, world_store_id
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.core.run import run_batch
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.realism.variety import profile_as_run
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.shop_limits import (
    AGAIN,
    SOLD_OF_ASKED,
    largest_year_cents,
    made_to_sell_cents,
    smallest_year_cents,
)
from jambo_ml.simulate.world.shopper import preferences

SEED = 42
MONDAY = date(2026, 1, 5)
STORES = 32
OFF = replace(EVERYTHING, smallest_shop=False, largest_shop=False)
SMALLEST, LARGEST = replace(OFF, smallest_shop=True), replace(OFF, largest_shop=True)
BOTH = replace(SMALLEST, largest_shop=True)
# With seed 42: store 7 is made to sell more than the largest shop and store 5 less than the
# smallest. Store 0 is between the lines.
FINE, TOO_SMALL, TOO_LARGE = 0, 5, 7


@cache
def made(index: int, options: WorldOptions, days: int = 1) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


def year_cents(scenario: StoreScenario) -> float:
    """What a shop is made to sell in a year, from its profile and what is on its first list."""
    source = scenario.source
    profile = profile_as_run(SEED, source["index"], source["options"])
    # What came with collections counts for nothing here. Its styles have the numbers after.
    said = source["resolved"]
    opening = said.get("styles_drawn", said["styles"])
    every = scenario.back_office.rows
    rows = [row for row in every if int(row.style_id.rpartition("-")[2]) < opening]
    conversion = preferences(SEED, profile).conversion
    return made_to_sell_cents(profile, conversion, rows) * SOLD_OF_ASKED


# --- Switched off ---


def test_they_are_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    options = WorldOptions()
    assert options.smallest_shop is options.largest_shop is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, options), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD
    assert "shop_limits" not in made(FINE, OFF).source["resolved"]


# --- Who is left out ---


def test_every_shop_lies_between_the_lines_of_its_run() -> None:
    assert year_cents(made(TOO_SMALL, OFF)) < smallest_year_cents(SEED)
    assert year_cents(made(TOO_LARGE, OFF)) > largest_year_cents(SEED)
    again = 0
    for index in range(STORES):
        shop = made(index, BOTH)
        assert smallest_year_cents(SEED) <= year_cents(shop) <= largest_year_cents(SEED)
        was_fine = (
            smallest_year_cents(SEED) <= year_cents(made(index, OFF)) <= largest_year_cents(SEED)
        )
        assert (shop.source["index"] == index) is was_fine
        assert shop.source["index"] % AGAIN == index
        again += not was_fine
    assert again >= 5


def test_each_setting_works_alone() -> None:
    assert made(TOO_SMALL, SMALLEST).source["index"] >= AGAIN
    assert made(TOO_LARGE, SMALLEST).source["index"] == TOO_LARGE
    assert made(TOO_SMALL, LARGEST).source["index"] == TOO_SMALL
    assert made(TOO_LARGE, LARGEST).source["index"] >= AGAIN


def test_the_shop_does_not_go_by_the_length_of_the_run() -> None:
    for index in range(10):
        ids = {made(index, BOTH, days).store.store_id for days in (1, 400)}
        assert ids == {world_store_id(SEED, index, MONDAY, BOTH)}


# --- The same shop as before, or a whole new one ---


def test_a_shop_between_the_lines_is_to_the_row_the_one_it_was() -> None:
    lived = [
        run_batch(
            run_id="run-1",
            seed=SEED,
            scenarios=[world_store(SEED, FINE, MONDAY, 90, options)],
            code_revision="test",
        )
        for options in (OFF, BOTH)
    ]
    assert lived[0].observed == lived[1].observed
    assert lived[0].hidden == lived[1].hidden


@pytest.mark.parametrize("index", [TOO_SMALL, TOO_LARGE])
def test_a_shop_drawn_again_is_the_one_that_its_new_number_gives(index: int) -> None:
    shop = made(index, BOTH)
    number = shop.source["index"]
    assert shop.store.store_id == f"store-{number}"
    assert {row.store_id for row in shop.back_office.rows} == {f"store-{number}"}
    # The manifest alone is enough to make it again, with the settings and without them.
    assert made(number, BOTH).source == shop.source
    without = made(number, OFF).source
    limits = shop.source["resolved"]["shop_limits"]
    assert shop.source["resolved"] == without["resolved"] | {"shop_limits": limits}


def test_the_manifest_has_the_lines_and_the_place() -> None:
    lines = {
        "smallest_year_cents": smallest_year_cents(SEED),
        "largest_year_cents": largest_year_cents(SEED),
    }
    for index in (FINE, TOO_SMALL, TOO_LARGE):
        says = made(index, BOTH).source["resolved"]["shop_limits"]
        assert says == lines | {"place": index}
        json.dumps(says)
    alone = made(FINE, SMALLEST).source["resolved"]["shop_limits"]
    assert alone == lines | {"largest_year_cents": None, "place": FINE}


# --- A whole run ---

SMALL_RUN = ["--seed", "42", "--stores", "8", "--days", "14", "--first-day", "2026-01-05"]


def test_a_run_has_the_new_ids_everywhere_and_no_word_of_the_lines(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 8, 14, MONDAY, BOTH), "saved", tmp_path / "run")
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    ids = [store["store_id"] for store in manifest["scenario"]["stores"]]
    assert ids == sorted(world_store_id(SEED, index, MONDAY, BOTH) for index in range(8))
    assert len(set(ids)) == 8
    exported = export_run(run_dir, tmp_path / "export")
    for path in (p for p in exported.rglob("*") if p.is_file() and p.suffix != ".parquet"):
        assert "shop_limits" not in path.read_text(encoding="utf-8"), path


def test_the_command_takes_them_and_makes_the_same_files_twice(tmp_path: Path) -> None:
    flags = ["--smallest-shop", "--largest-shop"]
    on = parse([*SMALL_RUN, *flags])
    assert on.settings.options == WorldOptions(smallest_shop=True, largest_shop=True)
    assert on.run_id != default_run_id(parse(SMALL_RUN).settings)
    # --check-repeat makes the second one in a fresh Python. Two jobs, as a large run has.
    assert main([*SMALL_RUN, *flags, "--check-repeat", "--jobs", "2", "--out", str(tmp_path)]) == 0
