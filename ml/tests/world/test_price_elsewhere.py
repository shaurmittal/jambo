"""Shoppers who know what a shoe costs in other shops (world/goods.py, world/choice.py)."""

from dataclasses import replace
from datetime import date
from functools import partial
from itertools import product
from math import exp, log
from statistics import median

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.catalog_habits import catalog_habits
from jambo_ml.simulate.world.choice import prepare, prepare_kinds
from jambo_ml.simulate.world.goods import (
    ELSEWHERE_APART,
    HAS_A_REASON,
    TRADE_MARKUP,
    Goods,
    goods_of,
    price_factor,
    prices_elsewhere,
)
from jambo_ml.simulate.world.shopper import Preferences

DAY = date(2026, 1, 5)
PLAIN = Preferences(0.45, 0, 0.75, 0.5)
HUNTER = Preferences(0.45, 4, 0.75, 0.5, comes_for_the_price=True)
# Costs of a shop whose tags are all the same number of times the cost, and of one that is mixed.
COSTS = {f"s{n}": 3_000 + 250 * n for n in range(12)}


def _shop(index: int, seed: int = 42, **more: object) -> tuple[Goods, tuple]:
    store = business(seed, index)
    rows = catalog(seed, store, DAY, habits=catalog_habits(seed, store.store_id))
    rows = tuple(row for row in rows if row.launch <= DAY)
    given = {"price_level": 1.0, "prices_matter": True, "price_elsewhere": True} | more
    appeal = {(row.style_id, row.color): 1.0 for row in rows}
    new_tags = given.pop("new_tags", {})
    return goods_of(seed, store, rows, None, DAY, new_tags, appeal=appeal, **given), rows


def _menu(goods: Goods, rows: tuple, policy: Preferences, off: int = 0) -> list[tuple]:
    """For each size: the chance that a visitor buys, and how wanted each shoe is there."""
    offers = prepare(
        42,
        business(42, 0),
        DAY,
        rows,
        policy,
        discounts={row.variant_id: off for row in rows} if off else None,
        priced=partial(goods.priced, DAY),
        plain=partial(goods.plain, DAY),
        new_buyers=goods.rule.new_buyers,
        at_usual=goods.at_usual,
    )
    return [(menu.conversion, menu.cumulative) for menu in offers.menus]


# --- What a shoe costs elsewhere ---


def test_the_middle_of_the_trade_is_the_middle_of_the_shops() -> None:
    markups = [
        _shop(n, seed, price_elsewhere=False)[0].usual_markup
        for seed in (42, 7, 11)
        for n in range(12)
    ]
    assert median(markups) == pytest.approx(TRADE_MARKUP, rel=0.1)
    assert min(markups) < 0.85 * TRADE_MARKUP < 1.2 * TRADE_MARKUP < max(markups)


@pytest.mark.parametrize("markup", [1.5, TRADE_MARKUP, 3.4])
def test_a_shop_lies_on_the_same_side_of_the_trade_as_its_tags(markup: float) -> None:
    tags = {style: round(cost * markup) for style, cost in COSTS.items()}
    for n in range(30):
        found = prices_elsewhere(42, f"store-{n}", COSTS, tags)
        dear = median(tags[style] / found[style] for style in tags)
        far = markup / TRADE_MARKUP
        least, most = sorted((far ** (1 - HAS_A_REASON[1]), far ** (1 - HAS_A_REASON[0])))
        assert least * exp(-ELSEWHERE_APART) <= dear <= most * exp(ELSEWHERE_APART)


def test_a_shoe_that_stands_out_in_its_shop_costs_more_elsewhere_too_but_not_as_much() -> None:
    tags = {style: round(cost * TRADE_MARKUP) for style, cost in COSTS.items()}
    tags["s3"] = round(tags["s3"] * 1.6)
    for n in range(30):
        found = prices_elsewhere(42, f"store-{n}", COSTS, tags)
        times = found["s3"] / (COSTS["s3"] * TRADE_MARKUP)
        luck = exp(ELSEWHERE_APART)
        assert 1.6 ** HAS_A_REASON[0] / luck <= times * 1.001
        assert times <= 1.6 ** HAS_A_REASON[1] * luck * 1.001


