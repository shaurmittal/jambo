"""Near copies, what explains a difference, and the days that are left out."""

from dataclasses import replace
from datetime import date, datetime, timedelta
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.simulate.realism.variety import (
    explained,
    near_copies,
    profile_as_run,
    same_catalogs,
    season_size,
    store_settings,
    store_traits,
    window,
)
from jambo_ml.simulate.world.business import business


def test_the_window_leaves_out_the_first_90_days() -> None:
    # 5 January plus 90 days is Sunday 5 April. 39 weeks from the 6th end on 3 January.
    assert window(date(2026, 1, 5), date(2027, 1, 4)) == (date(2026, 4, 6), 39)
    with pytest.raises(ValueError, match="no whole week"):
        window(date(2026, 1, 5), date(2026, 4, 11))


def test_near_copies_have_to_be_close_on_every_trait() -> None:
    # Five stores, so one place is a quarter. a and b are one place apart on both traits.
    # c and d are neighbours on size and four places apart on swing.
    table = pl.DataFrame(
        {
            "store_id": ["a", "b", "c", "d", "e"],
            "size": [1, 2, 3, 4, 5],
            "swing": [30, 20, 50, 10, 40],
        }
    )
    assert near_copies(table, within=0.25).rows() == [("a", "b", 0.25)]
    assert near_copies(table, within=0.2).is_empty()


def test_a_setting_that_orders_the_stores_explains_everything() -> None:
    stores = ["a", "b", "c", "d"]
    traits = pl.DataFrame({"store_id": stores, "units": [1.0, 10.0, 100.0, 1000.0]})
    settings = pl.DataFrame(
        {
            "store_id": stores,
            "visits": [4, 3, 2, 1],  # exactly the other way round
            "zone": ["x", "x", "y", "y"],
            "same": [7, 7, 7, 7],
        }
    )
    row = explained(traits, settings).row(0, named=True)
    assert row["visits"] == pytest.approx(1)
    # Places 1, 2, 3, 4 in groups of 1.5 and 3.5: 4 of the sum of squares of 5.
    assert row["zone"] == pytest.approx(0.8)
    assert row["same"] is None


def write_run(folder: Path) -> Path:
    """One store and one boot for 98 days from Monday 5 January, one unit sold every day.

    It holds 10 units until the window starts on 6 April. That day it receives 5 and puts back one
    of two returns. The record says 0 on the last two of the window's seven days.
    """
    observed = folder / "observed"
    observed.mkdir(parents=True)
    calendar = [date(2026, 1, 5) + timedelta(days=n) for n in range(98)]
    item = {"store_id": "store-0", "variant_id": "boot/8"}

    def save(table: str, rows: pl.DataFrame) -> None:
        rows.write_parquet(observed / f"synthetic_observed_{table}.parquet")

    days = pl.DataFrame({"day": calendar}).with_columns(
        **{name: pl.lit(value) for name, value in item.items()}
    )
    save("store_days", days)
    save("sales", days.with_columns(units=pl.lit(1)))
    last_two = pl.col("day") >= calendar[-2]
    save("snapshots", days.with_columns(recorded_units=pl.when(last_two).then(0).otherwise(10)))
    receipts = days.filter(pl.col("day") == datetime(2026, 4, 6).date())
    save("receipts", receipts.with_columns(received_units=pl.lit(5)))
    returns = pl.concat([receipts, receipts]).with_columns(restocked=pl.Series([True, False]))
    save("returns", returns)
    catalog = item | {"style_id": "boot", "color": "black", "launch_day": calendar[0]}
    save("catalog", pl.DataFrame([catalog | {"cost_cents": 1, "list_price_cents": 2}]))
    return folder


def test_traits_from_a_run(tmp_path: Path) -> None:
    row = store_traits(write_run(tmp_path / "run")).row(0, named=True)
    assert (row["units"], row["products"]) == (7, 1)
    assert row["sell_through"] == pytest.approx(7 / 16)
    assert row["empty_share"] == pytest.approx(2 / 7)


def test_a_repeated_catalog_is_found(tmp_path: Path) -> None:
    run = write_run(tmp_path / "run")
    assert same_catalogs(run) == 0
    path = run / "observed" / "synthetic_observed_catalog.parquet"
    one = pl.read_parquet(path)
    # As in a real run, every name of an item starts with the name of its store.
    named = [
        one.with_columns(store_id=pl.lit(store), variant_id=pl.lit(f"{store}/boot/8"))
        for store in ("store-1", "store-10")
    ]
    pl.concat(named).write_parquet(path)
    assert same_catalogs(run) == 1
    pl.concat([named[0], named[1].with_columns(pl.col("cost_cents") + 1)]).write_parquet(path)
    assert same_catalogs(run) == 0


def test_a_catalog_repeated_in_another_run_is_found(tmp_path: Path) -> None:
    one, other = write_run(tmp_path / "one"), write_run(tmp_path / "other")
    assert (same_catalogs(one), same_catalogs(other), same_catalogs(one, other)) == (0, 0, 1)


def test_the_season_size_is_what_the_store_drew() -> None:
    sizes = [season_size(42, business(seed=42, index=n)) for n in range(40)]
    flat = [size for size in sizes if size < 1e-9]
    # Half the stores draw no season. The others draw a wave of 0.1 to 0.65 up and down, so the
    # top and the bottom are 0.2 to 1.3 apart.
    assert 10 < len(flat) < 30
    assert all(0.19 < size < 1.32 for size in sizes if size not in flat)


@pytest.mark.parametrize("floor", [True, False])
def test_the_visits_are_the_ones_the_run_used(floor: bool) -> None:
    stores = [
        {
            "store_id": f"store-{n}",
            "timezone": "America/Toronto",
            "open_hour": 9,
            "close_hour": 17,
            "opening_units": 1,
            "source": {
                "seed": 42,
                "index": n,
                "options": {"traffic_floor": floor},
                "resolved": {
                    "styles": 6,
                    "opening_cash_cents": 1,
                    "opening_pack_limit": 1,
                    "supplier_terms": {"supplier-0": {"lead_days": 7}},
                },
                "interim": {"shrinkage": {"daily_loss_chance_per_unit": 0.0001}},
            },
        }
        for n in range(30)
    ]
    requests = store_settings({"scenario": {"stores": stores}})["weekly_requests"]
    # With the floor every store expects about 30 requests a week or more (data card).
    assert (requests.min() > 29) == floor


def test_a_store_is_rebuilt_with_the_weekend_share_of_its_run() -> None:
    options = {"traffic_floor": True, "low_traffic_floor": True}
    before = [profile_as_run(42, n, options) for n in range(200)]
    after = [profile_as_run(42, n, options | {"flat_weekends_27": True}) for n in range(200)]
    moved = [(a, b) for a, b in zip(before, after, strict=True) if a != b]
    assert moved
    # Only flat weekends change, and nothing else in the store does.
    assert {a.weekend_weight for a, _ in moved} == {1.0}
    assert all(replace(b, weekend_weight=1.0) == a for a, b in moved)
    assert sum(store.weekend_weight == 1 for store in after) < 0.15 * len(after)
