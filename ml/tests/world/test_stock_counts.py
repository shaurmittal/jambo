"""An owner counts the whole shop now and then, and looks into a few odd sizes between those."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from statistics import mean, median

import pytest

from jambo_ml.simulate.world.merchant import Snapshot
from jambo_ml.simulate.world.stock_counts import (
    AFTER_CHRISTMAS,
    NEVER_LOOKS,
    ODD_A_NIGHT,
    SIZES_A_MORNING,
    TIMES_A_YEAR,
    WRITES_DOWN,
    StockCounts,
    counts_tonight,
    of_the_whole_shop,
    stock_counts,
)

D = date(2026, 3, 2)
SHOP = [f"s/shoe-{n:02}/black/{size}" for n in range(10) for size in range(7, 12)]
RULE = StockCounts(0, 0, 200, 2, 1.0)
OWNERS = [stock_counts(seed, f"store-{n}") for seed in range(20) for n in range(200)]


def seen(name: str, recorded: int = 3, sold: int = 0, quiet: int = 30, day: date = D) -> Snapshot:
    return Snapshot(name, day, recorded, 0, sold, quiet, 10**6)


def tonight(rule: StockCounts = RULE, odd: tuple[Snapshot, ...] = (), **more: object) -> list[str]:
    return list(counts_tonight(rule, 1, D, odd=odd, **{"empty": (), "known": SHOP} | more))


def test_an_owner_looks_into_the_oddest_and_leaves_the_rest() -> None:
    odd = (seen("a"), seen("b", sold=9), seen("c", quiet=90), seen("d", sold=4))
    assert tonight(odd=odd) == ["b", "d"]
    assert tonight(replace(RULE, odd_a_night=3), odd) == ["b", "d", "c"]
    assert tonight(replace(RULE, odd_a_night=0), odd) == []


def test_a_record_below_zero_is_counted_at_once_by_everybody() -> None:
    odd = (seen("b", sold=9), seen("z", -1, sold=20), seen("y", -2), seen("c", 0))
    assert tonight(replace(RULE, odd_a_night=0), odd) == ["y", "z"]
    assert tonight(replace(RULE, odd_a_night=1), odd) == ["y", "z", "b"]


def test_a_shelf_that_somebody_found_empty_is_often_put_right() -> None:
    assert tonight(empty={"b", "a"}) == ["a", "b"]
    assert tonight(replace(RULE, writes_down=0.0), empty={"a", "b"}) == []
    some = [
        name
        for n in range(2000)
        for name in counts_tonight(
            replace(RULE, writes_down=0.3), n, D, odd=(), empty={"a", "b"}, known=()
        )
    ]
    assert len(some) / 4000 == pytest.approx(0.3, abs=0.03)
    assert Counter(some)["a"] != len(some) / 2
    # Another day is another chance.
    days = [
        counts_tonight(
            replace(RULE, writes_down=0.5), 1, D + timedelta(n), odd=(), empty={"a"}, known=()
        )
        for n in range(40)
    ]
    assert 5 < sum(map(len, days)) < 35


def test_nothing_is_counted_twice_in_one_morning() -> None:
    whole = StockCounts(1, D.toordinal() % 365, 200, 5, 1.0)
    odd = (seen(SHOP[3], sold=2), seen(SHOP[4], -1))
    found = tonight(whole, odd, empty={SHOP[3], SHOP[4], SHOP[9]})
    assert found[:3] == [SHOP[4], SHOP[3], SHOP[9]]
    assert sorted(found) == sorted(SHOP)


@pytest.mark.parametrize("times", [0, 1, 2, 4])
def test_a_whole_count_takes_every_size_once_shoe_by_shoe(times: int) -> None:
    rule = StockCounts(times, 40, 12, 0, 0.0)
    mornings = [of_the_whole_shop(rule, D + timedelta(n), reversed(SHOP)) for n in range(365)]
    assert Counter(name for some in mornings for name in some) == dict.fromkeys(SHOP, times) or (
        not times and not any(mornings)
    )
    busy = [n for n, some in enumerate(mornings) if some]
    assert len(busy) == 5 * times  # 50 sizes, 12 a morning
    first = [n for n in busy if n - 1 not in busy]
    assert all(
        b - a == pytest.approx(365 / times, abs=1) for a, b in zip(first, first[1:], strict=False)
    )
    if times:
        together = [name for n in range(first[0], first[0] + 5) for name in mornings[n]]
        assert together == sorted(SHOP)


def test_it_begins_on_its_day_of_the_year() -> None:
    begins = date(2026, 1, 20)
    rule = StockCounts(1, begins.toordinal() % 365, 1000, 0, 0.0)
    days = [begins + timedelta(n) for n in range(-10, 720)]
    assert [day for day in days if of_the_whole_shop(rule, day, SHOP)] == [
        begins,
        begins + timedelta(365),
    ]


def test_each_owner_has_their_own_way() -> None:
    times = Counter(owner.times_a_year for owner in OWNERS)
    for often, share in TIMES_A_YEAR.items():
        assert times[often] / 4000 == pytest.approx(share, abs=0.03)
    lookers = [owner.odd_a_night for owner in OWNERS if owner.odd_a_night]
    assert 1 - len(lookers) / 4000 == pytest.approx(NEVER_LOOKS, abs=0.03)
    assert (min(lookers), max(lookers)) == ODD_A_NIGHT
    sizes = [owner.sizes_a_morning for owner in OWNERS]
    assert SIZES_A_MORNING[0] <= min(sizes) < 160 and 1400 < max(sizes) <= SIZES_A_MORNING[1]
    # Few look into many: half of them into four or fewer, and half count under 480 a morning.
    assert median(lookers) in (4, 5) and 430 < median(sizes) < 520
    low, high = WRITES_DOWN
    assert mean(owner.writes_down for owner in OWNERS) == pytest.approx((low + high) / 2, abs=0.02)
    assert stock_counts(42, "store-1") == stock_counts(42, "store-1")
    assert stock_counts(42, "store-1") != stock_counts(43, "store-1")


def test_most_begin_after_christmas_and_some_on_any_day() -> None:
    first, last = (date(2026, *day).toordinal() % 365 for day in ((1, 2), (2, 28)))
    quiet = sum(first <= owner.begins <= last for owner in OWNERS) / 4000
    by_chance = (1 - AFTER_CHRISTMAS) * (last - first + 1) / 365
    assert quiet == pytest.approx(AFTER_CHRISTMAS + by_chance, abs=0.03)
    assert len({owner.begins for owner in OWNERS}) > 340


def test_what_cannot_be_is_refused() -> None:
    for wrong in (
        {"times_a_year": -1},
        {"times_a_year": 13},
        {"begins": 365},
        {"begins": 1.0},
        {"sizes_a_morning": 0},
        {"odd_a_night": -1},
        {"writes_down": 1.1},
        {"writes_down": "often"},
    ):
        with pytest.raises(ValueError, match="impossible stock counts"):
            replace(RULE, **wrong)
    with pytest.raises(ValueError, match="missing store"):
        stock_counts(1, " ")
    with pytest.raises(ValueError, match="tonight's records"):
        tonight(odd=(seen("a", day=D - timedelta(1)),))