def test_a_shoe_goes_by_its_own_dice_and_by_nothing_that_comes_later() -> None:
    tags = {style: round(cost * 2.4) for style, cost in COSTS.items()}
    found = prices_elsewhere(42, "store-1", COSTS, tags)
    assert found == prices_elsewhere(42, "store-1", dict(reversed(COSTS.items())), tags)
    assert found != prices_elsewhere(42, "store-2", COSTS, tags)
    assert found != prices_elsewhere(7, "store-1", COSTS, tags)
    assert len({round(found[style] / COSTS[style], 6) for style in COSTS}) == len(COSTS)


@pytest.mark.parametrize("elsewhere", [True, False])
def test_what_arrives_later_changes_no_price_of_today(elsewhere: bool) -> None:
    goods, rows = _shop(3, price_elsewhere=elsewhere)
    # Next year this shop takes in as many styles again, at twice the tag.
    later = tuple(
        replace(
            row,
            style_id=f"{row.style_id}-later",
            price_cents=2 * row.price_cents,
            launch=date(2027, 1, 5),
        )
        for row in rows
    )
    appeal = {(row.style_id, row.color): 1.0 for row in (*rows, *later)}
    given = {"price_level": 1.0, "prices_matter": True, "price_elsewhere": elsewhere}
    store = business(42, 3)
    longer = goods_of(42, store, (*rows, *later), None, DAY, {}, appeal=appeal, **given)
    assert len(longer.tags) == 2 * len(goods.tags)
    assert longer.at_usual == goods.at_usual
    for item in goods.launches:
        assert longer.usual(item[0], DAY) == goods.usual(item[0], DAY)
        assert longer.priced(DAY, item, 2000) == goods.priced(DAY, item, 2000)


@pytest.mark.parametrize("costs, tags", [({}, {}), ({"a": 1}, {"b": 1}), ({"a": 1}, {"a": 0})])
def test_a_style_without_a_cost_or_a_tag_is_refused(costs: dict, tags: dict) -> None:
    with pytest.raises(ValueError, match="cost and a tag"):
        prices_elsewhere(42, "store-1", costs, tags)


def test_a_brand_that_raises_its_price_raises_it_everywhere() -> None:
    plain, _ = _shop(0)
    item = sorted(plain.launches)[0]
    tag = plain.tags[item[0]]
    raised, _ = _shop(0, new_tags={item[0]: [(date(2026, 7, 1), round(tag * 1.05))]})
    before, after = date(2026, 6, 30), date(2026, 7, 1)
    assert raised.usual(item[0], before) == plain.usual(item[0], before)
    assert raised.usual(item[0], after) == pytest.approx(
        1.05 * plain.usual(item[0], after), rel=1e-3
    )
    # So nobody finds it dear for that.
    wish = raised.priced(before, item, 0)
    assert raised.priced(after, item, 0) == pytest.approx(wish, rel=1e-3)


def test_without_the_setting_the_usual_price_is_the_shops_own_as_before() -> None:
    goods, _ = _shop(0, price_elsewhere=False)
    assert goods.elsewhere is None
    assert goods.at_usual is None
    for style in goods.tags:
        assert goods.usual(style, DAY) == goods.usual_markup * goods.costs[style]


def test_it_needs_shoppers_who_mind_the_price() -> None:
    with pytest.raises(ValueError, match="mind the price"):
        _shop(0, prices_matter=False)


# --- What a price does to one shop ---


@pytest.mark.parametrize("index", [0, 3, 5])
def test_a_shop_as_it_was_drawn_has_the_shoppers_it_was_drawn_with(index: int) -> None:
    goods, _ = _shop(index)
    asked = sum(goods.priced(DAY, item, 0) for item in goods.launches) / len(goods.launches)
    assert asked == pytest.approx(1.0)
    for item in goods.launches:
        assert goods.priced(DAY, item, 0) == goods.plain(DAY, item)


@pytest.mark.parametrize("hunter", [False, True])
def test_a_shoe_that_costs_what_it_costs_elsewhere_is_on_the_line(hunter: bool) -> None:
    goods, _ = _shop(0)
    same = replace(goods, elsewhere={style: float(tag) for style, tag in goods.tags.items()})
    for item in goods.launches:
        assert same.priced(DAY, item, 0, hunter) == pytest.approx(goods.at_usual)
    cut = goods.priced(DAY, item, 1_000, hunter) / goods.priced(DAY, item, 0, hunter)
    assert cut > 1


