"""The messy export of generated shops, which sell, count, order and take back for three months."""

from collections.abc import Mapping
from dataclasses import replace
from datetime import UTC, date, datetime
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.simulate.assembly import WorldOptions, world_store
from jambo_ml.simulate.export import export_fingerprint, export_run
from jambo_ml.simulate.messy_export import KINDS, NO_MESS, Mess, draw_mess, messy_export
from jambo_ml.simulate.storage.parquet import run_to_disk

MONDAY = date(2026, 1, 5)
STORES = (0, 2)
NAMES = tuple(f"store-{index}" for index in STORES)
MOMENT = datetime(2026, 3, 20, 18, 30, tzinfo=UTC)
MUCH = replace(
    NO_MESS,
    misc=0.1,
    wrong_scan=0.1,
    shared_code=0.1,
    reused_code=0.5,
    unlinked=0.3,
    split_refund=0.3,
    blank=0.2,
)


@pytest.fixture(scope="module")
def root(tmp_path_factory: pytest.TempPathFactory) -> Path:
    """One run with a clean export of its middle and one of its end."""
    root = tmp_path_factory.mktemp("messy")
    options = WorldOptions(price_rises=True, collections=True)
    run_dir = run_to_disk(
        run_id="messy",
        seed=11,
        scenarios=[world_store(11, index, MONDAY, 120, options) for index in STORES],
        root=root / "runs",
        code_revision="test",
    )
    export_run(run_dir, root / "early", as_of=MOMENT)
    export_run(run_dir, root / "whole")
    return root


def make(root: Path, clean: str, name: str, mess: Mess | None, seed: int = 9) -> Path:
    given: Mapping[str, Mess] | None = None if mess is None else dict.fromkeys(NAMES, mess)
    messy_export(root / clean, root / name, root / f"{name}-true", seed=seed, mess=given)
    return root / name


def till(folder: Path, table: str) -> pl.DataFrame:
    return pl.read_parquet(folder / "till" / f"synthetic_till_{table}.parquet")


def true(folder: Path, table: str) -> pl.DataFrame:
    name = f"synthetic_hidden_messy_{table}.parquet"
    return pl.read_parquet(folder.with_name(f"{folder.name}-true") / name)


def clean(root: Path, name: str, table: str) -> pl.DataFrame:
    return pl.read_parquet(root / name / "observed" / f"synthetic_observed_{table}.parquet")


def test_without_mess_every_number_is_the_clean_one(root: Path) -> None:
    before = export_fingerprint(root / "whole")
    folder = make(root, "whole", "tidy", NO_MESS)
    assert export_fingerprint(root / "whole") == before, "the clean export is only read"
    items = true(folder, "true_items").select("store_id", "item_code", "variant_id")
    history = till(folder, "stock_history").join(items, on=["store_id", "item_code"])
    last = clean(root, "whole", "store_days")["day"].max()
    snapshots = clean(root, "whole", "snapshots").filter(pl.col("day") < last)
    both = snapshots.join(history, on=["store_id", "day", "variant_id"], how="left")
    assert both.height > 30_000
    assert (both["recorded_units"] == both["units"]).all() and both["units"].null_count() == 0
    sales, lines = clean(root, "whole", "sales"), till(folder, "sale_lines")
    assert lines.height == sales.height and lines["paid_cents"].sum() == sales["paid_cents"].sum()
    back, refunds = clean(root, "whole", "returns"), till(folder, "refund_lines")
    assert refunds["refund_cents"].sum() == back["refund_cents"].sum() > 0
    assert refunds["receipt_no"].null_count() == 0


def test_the_mess_changes_no_money_but_where_a_line_is_edited(root: Path) -> None:
    folder = make(root, "whole", "much", MUCH)
    assert till(folder, "sale_lines")["paid_cents"].sum() == (
        clean(root, "whole", "sales")["paid_cents"].sum()
    )
    assert till(folder, "refund_lines")["refund_cents"].sum() == (
        clean(root, "whole", "returns")["refund_cents"].sum()
    )


def test_so_many_lines_are_wrong_as_the_rates_say(root: Path) -> None:
    folder = make(root, "whole", "again", MUCH)
    items = true(folder, "true_items")
    assert (items["variant_id"] != items["scans_as"]).any()
    lines = true(folder, "true_sale_lines")
    wrong = lines.filter(pl.col("rung_as").ne_missing(pl.col("variant_id")))
    share = wrong.height / lines.height
    assert 0.2 < share < 0.35, "a tenth each on the misc key, scanned wrong, and with a shared code"
    kinds = true(folder, "damage")["kind"].value_counts()
    found = dict(kinds.iter_rows())
    assert 0.08 < found["misc line"] / lines.height < 0.12
    assert 0.07 < found["wrong scan"] / lines.height < 0.12


def test_an_earlier_moment_has_the_same_damage_as_far_as_it_had_happened(root: Path) -> None:
    early, whole = make(root, "early", "till-e", MUCH), make(root, "whole", "till-w", MUCH)
    # The text is the one of today: an old line gets the name of whoever has its code now.
    columns = ["store_id", "receipt_no", "line", "sold_at", "item_code", "units", "paid_cents"]
    then = till(whole, "sale_lines").filter(pl.col("sold_at") < MOMENT)
    assert till(early, "sale_lines").select(columns).equals(then.select(columns))
    money = ["store_id", "refund_no", "receipt_no", "item_code", "refund_cents", "tender"]
    refunded = till(whole, "refund_lines").filter(pl.col("refunded_at") < MOMENT)
    assert till(early, "refund_lines").select(money).equals(refunded.select(money))
    damage = true(whole, "damage").filter(pl.col("at") < MOMENT)
    assert set(true(early, "damage")["event_id"]) == set(damage["event_id"])


def test_two_shops_share_no_dice(root: Path) -> None:
    folder = make(root, "whole", "dice", None)
    shops = true(folder, "shops")
    assert shops["misc"].n_unique() == shops.height == len(STORES)
    assert shops["misc"].to_list() == [draw_mess(9, name).misc for name in sorted(NAMES)]
    codes = true(folder, "true_items").select("store_id", "item_code").unique()
    assert not codes["item_code"].is_duplicated().any()
    assert set(true(folder, "damage")["kind"]) <= set(KINDS)
