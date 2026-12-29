"""A belief told against the average shoe, with fair_beliefs (ml/docs/world/FAIR-BELIEFS.md).

An owner who believes in a new shoe buys more of it. The belief counts from the middle shoe of the
range, and the buy it is multiplied with goes by what the store sells of a size, which is an average
that a few hits lift far above the middle. So hits counted twice. The world has the sums
(`Buyer.average_times`, `Buyer.average_belief`). These tests hold the runtime to its part: the
average is taken over the range the store opened with, a shoe whose last season nobody remembers is
told against it as well, it is written down where no store can read it, and with the setting off
nothing moves.
"""

import json
from dataclasses import replace
from datetime import date, timedelta
from functools import lru_cache
from math import fsum, isclose
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of

from jambo_ml.simulate import assembly_back_office
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import run_fingerprint
from jambo_ml.simulate.world.buying import MOST_TIMES_USUAL
from jambo_ml.simulate.world.catalog_habits import believed_appeal

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG, SHORT = 150, 60
STORES = 6

# An owner with an eye, and first buys that go by what the store sells: what the setting is about.
OFF = WorldOptions(catalog_habits=True, first_buys_by_sales=True)
ON = replace(OFF, fair_beliefs=True)
# With shoes that are bought for a season, and remembered from one season to the next.
SEASONS = replace(OFF, core_styles=True, season_view=True, collections=True)
# With every setting beside it that is wired. The audit's list can have fair_beliefs in it one day,
# so it is switched off here and not left to the list.
# The stores below were chosen by their numbers, so none of them is drawn again.
NOT_AGAIN = {"smallest_shop": False, "largest_shop": False}
ALL_BUT = replace(EVERYTHING, **NOT_AGAIN, next_size=True, on_the_wall=True, fair_beliefs=False)
ALL = replace(ALL_BUT, fair_beliefs=True)


def live(index: int, options: WorldOptions = ON, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=32)(live)


def times_of(index: int, options: WorldOptions) -> dict[tuple[str, str], float]:
    """What the belief does to a buy of each shoe the store opened with, worked out here again."""
    scenario = world_store(SEED, index, MONDAY, 1, options)
    habits = scenario.source["resolved"]["catalog_habits"]
    there = {(row.style_id, row.color) for row in scenario.back_office.rows if row.launch <= MONDAY}
    return {
        item: min(
            MOST_TIMES_USUAL,
            believed_appeal(
                SEED, scenario.store.store_id, *item, habits["eye"], spread=habits["appeal_spread"]
            )
            ** habits["eye"],
        )
        for item in sorted(there)
    }


def ordered(result: RunResult) -> int:
    return sum(row.units for row in result.observed.purchase_orders)


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert WorldOptions().fair_beliefs is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, WorldOptions()), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_it_is_refused_without_an_owner_who_has_beliefs() -> None:
    with pytest.raises(ValueError, match="^fair_beliefs .* It needs catalog_habits$"):
        WorldOptions(fair_beliefs=True)


# --- Written down ---


@pytest.mark.parametrize("options", [OFF, ALL_BUT], ids=["alone", "with everything"])
def test_the_manifest_has_the_average_over_the_range_the_store_opened_with(
    options: WorldOptions,
) -> None:
    above = 0
    for index in range(20):
        off = world_store(SEED, index, MONDAY, 1, options)
        on = world_store(SEED, index, MONDAY, 1, replace(options, fair_beliefs=True))
        times = times_of(index, options)
        average = fsum(times.values()) / len(times)
        says = on.source["resolved"]
        assert says == off.source["resolved"] | {"fair_beliefs": says["fair_beliefs"]}
        assert says["fair_beliefs"].keys() == {"average_belief"}
        assert isclose(says["fair_beliefs"]["average_belief"], average, rel_tol=1e-12)
        assert on.back_office.policy.average_belief == says["fair_beliefs"]["average_belief"]
        assert off.back_office.policy.average_belief == 1.0
        assert "fair_beliefs" not in off.source["resolved"]
        above += average > 1.02
    # A few hits lift the average above the middle shoe for an owner who sees them coming.
    assert above >= 5
    json.dumps(says)


# --- What the owner buys ---


def test_an_owner_whose_hits_counted_twice_orders_less_and_meets_the_same_people() -> None:
    less = more = 0
    for index in range(STORES):
        off, on = lived(index, OFF), lived(index, ON)
        asked = [
            [(row.event_id, row.at, row.first_choice) for row in one.hidden.outcomes]
            for one in (off, on)
        ]
        assert asked[0] == asked[1] and asked[0]
        assert [(row.day, row.visits) for row in off.hidden.traffic] == [
            (row.day, row.visits) for row in on.hidden.traffic
        ]
        less += ordered(on) < ordered(off)
        more += ordered(on) > ordered(off)
    assert less > more and less >= STORES // 2
    total = [sum(ordered(lived(i, options)) for i in range(STORES)) for options in (OFF, ON)]
    assert total[1] < total[0]