def _one_shoe(before: float, after: float, share: float, at: float = 1.0) -> float:
    """How many times as many buy, in a shop with one shoe that goes from one wish to another."""
    row = next(row for row in catalog(42, business(42, 0), DAY) if row.launch <= DAY)

    def chance(now: float) -> float:
        offers = prepare(
            42,
            business(42, 0),
            DAY,
            (row,),
            Preferences(0.01, 0, 0.75, 0.5),
            priced=lambda item, off, hunter: now,
            plain=lambda item, hunter: before,
            new_buyers=share,
            at_usual=at,
        )
        return offers.menus[row.size_index].conversion

    return chance(after) / chance(before)


@pytest.mark.parametrize("share", [0.45, 0.75, 1.0])
def test_dearer_than_elsewhere_every_buyer_counts_and_cheaper_only_a_share(share: float) -> None:
    assert _one_shoe(0.5, 0.8, share) == pytest.approx(0.8 / 0.5)
    assert _one_shoe(0.8, 0.5, share) == pytest.approx(0.5 / 0.8)
    assert _one_shoe(1.5, 2.5, share) == pytest.approx((2.5 / 1.5) ** share)
    assert _one_shoe(2.5, 1.5, share) == pytest.approx((1.5 / 2.5) ** share)
    # Over the line in one step is the two parts one after the other.
    assert _one_shoe(2.0, 0.5, share) == pytest.approx(0.5 * 0.5**share)
    assert _one_shoe(0.5, 2.0, share) == pytest.approx(2.0 * 2.0**share)
    # And the line is where it is said to be.
    assert _one_shoe(0.5, 0.8, share, at=0.5) == pytest.approx((0.8 / 0.5) ** share)


def test_no_round_of_changes_brings_a_buyer_more() -> None:
    wishes = (0.3, 0.9, 1.0, 1.2, 2.6)
    for one, two, three in product(wishes, repeat=3):
        way_round = _one_shoe(one, two, 0.6) * _one_shoe(two, three, 0.6)
        assert way_round == pytest.approx(_one_shoe(one, three, 0.6))


@pytest.mark.parametrize("policy", [PLAIN, HUNTER])
def test_a_tag_put_up_and_marked_back_down_sells_as_before(policy: Preferences) -> None:
    goods, rows = _shop(0)
    raised, _ = _shop(0, price_level=1.25)
    for (one, before), (two, after) in zip(
        _menu(goods, rows, policy), _menu(raised, rows, policy, off=2_000), strict=True
    ):
        assert two == pytest.approx(one)
        assert after == pytest.approx(before)


@pytest.mark.parametrize("policy", [PLAIN, HUNTER])
def test_a_hundred_times_the_price_leaves_nobody(policy: Preferences) -> None:
    goods, rows = _shop(0, price_level=100.0)
    assert all(chance == 0 or chance < 1e-9 for chance, _ in _menu(goods, rows, policy))


def _reaction(goods: Goods) -> float:
    """By how many per cent fewer the shop has at a price one per cent higher, all its shoes."""
    line, share = goods.at_usual, goods.rule.new_buyers

    def brings(wish: float) -> float:
        return wish if wish <= line else line * (wish / line) ** share

    def shop(level: float) -> float:
        wishes = (
            price_factor(goods.rule, goods.tags[style] * level, goods.usual(style, DAY))
            for style, _ in goods.launches
        )
        return sum(brings(wish / goods.at_first) for wish in wishes)

    return -(log(shop(1.005)) - log(shop(0.995))) / 0.01


