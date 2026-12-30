"""Shoes that run small or large, with runs_small (ml/docs/world/RUNS-SMALL.md).

The world has the rule (world/runs_small.py). These tests hold the runtime to its part: whoever
finds out asks for the size that fits before anything else is asked of them, whoever does not is
back for it and gets it if it is there, only the size ever changes and never the shoe or the number
of people, nothing that a store can show says which shoes they are, and with the setting off
nothing moves.
"""

import json
import re
from collections import Counter, defaultdict
from collections.abc import Mapping
from dataclasses import asdict, replace
from datetime import date, timedelta
from functools import lru_cache
from pathlib import Path

import polars as pl
import pytest
from test_sim_world_cartons import SMALL_WORLD
from test_sim_world_quarter import rows_of
from test_sim_world_wrong_boxes import the_money_adds_up

from jambo_ml.simulate import assembly
from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.audit import dice
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.clock import business_days
from jambo_ml.simulate.core.interfaces import Request, StoreScenario
from jambo_ml.simulate.core.run import RunResult, run_batch
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.export import EXPORTED, export_run
from jambo_ml.simulate.generate import Settings, default_run_id, main, make_dataset, parse
from jambo_ml.simulate.observations.features import FEATURE_ALLOWLIST
from jambo_ml.simulate.observations.hidden import EXCHANGE
from jambo_ml.simulate.reconcile import reconcile
from jambo_ml.simulate.storage.parquet import read_hidden, read_observed, run_fingerprint
from jambo_ml.simulate.truth import daily_true_demand
from jambo_ml.simulate.world.exchanges import Exchanges, asks_instead, exchanges
from jambo_ml.simulate.world.next_size import makes_do, next_size, sizes_beside
from jambo_ml.simulate.world.runs_small import Asks, Fit, Fitting, asks_for, fits, fitting
from jambo_ml.simulate.world.shopper import Intent

SEED = 42
MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
LONG, SHORT = 120, 60

OFF = WorldOptions()
ON = WorldOptions(runs_small=True)
SWAPS = replace(ON, exchanges=True)
# Every setting that is wired. The audit's list can have this one in it one day, so it is switched
# off here and not left to the list. Its shop limits draw some stores again, so a store is asked
# for its id and never called by its place.
ALL_BUT = replace(EVERYTHING, runs_small=False)
ALL = replace(ALL_BUT, runs_small=True)
IDS = ["alone", "with everything"]
# With seed 42 and everything on, places 4 and 7 are a shoe store and a clothing store that are busy
# and take things back. The one in place 2 takes nothing back.
SHOES, CLOTHES, FINAL_SALE = 4, 7, 2
BUSY = (SHOES, CLOTHES)


@lru_cache(maxsize=64)
def store_at(index: int, options: WorldOptions, days: int = LONG) -> StoreScenario:
    return world_store(SEED, index, MONDAY, days, options)


def live(index: int, options: WorldOptions, days: int = LONG) -> RunResult:
    scenario = store_at(index, options, days)
    return run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


lived = lru_cache(maxsize=32)(live)


class ByTheWorld:
    """What the world says about the shoppers of one store, asked of it by hand."""

    def __init__(self, scenario: StoreScenario) -> None:
        self.store, rows = scenario.store, scenario.demand.rows
        self.style = {row.variant_id: row.style_id for row in rows}
        self.beside = sizes_beside(rows)
        self.fits = fits(SEED, self.store, dict.fromkeys(self.style.values()))
        self.rule = fitting(SEED, self.store.store_id)
        self.next_size = next_size(SEED, self.store)
        self.exchanges = exchanges(SEED, self.store)

    def asks(self, request_id: str, wanted: str) -> Asks:
        fit = self.fits[self.style[wanted]]
        return asks_for(SEED, self.store.store_id, self.rule, fit, request_id, wanted, self.beside)

    def makes_do(self, visit_id: str, first: str, others: tuple[str, ...]) -> tuple[str, ...]:
        name = self.store.store_id
        return makes_do(SEED, name, self.next_size, visit_id, first, others, self.beside)

    def old_rule(self, request_id: str, came_for: str, bought: str) -> str | None:
        name, beside = self.store.store_id, self.beside
        return asks_instead(SEED, name, self.exchanges, request_id, came_for, bought, beside)


