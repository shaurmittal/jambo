"""Every row of the variety gate on small tables worked out by hand."""

import json
from dataclasses import asdict
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import numpy as np
import polars as pl
import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.realism import gate, variety
from jambo_ml.simulate.realism.gate import (
    ANNOUNCED_OPTIONS,
    KNOWN_OPTIONS,
    Verdict,
    carried_styles,
    drawn_stores,
    few_limited,
    follow_sales,
    forms_found,
    no_copies,
    none_broken,
    not_comparable,
    one_count,
    own_rules,
    possible_forms,
    range_not_size,
    range_ratios,
    same_run,
    troubles,
)
from jambo_ml.simulate.world.catalog import drawn_range, usual_range
from jambo_ml.simulate.world.operations import OperationRules


def test_one_count_may_hold_a_tenth_of_the_stores() -> None:
    varied = pl.Series([6, 6, *range(7, 25)])
    assert one_count(varied) == Verdict(True, "2 of 20 stores carry 6")
    assert one_count(pl.Series([6, 6, 6, *range(7, 24)])).passed is False


def manifest_store(index: int, **options: object) -> dict:
    """A store as a manifest has it that records neither limits nor requests."""
    chosen = {"styles": None, "traffic_floor": True} | options
    profile = variety.profile_as_run(42, index, chosen)
    ranged = (drawn_range if options.get("store_range") else usual_range)(42, profile)
    source = {"seed": 42, "index": index, "options": chosen}
    return {
        "store_id": f"store-{index}",
        "source": source | {"resolved": {"styles": ranged.styles}},
    }


def test_limits_are_worked_out_for_a_run_that_does_not_record_them() -> None:
    drawn = drawn_stores([manifest_store(index) for index in range(1000)])
    assert drawn is not None
    # Both counts were made before this file, by this lane and by Codex on its own.
    assert sum(store.limits["styles"] for store in drawn) == 658
    assert sum(store.limits["traffic_floor"] for store in drawn) == 252


def test_limits_of_a_range_per_store_with_the_low_floor() -> None:
    options = {"store_range": True, "low_traffic_floor": True}
    drawn = drawn_stores([manifest_store(index, **options) for index in range(1000)])
    # As counted by a separate agent with its own code.
    assert sum(store.limits["styles"] for store in drawn) == 1
    assert sum(store.limits["traffic_floor"] for store in drawn) == 16


def test_what_is_not_known_is_not_guessed() -> None:
    assert drawn_stores([manifest_store(0, own_range=True)]) is None  # an option never seen here
    assert drawn_stores([manifest_store(0, own_range=0)]) is None
    assert drawn_stores([manifest_store(0, own_range=False)]) is not None
    other = manifest_store(0)  # a range that the rule does not give
    other["source"]["resolved"]["styles"] += 1
    assert drawn_stores([manifest_store(1), other]) is None
    assert few_limited(None).passed is None


