"""Pairs that go back into the wrong box, and a till that is wrong before the first day."""

from collections import Counter
from datetime import date, timedelta
from statistics import mean, median

import pytest

from jambo_ml.simulate.world.stock_counts import StockCounts
from jambo_ml.simulate.world.wrong_boxes import (
    CLOTHES,
    LONGEST_WEEKS,
    NEVER,
    OF_ASKS,
    put_back_as,
    weeks_since_a_count,
    wrong_at_first,
    wrong_box_share,
)
from jambo_ml.simulate.world.wrong_rings import Alike

SIZES = [f"shoe/{n}" for n in range(8)]
ALIKE = {
    name: Alike(tuple(SIZES[m] for m in (n - 1, n + 1) if 0 <= m < 8))
    for n, name in enumerate(SIZES)
}
FULL = dict.fromkeys(SIZES, 3)
D = date(2026, 1, 5)


def test_each_shop_is_careless_in_its_own_way() -> None:
    found = [wrong_box_share(seed, f"s{n}", shoes=True) for seed in range(10) for n in range(300)]
    some = [share for share in found if share]
    assert 1 - len(some) / 3000 == pytest.approx(NEVER, abs=0.02)
    low, high = OF_ASKS
    assert low <= min(some) < 1.05 * low and 0.95 * high < max(some) <= high
    assert median(some) == pytest.approx((low * high) ** 0.5, rel=0.08)
    for n in range(50):
        shoes = wrong_box_share(1, f"s{n}", shoes=True)
        assert wrong_box_share(1, f"s{n}", shoes=False) == pytest.approx(CLOTHES * shoes)
    assert wrong_box_share(1, "s1", shoes=True) != wrong_box_share(2, "s1", shoes=True)
    with pytest.raises(ValueError, match="missing store"):
        wrong_box_share(1, " ", shoes=True)


def mixed(shelf: dict[str, int], share: float = 1.0, asks: int = 3000) -> Counter:
    return Counter(put_back_as(share, 1, "s", f"r{n}", SIZES[3], ALIKE, shelf) for n in range(asks))


def test_a_pair_goes_from_a_size_that_is_there_into_the_box_of_another() -> None:
    found = mixed(FULL)
    # The size they asked for and the two beside it, each from and into each.
    around = SIZES[2:5]
    assert set(found) == {(a, b) for a in around for b in around if a != b}
    assert min(found.values()) > 400
    assert mixed(FULL, share=0.1)[None] == pytest.approx(2700, abs=60)
    assert set(mixed(FULL, share=0.0)) == {None}


def test_what_is_not_there_cannot_be_put_anywhere() -> None:
    only = FULL | {SIZES[3]: 0, SIZES[4]: 0}
    assert {pair for pair, _ in mixed(only)} == {SIZES[2]}
    assert {box for _, box in mixed(only)} == {SIZES[3], SIZES[4]}
    # Below nothing is not there either.
    assert set(mixed(dict.fromkeys(SIZES, -1))) == {None}
    # A belt comes in one size.
    assert put_back_as(1.0, 1, "s", "r", "belt", {"belt": Alike()}, {"belt": 5}) is None


def test_every_shopper_has_a_throw_of_their_own() -> None:
    def who(seed: int, store: str) -> list[bool]:
        return [
            put_back_as(0.3, seed, store, f"r{n}", SIZES[3], ALIKE, FULL) is not None
            for n in range(200)
        ]

    assert who(1, "s") == who(1, "s")
    assert who(1, "s") != who(2, "s") and who(1, "s") != who(1, "t")


def counts(times: int, begins: int) -> StockCounts:
    return StockCounts(times, begins, 300, 3, 0.5)


def test_it_goes_back_to_the_last_count_of_everything() -> None:
    here = D.toordinal() % 365
    assert weeks_since_a_count(counts(1, (here - 70) % 365), D) == 10
    # A count that begins today finds what a year has done.
    assert weeks_since_a_count(counts(1, here), D) == pytest.approx(365 / 7)
    assert weeks_since_a_count(counts(1, (here + 7) % 365), D) == pytest.approx(358 / 7)
    assert weeks_since_a_count(counts(2, (here - 70) % 365), D) == 10
    assert weeks_since_a_count(counts(2, (here + 70) % 365), D) == pytest.approx(112 / 7, abs=0.2)
    assert weeks_since_a_count(counts(0, 5), D) == LONGEST_WEEKS
    for n in range(400):
        assert 0 < weeks_since_a_count(counts(4, 17), D + timedelta(n)) <= 92 / 7


STOCK = {f"shoe-{s}/{n}": (n * 7 + s) % 5 for s in range(60) for n in range(8)}
ALL_ALIKE = {
    f"shoe-{s}/{n}": Alike(tuple(f"shoe-{s}/{m}" for m in (n - 1, n + 1) if 0 <= m < 8))
    for s in range(60)
    for n in range(8)
}


def first(share: float = 0.05, lost: float = 0.0, weeks: float = 40, seed: int = 1) -> dict:
    return wrong_at_first(
        share, seed, "s", STOCK, ALL_ALIKE, weeks=weeks, asks_a_week=100, lost_a_day=lost
    )


def test_an_old_shop_begins_with_a_till_that_is_wrong() -> None:
    before = dict(STOCK)
    says = first()
    assert before == STOCK and list(says) == list(STOCK)
    # Pairs in the wrong box make one size more and one size less.
    assert sum(says.values()) == sum(STOCK.values()) and min(says.values()) >= 0
    wrong = mean(says[name] != STOCK[name] for name in STOCK)
    assert 0.15 < wrong < 0.45
    # It stays within the shoe.
    for s in range(60):
        names = [f"shoe-{s}/{n}" for n in range(8)]
        assert sum(says[x] for x in names) == sum(STOCK[x] for x in names)
    # The till has a pair of a size of which there is none: it stands in the box beside it.
    assert any(says[name] > 0 for name in STOCK if STOCK[name] == 0)
    longer = first(weeks=150)
    assert mean(longer[name] != STOCK[name] for name in STOCK) > wrong
    assert first() == says != first(seed=2)


def test_what_vanished_is_still_in_the_till() -> None:
    says = first(share=0.0, lost=0.001)
    gone = {name: says[name] - STOCK[name] for name in STOCK}
    assert min(gone.values()) == 0
    # 280 days at one in a thousand is about a quarter.
    assert sum(gone.values()) / sum(STOCK.values()) == pytest.approx(0.244, abs=0.04)
    assert all(not gone[name] for name in STOCK if STOCK[name] == 0)


def test_a_shop_that_makes_no_mistakes_has_a_perfect_till() -> None:
    assert first(share=0.0) == first(weeks=0) == STOCK
    empty = dict.fromkeys(STOCK, 0)
    assert (
        wrong_at_first(0.1, 1, "s", empty, ALL_ALIKE, weeks=40, asks_a_week=100, lost_a_day=0.01)
        == empty
    )
    for wrong in ({"weeks": -1}, {"asks_a_week": float("inf")}, {"lost_a_day": -0.1}):
        known = {"weeks": 1, "asks_a_week": 1, "lost_a_day": 0} | wrong
        with pytest.raises(ValueError, match="impossible weeks"):
            wrong_at_first(0.1, 1, "s", STOCK, ALL_ALIKE, **known)
