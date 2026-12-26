"""Exports of generated stores, whose owners order, count, discount and pay.

The main question: is an export of a moment the same however long the run went on afterwards?
If it is, nothing that happened after the moment can be in it.
"""

from collections.abc import Callable
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.assembly_back_office import first_campaign_day
from jambo_ml.simulate.export import EXPORTED, export_fingerprint, export_run, made_from_one_seed
from jambo_ml.simulate.storage.parquet import run_to_disk
from jambo_ml.simulate.weekly import daily_sales_table, weekly_sales_table

SEED = 42
MONDAY = date(2026, 1, 5)
A_MOMENT = timedelta(microseconds=1)
A_DAY = timedelta(days=1)
# Store 2 has late sales on February 7, which is the last day of the short run.
STORES = (0, 2)
SHORT, LONG = 34, 90
LAST_DAY = MONDAY + timedelta(days=SHORT - 1)


def make(root: Path, days: int, *, campaigns: bool = True, name: str = "") -> Path:
    options = WorldOptions(campaigns=campaigns)
    return run_to_disk(
        run_id=name or f"{days}-days",
        seed=SEED,
        scenarios=[world_store(SEED, index, MONDAY, days, options) for index in STORES],
        root=root,
        code_revision="test",
    )


@pytest.fixture(scope="module")
def runs(tmp_path_factory: pytest.TempPathFactory) -> dict[int, Path]:
    """The same two stores for a short time and for a long time."""
    root = tmp_path_factory.mktemp("runs")
    return {days: make(root, days) for days in (SHORT, LONG)}


def rows(folder: Path, table: str) -> pl.DataFrame:
    return pl.read_parquet(folder / "observed" / f"synthetic_observed_{table}.parquet")


def last_close(run_dir: Path) -> datetime:
    return rows(run_dir, "store_days")["closes_at"].max()


def a_late_morning(run_dir: Path) -> datetime:
    """A moment at which the store is open and yesterday's last sales are not keyed in yet."""
    late = rows(run_dir, "sales").filter(
        pl.col("available_at") > pl.col("at"),
        pl.col("available_at").dt.date() <= LAST_DAY,
    )
    return late["available_at"].min()


MOMENTS: dict[str, Callable[[Path], datetime]] = {
    "the first evening": lambda _: datetime(2026, 1, 6, 6, tzinfo=UTC),
    "in the middle of a day": lambda _: datetime(2026, 1, 21, 18, 30, tzinfo=UTC),
    "midnight in UTC": lambda _: datetime(2026, 2, 1, tzinfo=UTC),
    "just before late sales are keyed in": a_late_morning,
    "just after": lambda run_dir: a_late_morning(run_dir) + A_MOMENT,
    "the end of the short run": lambda run_dir: last_close(run_dir) + A_MOMENT,
}


@pytest.fixture(scope="module", params=MOMENTS)
def moment(request: pytest.FixtureRequest, runs: dict[int, Path]) -> datetime:
    return MOMENTS[request.param](runs[SHORT])


@pytest.fixture(scope="module")
def exports(
    runs: dict[int, Path], moment: datetime, tmp_path_factory: pytest.TempPathFactory
) -> dict[int, Path]:
    """What the two runs say about the same moment."""
    root = tmp_path_factory.mktemp("exports")
    return {
        days: export_run(run_dir, root / f"{days}", as_of=moment) for days, run_dir in runs.items()
    }


def test_an_export_does_not_depend_on_how_long_the_run_went_on(exports: dict[int, Path]) -> None:
    for table in EXPORTED:
        assert rows(exports[SHORT], table).equals(rows(exports[LONG], table)), table
    assert export_fingerprint(exports[SHORT]) == export_fingerprint(exports[LONG])


def test_the_two_runs_go_on_after_these_moments_and_fill_every_table(
    runs: dict[int, Path], tmp_path: Path
) -> None:
    # Without this, the test above could pass on empty tables.
    end = last_close(runs[SHORT]) + A_MOMENT
    exported = export_run(runs[SHORT], tmp_path / "export", as_of=end)
    for table in EXPORTED:
        assert rows(exported, table).height > 0, table
        if table not in ("stores", "catalog", "opening_stock"):
            assert rows(runs[LONG], table).height > rows(exported, table).height, table
    # The short run ends on a late day. Those sales are in the run and in no export of a moment.
    waiting = rows(runs[SHORT], "sales").filter(pl.col("available_at") > end)
    assert waiting.height > 0
    assert set(waiting["day"]) == {LAST_DAY}


def test_the_sales_tables_of_an_export_are_those_of_the_run_at_that_moment(
    runs: dict[int, Path], exports: dict[int, Path], moment: datetime
) -> None:
    for level in ("variant", "style_color"):
        exported = daily_sales_table(exports[LONG], level=level)
        assert exported.height > 0
        assert exported.equals(daily_sales_table(runs[LONG], level=level, cutoff=moment))
    assert weekly_sales_table(exports[LONG]).equals(weekly_sales_table(runs[LONG], cutoff=moment))


# The columns that may hold a day or a time still to come: the store's own plans, what others
# promised it, and when it closes today.
PLANS = {
    ("catalog", "launch_day"),
    ("purchase_orders", "promised_day"),
    ("postings", "due_day"),
    ("store_days", "closes_at"),
}


