"""Now and then a pair is rung up as another size or colour of the same shoe."""

from collections import Counter
from dataclasses import replace
from datetime import date
from statistics import median

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.wrong_rings import (
    NEVER,
    NEXT_TO_IT,
    OF_SALES,
    SIZE,
    Alike,
    all_alike,
    rung_up_as,
    wrong_share,
)

ROWS = catalog(42, business(42, 0), date(2026, 1, 5), 12)
SHOE = {
    "s/a/black/8": Alike(("s/a/black/7", "s/a/black/9"), ("s/a/black/11",), ("s/a/tan/8",)),
    "s/a/tan/8": Alike((), (), ("s/a/black/8",)),
    "s/b/red/8": Alike(("s/b/red/9",), (), ()),
    "s/c/red/one": Alike(),
}


def rings(bought: str, share: float = 1.0, sales: int = 20_000) -> Counter[str]:
    return Counter(rung_up_as(share, 1, "s", f"sale-{n}", bought, SHOE) for n in range(sales))


def test_most_mistakes_are_in_the_size_and_most_of_those_one_off() -> None:
    found = rings("s/a/black/8")
    assert "s/a/black/8" not in found
    assert found["s/a/tan/8"] / 20_000 == pytest.approx(1 - SIZE, abs=0.02)
    beside = found["s/a/black/7"] + found["s/a/black/9"]
    assert beside / 20_000 == pytest.approx(SIZE * NEXT_TO_IT, abs=0.02)
    assert found["s/a/black/7"] / beside == pytest.approx(0.5, abs=0.03)
    assert found["s/a/black/11"] / 20_000 == pytest.approx(SIZE * (1 - NEXT_TO_IT), abs=0.02)


def test_without_another_size_or_colour_it_is_the_other_of_the_two() -> None:
    assert set(rings("s/a/tan/8", sales=200)) == {"s/a/black/8"}
    assert set(rings("s/b/red/8", sales=200)) == {"s/b/red/9"}
    assert set(rings("s/c/red/one", sales=200)) == {"s/c/red/one"}


def test_the_share_is_of_sales_and_a_sale_keeps_its_mistake() -> None:
    assert rings("s/a/black/8", 0.0, 500) == {"s/a/black/8": 500}
    wrong = 20_000 - rings("s/a/black/8", 0.03)["s/a/black/8"]
    assert wrong / 20_000 == pytest.approx(0.03, abs=0.005)
    # A store that makes more mistakes makes the same ones and others.
    for n in range(3000):
        few, many = (rung_up_as(x, 1, "s", f"{n}", "s/a/black/8", SHOE) for x in (0.02, 0.2))
        assert few in ("s/a/black/8", many)
    by_seed, by_store = (
        [rung_up_as(1.0, seed, store, "x", "s/a/black/8", SHOE) for seed, store in pairs]
        for pairs in ([(n, "s") for n in range(50)], [(1, f"s{n}") for n in range(50)])
    )
    assert len(set(by_seed)) > 2 and len(set(by_store)) > 2


def test_only_the_same_style_is_alike() -> None:
    alike, by_name = all_alike(ROWS), {row.variant_id: row for row in ROWS}
    assert set(alike) == set(by_name)
    for name, others in alike.items():
        row = by_name[name]
        beside, sizes, colors = (
            [by_name[x] for x in part] for part in (others.beside, others.sizes, others.colors)
        )
        assert all(x.style_id == row.style_id for x in (*beside, *sizes, *colors))
        assert all(x.color == row.color for x in (*beside, *sizes))
        assert all(abs(x.size_index - row.size_index) == 1 for x in beside)
        assert all(abs(x.size_index - row.size_index) > 1 for x in sizes)
        assert all(x.size_index == row.size_index and x.color != row.color for x in colors)
        same = [x for x in ROWS if x.style_id == row.style_id and x.color == row.color]
        assert len(beside) + len(sizes) + 1 == len(same)
    assert any(others.colors for others in alike.values())
    assert all_alike(ROWS[::-1]) == alike


def test_each_store_has_a_share_of_its_own() -> None:
    shares = [wrong_share(seed, f"store-{n}") for seed in range(10) for n in range(400)]
    some = [share for share in shares if share]
    assert 1 - len(some) / 4000 == pytest.approx(NEVER, abs=0.03)
    low, high = OF_SALES
    assert low <= min(some) < 1.1 * low and 0.9 * high < max(some) <= high
    assert median(some) == pytest.approx((low * high) ** 0.5, rel=0.1)
    assert len({wrong_share(seed, "store-1") for seed in range(40)}) > 20
    with pytest.raises(ValueError, match="missing store"):
        wrong_share(1, "")


def test_nothing_is_mistaken_for_what_has_not_come_yet() -> None:
    first = next(row for row in ROWS if all_alike(ROWS)[row.variant_id].colors)
    later = [
        replace(row, launch=date(2030, 1, 1))
        if (row.style_id, row.color) == (first.style_id, first.color)
        else row
        for row in ROWS
    ]
    alike = all_alike(later)
    assert alike[first.variant_id].beside == all_alike(ROWS)[first.variant_id].beside
    assert first.color not in {
        name.split("/")[2]
        for row in later
        if row.style_id == first.style_id and row.color != first.color
        for name in alike[row.variant_id].colors
    }
    assert not alike[first.variant_id].colors