def test_a_dear_shop_loses_more_by_a_higher_price_than_a_cheap_one() -> None:
    """The same shoppers and the same goods, in shops that ask 1.6 to 3.2 times the cost."""
    found = []
    for markup in (1.6, TRADE_MARKUP, 3.2):
        drawn, _ = _shop(0)
        tags = {style: round(cost * markup) for style, cost in drawn.costs.items()}
        elsewhere = prices_elsewhere(42, "store-0", drawn.costs, tags)
        goods = Goods(
            **{
                name: getattr(drawn, name)
                for name in ("seed", "region", "rule", "kinds", "launches", "begins", "costs")
            },
            tags=tags,
            elsewhere=elsewhere,
        )
        found.append(_reaction(goods))
    cheap, middle, dear = found
    assert cheap < middle < dear
    rule = goods.rule
    assert cheap >= rule.elasticity * rule.new_buyers * 0.99
    assert dear > 1.2 * cheap


def test_the_line_goes_with_what_the_tag_alone_does() -> None:
    row = next(row for row in catalog(42, business(42, 0), DAY) if row.launch <= DAY)
    given = {"priced": lambda item, off, hunter: 1.0, "plain": lambda item, hunter: 1.0}
    with pytest.raises(ValueError, match="at_usual"):
        prepare(42, business(42, 0), DAY, (row,), PLAIN, at_usual=1.0)
    with pytest.raises(ValueError, match="at_usual"):
        prepare(42, business(42, 0), DAY, (row,), PLAIN, **given, new_buyers=0.6, at_usual=0.0)


def test_each_kind_of_shopper_has_the_same_line() -> None:
    goods, rows = _shop(0, price_level=0.9)
    store = business(42, 0)
    given = {
        "priced": partial(goods.priced, DAY),
        "plain": partial(goods.plain, DAY),
        "new_buyers": goods.rule.new_buyers,
        "at_usual": goods.at_usual,
    }
    both = prepare_kinds(42, store, DAY, rows, {"a": PLAIN, "b": HUNTER}, **given)
    for name, policy in (("a", PLAIN), ("b", HUNTER)):
        assert both[name].menus == prepare(42, store, DAY, rows, policy, **given).menus


# Two shoes of one size: what each is wanted, as drawn and now, by a shopper and by a hunter.
TWO = [row for row in catalog(42, business(42, 0), DAY) if row.launch <= DAY]
TWO = next(
    (one, two)
    for one in TWO
    for two in TWO
    if (one.size_index, one.style_id) < (two.size_index, two.style_id)
    and one.size_index == two.size_index
)


def _two(now: dict[bool, tuple], drawn: dict[bool, tuple], hunter: bool, **given: float) -> object:
    items = [(row.style_id, row.color) for row in TWO]
    policy = Preferences(0.01, 0, 0.75, 0.5, comes_for_the_price=hunter)
    return prepare(
        42,
        business(42, 0),
        DAY,
        TWO,
        policy,
        priced=lambda item, off, hunter: now[hunter][items.index(item)],
        plain=lambda item, hunter: drawn[hunter][items.index(item)],
        **given,
    ).menus[TWO[0].size_index]


@pytest.mark.parametrize("hunter", [False, True])
def test_the_chance_of_a_shop_as_it_was_drawn_is_the_one_it_had_without_a_line(
    hunter: bool,
) -> None:
    drawn = {False: (0.7, 1.6), True: (0.4, 2.2)}
    without = _two(drawn, drawn, hunter, new_buyers=0.6)
    assert _two(drawn, drawn, hunter, new_buyers=0.6, at_usual=1.0) == without


@pytest.mark.parametrize("hunter", [False, True])
def test_a_dearer_shoe_loses_its_own_wish_and_the_shop_what_is_not_moved(hunter: bool) -> None:
    drawn = {False: (0.7, 1.6), True: (0.4, 2.2)}
    now = {False: (0.7, 1.2), True: (0.4, 1.3)}
    before = _two(drawn, drawn, hunter, new_buyers=0.6, at_usual=1.0)
    after = _two(now, drawn, hunter, new_buyers=0.6, at_usual=1.0)

    def wants(menu: object) -> list[float]:
        first, both = menu.cumulative
        return [first, both - first]

    (one, two), (same, less) = wants(before), wants(after)
    was, is_now = drawn[hunter][1], now[hunter][1]
    assert same == pytest.approx(one)
    assert less == pytest.approx(two * is_now / was)
    # The second shoe is cheaper than elsewhere both times, so six in ten of its loss go away.
    second = two / was
    there = one + second * is_now**0.6
    assert after.conversion / before.conversion == pytest.approx(there / (one + second * was**0.6))