def visit_of(request_id: str) -> str:
    """The visit on which somebody first wanted it, for either of two things and whenever they
    came again for it."""
    return re.findall(r"[0-9-]{10}/(?:won/)?visit-[0-9]+", request_id)[-1]


def exchanged(result: RunResult) -> list:
    return [row for row in result.hidden.outcomes if row.event_id.endswith(EXCHANGE)]


# --- Switched off, or in a shop where every shoe is true to size ---


def test_it_is_off_by_default_and_a_small_world_is_then_the_one_it_was(tmp_path: Path) -> None:
    assert OFF.runs_small is False
    small = make_dataset(Settings(SEED, 2, 60, MONDAY, OFF), "small", tmp_path)
    assert run_fingerprint(small) == SMALL_WORLD


def test_switched_off_nobody_draws_it(monkeypatch: pytest.MonkeyPatch) -> None:
    def never(*_: object, **__: object) -> None:
        raise AssertionError("somebody asked how a shoe fits")

    for name in ("fits", "fitting", "asks_for"):
        monkeypatch.setattr(assembly, name, never)
    for options in (OFF, replace(OFF, exchanges=True), ALL_BUT):
        scenario = world_store(SEED, SHOES, MONDAY, 30, options)
        assert "runs_small" not in scenario.source["resolved"]
        run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")


