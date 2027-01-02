"""The bars for wrong records, money and deliveries, on rows made by hand."""

from datetime import date, timedelta

import polars as pl
import pytest

from arithmetic import bench, benches, stock

DAY = date(2027, 6, 1)


def ago(n: int) -> date:
    return DAY - timedelta(n)


def sale(*days_and_cents: tuple[int, int], opened: int = 500) -> dict[str, pl.DataFrame]:
    rows = [{"kind": "sale", "day": ago(n), "cents": c} for n, c in days_and_cents]
    return {
        "postings": pl.DataFrame(rows),
        "store_days": pl.DataFrame({"day": [ago(opened), DAY]}),
    }


def test_takings_by_last_year_and_the_trend() -> None:
    # The last 13 weeks are half of the same weeks a year ago, and last year's next 30 days had 80.
    shop = sale((40, 100), (400, 200), (350, 80))
    assert benches.as_last_year(shop, DAY, 30) == 80
    assert benches.last_year_and_the_trend(shop, DAY, 30) == 40
    assert benches.as_before(shop, DAY, 30) == 0
    assert benches.half_of_each(shop, DAY, 30) == 20


def test_without_the_same_weeks_of_last_year_it_goes_by_the_days_before() -> None:
    shop = sale((10, 70), (350, 80), opened=400)
    assert benches.last_year_and_the_trend(shop, DAY, 30) == 70


def counting() -> dict[str, pl.DataFrame]:
    """`a` was counted ten days ago and sold once since, `b` never and came and sold twice."""
    sizes = ["a", "b"]
    return {
        "stores": pl.DataFrame({"store_id": ["s"]}),
        "store_days": pl.DataFrame({"day": [ago(100), DAY]}),
        "catalog": pl.DataFrame(
            {"variant_id": sizes, "launch_day": [ago(300), ago(40)]}
        ).with_columns(
            style_id=pl.col("variant_id"), color=pl.lit("red"), size=pl.lit("9"), cost_cents=100
        ),
        "snapshots": pl.DataFrame({"variant_id": sizes, "day": DAY, "recorded_units": [3, -1]}),
        "adjustments": pl.DataFrame({"variant_id": ["a"], "day": [ago(10)], "units": [-1]}),
        "sales": pl.DataFrame(
            {"variant_id": ["a", "a", "b", "b"], "day": [ago(20), ago(5), ago(9), ago(8)]}
        ),
        "receipts": pl.DataFrame({"variant_id": ["b"], "day": [ago(30)], "received_units": [1]}),
    }


def test_what_moved_since_the_last_count() -> None:
    rows = stock.since_counted(counting(), DAY).sort("variant_id")
    assert rows["moves"].to_list() == [1, 3]
    assert rows["days"].to_list() == [10, 40]
    assert rows["units"].to_list() == [3, 0]  # a record below nothing is worth nothing
    first = benches.LISTS["movements times cost"](counting(), DAY).sort("variant_id")
    assert first["first"].to_list() == [100, 300]


def test_a_brands_share_of_late_boxes_is_pulled_to_the_shops(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    # Ten boxes each: the first brand is never late, the other always. One more that is not here yet
    # and not overdue says nothing.
    def boxes(known: object) -> pl.DataFrame:
        rows = [("good", 0), ("bad", 9)] * 10
        done = [
            {"supplier_id": s, "day": ago(60), "promised_day": ago(30), "came": ago(30 - late)}
            for s, late in rows
        ]
        return pl.DataFrame(
            [*done, {"supplier_id": "bad", "day": ago(5), "promised_day": ago(-5), "came": None}]
        )

    monkeypatch.setattr(benches.suppliers, "boxes", boxes)
    tonight = pl.DataFrame({"supplier_id": ["bad", "good", "new"]})
    said = benches.brand_share(10, {}, DAY, tonight).to_list()
    assert said == pytest.approx([15 / 20, 5 / 20, 0.5])
    assert benches.the_shops_own({}, DAY, tonight).to_list() == pytest.approx([0.5] * 3, abs=1e-6)


@pytest.mark.parametrize("module", [bench, benches])
def test_two_exports_of_one_seed_stop_the_bench(
    module: object, monkeypatch: pytest.MonkeyPatch, tmp_path: object
) -> None:
    class Here:
        """A pool that works in this process, so that what the test replaces is replaced."""

        def __init__(self, *_: object, **__: object) -> None: ...
        def __enter__(self) -> "Here":
            return self

        def __exit__(self, *_: object) -> None: ...
        def map(self, f: object, *things: list) -> list:
            return [f(*x) for x in zip(*things, strict=True)]

    monkeypatch.setattr(module, "ProcessPoolExecutor", Here)
    monkeypatch.setattr(module, "export_run", lambda run, goal: goal)
    monkeypatch.setattr(module, "exports_that_share_a_seed", lambda exports: {"x": exports})
    with pytest.raises(ValueError, match="one seed"):
        if module is bench:
            bench.run_bench([tmp_path, tmp_path])
        else:
            benches.over_shops([tmp_path, tmp_path], [])
