"""Stores beside an owner's answers, on hand-made tables."""

from datetime import date, timedelta

import polars as pl
import pytest

from jambo_ml.simulate.realism.shops import WEEKS, markdown, shops

DAY = date(2026, 1, 5)


def store(
    shelf: dict[tuple[str, str], list[int]],
    *,
    later: tuple[str, ...] = (),
    weeks_sold: dict[str, int] | None = None,
    days: int = 7 * WEEKS,
    name: str = "store-0",
) -> pl.DataFrame:
    """shelf: the units per size of every style and colour. weeks_sold: per style, from week 0."""
    rows = [
        (f"{style}/{color}/{size}", style, color, units)
        for (style, color), sizes in shelf.items()
        for size, units in enumerate(sizes)
    ]
    at = {"run_id": "r", "store_id": name}
    catalog = pl.DataFrame(
        [
            {
                **at,
                "variant_id": variant,
                "style_id": style,
                "color": color,
                "supplier_id": f"by-{style}",
                "launch_day": DAY + timedelta(days=30 if style in later else 0),
            }
            for variant, style, color, _ in rows
        ]
    )
    opening = pl.DataFrame([{**at, "variant_id": row[0], "recorded_units": row[3]} for row in rows])
    first = {style: variant for variant, style, _, _ in reversed(rows)}
    sales = pl.DataFrame(
        [
            {**at, "variant_id": first[style], "day": DAY + timedelta(days=7 * week), "units": 1}
            for style, weeks in (weeks_sold or {}).items()
            for week in range(weeks)
        ],
        schema={
            "run_id": pl.String,
            "store_id": pl.String,
            "variant_id": pl.String,
            "day": pl.Date,
            "units": pl.Int64,
        },
    )
    open_days = pl.DataFrame([{**at, "day": DAY + timedelta(days=n)} for n in range(days)])
    return shops(catalog, opening, sales, open_days)


def nine(best: list[int]) -> dict[tuple[str, str], list[int]]:
    return {(f"s{n}", "black"): [2, 2, 2, 2, 2] for n in range(8)} | {("best", "black"): best}


def test_a_best_seller_is_measured_by_its_deepest_three_sizes() -> None:
    row = store(nine([2, 15, 15, 15, 2])).row(0, named=True)
    assert (row["styles"], row["units_per_size"], row["best_units"]) == (9, 2, 15)
    assert row["best_beside_middle"] == pytest.approx(7.5)
    assert row["units"] == 8 * 10 + 49


def test_too_few_items_have_no_best_seller_to_compare() -> None:
    few = store({("a", "black"): [2, 2], ("b", "black"): [15, 15]}).row(0, named=True)
    assert few["best_beside_middle"] is None
    assert few["best_units"] == 15


def test_colors_are_counted_per_style() -> None:
    row = store({("a", "black"): [1], ("a", "brown"): [1], ("b", "black"): [1]}).row(0, named=True)
    assert row["colors"] == pytest.approx(1.5)


def test_a_launch_to_come_is_not_on_the_shelf_but_its_supplier_counts() -> None:
    row = store({("a", "black"): [3], ("b", "black"): [0]}, later=("b",)).row(0, named=True)
    assert (row["styles"], row["units_per_size"], row["suppliers"]) == (1, 3, 2)


def test_nearly_every_week_is_four_weeks_in_five() -> None:
    shelf = {(style, "black"): [1, 1] for style in "abc"}
    row = store(shelf, weeks_sold={"a": 21, "b": 20}).row(0, named=True)
    assert row["weekly_styles"] == pytest.approx(1 / 3)


def test_a_style_also_sells_in_a_color_that_comes_later() -> None:
    at = {"run_id": "r", "store_id": "store-0"}
    listed = {**at, "style_id": "a", "supplier_id": "s"}
    catalog = pl.DataFrame(
        [
            {**listed, "variant_id": "old", "color": "black", "launch_day": DAY},
            {**listed, "variant_id": "new", "color": "tan", "launch_day": DAY + timedelta(days=7)},
        ]
    )
    opening = pl.DataFrame([{**at, "variant_id": name, "recorded_units": 2} for name in ["old"]])
    sales = pl.DataFrame(
        [
            {**at, "variant_id": "new", "day": DAY + timedelta(days=7 * week), "units": 1}
            for week in range(1, WEEKS)
        ]
    )
    days = pl.DataFrame([{**at, "day": DAY + timedelta(days=n)} for n in range(7 * WEEKS)])
    row = shops(catalog, opening, sales, days).row(0, named=True)
    assert (row["weekly_styles"], row["colors"], row["units"]) == (1, 1, 2)


def test_a_short_run_does_not_say_how_often_a_style_sells() -> None:
    shelf = {("a", "black"): [1]}
    assert store(shelf, days=7 * WEEKS - 1)["weekly_styles"][0] is None
    assert store(shelf)["weekly_styles"][0] == 0


def test_the_report_counts_small_and_mid_sized_shops_with_their_overlap() -> None:
    def sized(styles: int) -> pl.DataFrame:
        return store({(f"s{n}", "black"): [2] for n in range(styles)}, name=f"store-{styles}")

    text = markdown(pl.concat([sized(n) for n in (49, 50, 85, 100, 101, 170, 171)]))
    assert "| Under 50 | 1 of 7 |" in text
    assert "| 50 to 100, a smaller shop | 3 of 7 |" in text
    assert "| 85 to 170, a mid-sized shop | 4 of 7 |" in text
    assert "| Over 170 | 1 of 7 |" in text
