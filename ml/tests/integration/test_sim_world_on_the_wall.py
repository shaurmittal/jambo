"""Shoppers who choose from what is on the wall, with on_the_wall (ml/docs/world/ON-THE-WALL.md).

Without it a shoe that is there in no size is asked for like any other. With it some still ask for
it by name, others ask for another shoe, and others leave without a word. The world says who. These
tests hold the runtime to its part: what is there is the shelf at the opening, the answer key goes
by what people wanted, whoever was told no goes by what they asked for, and no record of the store
says any of it. What becomes of one person, by hand, is in tests/core/test_sim_on_the_wall.py.
"""

import json
from collections import Counter
from collections.abc import Mapping
from dataclasses import asdict, replace
from datetime import UTC, date, datetime, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of

from jambo_ml.simulate.assembly import WorldOptions, _both_wishes, world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import Request
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import is_first_ask
from jambo_ml.simulate.realism.gate import troubles
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import (
    read_hidden,
    read_manifest,
    read_observed,
    run_fingerprint,
    run_to_disk,
)
from jambo_ml.simulate.truth import daily_true_demand, weekly_true_demand
from jambo_ml.simulate.world.on_the_wall import Asks, Wants, on_the_wall, what_they_ask

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG, SHORT = 120, 60
STORES = 4
FILE = "synthetic_hidden_not_on_the_wall.parquet"

OFF = WorldOptions()
ON = WorldOptions(on_the_wall=True)
WITH_BASKETS = replace(ON, baskets=True)
# With every setting beside it that is wired and that the audit goes by. The audit's list can have
# on_the_wall in it, so it is set here.
# supplier_stock is refused without the wall, so it goes off with it.
# The stores below were chosen by their numbers, so none of them is drawn again.
NOT_AGAIN = {"smallest_shop": False, "largest_shop": False}
ALL_BUT = replace(EVERYTHING, **NOT_AGAIN, next_size=True, on_the_wall=False, supplier_stock=False)
ALL = replace(ALL_BUT, on_the_wall=True)
# With seed 42 many of those who left with nothing in this store come again.
COMES = 125
# And between them these four have everything that two wishes of one person can come to.
OF_EVERY_KIND = (1, 2, 7, 10)


def shoe(variant_id: str) -> str:
    return variant_id.rpartition("/")[0]


def made_on(event_id: str) -> date:
    """The day in the id of a request."""
    return date.fromisoformat(event_id[:10])


def run(index: int, options: WorldOptions, days: int = LONG) -> RunResult:
    scenario = world_store(SEED, index, MONDAY, days, options)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=16)(run)


def openings(result: RunResult, opened_with: Mapping[str, int]) -> dict[date, dict[str, int]]:
    """What was on the shelf of one store when the doors opened, for every day, from its rows.

    That is what was there at the last close, and with it the boxes of that morning, less what was
    cleared out. An item that has not launched has no close yet, and nobody could buy it.
    """
    typed_wrong = {row.observed_event_id: row.true_units for row in result.hidden.receipt_errors}
    changes: dict[date, Counter[str]] = {}
    for row in result.observed.receipts:
        came = typed_wrong.get(row.event_id, row.received_units)
        changes.setdefault(row.day, Counter())[row.variant_id] += came
    for row in result.hidden.clearances:
        changes.setdefault(row.day, Counter())[row.variant_id] -= row.units
    closes: dict[date, dict[str, int]] = {}
    for row in result.hidden.balances:
        closes.setdefault(row.day, {})[row.variant_id] = row.physical_units
    shelf, opened = Counter(opened_with), {}
    for row in result.observed.store_days:
        shelf.update(changes.get(row.day, Counter()))
        opened[row.day] = dict(shelf)
        shelf = Counter(dict(shelf) | closes[row.day])
    return opened


def gone_at(opened: Mapping[date, Mapping[str, int]], day: date) -> set[str]:
    there = {shoe(name) for name, units in opened[day].items() if units > 0}
    return {shoe(name) for name in opened[day]} - there


