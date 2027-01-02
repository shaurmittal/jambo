"""The command that makes a dataset, run the way a person would run it, into a temporary folder."""

import io
import json
import shutil
from collections.abc import Sequence
from contextlib import redirect_stdout
from dataclasses import dataclass, fields, replace
from datetime import date
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.paths import DATA_DIR
from jambo_ml.simulate import generate
from jambo_ml.simulate.assembly import WorldOptions
from jambo_ml.simulate.generate import (
    Settings,
    default_run_id,
    main,
    make_dataset,
    parse,
    peak_memory_bytes,
    tables_that_differ,
)
from jambo_ml.simulate.measure import measure_run
from jambo_ml.simulate.storage.parquet import RunWriter, read_manifest, run_fingerprint

MONDAY = date(2026, 1, 5)
WEEK = ["--seed", "42", "--stores", "2", "--days", "7", "--first-day", "2026-01-05"]
SMALL = Settings(seed=42, stores=1, days=2, first_day=MONDAY, options=WorldOptions(styles=4))
SMALL_ARGUMENTS = [
    *["--seed", "42", "--stores", "1", "--days", "2"],
    *["--first-day", "2026-01-05", "--styles", "4"],
]
SWITCHES = [field.name for field in fields(WorldOptions) if isinstance(field.default, bool)]


@dataclass(frozen=True)
class Finished:
    exit_code: int
    printed: str
    run_dir: Path
    report: dict[str, object]


def run_command(arguments: Sequence[str], root: Path) -> tuple[int, str]:
    printed = io.StringIO()
    with redirect_stdout(printed):
        exit_code = main([*arguments, "--out", str(root)])
    return exit_code, printed.getvalue()


@pytest.fixture(scope="module")
def finished(tmp_path_factory: pytest.TempPathFactory) -> Finished:
    """The guide's first step, two stores for seven days, made twice to compare."""
    root = tmp_path_factory.mktemp("runs")
    exit_code, printed = run_command([*WEEK, "--check-repeat"], root)
    (run_dir,) = root.iterdir()
    report = json.loads((run_dir / "run_report.json").read_text(encoding="utf-8"))
    return Finished(exit_code, printed, run_dir, report)


# --- One run ---


def test_the_command_makes_a_finished_run_with_a_readable_name(finished: Finished) -> None:
    assert finished.exit_code == 0
    assert finished.run_dir.name == "synthetic-v1-seed42-2stores-7days-20260105"
    manifest = read_manifest(finished.run_dir)
    assert [store["store_id"] for store in manifest["scenario"]["stores"]] == ["store-0", "store-1"]
    assert manifest["seed"] == 42


def test_the_report_holds_what_the_guide_asks_for(finished: Finished) -> None:
    report, run_dir = finished.report, finished.run_dir
    assert report["settings"]["seed"] == 42
    assert report["settings"]["first_day"] == "2026-01-05"
    assert report["settings"]["options"]["styles"] == WorldOptions().styles
    assert report["seconds"] > 0
    # Python with polars loaded takes more than 20 MB, and this run needs nowhere near 20 GB.
    assert 20e6 < report["peak_memory_bytes_while_generating"] < 20e9
    assert report["peak_memory_bytes"] >= report["peak_memory_bytes_while_generating"]
    assert report["rows"] == read_manifest(run_dir)["tables"]
    assert report["fingerprint"] == run_fingerprint(run_dir)
    assert report["measures"] == json.loads(measure_run(run_dir).to_json())


def test_the_disk_space_is_that_of_the_data_and_is_scaled_to_a_store_year(
    finished: Finished,
) -> None:
    files = [*finished.run_dir.glob("*/*.parquet"), finished.run_dir / "manifest.json"]
    size = sum(file.stat().st_size for file in files)
    assert finished.report["disk_bytes"] == size
    # Two stores for seven days are 14 store-days.
    assert finished.report["disk_bytes_per_store_year"] == pytest.approx(size * 365 / 14)