def test_without_an_owner_at_work_nothing_changes() -> None:
    idle = [replace(options, buying=False) for options in (OFF, ON)]
    off, on = (live(0, options, SHORT) for options in idle)
    assert rows_of(off, "store-0") == rows_of(on, "store-0")


def test_a_shoe_whose_last_season_nobody_remembers_is_told_against_the_average_too(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Where a season ends and the owner has no memory of the shoe, what they believed of it is the
    starting point. That is compared with what an average shoe sold, so it is over the average."""
    real = assembly_back_office.how_a_season_went
    index, days = 3, 420

    def believed_before(options: WorldOptions) -> tuple[set[float], set[float]]:
        """What the owner believed before each season that ended, and what they remember by now."""
        before, after = set(), set()

        def watched(**given: object) -> float:
            before.add(given["before"])
            after.add(real(**given))
            return real(**given)

        scenario = world_store(SEED, index, MONDAY, days, options)
        remembered = set(scenario.back_office._last_season.values())
        monkeypatch.setattr(assembly_back_office, "how_a_season_went", watched)
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
        monkeypatch.setattr(assembly_back_office, "how_a_season_went", real)
        # What is left is what came from a belief, and not from a season that was seen.
        return before - after - {min(MOST_TIMES_USUAL, one) for one in remembered}, before

    times = times_of(index, SEASONS)
    average = fsum(times.values()) / len(times)
    # Above the middle shoe or below it, but not the same, or there is nothing to tell apart.
    assert abs(average - 1) > 0.02
    # Over the whole run, since a shoe of a later collection has a belief as well.
    scenario = world_store(SEED, index, MONDAY, days, replace(SEASONS, fair_beliefs=True))
    every = {
        min(
            MOST_TIMES_USUAL,
            belief**scenario.back_office.policy.belief_pull,
        )
        for belief in scenario.back_office._beliefs.values()
    }
    as_it_was, fair = {*every, 1.0}, {*(one / average for one in every), 1.0}
    off, _ = believed_before(SEASONS)
    on, _ = believed_before(replace(SEASONS, fair_beliefs=True))
    assert off and off <= as_it_was
    assert on and on <= fair
    assert on - as_it_was


# --- It stays a world that adds up ---


@pytest.mark.parametrize("options", [ON, ALL], ids=["alone", "with everything"])
def test_stock_adds_up_and_a_shorter_run_is_the_start_of_a_longer_one(
    options: WorldOptions,
) -> None:
    last = MONDAY + (SHORT - 1) * DAY
    for index in range(3):
        whole = lived(index, options)
        assert reconcile(whole.observed, whole.hidden) == ()
        begun = lived(index, options, SHORT)
        rows = [rows_of(one, f"store-{index}", last) for one in (begun, whole)]
        # A run can only say who came back for a markdown while it lasted.
        for one in rows:
            one["waiting_shoppers"] = [
                replace(row, came_back_day=None) for row in one["waiting_shoppers"]
            ]
        assert rows[0] == rows[1]


def test_with_everything_it_changes_what_is_bought() -> None:
    assert any(ordered(lived(index, ALL)) != ordered(lived(index, ALL_BUT)) for index in range(3))


# --- What is hidden ---


def test_nothing_of_it_is_in_an_observed_row_an_export_or_a_feature(tmp_path: Path) -> None:
    run_dir = make_dataset(Settings(SEED, 2, SHORT, MONDAY, ALL), "saved", tmp_path / "run")
    exported = export_run(run_dir, tmp_path / "export")
    own = {"fair_beliefs", "average_belief", "belief"}
    files = [*(run_dir / "observed").iterdir(), *(p for p in exported.rglob("*") if p.is_file())]
    assert files
    for path in files:
        if path.suffix == ".parquet":
            table = pl.read_parquet(path)
            assert not any(word in column for word in own for column in table.columns), path
        else:
            assert "belief" not in path.read_text(encoding="utf-8"), path
    assert not any("belief" in name for name in FEATURE_ALLOWLIST)
    manifest = json.loads((run_dir / "manifest.json").read_text(encoding="utf-8"))
    assert all(
        store["source"]["resolved"]["fair_beliefs"]["average_belief"] > 0
        for store in manifest["scenario"]["stores"]
    )


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]
WITH_AN_EYE = [*SMALL_RUN, "--catalog-habits", "--first-buys-by-sales"]


def test_the_command_takes_it_and_makes_the_same_files_twice(tmp_path: Path) -> None:
    usual, on = parse(WITH_AN_EYE), parse([*WITH_AN_EYE, "--fair-beliefs"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-fair-beliefs"
    with pytest.raises(SystemExit):
        parse([*SMALL_RUN, "--fair-beliefs"])
    # --check-repeat makes the second one in a fresh Python.
    assert main([*WITH_AN_EYE, "--fair-beliefs", "--check-repeat", "--out", str(tmp_path)]) == 0
