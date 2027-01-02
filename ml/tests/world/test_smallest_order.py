"""A brand that sends nothing below a certain sum, and no new style below so many pairs."""

from datetime import date
from statistics import mean, median

import pytest

from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.smallest_order import (
    LARGER_BRAND,
    NO_PAIRS,
    NO_SUM,
    PAIRS,
    PAIRS_LARGER,
    PIECES,
    SHARE,
    SUM_DOLLARS,
    WEEKS,
    Sells,
    SmallestOrder,
    TakesMore,
    large_enough,
    smallest_order,
    takes_more,
)
from jambo_ml.simulate.world.supply import Order

D = date(2026, 3, 2)
BRANDS = [(seed, f"b{n}") for seed in range(8) for n in range(500)]


def test_most_brands_have_a_smallest_order() -> None:
    found = [smallest_order(seed, brand, shoes=True) for seed, brand in BRANDS]
    sums = [rule.cents for rule in found if rule.cents]
    assert 1 - len(sums) / len(found) == pytest.approx(NO_SUM, abs=0.02)
    low, high = (100 * dollars for dollars in SUM_DOLLARS)
    assert min(sums) == low and high * 0.97 < max(sums) <= high
    assert median(sums) == pytest.approx((low * high) ** 0.5, rel=0.06)
    assert all(cents % 1000 == 0 for cents in sums)
    pairs = [rule.of_a_new_style for rule in found if rule.of_a_new_style]
    assert 1 - len(pairs) / len(found) == pytest.approx(NO_PAIRS, abs=0.03)
    usual, larger = range(PAIRS[0], PAIRS[1] + 1), range(PAIRS_LARGER[0], PAIRS_LARGER[1] + 1)
    assert set(pairs) == {*usual, *larger}
    assert mean(n in larger for n in pairs) == pytest.approx(LARGER_BRAND, abs=0.03)
    # The one says nothing about the other.
    assert mean(rule.cents == 0 for rule in found if rule.of_a_new_style) == pytest.approx(
        NO_SUM, abs=0.03
    )


def test_clothes_are_wanted_by_the_piece() -> None:
    found = {smallest_order(seed, brand, shoes=False).of_a_new_style for seed, brand in BRANDS}
    assert found == {0, *range(PIECES[0], PIECES[1] + 1)}


def test_a_brand_and_an_owner_stay_as_they_are() -> None:
    assert smallest_order(1, "b", shoes=True) == smallest_order(1, "b", shoes=True)
    assert len({smallest_order(seed, "b", shoes=True) for seed in range(20)}) > 10
    found = [takes_more(seed, f"s{n}") for seed in range(5) for n in range(300)]
    for (low, high), drawn in (
        (WEEKS, [rule.weeks for rule in found]),
        (SHARE, [rule.share for rule in found]),
    ):
        near = 0.02 * (high - low)
        assert low <= min(drawn) < low + near and high - near < max(drawn) <= high
        assert mean(drawn) == pytest.approx((low + high) / 2, rel=0.05)
    assert takes_more(1, "s") != takes_more(2, "s")
    for ask in (
        lambda: smallest_order(1, " ", shoes=True),
        lambda: takes_more(1, ""),
    ):
        with pytest.raises(ValueError, match="missing"):
            ask()
    for wrong in ((-1, 0), (0, -1), (1.5, 0)):
        with pytest.raises(ValueError, match="impossible smallest"):
            SmallestOrder(*wrong)
    for wrong in ((-1, 0), (0, -1), (float("nan"), 0)):
        with pytest.raises(ValueError, match="impossible owner"):
            TakesMore(*wrong)


def order(style: str, size: int, units: int, *, cents: int = 5000, pack: int = 1) -> Order:
    name = f"s/{style}/black/{size}"
    return Order(f"{D}/{name}", name, D, units, Terms(cents, pack))


def send(
    orders: list[Order],
    rule: SmallestOrder,
    *,
    new: tuple[str, ...] = (),
    more: float = 1.0,
    weeks: float = 0.0,
    sells: tuple[Sells, ...] = (),
    free: int = 10**9,
    brands: dict[str, str] | None = None,
) -> tuple[dict[str, int], tuple[str, ...]]:
    """How many of each size went off, and what was left."""
    names = [x.variant_id for x in (*orders, *sells)]
    brand_of = {name: (brands or {}).get(name.split("/")[1], "b") for name in names}
    first = {o.variant_id for o in orders if o.variant_id.split("/")[1] in new}
    sent, left = large_enough(
        D,
        orders,
        brand_of,
        {"b": rule},
        new=first,
        sells=sells,
        more=TakesMore(weeks, more),
        free_cents=free,
    )
    return {o.variant_id.removeprefix("s/"): o.units for o in sent}, left