def test_a_steady_start_may_leave_out_styles_and_has_to_say_how_many_were_drawn(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(gate, "KNOWN_OPTIONS", KNOWN_OPTIONS | {"steady_start"})

    def store(steady: bool, fewer: int, **recorded: int) -> dict:
        made = manifest_store(0, steady_start=steady)
        styles = made["source"]["resolved"]["styles"]
        more = {name: styles + off for name, off in recorded.items()}
        made["source"]["resolved"] |= {"styles": styles - fewer} | more
        return made

    assert drawn_stores([store(True, 0)]) is not None
    assert drawn_stores([store(True, 2, styles_drawn=0)]) is not None
    assert drawn_stores([store(True, 2)]) is None  # it does not say so
    assert drawn_stores([store(True, 2, styles_drawn=1)]) is None  # another number was drawn
    assert drawn_stores([store(True, -1, styles_drawn=0)]) is None  # more than were drawn
    assert drawn_stores([store(False, 2, styles_drawn=0)]) is None  # nothing is left out then


def right_record(index: int) -> dict:
    store = manifest_store(index, store_range=True)
    drawn = drawn_stores([store])[0]
    store["source"]["resolved"] |= {"limits": drawn.limits, "weekly_requests": drawn.requests}
    return store


def test_a_record_that_agrees_is_judged() -> None:
    assert drawn_stores([right_record(index) for index in range(3)]) is not None


@pytest.mark.parametrize(
    "limits",
    [{}, None, {"styles": False}, {"styles": True, "traffic_floor": True}, {"packs": False}],
)
def test_other_limits_than_the_worked_out_ones_are_not_judged(limits: object) -> None:
    wrong = right_record(1)
    wrong["source"]["resolved"]["limits"] = limits
    assert drawn_stores([right_record(0), wrong]) is None


@pytest.mark.parametrize("factor", [1.3, 0.0, -1.0, float("nan"), float("inf")])
def test_other_requests_than_the_worked_out_ones_are_not_judged(factor: float) -> None:
    wrong = right_record(1)
    wrong["source"]["resolved"]["weekly_requests"] *= factor
    assert drawn_stores([right_record(0), wrong]) is None


@pytest.mark.parametrize("requests", [None, True, "30"])
def test_requests_that_are_no_number_are_not_judged(requests: object) -> None:
    wrong = right_record(1)
    wrong["source"]["resolved"]["weekly_requests"] = requests
    assert drawn_stores([wrong]) is None


def test_styles_are_counted_in_the_catalog(tmp_path: Path) -> None:
    (tmp_path / "observed").mkdir()
    rows = {"store_id": ["store-0"] * 3 + ["store-1"], "style_id": ["a", "a", "b", "a"]}
    pl.DataFrame(rows).write_parquet(tmp_path / "observed" / "synthetic_observed_catalog.parquet")

    def recorded(*styles: int) -> list[dict]:
        return [
            {"store_id": f"store-{n}", "source": {"resolved": {"styles": count}}}
            for n, count in enumerate(styles)
        ]

    assert carried_styles(tmp_path, recorded(2, 1)) == [2, 1]
    for wrong in (recorded(1, 2), recorded(2, 1, 1)):  # exchanged, and one without a catalog
        with pytest.raises(ValueError, match="another catalog"):
            carried_styles(tmp_path, wrong)


def test_a_closed_store_never_lists_its_last_collections(tmp_path: Path) -> None:
    (tmp_path / "observed").mkdir()
    (tmp_path / "hidden").mkdir()
    # Three styles on the first day and one a month later. Two more were planned. Of a collection
    # that comes in spring, the store had heard before the run, so it is on the first list as well.
    listed = [datetime(2026, 1, 5, 18, tzinfo=UTC)] * 3 + [datetime(2026, 2, 5, 18, tzinfo=UTC)]
    launch = [date(2025, 12, 1), date(2026, 1, 5), date(2026, 3, 6), date(2026, 6, 1)]
    pl.DataFrame(
        {
            "store_id": ["store-0"] * 6,
            "style_id": ["a", "b", "c", "d", "e", "f"],
            "at": [*listed, listed[0], listed[0]],
            "launch_day": [*launch, date(2026, 3, 17), date(2026, 3, 17)],
        }
    ).write_parquet(tmp_path / "observed" / "synthetic_observed_catalog.parquet")

    def store(opening: int, added: int) -> list[dict]:
        coming = {"styles_added": added + 2, "arrival_days": ["2026-03-17", "2026-06-01"]}
        resolved = {"styles": opening, "collections": coming}
        return [{"store_id": "store-0", "source": {"resolved": resolved}}]

    with pytest.raises(ValueError, match="another catalog"):  # it is open, so all must be there
        carried_styles(tmp_path, store(3, 3))
    pl.DataFrame({"store_id": ["store-0"], "day": [date(2026, 3, 1)]}).write_parquet(
        tmp_path / "hidden" / "synthetic_hidden_closings.parquet"
    )
    assert carried_styles(tmp_path, store(3, 3)) == [3]
    for wrong in (store(2, 3), store(4, 3), store(3, 0)):  # the opening range, and one too many
        with pytest.raises(ValueError, match="another catalog"):
            carried_styles(tmp_path, wrong)


def test_styles_of_later_collections_are_counted_apart(tmp_path: Path) -> None:
    """The catalog holds all of them, and the rows judge the range that a store opened with."""
    (tmp_path / "observed").mkdir()
    rows = [("store-0", f"style-{n}") for n in range(5)]
    pl.DataFrame(rows, schema=["store_id", "style_id"], orient="row").write_parquet(
        tmp_path / "observed" / "synthetic_observed_catalog.parquet"
    )

    def store(opening: int, collections: dict | None) -> list[dict]:
        resolved = {"styles": opening, "collections": collections}
        return [{"store_id": "store-0", "source": {"resolved": resolved}}]

    assert carried_styles(tmp_path, store(3, {"styles_added": 2})) == [3]
    assert carried_styles(tmp_path, store(5, {"styles_added": 0})) == [5]
    assert carried_styles(tmp_path, store(5, None)) == [5]
    for wrong in (store(3, {"styles_added": 1}), store(3, None), store(5, {"styles_added": 2})):
        with pytest.raises(ValueError, match="another catalog"):
            carried_styles(tmp_path, wrong)


def test_requests_have_to_put_the_stores_in_the_order_of_their_sales() -> None:
    units = [10.0, 400.0, 30.0, 200.0, 90.0]
    assert follow_sales([1.0, 40.0, 3.0, 20.0, 9.0], units)
    assert not follow_sales([1.0, 20.0, 3.0, 40.0, 9.0][::-1], units)
    assert not follow_sales([1.0, 2.0, 3.0, 4.0, 5.0], units)  # the number of the store
    assert not follow_sales([30.0] * 5, units)


def test_every_option_of_today_is_known() -> None:
    # A new option has to be looked at before the gate works out limits by itself.
    assert set(vars(WorldOptions())) <= KNOWN_OPTIONS | ANNOUNCED_OPTIONS


def test_an_announced_option_is_not_judged_before_it_is_looked_at() -> None:
    assert not KNOWN_OPTIONS & ANNOUNCED_OPTIONS
    for option in ANNOUNCED_OPTIONS:
        assert drawn_stores([manifest_store(0, **{option: True})]) is None
        assert drawn_stores([manifest_store(0, **{option: False})]) is not None


def test_a_shop_that_was_drawn_again_is_found_by_its_new_number() -> None:
    limits = WorldOptions(smallest_shop=True, largest_shop=True, store_range=True)
    made = [world_store(42, place, date(2026, 1, 5), 1, limits).source for place in range(8)]
    # Some are too small, and others stand in their places.
    assert [source["index"] % 1_000_000 for source in made] == list(range(8))
    assert sum(source["index"] >= 1_000_000 for source in made) >= 1
    assert drawn_stores([{"source": source} for source in made]) is not None
    # With the number of its place it would be the shop that was left out.
    moved = next(source for source in made if source["index"] >= 1_000_000)
    wrong = moved | {"index": moved["index"] % 1_000_000}
    assert drawn_stores([{"source": wrong}]) is None


def test_the_range_is_drawn_with_what_a_new_owner_knows(monkeypatch: pytest.MonkeyPatch) -> None:
    named = "store_range catalog_habits fixed_costs costs_of_sales new_openings".split()
    options = WorldOptions(**dict.fromkeys(named, True))
    made = [
        {"source": world_store(42, place, date(2026, 1, 5), 1, options).source}
        for place in range(4)
    ]
    assert drawn_stores(made) is not None
    # Who has a shop already guesses its traffic better. With the first guess it is another range.
    monkeypatch.setattr(gate, "what_the_owner_knows", lambda rule, habits: habits)
    assert drawn_stores(made) is None


def test_the_widest_tenth_is_set_against_the_narrowest() -> None:
    # Two bands of ten stores: styles 1 to 10, then ten stores with 5 styles each.
    styles = [*range(1, 11), *[5] * 10]
    assert range_ratios(styles, list(range(20)), bands=2) == [10, 1]
    # The order of the rows does not matter, only the requests.
    assert range_ratios(styles[::-1], list(range(20))[::-1], bands=2) == [10, 1]
    assert range_not_size(styles, list(range(20)), 2).passed is False
    assert range_not_size(styles, None, 2).passed is None


def test_narrow_bands_catch_a_range_that_follows_size_alone() -> None:
    # Requests from 1 to 1,000 and a range that is nothing but size.
    requests = np.geomspace(1, 1000, 1000)
    by_size = requests.tolist()
    assert range_not_size(by_size, requests.tolist(), 3).passed is True
    assert range_not_size(by_size, requests.tolist(), 20).passed is False
    # Half the stores are specialists with a third of that range.
    mixed = [r / 3 if n % 2 else r for n, r in enumerate(by_size)]
    assert range_not_size(mixed, requests.tolist(), 20).passed is True


def every_form() -> list[dict]:
    """Sixty stores that share out the forms of every rule evenly."""
    return [
        {
            rule_set: {
                rule: json.loads(sorted(forms)[n % len(forms)])
                for rule, forms in possible_forms(rule_set).items()
            }
            for rule_set in gate.RULE_SETS
        }
        for n in range(60)
    ]


def test_choices_from_a_list_are_forms_and_ranges_are_not() -> None:
    traffic = possible_forms("traffic_rules")
    assert traffic["annual"] == {'"none"', '"additive"', '"multiplicative"'}
    assert traffic["shape"] == {"1.0", "4.0", "16.0"}
    assert "amplitude" not in traffic
    assert possible_forms("product_rules")["threshold_bps"] == {"1000", "2000", "3000"}


def test_every_form_has_to_be_found() -> None:
    assert forms_found(every_form()).passed is True
    stores = every_form()
    for store in stores:
        store["operation_rules"]["returns"] = True
        # The threshold response is never drawn.
        if store["product_rules"]["response"] == "threshold":
            store["product_rules"]["response"] = "linear"
    found = forms_found(stores)
    assert found.passed is False
    assert "operation_rules.returns false 0.0%" in found.found
    assert "operation_rules.returns true 100.0%" in found.found
    assert 'product_rules.response "threshold" 0.0%' in found.found


@pytest.mark.parametrize("rules", [None, {}, {"returns": True}])
def test_forms_are_not_judged_without_all_the_rules(rules: dict | None) -> None:
    stores = every_form()
    stores[7]["operation_rules"] = rules
    assert forms_found(stores) == Verdict(
        None, "not in the manifest of every store: operation_rules"
    )


def unrelated(stores: int) -> pl.DataFrame:
    random = np.random.default_rng(5)
    traits = {name: random.normal(size=stores) for name in ("units", "returns", "misses", "swing")}
    return pl.DataFrame({"store_id": [f"store-{n}" for n in range(stores)]} | traits)


def test_a_single_copy_fails() -> None:
    stores = unrelated(100)
    assert no_copies(stores, 0, 100).passed is True
    assert no_copies(stores, 1, 100).passed is False
    again = stores.head(1).with_columns(store_id=pl.lit("again"))
    assert no_copies(pl.concat([stores, again]), 0, 101).passed is False


def test_a_store_without_a_trait_is_not_passed_over() -> None:
    stores = unrelated(100).with_columns(
        swing=pl.when(pl.col("store_id") != "store-3").then("swing")
    )
    assert no_copies(stores, 0, 100) == Verdict(None, "1 of 100 stores lack a trait")


def test_a_store_that_is_not_in_the_tables_is_noticed() -> None:
    assert no_copies(unrelated(99), 0, 100).passed is None
    odd = unrelated(100).with_columns(
        swing=pl.when(pl.col("store_id") == "store-3").then(float("nan")).otherwise("swing")
    )
    assert no_copies(odd, 0, 100).passed is None
    assert none_broken(pl.DataFrame({"missed": [0.1], "short": [0.0]}), 2).passed is None


def test_a_broken_store_fails() -> None:
    def judged(missed: float | None, short: float | None) -> bool | None:
        return none_broken(pl.DataFrame({"missed": [missed, 0.1], "short": [short, 0.0]}), 2).passed

    assert judged(missed=0.5, short=0.89) is True
    assert judged(missed=0.51, short=0.0) is False
    # Often short of money, and shoppers served or not.
    assert judged(missed=0.3, short=1.0) is True
    assert judged(missed=0.31, short=0.9) is False
    # Nobody came in all year, or nothing was ever ordered and much was missed.
    assert judged(missed=None, short=0.0) is False
    assert judged(missed=0.31, short=None) is False


def test_two_stores_in_a_hundred_may_miss_over_half() -> None:
    def judged(*wrong: tuple[float, float], stores: int = 100) -> Verdict:
        rows = [*wrong, *[(0.1, 0.0)] * (stores - len(wrong))]
        return none_broken(pl.DataFrame(rows, schema=["missed", "short"], orient="row"), stores)

    # Whether such a store has money or not.
    assert judged((0.6, 0.0), (0.7, 0.95)).passed is True
    assert "2 of 100 missing over half" in judged((0.6, 0.0), (0.7, 0.95)).found
    assert "misses is 70%" in judged((0.6, 0.0), (0.7, 0.95)).found
    assert judged(*[(0.6, 0.0)] * 3).passed is False
    assert judged((0.6, 0.0), stores=49).passed is False
    # Nobody has allowed a store that is always short of money and misses over 30%.
    assert judged((0.4, 0.95)).passed is False


def test_troubles_from_a_run(tmp_path: Path) -> None:
    (tmp_path / "observed").mkdir()
    (tmp_path / "hidden").mkdir()
    days = [date(2026, 1, 5 + n) for n in range(4)]
    pl.DataFrame({"store_id": ["a", "b"] * 4, "day": sorted(days * 2)}).write_parquet(
        tmp_path / "observed" / "synthetic_observed_store_days.parquet"
    )
    # On the first evening a puts two lines off and orders a third. On the second it only orders.
    # On the last two it wants nothing. b never orders.
    pl.DataFrame({"store_id": ["a", "a"], "day": [days[0]] * 2}).write_parquet(
        tmp_path / "hidden" / "synthetic_hidden_deferred_orders.parquet"
    )
    pl.DataFrame({"store_id": ["a", "a"], "day": days[:2]}).write_parquet(
        tmp_path / "observed" / "synthetic_observed_purchase_orders.parquet"
    )
    # Met, another item instead, nothing at all, met.
    pl.DataFrame(
        {
            "event_id": [
                "v1",
                "v2",
                "v3",
                "v4",
                "v3/again-1",
                "v3/again-2",
                "v1/2",
                "v1/2/again-1",
                "v4/exchange",
                "v1/2/exchange",
            ],
            "store_id": ["a"] * 10,
            # With comes_again one person asks up to four times for one pair. It is one missed wish.
            # With baskets a person can have a second wish. The first one counts.
            # With exchanges they can ask for another size when they bring something back.
            "first_choice": ["x", "x", "x", "y", "x", "x", "z", "z", "z", "z"],
            "fulfilled_variant": ["x", "y", None, "y", None, "x", None, None, None, None],
        }
    ).write_parquet(tmp_path / "hidden" / "synthetic_hidden_outcomes.parquet")
    assert troubles(tmp_path).rows(named=True) == [
        {"store_id": "a", "missed": 0.5, "short": 0.5},
        {"store_id": "b", "missed": None, "short": None},
    ]
    # Four more with a wish stayed at home because of the empty shelf. Nobody at the door missed
    # them, so they are counted apart: 4 of the 8 who would have asked.
    pl.DataFrame({"store_id": ["a", "a"], "requests": [3, 1]}).write_parquet(
        tmp_path / "hidden" / "synthetic_hidden_stayed_home.parquet"
    )
    assert troubles(tmp_path).rows(named=True) == [
        {"store_id": "a", "missed": 0.5, "short": 0.5, "stayed_home": 0.5},
        {"store_id": "b", "missed": None, "short": None, "stayed_home": None},
    ]


def test_lost_regulars_are_shown_and_decide_nothing() -> None:
    # Met half of those who came, and as many stayed at home: it lets 3 of 4 down in all.
    rows = {"missed": [0.5, 0.1, None], "short": [0.0] * 3, "stayed_home": [0.5, 0.1, None]}
    stores = pl.DataFrame(rows).head(2)
    verdict = none_broken(stores, 2)
    assert verdict.passed is True
    assert "0 of 2 missing over half" in verdict.found
    assert "lost regulars, who are not counted, are 30% of those who would have asked in the " in (
        verdict.found
    )
    assert "average store and 50% in the worst" in verdict.found
    assert "with them 1 would miss over half" in verdict.found
    # A store that lost everybody has nobody left to miss. It is still a broken one.
    gone = pl.DataFrame({"missed": [None], "short": [0.0], "stayed_home": [1.0]})
    assert none_broken(gone.cast({"missed": pl.Float64}), 1).passed is False
    # Nobody ever wanted anything of the third store, so it lost nobody.
    assert "are 20% of those" in none_broken(pl.DataFrame(rows), 3).found


def test_row_6_counts_who_never_asked(tmp_path: Path) -> None:
    for folder in ("observed", "hidden"):
        (tmp_path / folder).mkdir()
    day = date(2026, 1, 5)
    hidden = tmp_path / "hidden"
    row = pl.DataFrame({"store_id": ["a"], "day": [day]})
    row.write_parquet(tmp_path / "observed" / "synthetic_observed_store_days.parquet")
    row.write_parquet(tmp_path / "observed" / "synthetic_observed_purchase_orders.parquet")
    row.clear().write_parquet(hidden / "synthetic_hidden_deferred_orders.parquet")
    # v1 got what they wanted. v2 wanted a shoe that was not on the wall, asked for y and got it.
    # v3 asked for y instead and did not get it. v4 left without a word, so no outcome has them.
    # A second wish that was not on the wall counts no more than any other second wish.
    pl.DataFrame(
        {
            "event_id": ["v1", "v2", "v3", "v1/2"],
            "store_id": ["a"] * 4,
            "first_choice": ["x", "y", "y", "y"],
            "fulfilled_variant": ["x", "y", None, "y"],
        }
    ).write_parquet(hidden / "synthetic_hidden_outcomes.parquet")
    pl.DataFrame(
        {
            "event_id": ["v2", "v3", "v4", "v1/2", "v2/2"],
            "store_id": ["a"] * 5,
            "wanted": ["z"] * 5,
            "asked_for": ["y", "y", None, "y", None],
        }
    ).write_parquet(hidden / "synthetic_hidden_not_on_the_wall.parquet")
    found = troubles(tmp_path)
    assert found["missed"].to_list() == [0.75]
    assert found["missed_asked"].to_list() == [pytest.approx(1 / 3)]
    # The stricter count decides, and the other one is shown.
    verdict = none_broken(found, 1)
    assert verdict.passed is False
    assert "0 missing over half by what they asked for" in verdict.found


@pytest.mark.parametrize(("stores", "days"), [(32, 365), (1000, 90)])
def test_a_small_or_short_run_is_refused(stores: int, days: int) -> None:
    manifest = {"scenario": {"stores": [{"days": days}] * stores}}
    with pytest.raises(ValueError, match="1,000 stores and a year"):
        gate.judge(Path("some-run"), manifest)


def manifest(seed: int, code: str | None = "abc", **options: object) -> dict:
    source = {"options": options, "seed": seed}
    store = {"first_day": "2026-01-05", "days": 365, "source": source}
    return {"seed": seed, "code_revision": code, "scenario": {"stores": [store]}}


def test_the_four_seeds_have_to_be_made_in_the_same_way() -> None:
    four = [manifest(seed) for seed in (7, 11, 23, 42)]
    assert not_comparable(four) == []
    assert "seeds" in not_comparable(four[:3])[0]
    assert "seeds" in not_comparable([*four, four[0]])[0]
    assert "code" in not_comparable([*four[:3], manifest(42, code="def")])[0]
    for unnamed in ("abc-dirty", None):
        uncommitted = [manifest(seed, code=unnamed) for seed in gate.SEEDS]
        assert "committed" in not_comparable(uncommitted)[0]
    mislabelled = manifest(42)
    mislabelled["scenario"]["stores"][0]["source"]["seed"] = 7
    assert "another seed" in not_comparable([*four[:3], mislabelled])[0]
    assert "options" in not_comparable([*four[:3], manifest(42, returns=False)])[0]


def run_gate(folder: Path, monkeypatch: pytest.MonkeyPatch, first: bool | None) -> str:
    """Four runs whose folders share one name. The first run gets the verdict on row 2."""
    runs = []
    for seed in gate.SEEDS:
        run = folder / str(seed) / "run"
        run.mkdir(parents=True)
        (run / "manifest.json").write_text(json.dumps(manifest(seed)))
        runs.append(run)
    fine = {row: Verdict(True, "fine") for row in gate.ROWS}
    changed = fine | {"2": Verdict(first, "seen")}
    monkeypatch.setattr(gate, "judge", lambda run, _: changed if run == runs[0] else fine)
    gate.main(["--runs", *map(str, runs), "--out", str(folder / "out")])
    return (folder / "out" / "gate.md").read_text(encoding="utf-8")


def test_the_command_passes_when_every_row_does(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    text = run_gate(tmp_path, monkeypatch, first=True)
    assert "FAILED" not in text and "NOT JUDGED" not in text
    assert text.count("| passed |") == 4 * len(gate.ROWS)


@pytest.mark.parametrize("verdict", [False, None])
def test_one_row_of_one_run_is_enough_to_end_with_an_error(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, verdict: bool | None
) -> None:
    with pytest.raises(SystemExit) as stopped:
        run_gate(tmp_path, monkeypatch, first=verdict)
    assert stopped.value.code
    text = (tmp_path / "out" / "gate.md").read_text(encoding="utf-8")
    assert ("FAILED" if verdict is False else "NOT JUDGED") in text


@pytest.mark.parametrize("together", [False, True])
def test_a_secret_seed_is_never_shown(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    capsys: pytest.CaptureFixture[str],
    together: bool,
) -> None:
    """The final data has large random seeds. Whoever reads one could make its stores again."""
    secret = 2**127 + 12345
    folders = []
    for name, seed in (("part-1", secret), ("part-2", 42)):
        (tmp_path / name).mkdir()
        (tmp_path / name / "manifest.json").write_text(json.dumps(manifest(seed)))
        folders.append(str(tmp_path / name))
    fine = {row: Verdict(True, "fine") for row in gate.ROWS}
    monkeypatch.setattr(gate, "judge", lambda *_: fine)
    monkeypatch.setattr(gate, "judge_together", lambda _: fine)
    with pytest.raises(SystemExit) as stopped:
        gate.main(["--runs", *folders, "--out", str(tmp_path / "out"), *["--together"] * together])
    shown = "".join(capsys.readouterr()) + str(stopped.value.code)
    shown += (tmp_path / "out" / "gate.md").read_text(encoding="utf-8")
    assert str(secret) not in shown
    if not together:
        assert "part-1" in shown and "seed 42" in shown


def test_an_earlier_verdict_is_not_overwritten(tmp_path: Path) -> None:
    # It stops before it opens the run, which is not there.
    with pytest.raises(FileExistsError):
        gate.main(["--runs", str(tmp_path / "nowhere"), "--out", str(tmp_path)])


def test_the_low_floor_is_used_for_a_run_that_had_it(monkeypatch: pytest.MonkeyPatch) -> None:
    asked = []
    monkeypatch.setattr(variety, "business", lambda *a, **settings: asked.append(settings))
    variety.profile_as_run(42, 0, {"traffic_floor": True})
    variety.profile_as_run(42, 0, {"traffic_floor": True, "low_traffic_floor": True})
    assert asked == [
        {"traffic_floor": True},
        {"traffic_floor": True, "floor_requests": (4, 6)},
    ]


def test_a_twentieth_of_the_stores_may_be_moved_and_two_limits_count_once() -> None:
    free = {"styles": False, "traffic_floor": False}
    both = {"styles": True, "traffic_floor": True}
    assert few_limited([both, *[free] * 19]) == Verdict(
        True, "1 of 20 stores (styles 1, traffic_floor 1)"
    )
    assert few_limited([both, *[free] * 18]).passed is False


def small_run(folder: Path, run_id: str = "one", days: int = 3) -> dict:
    """A run of one table, and its manifest."""
    (folder / "observed").mkdir(exist_ok=True)
    name = "observed/synthetic_observed_store_days.parquet"
    rows = [(run_id, "store-0", date(2026, 1, 5) + timedelta(days=n)) for n in range(days)]
    pl.DataFrame(rows, schema=["run_id", "store_id", "day"], orient="row").write_parquet(
        folder / name
    )
    store = {"store_id": "store-0", "first_day": "2026-01-05", "days": days}
    return {"run_id": run_id, "tables": {name: days}, "scenario": {"stores": [store]}}


def test_tables_of_another_run_are_refused(tmp_path: Path) -> None:
    right = small_run(tmp_path)
    same_run(tmp_path, right)
    store = right["scenario"]["stores"][0]
    name = next(iter(right["tables"]))
    for wrong, said in (
        (right | {"run_id": "other"}, "another run"),
        (right | {"tables": {name: 4}}, "3 rows"),
        (right | {"tables": {}}, "other tables"),
        (right | {"scenario": {"stores": [store | {"days": 730}]}}, "other days"),
        (right | {"scenario": {"stores": [store | {"first_day": "2020-01-06"}]}}, "other days"),
        (right | {"scenario": {"stores": [store, store | {"store_id": "b"}]}}, "other days"),
    ):
        with pytest.raises(ValueError, match=said):
            same_run(tmp_path, wrong)


def record_closing(folder: Path, made: dict, day: date) -> dict:
    """The run again, with a record that its store closed for good on that day."""
    (folder / "hidden").mkdir(exist_ok=True)
    name = "hidden/synthetic_hidden_closings.parquet"
    row = {"run_id": made["run_id"], "store_id": "store-0", "day": day}
    pl.DataFrame([row]).write_parquet(folder / name)
    return made | {"tables": made["tables"] | {name: 1}}


def test_a_store_that_closed_has_days_until_it_closed(tmp_path: Path) -> None:
    made = small_run(tmp_path)
    store = made["scenario"]["stores"][0]
    planned = made | {"scenario": {"stores": [store | {"days": 365}]}}
    with pytest.raises(ValueError, match="other days"):
        same_run(tmp_path, planned)
    same_run(tmp_path, record_closing(tmp_path, planned, date(2026, 1, 7)))
    # Rows that stop on another evening than the one the store closed on are not that store's.
    for day in (date(2026, 1, 6), date(2026, 1, 8)):
        with pytest.raises(ValueError, match="other days"):
            same_run(tmp_path, record_closing(tmp_path, planned, day))


def test_closed_stores_are_named_and_decide_nothing() -> None:
    fine = pl.DataFrame({"store_id": ["a", "b"], "missed": [0.1, 0.2], "short": [0.0, 0.1]})
    assert "closed" not in none_broken(fine, 2).found
    verdict = none_broken(fine, 2, closed=1)
    assert verdict.passed
    assert verdict.found.endswith("1 closed for good")


def test_rules_have_to_be_the_ones_drawn_for_the_store() -> None:
    def ruled(n: int, rules_of: int, returns: bool = True) -> dict:
        options = {f"store_{rule_set}": True for rule_set in gate.RULE_SETS}
        options |= dict.fromkeys(gate.EVENTS, True) | {"returns": returns}
        drawn = {
            name: asdict(draw(42, f"store-{rules_of}")) for name, draw in gate.RULE_SETS.items()
        }
        source = {"seed": 42, "options": options, "resolved": json.loads(json.dumps(drawn))}
        return {"store_id": f"store-{n}", "source": source}

    assert all(own_rules(ruled(n, n)) for n in range(20))
    assert not own_rules(ruled(0, 1))
    # Returns are switched off for the whole run, so no store may say that it has them.
    some = next(
        n for n in range(20) if ruled(n, n)["source"]["resolved"]["operation_rules"]["returns"]
    )
    assert not own_rules(ruled(some, some, returns=False))
    recorded_but_off = ruled(0, 0)
    recorded_but_off["source"]["options"]["store_operation_rules"] = False
    assert not own_rules(recorded_but_off)


def test_final_sale_is_drawn_as_the_world_draws_it_with_exchanges(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def with_swaps(seed: int, store_id: str, *, swaps: bool = False) -> OperationRules:
        return OperationRules(not swaps, True, True, True)

    def recorded(returns: bool, exchanges: bool) -> dict:
        options = dict.fromkeys(gate.EVENTS, True) | {
            "store_operation_rules": True,
            "exchanges": exchanges,
        }
        rules = asdict(OperationRules(returns, True, True, True))
        source = {"seed": 42, "options": options, "resolved": {"operation_rules": rules}}
        return {"store_id": "store-0", "source": source}

    monkeypatch.setitem(gate.RULE_SETS, "operation_rules", with_swaps)
    assert own_rules(recorded(returns=False, exchanges=True))
    assert not own_rules(recorded(returns=True, exchanges=True))
    assert own_rules(recorded(returns=True, exchanges=False))

    # Before the world has it, a run with exchanges draws as any other.
    def without(seed: int, store_id: str) -> OperationRules:
        return OperationRules(True, True, True, True)

    monkeypatch.setitem(gate.RULE_SETS, "operation_rules", without)
    assert own_rules(recorded(returns=True, exchanges=True))


def test_many_small_runs_need_fifty_different_seeds() -> None:
    runs = [manifest(seed) for seed in range(100, 150)]
    assert not_comparable(runs, together=True) == []
    assert not_comparable(runs)  # judged one by one, it is the four development seeds
    assert len(not_comparable(runs[1:], together=True)) == 1
    assert not_comparable([*runs, runs[0]], together=True) == ["a seed is in the set twice"]
    assert not_comparable([*runs[1:], manifest(100, code="other")], together=True)


def test_stores_of_two_runs_with_one_name_stay_apart(monkeypatch: pytest.MonkeyPatch) -> None:
    """Every run has a store-0. Nothing of one run may be counted for the other."""
    stores = {
        "a": [manifest_store(index) | {"days": 365} for index in range(400)],
        "b": [manifest_store(index) | {"days": 365} for index in range(400, 1000)],
    }
    for made in stores.values():
        for place, store in enumerate(made):
            store["store_id"] = f"store-{place}"

    def traits(run: Path) -> pl.DataFrame:
        first = 0 if run.name == "a" else 400
        rows = range(first, first + len(stores[run.name]))
        table = pl.DataFrame({"store_id": [f"store-{n - first}" for n in rows]})
        # Every store has its own places, so that no two are close on all traits.
        values = {
            trait: [(n * (2 * k + 3) * 7 + k) % 1009 for n in rows]
            for k, trait in enumerate(gate.TRAITS)
        }
        drawn = drawn_stores([manifest_store(n) for n in rows])
        table = table.with_columns(**{k: pl.Series(v) for k, v in values.items()})
        return table.with_columns(units=pl.Series([int(d.requests * 100) for d in drawn])).sort(
            "store_id"
        )

    def missed(run: Path) -> pl.DataFrame:
        worst = 0.9 if run.name == "b" else 0.1
        names = [store["store_id"] for store in stores[run.name]]
        return pl.DataFrame({"store_id": names, "missed": [worst] + [0.1] * (len(names) - 1)})

    monkeypatch.setattr(gate, "same_run", lambda *_: None)
    monkeypatch.setattr(gate, "store_traits", traits)
    monkeypatch.setattr(
        gate, "carried_styles", lambda _, made: [s["source"]["resolved"]["styles"] for s in made]
    )
    monkeypatch.setattr(gate, "same_catalogs", lambda *runs: len(runs) - 2)
    monkeypatch.setattr(gate, "troubles", lambda run: missed(run).with_columns(short=pl.lit(0.0)))
    runs = [(Path(name), {"scenario": {"stores": made}}) for name, made in stores.items()]
    judged = gate.judge_together(runs)
    assert judged["6"].passed is True  # one in a thousand is allowed, and it is still counted
    assert "1 of 1000 missing over half" in judged["6"].found
    assert "of 1000 stores" in judged["2"].found
    assert judged["3"].passed is not None  # the sales were joined to the right stores
    assert judged["5"].found.startswith("0 repeated catalogs")
    # One of the two alone is too small.
    with pytest.raises(ValueError, match="1,000 stores"):
        gate.judge_together(runs[:1])


def test_the_command_judges_runs_together(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    folders = []
    for seed in range(100, 150):
        folder = tmp_path / str(seed)
        folder.mkdir()
        (folder / "manifest.json").write_text(json.dumps(manifest(seed)))
        folders.append(str(folder))
    asked = []

    def judged(runs: list) -> dict[str, Verdict]:
        asked.append(len(runs))
        return dict.fromkeys(gate.ROWS, Verdict(True, "fine"))

    monkeypatch.setattr(gate, "judge_together", judged)
    gate.main(["--together", "--runs", *folders, "--out", str(tmp_path / "out")])
    assert asked == [50]
    assert "50 runs together" in (tmp_path / "out" / "gate.md").read_text()