def test_the_written_report_has_the_settings_the_cost_and_the_measures(finished: Finished) -> None:
    text = (finished.run_dir / "run_report.md").read_text(encoding="utf-8")
    for part in ("42", "2026-01-05", "seconds", "MB", finished.report["fingerprint"]):
        assert part in text
    assert "observed/synthetic_observed_sales.parquet" in text
    assert measure_run(finished.run_dir).to_markdown() in text


def test_the_summary_says_where_the_run_is_and_what_is_in_it(finished: Finished) -> None:
    assert str(finished.run_dir) in finished.printed
    units = finished.report["measures"]["observed"]["units_sold"]
    assert f"{units:,} units sold" in finished.printed


# --- The same settings again ---


def test_a_repeated_run_is_the_same(finished: Finished) -> None:
    assert finished.report["repeat"] == {"same": True, "tables_that_differ": []}
    assert "same fingerprint" in finished.printed


def test_the_same_settings_give_the_same_fingerprint_and_another_seed_does_not(
    tmp_path: Path,
) -> None:
    first = make_dataset(SMALL, "run", tmp_path / "first")
    again = make_dataset(SMALL, "run", tmp_path / "again")
    other = make_dataset(replace(SMALL, seed=43), "run", tmp_path / "other")
    assert run_fingerprint(first) == run_fingerprint(again) != run_fingerprint(other)
    assert tables_that_differ(first, again) == []