def test_only_plans_and_promises_are_about_later_than_the_moment(
    exports: dict[int, Path], moment: datetime
) -> None:
    for table in EXPORTED:
        for name, column in rows(exports[LONG], table).to_dict().items():
            if (table, name) in PLANS or column.is_empty():
                continue
            if column.dtype == pl.Date:
                assert column.max() <= moment.date(), (table, name)
            elif column.dtype == pl.Datetime:
                assert column.max() < moment, (table, name)


def test_every_row_an_exported_row_points_at_is_in_the_export_too(
    exports: dict[int, Path],
) -> None:
    exported = exports[LONG]
    sold = rows(exported, "sales").select("store_id", "event_id")
    pointers = {
        "returns": rows(exported, "returns").select("store_id", event_id="sale_id"),
        "postings": rows(exported, "postings")
        .filter(pl.col("kind").is_in(["sale", "refund"]))
        .select("store_id", event_id="reference"),
    }
    for table, pointing in pointers.items():
        assert pointing.join(sold, on=["store_id", "event_id"], how="anti").is_empty(), table
    ordered = rows(exported, "purchase_orders").select("order_id")
    assert rows(exported, "receipts").join(ordered, on="order_id", how="anti").is_empty()


def numbers_by_store(exported: Path) -> dict[str, list[int]]:
    """The numbers of each store's records. The two tables about the store have their own."""
    records = pl.concat(
        rows(exported, table).select("store_id", "sequence", "event_id")
        for table in EXPORTED
        if table not in ("stores", "store_days")
    ).unique()
    for number, name in records.select("sequence", "event_id").iter_rows():
        assert name == f"obs-{number:06d}"
    return {
        store_id: sorted(store["sequence"]) for (store_id,), store in records.group_by("store_id")
    }


def without_a_gap(numbers: list[int]) -> bool:
    return numbers == list(range(1, len(numbers) + 1))


def test_the_stores_row_numbers_have_no_gaps_at_night(
    runs: dict[int, Path], tmp_path: Path
) -> None:
    # A gap would show that something happened which the store did not write down.
    midnight = datetime(2026, 2, 1, tzinfo=UTC)
    numbers = numbers_by_store(export_run(runs[LONG], tmp_path / "export", as_of=midnight))
    assert set(numbers) == {f"store-{index}" for index in STORES}
    assert all(map(without_a_gap, numbers.values()))


def test_the_stores_row_numbers_have_no_gaps_just_after_an_opening(
    runs: dict[int, Path], tmp_path: Path
) -> None:
    # Late sales are keyed in up to two hours after an opening. If they had a number before
    # that, a gap would show how many are still waiting.
    openings = rows(runs[LONG], "store_days").filter(store_id="store-2")["opens_at"].to_list()
    assert len(openings) == LONG
    with_a_gap = []
    for opening in openings:
        moment = opening + timedelta(seconds=1)
        exported = export_run(runs[LONG], tmp_path / f"{opening:%Y%m%d}", as_of=moment)
        if not without_a_gap(numbers_by_store(exported)["store-2"]):
            with_a_gap.append(opening)
    assert with_a_gap == []


def test_the_run_of_the_test_above_has_sales_waiting_just_after_an_opening(
    runs: dict[int, Path],
) -> None:
    openings = rows(runs[LONG], "store_days").filter(store_id="store-2")["opens_at"].to_list()
    late = rows(runs[LONG], "sales").filter(pl.col("available_at") > pl.col("at"))
    entered = late.filter(store_id="store-2")["available_at"].unique().to_list()
    waiting = [
        o for o in openings if any(o < e - timedelta(seconds=1) < o + A_DAY for e in entered)
    ]
    assert len(waiting) >= 3


# --- Two runs made from one seed ---


def test_two_runs_from_one_seed_are_recognised_from_their_exports(
    runs: dict[int, Path], tmp_path: Path
) -> None:
    def exported(name: str, seed: int, first_day: date, options: WorldOptions) -> Path:
        store = world_store(seed, 0, first_day, 3, options)
        made = run_to_disk(
            run_id=f"run-{name}", seed=seed, scenarios=[store], root=tmp_path, code_revision="test"
        )
        return export_run(made, tmp_path / name)

    one = export_run(runs[SHORT], tmp_path / "one")
    # Other days, other settings and fewer products do not hide it.
    same = exported("same", SEED, date(2027, 6, 7), WorldOptions(styles=5, returns=False))
    other = exported("other", SEED + 1, MONDAY, WorldOptions())
    assert made_from_one_seed(one, same)
    assert made_from_one_seed(same, one)
    assert not made_from_one_seed(one, other)
    assert not made_from_one_seed(same, other)


def test_an_offer_that_is_still_to_come_changes_nothing(
    runs: dict[int, Path], tmp_path: Path
) -> None:
    # The same stores, one time without campaigns. Until the first store thinks about its first
    # offer nobody can tell the two apart.
    without = make(tmp_path, SHORT, campaigns=False, name="no-campaigns")
    first = min(first_campaign_day(SEED, f"store-{index}") for index in STORES)
    openings = rows(without, "store_days").filter(day=MONDAY + timedelta(days=first))
    moment = openings["opens_at"].min()
    prints = [
        export_fingerprint(export_run(run_dir, tmp_path / f"export-{number}", as_of=moment))
        for number, run_dir in enumerate((runs[SHORT], without))
    ]
    assert prints[0] == prints[1]
    whole = [
        export_fingerprint(export_run(run_dir, tmp_path / f"whole-{number}"))
        for number, run_dir in enumerate((runs[SHORT], without))
    ]
    assert whole[0] != whole[1]