def test_what_is_large_enough_goes_as_it_is() -> None:
    orders = [order("a", 8, 3), order("a", 9, 1), order("c", 8, 2)]
    for rule in (SmallestOrder(0, 0), SmallestOrder(30_000, 0), SmallestOrder(30_000, 50)):
        assert send(orders, rule) == ({"a/black/8": 3, "a/black/9": 1, "c/black/8": 2}, ())
    assert send([], SmallestOrder(30_000, 5)) == ({}, ())


def test_an_owner_takes_a_little_more_and_leaves_what_is_far_too_small() -> None:
    orders = [order("a", 8, 1), order("a", 9, 2)]  # 150 dollars
    # Two more pairs. The size they want most gets the first.
    assert send(orders, SmallestOrder(25_000, 0)) == ({"a/black/8": 2, "a/black/9": 3}, ())
    assert send(orders, SmallestOrder(20_000, 0))[0] == {"a/black/8": 1, "a/black/9": 3}
    # Twice as much is as far as this one goes, and another goes nowhere.
    names = ("s/a/black/8", "s/a/black/9")
    assert send(orders, SmallestOrder(30_000, 0)) == ({"a/black/8": 2, "a/black/9": 4}, ())
    assert send(orders, SmallestOrder(30_001, 0)) == ({}, names)
    assert send(orders, SmallestOrder(15_001, 0), more=0.0) == ({}, names)
    # Nobody spends what they do not have.
    assert send(orders, SmallestOrder(25_000, 0), free=9_999) == ({}, names)
    assert send(orders, SmallestOrder(25_000, 0), free=10_000)[1] == ()


def test_whole_packs_are_added() -> None:
    assert send([order("a", 8, 6, pack=6)], SmallestOrder(35_000, 0))[0] == {"a/black/8": 12}


def test_a_new_style_needs_enough_pairs_and_a_refill_does_not() -> None:
    orders = [order("a", 8, 3), order("a", 9, 2), order("c", 8, 1)]
    rule = SmallestOrder(0, 8)
    assert send(orders, rule)[0] == {"a/black/8": 3, "a/black/9": 2, "c/black/8": 1}
    assert send(orders, rule, new=("a",)) == (
        {"a/black/8": 5, "a/black/9": 3, "c/black/8": 1},
        (),
    )
    # One new style is too small, and the rest goes without it.
    assert send(orders, SmallestOrder(0, 12), new=("a",)) == (
        {"c/black/8": 1},
        ("s/a/black/8", "s/a/black/9"),
    )
    # Two new styles are not one.
    assert send(orders, SmallestOrder(0, 6), new=("a", "c"), more=0.5)[0] == {
        "a/black/8": 4,
        "a/black/9": 2,
    }


def test_the_pairs_added_to_a_style_count_towards_the_sum_and_what_is_added_at_most() -> None:
    orders = [order("a", 8, 4)]  # 200 dollars
    assert send(orders, SmallestOrder(30_000, 6), new=("a",))[0] == {"a/black/8": 6}
    assert send(orders, SmallestOrder(40_000, 6), new=("a",))[0] == {"a/black/8": 8}
    assert send(orders, SmallestOrder(45_000, 6), new=("a",))[0] == {}


def test_two_new_styles_share_what_is_added_at_most() -> None:
    orders = [order("a", 8, 4), order("c", 8, 4)]  # 400 dollars, and each is two pairs short
    rule, new = SmallestOrder(0, 6), ("a", "c")
    assert send(orders, rule, new=new, more=0.5)[0] == {"a/black/8": 6, "c/black/8": 6}
    assert send(orders, rule, new=new, more=0.49) == ({"a/black/8": 6}, ("s/c/black/8",))


def test_what_one_brand_added_is_gone_for_the_next() -> None:
    orders = [order("a", 8, 4), order("z", 8, 2)]
    names = {"s/a/black/8": "b", "s/z/black/8": "other"}
    rules = {"b": SmallestOrder(0, 6), "other": SmallestOrder(15_000, 0)}
    for free, left in ((15_000, ()), (14_999, ("s/z/black/8",))):
        _, waits = large_enough(
            D,
            orders,
            names,
            rules,
            new={"s/a/black/8"},
            sells=(),
            more=TakesMore(0, 1),
            free_cents=free,
        )
        assert waits == left


def test_each_brand_is_an_order_of_its_own() -> None:
    orders = [order("a", 8, 2), order("z", 8, 2), order("a", 9, 2)]
    rule = SmallestOrder(30_000, 0)
    # The other brand wants nothing, and what it gets does not help the first one.
    sent, left = send(orders, rule, brands={"z": "other"}, more=0.2)
    assert sent == {"z/black/8": 2} and left == ("s/a/black/8", "s/a/black/9")
    # Two brands spend from the same purse.
    names = {"s/a/black/8": "b", "s/z/black/8": "other", "s/a/black/9": "b"}
    both = {"b": rule, "other": SmallestOrder(20_000, 0)}
    for free, left in ((20_000, ()), (19_999, ("s/z/black/8",))):
        _, waits = large_enough(
            D, orders, names, both, new=(), sells=(), more=TakesMore(0, 1), free_cents=free
        )
        assert waits == left