# --- Switched off ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.on_the_wall is False
    run_dir = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(run_dir) == SMALL_WORLD
    assert not (run_dir / "hidden" / FILE).exists()
    assert "Left without a word" not in measure_run(run_dir).to_markdown()


# --- Written down ---


def test_the_manifest_has_the_three_numbers_the_store_drew() -> None:
    for index in range(20):
        on, off = (world_store(SEED, index, MONDAY, 1, options).source for options in (ON, OFF))
        rule = asdict(on_the_wall(SEED, f"store-{index}"))
        assert on["resolved"] == off["resolved"] | {"on_the_wall": rule}
        assert rule.keys() == {"by_name", "half_life_days", "finds"}
    json.dumps(on)


# --- Who asks for what ---


@pytest.mark.parametrize(
    "options",
    [ON, WITH_BASKETS, replace(WITH_BASKETS, shopper_types=True, next_size=True, collections=True)],
    ids=["alone", "with baskets", "with kinds of shoppers and the next size"],
)
def test_the_world_says_who_asks_for_what(options: WorldOptions) -> None:
    """Work out every day again, from the rows of the run and the world's functions."""
    kinds: Counter[str] = Counter()
    for index in OF_EVERY_KIND:
        result, scenario = lived(index, options), world_store(SEED, index, MONDAY, LONG, options)
        name, demand = scenario.store.store_id, scenario.demand
        rule = on_the_wall(SEED, name)
        launch = {shoe(row.variant_id): row.launch for row in demand.rows}
        opened = openings(result, scenario.opening_units)
        prices: dict[date, dict[str, int]] = {}
        for row in result.observed.price_changes:
            prices.setdefault(row.day, {})[row.variant_id] = row.discount_bps
        outcomes = {row.event_id: row for row in result.hidden.outcomes}
        table = {row.event_id: row for row in result.hidden.not_on_the_wall}
        assert len(table) == len(result.hidden.not_on_the_wall)
        unspoken = {row.event_id: row for row in result.hidden.unspoken_wishes}

        last_there: dict[str, date] = {}
        discounts: dict[str, int] = {}
        for day in business_days(scenario.store, MONDAY, LONG):
            today = day.day
            discounts |= prices.get(today, {})
            off_today = {variant: bps for variant, bps in discounts.items() if bps}
            gone = {one for one in gone_at(opened, today) if launch[one] <= today}
            last_there |= dict.fromkeys(launch.keys() - gone_at(opened, today), today)
            days = {s: (today - max(last_there.get(s, launch[s]), launch[s])).days for s in gone}

            def says(
                wish: Request, days: dict = days, today: date = today, off: dict = off_today
            ) -> Asks | None:
                wants = Wants(
                    wish.request_id, wish.first_choice, wish.alternatives, wish.kind == "exact"
                )
                menu = demand.menu_of(today, off, wish)  # noqa: B023
                return what_they_ask(SEED, name, rule, wants, days, menu)  # noqa: B023

            for wants in demand.requests_for(day, off_today).requests:
                first, second = says(wants), wants.second
                asked = outcomes.pop(wants.request_id, None)
                row = table.pop(wants.request_id, None)
                changes = first is None or first.first != wants.first_choice
                assert (row is not None) is changes
                if changes:
                    kinds["silent" if first is None else "another"] += 1
                    assert (row.wanted, row.at) == (wants.first_choice, wants.at)
                    assert row.asked_for == (None if first is None else first.first)
                else:
                    kinds["by name"] += shoe(wants.first_choice) in gone
                if first is None:
                    assert asked is None
                else:
                    assert (asked.first_choice, asked.alternatives) == (
                        first.first,
                        first.alternatives,
                    )
                    assert asked.return_after_days == wants.return_after_days
                    assert asked.at == wants.at
                if second is None:
                    continue

                # The second wish: is it their turn, and what do they say then? Whoever wanted two
                # of one thing says it once. Nobody else asks for what is in the first wish already.
                name_2, twin = second.request_id, second.first_choice == wants.first_choice
                if twin and not changes:
                    also = Asks(second.first_choice, second.alternatives)
                else:
                    also = first if twin else says(second)
                met = asked is not None and asked.fulfilled_variant is not None
                turn = met or wants.second_anyway
                taken = () if first is None or twin else (first.first, *first.alternatives)
                falls = also is not None and also.first in taken
                kinds["two of one"] += twin and changes
                asked, row = outcomes.pop(name_2, None), table.pop(name_2, None)
                left = unspoken.pop(name_2, None)
                if not turn or (falls and shoe(second.first_choice) not in gone):
                    kinds["falls away"] += turn
                    kinds["unspoken after silence"] += first is None
                    assert asked is None and row is None
                    assert (left.first_choice, left.alternatives) == (
                        second.first_choice,
                        second.alternatives,
                    )
                elif also is None or falls:
                    kinds["second silent"] += 1
                    assert asked is None and left is None
                    assert (row.wanted, row.asked_for) == (second.first_choice, None)
                else:
                    kinds["second alone"] += first is None
                    assert left is None and asked.first_choice == also.first
                    rest = tuple(one for one in also.alternatives if one not in taken)
                    kinds["fewer second choices"] += rest != also.alternatives
                    assert asked.alternatives == rest
                    assert (row is not None) is (also.first != second.first_choice)
        assert not outcomes and not table and not unspoken  # nobody else asked, or is written down
    assert kinds["silent"] and kinds["another"] and kinds["by name"]
    if options.baskets:
        assert kinds["second silent"] and kinds["second alone"] and kinds["unspoken after silence"]
        assert kinds["two of one"]
    if options == WITH_BASKETS:  # rare: the other set of options has none in these four stores
        assert kinds["fewer second choices"]