@pytest.mark.parametrize("options", [SWAPS, ALL], ids=IDS)
def test_a_shop_where_every_shoe_is_true_to_size_lives_the_days_it_did_without_it(
    options: WorldOptions, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(assembly, "fits", lambda _, __, styles: dict.fromkeys(styles, Fit(0.0)))
    runs = [
        run_batch(
            run_id="run-1",
            seed=SEED,
            scenarios=[world_store(SEED, SHOES, MONDAY, SHORT, one)],
            code_revision="test",
        )
        for one in (options, replace(options, runs_small=False))
    ]
    (name,) = {row.store_id for row in runs[0].observed.stores}
    assert rows_of(runs[0], name) == rows_of(runs[1], name)


# --- Written down ---


@pytest.mark.parametrize("options", [OFF, ALL_BUT], ids=IDS)
def test_the_manifest_has_the_styles_that_are_off_and_nothing_else_moves(
    options: WorldOptions,
) -> None:
    segments, styles = set(), []
    for index in range(12):
        off, on = (store_at(index, replace(options, runs_small=x), 30) for x in (False, True))
        world, now = ByTheWorld(on), dict(on.source["resolved"])
        segments.add(on.store.segment)
        said = now.pop("runs_small")
        assert said.keys() == {"fitting", "fits"}
        assert said["fitting"] == asdict(world.rule)
        assert said["fits"] == {s: asdict(fit) for s, fit in world.fits.items() if fit.needs}
        styles.append((len(said["fits"]), len(world.fits)))
        assert now == off.source["resolved"]
        assert on.source.get("interim") == off.source.get("interim")
        # What the shop has and says of itself on the first day is what it was.
        for part in ("store", "variants", "opening_units", "opening_record", "price_cents"):
            assert getattr(on, part) == getattr(off, part)
        json.dumps(on.source["resolved"])
    assert segments == {"footwear", "apparel"}
    listed, there = (sum(numbers) for numbers in zip(*styles, strict=True))
    assert 0 < listed < there / 2


# --- Who asks for what ---


@pytest.mark.parametrize(
    "options",
    [ON, replace(ON, baskets=True), replace(ON, next_size=True), ALL],
    ids=["alone", "with baskets", "with next_size", "with everything"],
)
def test_the_world_says_which_size_everybody_asks_for_and_nothing_else_changes(
    options: WorldOptions,
) -> None:
    """Every request of three months, made again without the setting and with the world's word.

    First comes the shoe they like, then the size of it that they ask for, and then what else they
    would take, which begins beside the size they ask for and not beside their own.
    """
    seen: Counter[str] = Counter()
    for index in (0, *BUSY):
        plain = store_at(index, replace(options, runs_small=False, next_size=False))
        scenario = store_at(index, options)
        world = ByTheWorld(plain)
        for day in business_days(scenario.store, MONDAY, 90):
            usual, now = (s.demand.requests_for(day, {}) for s in (plain, scenario))
            assert (now.visits, now.tried_on) == (usual.visits, usual.tried_on)
            for request, before in zip(now.requests, usual.requests, strict=True):
                assert request.second_anyway == before.second_anyway
                visit = before.request_id
                for wish, was in ((request, before), (request.second, before.second)):
                    if was is None:
                        assert wish is None
                        continue
                    asks = world.asks(visit, was.first_choice)
                    others = tuple(one for one in was.alternatives if one != asks.size)
                    if options.next_size:
                        # One person goes one way, up or down, for both of their wishes.
                        others = world.makes_do(visit, asks.size, others)
                    back = asks.back_after_days
                    assert wish == replace(
                        was,
                        first_choice=asks.size,
                        alternatives=others,
                        return_after_days=was.return_after_days if back is None else back,
                        second=wish.second,
                    )
                    # If that shoe is gone they look at the others in their own size, as ever.
                    menus = (s.demand.menu_of(day.day, {}, w) for s, w in
                             ((scenario, wish), (plain, was)))  # fmt: skip
                    assert next(menus) == next(menus)
                    which = "second" if was is before.second else "first"
                    seen[f"{which} in another size"] += asks.size != was.first_choice
                    seen[f"{which} back for it"] += back is not None
                    seen["back sooner or later"] += None not in (back, was.return_after_days)
                    seen["and the size beside that"] += others[:1] != was.alternatives[:1]
    assert seen["first in another size"] > seen["first back for it"] > 20
    assert seen["back sooner or later"]
    assert bool(seen["second in another size"]) is options.baskets
    assert bool(seen["second back for it"]) is options.baskets
    assert bool(seen["and the size beside that"]) is options.next_size


def test_those_the_owner_wins_back_find_out_like_all_the_others() -> None:
    plain, scenario = (store_at(SHOES, options) for options in (OFF, ON))
    world, moved = ByTheWorld(plain), 0
    for day in business_days(scenario.store, MONDAY, 30):
        usual, now = (s.demand.more_requests(day, {}, 0.5) for s in (plain, scenario))
        for request, before in zip(now.requests, usual.requests, strict=True):
            assert "/won/" in before.request_id
            asks = world.asks(before.request_id, before.first_choice)
            assert request.first_choice == asks.size
            moved += asks.size != before.first_choice
    assert moved


def test_the_same_shoes_are_wanted_by_as_many_people_in_other_sizes(tmp_path: Path) -> None:
    """What a forecast is scored against is the size they ask for, and the shoe is what it was."""
    made = {}
    for name, options in (("off", OFF), ("on", ON)):
        options = replace(options, buying=False)
        made[name] = make_dataset(Settings(SEED, 2, SHORT, MONDAY, options), name, tmp_path)
    shoes, sizes = (
        [daily_true_demand(run, level=level) for run in made.values()]
        for level in ("style_color", "variant")
    )
    asked = ["series_id", "date", "first_choice_requests"]
    assert shoes[0].select(asked).equals(shoes[1].select(asked))
    assert not sizes[0].select(asked).equals(sizes[1].select(asked))
    # The size that somebody found out about is their wish, and no other row says anything else.
    hidden = read_hidden(made["on"])
    world = {f"store-{n}": ByTheWorld(store_at(n, OFF)) for n in range(2)}
    demand = {f"store-{n}": store_at(n, OFF).demand for n in range(2)}
    wanted = {
        (name, request.request_id): request.first_choice
        for name, one in demand.items()
        for day in business_days(one.store, MONDAY, SHORT)
        for request in one.requests_for(day, {}).requests
    }
    assert {(row.store_id, row.event_id): row.first_choice for row in hidden.outcomes} == {
        (name, visit): world[name].asks(visit, shoe).size for (name, visit), shoe in wanted.items()
    }


# --- Who is back for the other size ---


@pytest.mark.parametrize("options", [SWAPS, ALL], ids=IDS)
def test_who_brings_back_their_own_size_asks_for_the_one_that_fits(options: WorldOptions) -> None:
    """And whoever took something else that day, or found out in the shop, goes by the old rule."""
    seen: Counter[str] = Counter()
    for index in BUSY:
        result, world = lived(index, options), ByTheWorld(store_at(index, options))
        rows = {row.event_id: row for row in result.hidden.outcomes}
        refunds = {row.event_id: row for row in result.observed.returns}
        should = {}
        for why in result.hidden.return_reasons:
            bought = rows[why.request_id]
            back_for = world.asks(visit_of(why.request_id), bought.first_choice).back_for
            theirs = why.variant_id == bought.first_choice
            by_the_old = world.old_rule(why.request_id, bought.first_choice, why.variant_id)
            wants = back_for if back_for and theirs else by_the_old
            if refunds[why.observed_event_id].restocked and wants is not None:
                should[why.request_id + EXCHANGE] = (why.at, wants)
                seen["for the size that fits"] += wants == back_for and theirs
                seen["and not by the old rule"] += wants != by_the_old
                seen["by the old rule"] += not (back_for and theirs)
                seen["who took something else"] += bool(back_for) and not theirs
        assert {row.event_id: (row.at, row.first_choice) for row in exchanged(result)} == should
        seen["got it"] += sum(row.fulfilled_variant is not None for row in exchanged(result))
    assert min(seen.values()) > 0 and len(seen) == 5, seen
    assert seen["for the size that fits"] > 20


def test_who_came_again_or_waited_is_still_the_same_person() -> None:
    """They bought it with a request of another name, and what they found out goes by the first."""
    scenario = store_at(SHOES, SWAPS)
    world, days = ByTheWorld(scenario), business_days(scenario.store, MONDAY, 30)
    back = 0
    for request in (one for day in days for one in scenario.demand.requests_for(day, {}).requests):
        name, own = request.request_id, request.first_choice
        back_for = world.asks(name, own).back_for
        if back_for is None:
            continue
        back += 1
        later = "2026-03-09/waited/"
        for bought_with in (name, f"{name}/again-1", f"{name}/again-12", f"{later}{name}",
                            f"{later}{name}/again-2"):  # fmt: skip
            assert scenario.exchanges.asks_instead(bought_with, own, own) == back_for
        # Who left with another size of it goes by the old rule, whatever that says.
        assert scenario.exchanges.asks_instead(name, own, back_for) == world.old_rule(
            name, own, back_for
        )
    assert back > 5


def test_one_person_has_one_foot_all_day_also_for_the_second_thing(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Every style is as far off here, so what is true of the first thing is true of the second."""
    monkeypatch.setattr(assembly, "fits", lambda _, __, styles: dict.fromkeys(styles, Fit(0.5)))
    monkeypatch.setattr(assembly, "fitting", lambda *_: Fitting(0.5, 0.5))
    # Nobody asks for another size by the older rule, so whoever does is back for the one that fits.
    monkeypatch.setattr(assembly, "exchanges", lambda *_: Exchanges(0.0, 0.5, 0.0))
    options = replace(SWAPS, baskets=True)
    scenario, plain = (
        world_store(SEED, 0, MONDAY, 30, replace(options, runs_small=on)) for on in (True, False)
    )
    assert scenario.store.segment == "apparel"  # there some want two of the same shirt
    beside, seen = sizes_beside(plain.demand.rows), Counter()

    def what_became_of(wish: Request, own: str) -> tuple[bool, bool, int | None]:
        names = (wish.request_id, f"{wish.request_id}/again-1")
        (back,) = {scenario.exchanges.asks_instead(name, own, own) for name in names}
        found_out, is_back = (size == beside[own].above for size in (wish.first_choice, back))
        return found_out, is_back, wish.return_after_days if is_back else None

    for day in business_days(scenario.store, MONDAY, 30):
        pairs = (s.demand.requests_for(day, {}).requests for s in (scenario, plain))
        for now, was in zip(*pairs, strict=True):
            if was.second is None:
                continue
            both = (was.first_choice, was.second.first_choice)
            if None in (beside[own].above for own in both):
                continue
            first = what_became_of(now, both[0])
            assert what_became_of(now.second, both[1]) == first
            seen["the same shirt twice"] += both[0] == both[1]
            seen["found out" if first[0] else "back for it" if first[1] else "neither"] += 1
    assert len(seen) == 4 and min(seen.values()) > 3, seen


def all_too_small(monkeypatch: pytest.MonkeyPatch, *, find_out: float) -> None:
    """Every shoe runs small for everybody, and whoever does not find out comes back."""
    monkeypatch.setattr(assembly, "fits", lambda _, __, styles: dict.fromkeys(styles, Fit(1.0)))
    monkeypatch.setattr(assembly, "fitting", lambda *_: Fitting(find_out, 1.0))


def test_where_everybody_finds_out_nobody_asks_for_their_own_size_but_the_largest(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    all_too_small(monkeypatch, find_out=1.0)
    on, off = (world_store(SEED, SHOES, MONDAY, 30, options) for options in (ON, OFF))
    beside, seen = sizes_beside(off.demand.rows), Counter()
    for day in business_days(on.store, MONDAY, 30):
        pairs = (s.demand.requests_for(day, {}).requests for s in (off, on))
        for own, asked in zip(*pairs, strict=True):
            above = beside[own.first_choice].above
            assert asked == replace(own, first_choice=above or own.first_choice)
            seen["largest" if above is None else "others"] += 1
    assert min(seen["largest"], seen["others"]) > 0
    # Nobody takes instead of a size that very size. Today the choice never offers another size of
    # the same shoe, so it is asked by hand.
    own, above = next((name, one.above) for name, one in beside.items() if one.above)
    other = next(name for name in beside if name not in (own, above))
    asked = on.demand._that_fits("2026-01-05/visit-00001", Intent(own, (above, other), 9))
    assert asked == Intent(above, (other,), 9)


@pytest.mark.parametrize("swaps", [True, False], ids=["swaps", "money back only"])
def test_where_nobody_finds_out_all_are_back_within_two_weeks(
    swaps: bool, monkeypatch: pytest.MonkeyPatch
) -> None:
    """For the size above where the shop swaps, and only for their money where it does not."""
    all_too_small(monkeypatch, find_out=0.0)
    options = replace(ON, exchanges=swaps, buying=False, late_entries=False)
    scenario = world_store(SEED, SHOES, MONDAY, SHORT, options)
    result = run_batch(run_id="run-1", seed=SEED, scenarios=[scenario], code_revision="test")
    beside, sales = (
        sizes_beside(scenario.demand.rows),
        {row.event_id: row for row in result.observed.sales},
    )
    came_back = {row.sale_id: row for row in result.observed.returns}
    asked = {row.event_id: row.first_choice for row in exchanged(result)}
    early = MONDAY + (SHORT - 21) * DAY
    checked = 0
    for row in result.hidden.outcomes:
        above = beside[row.first_choice].above
        if row.sale_event_id is None or above is None or row.event_id.endswith(EXCHANGE):
            continue
        assert 1 <= row.return_after_days <= 14
        if row.substituted or sales[row.sale_event_id].day > early:
            continue
        back = came_back[row.sale_event_id]
        # On the day they planned, or the next one on which the shop is open.
        assert (back.day - sales[row.sale_event_id].day).days >= row.return_after_days
        expected = above if swaps and back.restocked else None
        assert asked.get(row.event_id + EXCHANGE) == expected
        checked += 1
    assert checked > 100
    assert bool(asked) is swaps


def test_a_shop_that_takes_nothing_back_keeps_the_money() -> None:
    scenario, result = store_at(FINAL_SALE, ALL), lived(FINAL_SALE, ALL)
    assert scenario.source["resolved"]["operation_rules"]["returns"] is False
    world = ByTheWorld(scenario)
    stuck = [
        row
        for row in result.hidden.outcomes
        if row.fulfilled_variant == row.first_choice
        and world.asks(visit_of(row.event_id), row.first_choice).back_for
    ]
    assert stuck
    assert result.observed.returns == () and exchanged(result) == []


# --- What comes of it ---


def test_what_runs_small_sells_larger_sizes_and_more_of_it_comes_back() -> None:
    """An owner could find that in their own sales and returns. That is what the setting is for."""
    sold: dict[tuple[bool, str], list[int]] = defaultdict(list)
    returned: Counter[tuple[bool, str]] = Counter()
    for on in (False, True):
        for index in range(8):
            result = lived(index, replace(SWAPS, runs_small=on))
            scenario = store_at(index, SWAPS)
            world = ByTheWorld(scenario)
            size = {row.variant_id: row.size_index for row in scenario.variants}

            def group(variant_id: str) -> str:
                fit = world.fits[world.style[variant_id]]  # noqa: B023
                return "others" if not fit.needs else "small" if fit.larger else "large"

            for row in result.observed.sales:
                sold[on, group(row.variant_id)].append(size[row.variant_id])
            returned.update((on, group(row.variant_id)) for row in result.observed.returns)
    average = {key: sum(sizes) / len(sizes) for key, sizes in sold.items()}
    of_100 = {key: 100 * returned[key] / len(sold[key]) for key in sold}
    assert average[True, "small"] > average[False, "small"] + 0.1
    assert average[True, "large"] < average[False, "large"] - 0.1
    assert average[True, "others"] == pytest.approx(average[False, "others"], abs=0.05)
    for kind in ("small", "large"):
        assert of_100[True, kind] > of_100[False, kind] + 1
    assert of_100[True, "others"] == pytest.approx(of_100[False, "others"], abs=1)


# --- A run with it is a run like any other ---


@pytest.mark.parametrize("options", [SWAPS, ALL], ids=IDS)
@pytest.mark.parametrize("index", BUSY)
def test_stock_and_money_add_up(index: int, options: WorldOptions) -> None:
    result, scenario = lived(index, options), store_at(index, options)
    assert reconcile(result.observed, result.hidden) == ()
    the_money_adds_up(result, scenario.source["resolved"]["opening_cash_cents"])


@pytest.mark.parametrize("options", [SWAPS, ALL], ids=IDS)
@pytest.mark.parametrize("index", BUSY)
def test_twice_is_the_same_and_a_shorter_run_is_the_start_of_a_longer_one(
    index: int, options: WorldOptions
) -> None:
    one, two = (live(index, options, SHORT) for _ in range(2))
    assert one == two
    name, last = store_at(index, options).store.store_id, MONDAY + (SHORT - 1) * DAY
    rows = [rows_of(run, name, last) for run in (one, lived(index, options))]
    # A run can only say who came back for a markdown while it lasted.
    for part in rows:
        part["waiting_shoppers"] = [
            replace(row, came_back_day=None) for row in part["waiting_shoppers"]
        ]
    assert rows[0] == rows[1]


def test_two_owners_still_meet_the_same_people_so_they_can_be_compared(tmp_path: Path) -> None:
    runs = [
        make_dataset(Settings(SEED, 2, 30, MONDAY, options), rule, tmp_path)
        for rule in ("owner", "last_month")
        for options in [replace(SWAPS, buying_rule=rule)]
    ]
    assert compare_policies(runs).store_days_with_other_requests == 0


def test_no_two_stores_and_no_two_effects_share_its_dice() -> None:
    made = dice.dice_of_stores(SEED, 5, 40, MONDAY, ALL)
    assert dice.shared_by_stores(made, SEED) == {}
    assert dice.used_in_two_places(made) == {}
    for names in made:
        effects = Counter(dice.effect(name, SEED) for name in names)
        assert effects["fitting-v1"] == 2 and effects["runs-small-v1"] > 10
        assert effects["fitting-shopper-v1"] > 0


# --- What is hidden ---


def test_nothing_a_store_can_show_says_which_shoes_they_are(tmp_path: Path) -> None:
    """Not a word of the setting, not a number that was drawn, no column of its own and no row
    that names a request. The catalog is to the letter what it is without it."""
    words = ("runs_small", "runs-small", "fitting", "find_out", "come_back", "back_for", "exchange")
    folders: dict[bool, Path] = {}
    tables: dict[bool, Mapping[str, pl.DataFrame]] = {}
    for on in (True, False):
        options, name = replace(ALL, runs_small=on), "one" if on else "two"
        run_dir = make_dataset(Settings(SEED, 5, SHORT, MONDAY, options), name, tmp_path / name)
        exported = export_run(run_dir, tmp_path / f"export-{int(on)}")
        folders[on] = run_dir
        files = [p for top in (run_dir / "observed", exported) for p in top.rglob("*")]
        files = [path for path in files if path.is_file()]
        for path in files:
            if path.suffix != ".parquet":
                text = path.read_text(encoding="utf-8")
                assert not [word for word in words if word in text], path
        tables[on] = {
            f"{path.is_relative_to(exported)}/{path.name}": pl.read_parquet(path)
            for path in files
            if path.suffix == ".parquet"
        }
        for table, columns in EXPORTED.items():
            path = exported / "observed" / f"synthetic_observed_{table}.parquet"
            assert pl.read_parquet(path).columns == list(columns)
    # The same tables with the same columns, so there is none that only a run with it has.
    assert {name: table.schema for name, table in tables[True].items()} == {
        name: table.schema for name, table in tables[False].items()
    }

    drawn, requests = set(), {row.event_id for row in read_hidden(folders[True]).outcomes}
    for index in range(5):
        said = store_at(index, ALL, SHORT).source["resolved"]["runs_small"]
        drawn |= set(said["fitting"].values()) | {fit["needs"] for fit in said["fits"].values()}
    assert len(drawn) > 50 and requests
    for name, table in tables[True].items():
        for column, kind in table.schema.items():
            values = table[column].drop_nulls()
            if kind == pl.String:
                assert not requests & set(values), (name, column)
                for word in words:
                    assert not values.str.contains(word, literal=True).any(), (name, column)
            elif kind.is_float():
                assert not drawn & set(values), (name, column)

    # Later a shop can be in another state than without it, and close or not.
    on, off = (read_observed(folders[one]) for one in (True, False))
    news = min(row.at for row in on.sales) + 7 * DAY
    assert [replace(row, run_id="") for row in on.catalog if row.at < news] == [
        replace(row, run_id="") for row in off.catalog if row.at < news
    ]
    assert on.returns != off.returns and news < max(row.at for row in on.catalog)
    hidden_names = {"runs_small", "fits", "fitting", "needs", "larger", "find_out", "come_back"}
    assert not hidden_names & set(FEATURE_ALLOWLIST)


def test_the_owner_is_told_nothing_of_it() -> None:
    """Whoever buys for the shop holds neither which shoes they are nor who finds out."""
    on, off = (store_at(SHOES, options, SHORT) for options in (ALL, ALL_BUT))
    assert on.back_office.settings() == off.back_office.settings()
    known = repr({name: value for name, value in vars(on.back_office).items() if name != "rows"})
    assert "Fit(" not in known and "Fitting(" not in known
    assert on.back_office.rows == off.back_office.rows


# --- The command ---

SMALL_RUN = ["--seed", "42", "--stores", "2", "--days", "60", "--first-day", "2026-01-05"]


def test_the_command_takes_it_and_makes_the_same_files_twice(tmp_path: Path) -> None:
    usual, on = parse(SMALL_RUN), parse([*SMALL_RUN, "--runs-small"])
    assert on.settings.options == ON  # it needs no other setting
    assert on.run_id == f"{default_run_id(usual.settings)}-with-runs-small"
    # --check-repeat makes the second one in a fresh Python.
    arguments = [*SMALL_RUN, "--runs-small", "--exchanges", "--check-repeat"]
    assert main([*arguments, "--out", str(tmp_path)]) == 0