def test_the_orders_keep_their_turn_and_their_names() -> None:
    orders = [order("c", 8, 2), order("a", 8, 2), order("a", 9, 5)]
    names = {o.variant_id: o.variant_id.split("/")[1] for o in orders}
    sent, _ = large_enough(
        D, orders, names, {}, new=(), sells=(), more=TakesMore(0, 0), free_cents=0
    )
    assert sent == tuple(orders)
    with pytest.raises(ValueError, match="impossible money"):
        large_enough(D, [], {}, {}, new=(), sells=(), more=TakesMore(0, 0), free_cents=-1)


def sold(style: str, size: int, a_week: float, there: int, **terms: int) -> Sells:
    return Sells(f"s/{style}/black/{size}", a_week, there, Terms(5000, **terms))


def test_an_order_is_filled_up_with_what_runs_out_first() -> None:
    orders = [order("a", 8, 1)]  # 50 dollars
    sells = (
        sold("a", 8, 1.0, 0),  # with the pair ordered tonight there is one week of it
        sold("a", 9, 1.0, 3),
        sold("c", 8, 0.5, 0),  # there is none
        sold("c", 9, 0.0, 0),  # nobody buys it
    )
    # Ten weeks of all that is 1,250 dollars. Six pairs more, each for the emptiest place.
    found, left = send(orders, SmallestOrder(35_000, 0), more=0, weeks=10, sells=sells)
    assert found == {"a/black/8": 4, "a/black/9": 1, "c/black/8": 2} and left == ()
    # The first pair is of what there is none of.
    assert send(orders, SmallestOrder(10_000, 0), more=0, weeks=10, sells=sells)[0] == {
        "a/black/8": 1,
        "c/black/8": 1,
    }
    # Six weeks of it are 750 dollars, but not when three are there of one of them.
    assert send(orders, SmallestOrder(60_000, 0), more=0, weeks=6, sells=sells)[0] == {
        "a/black/8": 6,
        "a/black/9": 3,
        "c/black/8": 3,
    }
    assert send(orders, SmallestOrder(60_001, 0), more=0, weeks=6, sells=sells)[0] == {}
    # What is large enough stays as it is.
    assert send(orders, SmallestOrder(5_000, 0), weeks=10, sells=sells)[0] == {"a/black/8": 1}
    # Another brand's shoes do not help.
    other = {"c": "other"}
    found, _ = send(orders, SmallestOrder(20_000, 0), more=0, weeks=10, sells=sells, brands=other)
    assert found == {"a/black/8": 4}


def test_nobody_fills_up_again_with_what_they_have_plenty_of() -> None:
    """One pair is short every few days, and the brand wants six. The rest is still there."""
    orders, rule = [order("a", 8, 1)], SmallestOrder(30_000, 0)

    def after(there: int, **owner: float) -> dict[str, int]:
        sells = (sold("a", 8, 1.0, 0), sold("a", 9, 1.0, there), sold("c", 8, 1.0, there))
        return send(orders, rule, sells=sells, **owner)[0]

    # Up to four weeks of each: three more of the size they need, and one of both others.
    assert after(3, more=0, weeks=4) == {"a/black/8": 4, "a/black/9": 1, "c/black/8": 1}
    assert after(4, more=0, weeks=4) == {}
    # It holds too for an owner who would spend ten times what they need on it.
    assert after(4, more=10, weeks=4) == {}
    # A whole pack has to fit, and the smallest number that the brand sends of a size.
    full = (sold("a", 9, 1.0, 0, pack=6),)
    assert send(orders, rule, more=9, weeks=5.9, sells=full)[0] == {}
    assert send(orders, rule, more=9, weeks=6, sells=full)[0] == {"a/black/8": 1, "a/black/9": 6}
    least = (sold("a", 9, 1.0, 0, minimum=5),)
    assert send(orders, rule, more=9, weeks=4, sells=least)[0] == {}
    assert send(orders, rule, more=9, weeks=5, sells=least)[0] == {"a/black/8": 1, "a/black/9": 5}


def test_a_record_below_nothing_and_whole_packs() -> None:
    orders = [order("a", 8, 1)]
    sells = (sold("a", 9, 1.0, -4, pack=6), sold("a", 10, 1.0, 1, minimum=2))
    # Below nothing is no emptier than nothing, so the one that comes first is first.
    both = (sold("c", 7, 1.0, -9), sold("c", 6, 1.0, 0))
    found, _ = send(orders, SmallestOrder(10_000, 0), more=0, weeks=20, sells=both)
    assert found == {"a/black/8": 1, "c/black/6": 1}
    # Six pairs of the one are more than there is of the other.
    found, _ = send(orders, SmallestOrder(40_000, 0), more=0, weeks=20, sells=sells)
    assert found == {"a/black/8": 1, "a/black/9": 6, "a/black/10": 2}