def test_two_wishes_of_one_person_go_together() -> None:
    """By hand: a, b and c are on the wall, and x and y are not."""

    def two(first: str, second: str, anyway: bool = False) -> Request:
        """The letters are the first choice and the second choices of each wish."""
        at = datetime(2026, 1, 5, 17, tzinfo=UTC)
        also = Request("v/2", at, second[0], tuple(second[1:]))
        return Request("v", at, first[0], tuple(first[1:]), second=also, second_anyway=anyway)

    def says(wishes: Request, **answers: str) -> tuple[str, ...] | None:
        """What they ask for, when the wall turns a wish (its first letter) into another one."""

        def asks(wish: Request) -> Request | None:
            turned = answers.get(wish.request_id.replace("v/2", "second").replace("v", "first"))
            if turned is None:
                return wish
            return replace(wish, first_choice=turned[0], alternatives=tuple(turned[1:]))

        def or_nothing(wish: Request) -> Request | None:
            answer = asks(wish)
            return None if answer.first_choice == "-" else answer

        said = _both_wishes(wishes, or_nothing)
        if said is None:
            return None
        parts = [said] if said.second is None else [said, said.second]
        assert said.second_anyway is (wishes.second_anyway and len(parts) == 2)
        return (said.request_id, *(p.first_choice + "".join(p.alternatives) for p in parts))

    assert says(two("a", "bc")) == ("v", "a", "bc")
    # What the first wish has now comes out of the second, its second choices too.
    assert says(two("x", "abc"), first="b") == ("v", "b", "ac")
    assert says(two("xbc", "acb"), first="bc") == ("v", "bc", "a")
    # It falls away when that takes its choice, whether it was there or is a pick itself.
    assert says(two("x", "ab", anyway=True), first="a") == ("v", "a")
    assert says(two("a", "y"), second="a") == ("v", "a")
    assert says(two("ab", "y"), second="b") == ("v", "ab")
    # Two of one thing stay two of one thing, and those who ask by name keep their second choices.
    assert says(two("x", "x"), first="b", second="c") == ("v", "b", "b")
    assert says(two("x", "xc")) == ("v", "x", "xc")
    assert says(two("x", "x", anyway=True), first="-", second="c") is None
    # Whoever says nothing of the first wish.
    assert says(two("x", "ab"), first="-") is None
    assert says(two("x", "ab", anyway=True), first="-") == ("v/2", "ab")
    assert says(two("x", "y", anyway=True), first="-", second="-") is None