def test_a_repeat_that_differs_fails_and_names_the_tables(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    def another_seed(settings: Settings, run_id: str, root: Path, jobs: int) -> Path:
        return make_dataset(replace(settings, seed=43), run_id, root, jobs)

    monkeypatch.setattr(generate, "make_in_a_fresh_process", another_seed)
    exit_code, printed = run_command([*SMALL_ARGUMENTS, "--check-repeat"], tmp_path)
    assert exit_code != 0
    assert "NOT the same" in printed
    assert "observed/synthetic_observed_catalog.parquet" in printed
    # The run is kept, and its report says that it cannot be trusted.
    (run_dir,) = tmp_path.iterdir()
    report = json.loads((run_dir / "run_report.json").read_text(encoding="utf-8"))
    assert report["repeat"]["same"] is False
    assert "NOT the same" in (run_dir / "run_report.md").read_text(encoding="utf-8")


# --- Many stores ---


def test_each_store_is_written_before_the_next_one_is_made(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # A thousand stores never fit in memory together, so none may wait for the others.
    happened = []
    make_store, write = generate.world_store, RunWriter.write_tables

    def made(*arguments: object) -> object:
        happened.append("made")
        return make_store(*arguments)

    def written(writer: RunWriter, tables: object) -> None:
        happened.append("written")
        write(writer, tables)

    monkeypatch.setattr(generate, "world_store", made)
    monkeypatch.setattr(RunWriter, "write_tables", written)
    make_dataset(replace(SMALL, stores=3), "run", tmp_path)
    assert happened == ["made", "written"] * 3


def test_several_workers_write_the_same_files_as_one(tmp_path: Path) -> None:
    # Eleven stores, because store-10 is written between store-1 and store-2.
    eleven = replace(SMALL, stores=11, days=1)
    alone = make_dataset(eleven, "run", tmp_path / "alone")
    together = make_dataset(eleven, "run", tmp_path / "together", jobs=3)
    assert tables_that_differ(alone, together) == []
    assert run_fingerprint(alone) == run_fingerprint(together)
    assert read_manifest(alone)["scenario"] == read_manifest(together)["scenario"]
    assert read_manifest(alone)["tables"] == read_manifest(together)["tables"]


@pytest.mark.parametrize("stores", [9, 11])
@pytest.mark.parametrize("jobs", [2, 3])
def test_the_fingerprint_does_not_depend_on_how_the_stores_divide_among_workers(
    tmp_path: Path, stores: int, jobs: int
) -> None:
    # Each worker reads a few stores at a time. The last piece is short when the number of
    # stores is not a multiple of the piece: a thousand stores and eight workers are like that.
    run_dir = make_dataset(replace(SMALL, stores=stores, days=1), "run", tmp_path)
    assert run_fingerprint(run_dir, jobs) == run_fingerprint(run_dir)


def test_stores_are_written_in_the_order_of_their_ids(tmp_path: Path) -> None:
    run_dir = make_dataset(replace(SMALL, stores=11, days=1), "run", tmp_path)
    ids = sorted(f"store-{index}" for index in range(11))
    assert ids[2] == "store-10"
    assert [store["store_id"] for store in read_manifest(run_dir)["scenario"]["stores"]] == ids
    catalog = pl.read_parquet(run_dir / "observed/synthetic_observed_catalog.parquet")
    assert catalog["store_id"].unique(maintain_order=True).to_list() == ids


def test_the_command_takes_a_number_of_workers_and_reports_it(tmp_path: Path) -> None:
    assert parse(SMALL_ARGUMENTS).jobs == 1
    assert run_command([*SMALL_ARGUMENTS, "--stores", "2", "--jobs", "2"], tmp_path)[0] == 0
    (run_dir,) = tmp_path.iterdir()
    report = json.loads((run_dir / "run_report.json").read_text(encoding="utf-8"))
    assert report["jobs"] == 2
    # A worker is a whole Python of its own, so it holds more than 20 MB.
    assert report["peak_memory_bytes_of_the_largest_worker"] > 20e6
    assert "2 at a time" in (run_dir / "run_report.md").read_text(encoding="utf-8")
    # The number of workers is not a setting: it changes how fast the rows come, not the rows.
    assert "jobs" not in report["settings"]
    assert "jobs" not in run_dir.name


def test_the_files_are_checked_with_as_many_workers_as_made_them(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # Reading a thousand stores back with one process takes longer than making them with eight.
    asked = []

    def fingerprint(run_dir: Path, jobs: int = 1) -> str:
        asked.append(jobs)
        return run_fingerprint(run_dir, jobs)

    monkeypatch.setattr(generate, "run_fingerprint", fingerprint)
    arguments = [*SMALL_ARGUMENTS, "--stores", "2", "--jobs", "2", "--check-repeat"]
    assert run_command(arguments, tmp_path)[0] == 0
    assert asked == [2, 2]  # the run, and the one made to compare it with


def test_one_worker_reports_no_other_process(tmp_path: Path) -> None:
    assert run_command(SMALL_ARGUMENTS, tmp_path)[0] == 0
    (run_dir,) = tmp_path.iterdir()
    report = json.loads((run_dir / "run_report.json").read_text(encoding="utf-8"))
    assert report["jobs"] == 1
    assert report["peak_memory_bytes_of_the_largest_worker"] is None


def test_no_workers_is_refused(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit):
        parse([*SMALL_ARGUMENTS, "--jobs", "0"])
    assert "not a whole number above zero" in capsys.readouterr().err


def test_only_the_tables_that_differ_are_named(tmp_path: Path) -> None:
    first = make_dataset(SMALL, "run", tmp_path / "first")
    changed = tmp_path / "changed"
    shutil.copytree(first, changed)
    name = "hidden/synthetic_hidden_balances.parquet"
    pl.read_parquet(changed / name).with_columns(pl.col("physical_units") + 1).write_parquet(
        changed / name
    )
    assert tables_that_differ(first, changed) == [name]


def test_without_the_check_the_report_says_no_repeat_was_made(tmp_path: Path) -> None:
    assert run_command(SMALL_ARGUMENTS, tmp_path)[0] == 0
    (run_dir,) = tmp_path.iterdir()
    report = json.loads((run_dir / "run_report.json").read_text(encoding="utf-8"))
    assert report["repeat"] is None


# --- Never writing over a run ---


def test_a_run_that_is_already_there_is_refused_with_the_way_out(
    tmp_path: Path, capsys: pytest.CaptureFixture[str]
) -> None:
    taken = tmp_path / "mine"
    taken.mkdir()
    exit_code = main([*SMALL_ARGUMENTS, "--out", str(tmp_path), "--run-id", "mine"])
    assert exit_code != 0
    assert "--run-id" in capsys.readouterr().err
    assert list(taken.iterdir()) == []


def test_another_run_id_makes_a_second_run_next_to_the_first(tmp_path: Path) -> None:
    for name in ("one", "two"):
        assert run_command([*SMALL_ARGUMENTS, "--run-id", name], tmp_path)[0] == 0
    assert sorted(folder.name for folder in tmp_path.iterdir()) == ["one", "two"]


# --- The settings ---


# A setting that is refused without others is tried together with them.
NEEDS = {
    "steady_start": ("collections",),
    "level_shelves": ("range_drops", "catalog_habits"),
    "supplier_stock": ("on_the_wall",),
    "cuts_hours": ("fixed_costs",),
    "rescues": ("fixed_costs",),
    "owner_pay": ("fixed_costs",),
    "credit_line": ("fixed_costs", "owner_pay"),
    "costs_of_sales": ("fixed_costs",),
    "new_openings": ("fixed_costs", "costs_of_sales"),
    "wrong_boxes": ("stock_counts", "fixed_costs", "costs_of_sales"),
    "counts_are_work": ("stock_counts", "fixed_costs", "staff_roster"),
    "fair_beliefs": ("catalog_habits",),
    "goods": ("core_styles",),
    "trades_calendar": ("core_styles", "goods", "collections"),
    "departments": ("core_styles", "goods"),
    "stock_costs": ("fixed_costs",),
    "mishaps": ("fixed_costs",),
    "closeouts": ("core_styles",),
    "booking_discount": ("core_styles", "season_orders"),
    "overheads": ("fixed_costs", "costs_of_sales"),
    "price_elsewhere": ("tag_price",),
    "worn_range": ("goods", "core_styles", "demand_habits"),
    "pays_first": ("supplier_credit",),
    "shared_shoppers": ("core_styles",),
    "keeps_up": ("collections", "core_styles", "carry_over"),
    "bad_spells": ("supplier_habits",),
    "two_sellers": ("supplier_stock", "on_the_wall"),
    "supplier_ends_it": ("supplier_credit", "fixed_costs"),
    "owner_leaves": ("rescues", "costs_of_sales", "fixed_costs"),
    "sale_draws": ("tag_price",),
    "settled_stock": ("catalog_habits",),
    "fits_its_sales": (
        "catalog_habits",
        "settled_stock",
        "store_range",
        "shop_sizes",
        "collections",
        "steady_start",
    ),
    "pay_by_books": ("fixed_costs", "owner_pay"),
    "plans_by_sales": (
        "fits_its_sales",
        "catalog_habits",
        "settled_stock",
        "store_range",
        "shop_sizes",
        "collections",
        "steady_start",
    ),
    "hopes_in_sales": (
        "new_openings",
        "costs_of_sales",
        "fixed_costs",
        "plans_by_sales",
        "fits_its_sales",
        "catalog_habits",
        "settled_stock",
        "store_range",
        "shop_sizes",
        "collections",
        "steady_start",
    ),
    "stocks_as_meant": (
        "owner_habits",
        "fits_its_sales",
        "catalog_habits",
        "settled_stock",
        "store_range",
        "shop_sizes",
        "collections",
        "steady_start",
    ),
    "settled_mix": (
        "core_styles",
        "fits_its_sales",
        "catalog_habits",
        "settled_stock",
        "store_range",
        "shop_sizes",
        "collections",
        "steady_start",
    ),
    "slow_shoes": ("core_styles", "range_drops"),
    "year_memory": ("core_styles",),
    "place_year": ("store_calendar", "departments", "core_styles", "goods"),
    "season_ends": ("core_styles", "level_shelves", "range_drops", "catalog_habits"),
    "older_range": (
        "carry_over",
        "keeps_up",
        "worn_range",
        "collections",
        "core_styles",
        "demand_habits",
        "goods",
    ),
    "fills_gaps": ("brand_swaps", "range_drops", "collections"),
    "old_street": ("lasting_loss",),
    "moves_on": ("on_the_wall",),
    "price_levels": ("catalog_habits", "fixed_costs"),
    "winters": ("departments", "core_styles", "goods"),
    "sale_ladder": ("core_styles", "reasoned_sales"),
    "steady_hours": ("fixed_costs", "staff_roster", "paid_cover"),
    "quiet_hours": ("fixed_costs", "staff_roster", "busy_floor", "owner_evenings"),
    "wall_room": ("on_the_wall",),
    "tired_owner": ("fixed_costs", "staff_roster", "busy_floor", "able_staff", "paid_cover"),
    "sound_shops": ("fixed_costs", "costs_of_sales"),
    "reasoned_sales": ("core_styles",),
    "one_shipment": ("supplier_habits",),
    "supplier_kinds": ("supplier_habits", "one_shipment"),
    "brand_turns": ("supplier_habits", "one_shipment", "supplier_kinds"),
    "brand_taste": ("catalog_habits",),
    "broken_runs": ("on_the_wall",),
    "line_sheets": ("catalog_habits", "demand_habits"),
    "season_orders": ("core_styles",),
    "hits_again": ("core_styles",),
    "staff_roster": ("fixed_costs",),
    "busy_floor": ("fixed_costs", "staff_roster"),
    "able_staff": ("fixed_costs", "staff_roster", "busy_floor"),
    "thin_floor": ("fixed_costs", "staff_roster", "busy_floor", "able_staff"),
    "paid_cover": ("fixed_costs", "staff_roster"),
    "stretched_mistakes": ("fixed_costs", "staff_roster", "busy_floor"),
    "boxes_wait": ("fixed_costs", "staff_roster", "busy_floor"),
    "owner_evenings": ("fixed_costs", "staff_roster"),
    "seasonal_sells_out": ("core_styles", "on_the_wall", "supplier_stock"),
    "carry_over": ("core_styles",),
    "next_versions": ("core_styles", "collections"),
}


def test_every_effect_of_the_world_can_be_switched_on_and_off() -> None:
    assert {"conditions", "seasonal", "hourly"} <= set(SWITCHES)
    assert parse(WEEK).settings.options == WorldOptions()
    for name in SWITCHES:
        flag = name.replace("_", "-")
        for argument, value in ((f"--{flag}", True), (f"--no-{flag}", False)):
            needed = NEEDS.get(name, ())
            also = [f"--{other.replace('_', '-')}" for other in needed]
            arguments = parse([*WEEK, *also, argument])
            expected = replace(WorldOptions(), **dict.fromkeys(needed, True), **{name: value})
            assert arguments.settings.options == expected


@pytest.mark.parametrize(("name", "needed"), NEEDS.items())
def test_a_setting_that_needs_others_is_refused_without_them(
    name: str, needed: tuple[str, ...], capsys: pytest.CaptureFixture[str]
) -> None:
    for missing in needed:
        also = [f"--{other.replace('_', '-')}" for other in needed if other != missing]
        with pytest.raises(SystemExit):
            parse([*WEEK, *also, f"--{name.replace('_', '-')}"])
        assert f"{name} is about" in capsys.readouterr().err


def test_a_switched_off_effect_reaches_the_run(tmp_path: Path) -> None:
    assert run_command([*SMALL_ARGUMENTS, "--no-hourly"], tmp_path)[0] == 0
    (run_dir,) = tmp_path.iterdir()
    (store,) = read_manifest(run_dir)["scenario"]["stores"]
    assert store["source"]["options"]["hourly"] is False
    assert store["source"]["options"]["styles"] == 4


def test_runs_with_other_settings_get_other_names() -> None:
    normal = parse(WEEK).settings
    # The other way round from what is usual: most effects are on, and one is off.
    changes = [
        replace(
            normal.options,
            **dict.fromkeys(NEEDS.get(name, ()), True),
            **{name: not getattr(normal.options, name)},
        )
        for name in SWITCHES
    ]
    others = [
        *(replace(normal, options=options) for options in changes),
        replace(normal, options=replace(normal.options, styles=5)),
        replace(normal, seed=43),
        replace(normal, days=8),
    ]
    names = [default_run_id(settings) for settings in (normal, *others)]
    assert len(set(names)) == len(names)
    assert default_run_id(others[0]).startswith(default_run_id(normal))


# The twelve settings proposed for training data on Dec 28, 2026 (docs/DECISIONS.md).
TRAINING = [
    *["--price-replay", "--store-product-rules", "--store-operation-rules"],
    *["--store-traffic-rules", "--cartons", "--supplier-bills", "--store-range"],
    *["--low-traffic-floor", "--cash-for-range", "--flexible-launch", "--partial-refills"],
    "--sold-is-established",
]


def test_a_run_with_many_settings_gets_a_name_a_folder_can_have() -> None:
    # Spelled out, the twelve make a name of 313 characters, and a folder name may have 255.
    name = parse([*WEEK, *TRAINING]).run_id
    assert name.startswith("synthetic-v1-seed42-2stores-7days-20260105-12-settings-")
    assert len(name.encode()) <= 200


def test_two_long_lists_of_settings_get_different_names() -> None:
    one, other = parse([*WEEK, *TRAINING]).run_id, parse([*WEEK, *TRAINING, "--no-returns"]).run_id
    assert one != other
    assert "-13-settings-" in other


def test_a_long_list_of_settings_with_a_buying_rule_keeps_the_rule_in_the_name() -> None:
    name = parse([*WEEK, *TRAINING, "--buying-rule", "last_month"]).run_id
    assert "-buying-last-month-12-settings-" in name


def test_a_run_with_the_training_settings_is_made_without_a_name_given(tmp_path: Path) -> None:
    small = ["--seed", "42", "--stores", "1", "--days", "2", "--first-day", "2026-01-05"]
    assert run_command([*small, *TRAINING], tmp_path)[0] == 0
    (run_dir,) = tmp_path.iterdir()
    (store,) = read_manifest(run_dir)["scenario"]["stores"]
    assert all(store["source"]["options"][name[2:].replace("-", "_")] is True for name in TRAINING)


def test_the_range_follows_the_traffic_unless_a_number_of_styles_is_given() -> None:
    usual, fixed = parse(WEEK).settings, parse([*WEEK, "--styles", "24"]).settings
    assert (usual.options.styles, fixed.options.styles) == (None, 24)
    assert default_run_id(usual) == "synthetic-v1-seed42-2stores-7days-20260105"
    assert default_run_id(fixed) == f"{default_run_id(usual)}-24styles"


def test_runs_go_to_the_data_folder_that_git_ignores_unless_told_otherwise() -> None:
    assert parse(WEEK).root == DATA_DIR / "synthetic_v1"


@pytest.mark.parametrize(
    "wrong",
    [["--stores", "0"], ["--days", "-1"], ["--first-day", "tomorrow"], ["--styles", "0"]],
    ids=lambda wrong: " ".join(wrong),
)
def test_settings_that_cannot_be_are_refused(wrong: list[str]) -> None:
    with pytest.raises(SystemExit):
        parse([*WEEK, *wrong])


def test_memory_is_reported_in_bytes_on_a_mac_and_on_linux(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # A Mac counts this number in bytes and Linux in kilobytes.
    monkeypatch.setattr(generate, "_peak_memory_as_reported", lambda: 5000)
    monkeypatch.setattr(generate.sys, "platform", "darwin")
    assert peak_memory_bytes() == 5000
    monkeypatch.setattr(generate.sys, "platform", "linux")
    assert peak_memory_bytes() == 5000 * 1024
