"""Weekends like weekdays in 27% of stores, with flat_weekends_27.

The world gives a third of all stores a weekend factor of exactly 1, and the per-store traffic
rules switch the weekly pattern off in a fifth, so about 47% of stores have weekends like
weekdays. Ishnoor decided on Dec 28, 2026 that it should be 27%. With flat_weekends_27 the world
draws the factor of exactly 1 in 8.75% of stores, which with the traffic rules gives 27%.
"""

from datetime import date
from pathlib import Path

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.generate import default_run_id, main, parse
from jambo_ml.simulate.storage.parquet import read_manifest
from jambo_ml.simulate.world.business import business

SEED = 42
MONDAY = date(2026, 1, 5)
STORES = 400

COMMON = WorldOptions()
RULES = WorldOptions(store_traffic_rules=True)
ON = WorldOptions(store_traffic_rules=True, flat_weekends_27=True)
SMALL_RUN = ["--seed", "42", "--stores", "1", "--days", "2", "--first-day", "2026-01-05"]


def flat(index: int, options: WorldOptions) -> bool:
    """Whether a weekend day of this store expects what a weekday expects."""
    made = world_store(SEED, index, MONDAY, 1, options)
    rules = made.source["resolved"].get("traffic_rules")
    return made.store.weekend_weight == 1.0 or (rules is not None and not rules["weekly"])


def test_it_is_off_unless_asked_for_and_then_every_store_is_the_one_it_was() -> None:
    assert COMMON.flat_weekends_27 is False
    for index in range(40):
        assert world_store(SEED, index, MONDAY, 1, COMMON).store == business(SEED, index)


def test_switched_on_the_store_is_the_one_the_world_draws_with_it() -> None:
    changed = 0
    for index in range(STORES):
        store = world_store(SEED, index, MONDAY, 1, ON).store
        assert store == business(SEED, index, flat_weekends_27=True)
        changed += store != business(SEED, index)
    assert changed > STORES / 8  # about a quarter of all stores lose their flat weekend


def test_about_27_in_100_stores_have_weekends_like_weekdays() -> None:
    before = sum(flat(index, RULES) for index in range(STORES))
    now = sum(flat(index, ON) for index in range(STORES))
    assert 0.40 * STORES < before < 0.54 * STORES
    assert 0.21 * STORES < now < 0.33 * STORES


def test_a_store_that_keeps_its_weekend_is_untouched() -> None:
    for index in range(STORES):
        usual = world_store(SEED, index, MONDAY, 1, RULES).store
        if usual.weekend_weight != 1.0:
            assert world_store(SEED, index, MONDAY, 1, ON).store == usual


def test_the_manifest_names_the_setting() -> None:
    assert world_store(SEED, 0, MONDAY, 1, ON).source["options"]["flat_weekends_27"] is True
    assert world_store(SEED, 0, MONDAY, 1, RULES).source["options"]["flat_weekends_27"] is False


def test_the_command_takes_it_and_names_the_run() -> None:
    usual = parse([*SMALL_RUN, "--store-traffic-rules"])
    on = parse([*SMALL_RUN, "--store-traffic-rules", "--flat-weekends-27"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-flat-weekends-27"


def test_the_same_seed_makes_the_same_files_twice(tmp_path: Path) -> None:
    flags = ["--store-traffic-rules", "--flat-weekends-27", "--check-repeat"]
    assert main([*SMALL_RUN, *flags, "--out", str(tmp_path)]) == 0
    (run_dir,) = tmp_path.iterdir()
    (store,) = read_manifest(run_dir)["scenario"]["stores"]
    assert store["source"]["options"]["flat_weekends_27"] is True
    report = (run_dir / "run_report.md").read_text(encoding="utf-8")
    assert "made twice, with the same fingerprint both times" in report