@pytest.fixture(scope="module")
def run_dir(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """Four stores with everything. --check-repeat makes them again in a fresh Python."""
    root = tmp_path_factory.mktemp("all")
    usual = WorldOptions()
    switches = [
        f"--{name.replace('_', '-')}"
        for name, value in asdict(ALL).items()
        if value is True and getattr(usual, name) is False
    ]
    small = ["--seed", str(SEED), "--stores", str(STORES), "--days", str(LONG)]
    first_day = ["--first-day", MONDAY.isoformat()]
    arguments = [*small, *first_day, *switches, "--check-repeat", "--out", str(root)]
    assert parse(arguments).settings.options == ALL
    assert main(arguments) == 0, "the same settings gave other files the second time"
    (made,) = root.iterdir()
    return made


@pytest.fixture(scope="module")
def result(run_dir: Path) -> RunResult:
    return RunResult(read_manifest(run_dir), read_observed(run_dir), read_hidden(run_dir))


def test_every_row_is_a_visit_of_that_day_whose_shoe_was_there_in_no_size(
    result: RunResult,
) -> None:
    rows = result.hidden.not_on_the_wall
    seen: Counter[bool] = Counter()
    for index in range(STORES):
        name = f"store-{index}"
        one = RunResult(None, result.observed.for_store(name), result.hidden.for_store(name))
        opened = openings(one, world_store(SEED, index, MONDAY, LONG, ALL).opening_units)
        asked = {row.event_id: row for row in one.hidden.outcomes}
        waits = {row.visit_id: row for row in one.hidden.waiting_shoppers}
        shut = {row.day for row in one.observed.store_days if not row.is_open}
        for row in one.hidden.not_on_the_wall:
            day = made_on(row.event_id)
            assert "/again-" not in row.event_id and "/waited/" not in row.event_id
            assert day not in shut
            gone = gone_at(opened, day)
            assert shoe(row.wanted) in gone
            seen[row.asked_for is None] += 1
            if row.asked_for is None:
                assert row.event_id not in asked and row.event_id not in waits
                continue
            assert shoe(row.asked_for) not in gone
            if row.event_id in asked:
                assert asked[row.event_id].first_choice == row.asked_for
                assert asked[row.event_id].at == row.at
            else:  # they saw another one, and went home to wait for a markdown of that
                assert waits[row.event_id].variant_id == row.asked_for
    assert seen[True] and seen[False] and sum(seen.values()) == len(rows)


def test_with_everything_on_the_stock_adds_up(result: RunResult) -> None:
    for index in range(STORES):
        name = f"store-{index}"
        assert reconcile(result.observed.for_store(name), result.hidden.for_store(name)) == ()


# --- What they wanted, and what they asked for ---


def wanted_by_hand(result: RunResult) -> Counter[tuple[str, str, date]]:
    """Every first wish by store, variant and day, from the outcomes and the table beside them."""
    changed = {(row.store_id, row.event_id): row for row in result.hidden.not_on_the_wall}
    wanted: Counter[tuple[str, str, date]] = Counter()
    for row in result.hidden.outcomes:
        # Who comes again, or asks for another size of what they bring back, had their wish before.
        if is_first_ask(row.event_id):
            instead = changed.get((row.store_id, row.event_id))
            variant = row.first_choice if instead is None else instead.wanted
            wanted[row.store_id, variant, made_on(row.event_id)] += 1
    for row in changed.values():
        if row.asked_for is None:
            wanted[row.store_id, row.wanted, made_on(row.event_id)] += 1
    return wanted


def test_the_answer_key_and_the_report_go_by_what_they_should(
    run_dir: Path, result: RunResult
) -> None:
    wanted = wanted_by_hand(result)
    days = daily_true_demand(run_dir, level="variant").filter(pl.col("first_choice_requests") > 0)
    counted = {
        (*series.split("|", 1), day): count
        for series, day, count in days.select(
            "series_id", "date", "first_choice_requests"
        ).iter_rows()
    }
    assert counted == dict(wanted)

    first = [row for row in result.hidden.outcomes if is_first_ask(row.event_id)]
    silent = [row for row in result.hidden.not_on_the_wall if row.asked_for is None]
    hidden = measure_run(run_dir).hidden
    assert hidden.requests == len(first)
    assert hidden.unmet_first_choices == sum(r.walked_away or r.substituted for r in first)
    assert hidden.left_without_a_word == len(silent)
    assert hidden.asked_for_another_shoe == len(result.hidden.not_on_the_wall) - len(silent)
    assert hidden.wishes == len(first) + len(silent) == wanted.total()
    # Nobody who changed their wish got what they wanted.
    asked = {(row.store_id, row.event_id) for row in first}
    changed = {(row.store_id, row.event_id) for row in result.hidden.not_on_the_wall} & asked
    met = [row for row in first if row.fulfilled_variant == row.first_choice]
    met = [row for row in met if (row.store_id, row.event_id) not in changed]
    assert hidden.wishes_not_met == hidden.wishes - len(met) > hidden.unmet_first_choices

    weeks = weekly_true_demand(run_dir)
    ended = ("got_first_choice", "took_something_else", "left_with_nothing")
    assert weeks["first_choice_requests"].sum() == sum(weeks[name].sum() for name in ended)


def test_the_gate_reads_the_table(run_dir: Path, result: RunResult) -> None:
    """Its row on misses counts who came by their first wish, and who never asked with them."""
    found = {row["store_id"]: row for row in troubles(run_dir).to_dicts()}
    changed = {(row.store_id, row.event_id): row for row in result.hidden.not_on_the_wall}
    home = Counter()
    for row in result.hidden.stayed_home:
        home[row.store_id] += row.requests
    for index in range(STORES):
        name = f"store-{index}"
        people = [
            row
            for row in result.hidden.for_store(name).outcomes
            if is_first_ask(row.event_id) and not row.event_id.endswith("/2")
        ]
        silent = [
            event_id
            for (store, event_id), row in changed.items()
            if store == name and row.asked_for is None and not event_id.endswith("/2")
        ]
        missed = sum(
            (name, row.event_id) in changed or row.fulfilled_variant != row.first_choice
            for row in people
        )
        # Who stayed at home is no missed shopper: a lost regular, counted apart (decided by
        # Ishnoor on Dec 29). Missed is who came, wanted something and left without it.
        came = len(people) + len(silent)
        assert found[name]["missed"] == pytest.approx((missed + len(silent)) / came)
        refused = sum(row.fulfilled_variant != row.first_choice for row in people)
        assert found[name]["missed_asked"] == pytest.approx(refused / len(people))
        assert found[name]["stayed_home"] == pytest.approx(home[name] / (came + home[name]))


@pytest.mark.parametrize("baskets", [False, True], ids=["alone", "with baskets"])
def test_what_people_want_is_what_it_was(baskets: bool) -> None:
    """Without an owner nothing they hear of differs, so each wish is there in both runs.

    A second wish that nobody spoke of is in no answer key. Which those are goes by the shelf.
    """
    moved = 0
    for index in range(STORES):
        off = replace(OFF, buying=False, baskets=baskets)
        runs = [run(index, options) for options in (off, replace(off, on_the_wall=True))]
        every = []
        for one in runs:
            unspoken = Counter(
                (row.store_id, row.first_choice, made_on(row.event_id))
                for row in one.hidden.unspoken_wishes
            )
            assert baskets or not unspoken
            every.append(wanted_by_hand(one) + unspoken)
        assert every[0] == every[1]
        moved += len(runs[1].hidden.not_on_the_wall)
    assert moved


# --- Who comes another day ---


@pytest.mark.parametrize("baskets", [False, True], ids=["alone", "with baskets"])
def test_who_left_without_a_word_does_not_come_again(baskets: bool) -> None:
    options = replace(ON, comes_again=True, baskets=baskets)
    hidden = lived(COMES, options).hidden
    silent = {row.event_id for row in hidden.not_on_the_wall if row.asked_for is None}
    first = {row.event_id: row for row in hidden.outcomes}
    came = {}
    for row in hidden.outcomes:
        person, again, _ = row.event_id.partition("/again-")
        if again:
            came[person] = row
    assert silent and came
    assert not came.keys() & silent
    # Whoever does come again asks for what they asked for, and not for what they had wanted.
    assert all(row.first_choice == first[person].first_choice for person, row in came.items())


# --- A run with it is a run like any other ---


def test_with_everything_on_a_shorter_run_is_the_start_of_a_longer_one(
    result: RunResult, tmp_path: Path
) -> None:
    """And a run of fewer stores has the same stores."""
    made = make_dataset(Settings(SEED, STORES - 1, SHORT, MONDAY, ALL), "short", tmp_path)
    short = RunResult(read_manifest(made), read_observed(made), read_hidden(made))
    assert short.hidden.not_on_the_wall
    last = MONDAY + (SHORT - 1) * DAY
    for index in range(STORES - 1):
        begun, whole = (rows_of(one, f"store-{index}", last) for one in (short, result))
        # A run can only say who came back for a markdown while it lasted.
        for rows in (begun, whole):
            rows["waiting_shoppers"] = [
                replace(row, came_back_day=None) for row in rows["waiting_shoppers"]
            ]
        assert begun == whole


def test_alone_a_shorter_run_is_the_start_of_a_longer_one() -> None:
    last = MONDAY + (SHORT - 1) * DAY
    begun, whole = (rows_of(lived(1, ON, days), "store-1", last) for days in (SHORT, LONG))
    assert begun == whole and whole["not_on_the_wall"]


def test_a_scenario_can_be_run_twice() -> None:
    scenario = world_store(SEED, 1, MONDAY, LONG, ON)
    first, second = (
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
        for _ in range(2)
    )
    assert (first.observed, first.hidden) == (second.observed, second.hidden)
    assert first.hidden.not_on_the_wall


# --- What is hidden and what is not ---


def test_nothing_of_it_is_in_an_observed_row_an_export_or_a_feature(
    run_dir: Path, tmp_path: Path
) -> None:
    assert (run_dir / "hidden" / FILE).is_file()
    exported = export_run(run_dir, tmp_path / "export")
    own = {"on_the_wall", "wanted", "asked_for", "by_name", "half_life_days", "finds"}
    files = [*(run_dir / "observed").iterdir(), *(p for p in exported.rglob("*") if p.is_file())]
    assert files and not [path for path in files if "wall" in path.name]
    for path in files:
        if path.suffix == ".parquet":
            assert not own & set(pl.read_parquet_schema(path)), path
        else:
            text = path.read_text(encoding="utf-8")
            assert not [name for name in own if f'"{name}"' in text], path
            assert "on_the_wall" not in text, path
    assert "not_on_the_wall" not in EXPORTED
    assert not own & set(FEATURE_ALLOWLIST)


# --- The command and those who read the run ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_names_the_run_after_it() -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--on-the-wall"])
    assert on.settings.options == ON
    assert on.run_id == f"{default_run_id(usual.settings)}-with-on-the-wall"


def test_the_policy_table_counts_what_they_wanted(tmp_path: Path) -> None:
    scenario = world_store(SEED, 1, MONDAY, 30, ON)
    made = run_to_disk(run_id="on", seed=SEED, scenarios=[scenario], root=tmp_path)
    table = compare_policies([made, made], labels=["one", "other"])
    ((money, _),) = table.currencies.values()
    hidden = read_hidden(made)
    silent = [row for row in hidden.not_on_the_wall if row.asked_for is None]
    assert money.silent_requests == len(silent) > 0
    assert money.asked_instead_requests == len(hidden.not_on_the_wall) - len(silent) > 0
    assert money.requests == len(hidden.outcomes) + len(silent)
