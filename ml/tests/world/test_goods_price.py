"""What a price does to how many ask (world/goods.py): the tag and the markdown as one price."""

import math
from datetime import date
from functools import partial

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare
from jambo_ml.simulate.world.goods import (
    BARGAIN,
    ELASTICITY,
    HUNTER,
    MOST,
    NEW_BUYERS,
    Goods,
    GoodsRule,
    asked_factor,
    goods_of,
    goods_rule,
    price_factor,
)
from jambo_ml.simulate.world.shopper import Preferences

DAY = date(2026, 1, 5)
STORE = business(42, 0)
ROWS = tuple(v for v in catalog(42, STORE, DAY) if v.launch <= DAY)
ITEMS = sorted({(v.style_id, v.color) for v in ROWS})
# Somebody whom a discount moves a lot by the older rule, and somebody whom it does not move.
KEEN = Preferences(0.45, 4, 0.75, 0.5, comes_for_the_price=True)
PLAIN = Preferences(0.45, 0, 0.75, 0.5)

RULES = [
    GoodsRule(elasticity=e, bargain=b, weather=0.1, a_year_later=0.6, hunter=h)
    for e in ELASTICITY
    for b in BARGAIN
    for h in HUNTER
]


def _goods(price_level: float = 1.0) -> Goods:
    return goods_of(
        42,
        STORE,
        ROWS,
        None,
        DAY,
        {},
        price_level=price_level,
        prices_matter=True,
        appeal=dict.fromkeys(ITEMS, 1.0),
    )


@pytest.mark.parametrize("rule", RULES)
def test_the_usual_price_is_asked_for_as_often_as_ever(rule: GoodsRule) -> None:
    assert price_factor(rule, 9_999, 9_999) == 1.0
    assert asked_factor(rule, 9_999, 9_999, 0) == 1.0


@pytest.mark.parametrize("rule", RULES)
def test_a_cent_either_side_of_the_usual_price_moves_the_wish_alike(rule: GoodsRule) -> None:
    up = 1 - price_factor(rule, 1_000_100, 1_000_000)
    down = price_factor(rule, 999_900, 1_000_000) - 1
    assert up == pytest.approx(down, rel=1e-3)
    assert up == pytest.approx(rule.elasticity * 1e-4, rel=1e-3)


@pytest.mark.parametrize("rule", RULES)
def test_a_dearer_price_is_never_asked_for_more(rule: GoodsRule) -> None:
    prices = (2_000, 5_000, 8_000, 9_999, 10_000, 10_001, 12_000, 15_000, 20_000, 40_000)
    asked = [price_factor(rule, cents, 10_000) for cents in prices]
    assert asked == sorted(asked, reverse=True)
    assert asked[0] <= MOST


@pytest.mark.parametrize("rule", RULES)
def test_nothing_is_won_by_asking_far_too_much(rule: GoodsRule) -> None:
    """From twice the price on, every rise takes in less money, and in the end nothing.

    With a least share of shoppers whom no price sends away, a shop at a hundred times its prices
    took in twice the money.
    """
    takings = [
        times * price_factor(rule, 10_000 * times, 10_000)
        for times in (2, 3, 5, 10, 20, 100, 10_000)
    ]
    assert takings[0] <= 1.0
    assert takings == sorted(takings, reverse=True)
    assert takings[2] < 0.01
    assert takings[-1] == 0.0


@pytest.mark.parametrize("rule", RULES)
@pytest.mark.parametrize("up", [1.1, 1.25, 1.5, 2.0, 4.0])
def test_a_tag_put_up_and_marked_back_down_sells_no_more(rule: GoodsRule, up: float) -> None:
    off = round((1 - 1 / up) * 10_000)
    assert asked_factor(rule, 10_000 * up, 10_000, off) == pytest.approx(1.0, abs=2e-3)
    # And a tag that stays above the usual price after the cut is no bargain at all.
    part = off // 2
    left = 10_000 * up * (1 - part / 10_000)
    assert asked_factor(rule, 10_000 * up, 10_000, part) == price_factor(rule, left, 10_000)
    assert asked_factor(rule, 10_000 * up, 10_000, part) < 1.0


@pytest.mark.parametrize("rule", RULES)
def test_a_markdown_from_the_usual_tag_is_a_bargain(rule: GoodsRule) -> None:
    for off in (1_000, 2_500, 5_000):
        left = 1 - off / 10_000
        expected = min(MOST, left ** -(rule.elasticity * rule.bargain))
        assert asked_factor(rule, 10_000, 10_000, off) == pytest.approx(expected)
        assert asked_factor(rule, 10_000, 10_000, off) >= price_factor(rule, 10_000 * left, 10_000)


@pytest.mark.parametrize("rule", RULES)
def test_a_bargain_hunter_minds_the_price_more_both_ways(rule: GoodsRule) -> None:
    assert asked_factor(rule, 10_000, 10_000, 0, hunter=True) == 1.0
    assert price_factor(rule, 13_000, 10_000, True) < price_factor(rule, 13_000, 10_000)
    assert price_factor(rule, 9_000, 10_000, True) > price_factor(rule, 9_000, 10_000)
    assert asked_factor(rule, 10_000, 10_000, 1_000, hunter=True) > asked_factor(
        rule, 10_000, 10_000, 1_000
    )
    # And the tag trick pays as little with them.
    assert asked_factor(rule, 12_500, 10_000, 2_000, hunter=True) == pytest.approx(1.0)
    assert asked_factor(rule, 10_000, 8_000, 2_000, 8_000, hunter=True) == pytest.approx(1.0)


@pytest.mark.parametrize("rule", RULES)
def test_a_cut_that_takes_a_raised_tag_back_is_no_bargain(rule: GoodsRule) -> None:
    """A shoe the shop is known to sell below the usual price: up a quarter, a fifth off."""
    known = 8_000
    plain = asked_factor(rule, known, 10_000, 0, known)
    assert asked_factor(rule, known * 1.25, 10_000, 2_000, known) == pytest.approx(plain)
    # A real cut from the tag they know is a bargain.
    assert asked_factor(rule, known, 10_000, 2_000, known) >= price_factor(rule, 6_400, 10_000)


@pytest.mark.parametrize("rule", RULES)
def test_a_sign_with_next_to_nothing_off_moves_next_to_nobody(rule: GoodsRule) -> None:
    """The bargain is the cut's own part of the way down, not all of a tag that was low anyway."""
    for tag in (6_000, 8_000, 10_000, 13_000):
        plain = asked_factor(rule, tag, 10_000, 0)
        signed = asked_factor(rule, tag, 10_000, 1)
        assert plain <= signed <= plain * 1.001


@pytest.mark.parametrize("rule", RULES)
def test_more_off_is_never_asked_for_less(rule: GoodsRule) -> None:
    for tag in (7_000, 10_000, 14_000, 30_000):
        asked = [asked_factor(rule, tag, 10_000, off) for off in range(0, 10_001, 250)]
        assert asked == sorted(asked)


def test_a_hunter_who_minds_less_than_the_others_is_refused() -> None:
    with pytest.raises(ValueError):
        GoodsRule(elasticity=2.0, bargain=1.2, weather=0.1, a_year_later=0.6, hunter=0.9)


def test_an_impossible_price_or_discount_is_refused() -> None:
    rule = RULES[0]
    for price, usual in ((0, 100), (100, 0), (-1, 100)):
        with pytest.raises(ValueError):
            price_factor(rule, price, usual)
    for off in (-1, 10_001, 0.5):
        with pytest.raises(ValueError):
            asked_factor(rule, 100, 100, off)  # type: ignore[arg-type]


def test_a_shop_draws_its_own_rule_within_the_ranges() -> None:
    drawn = [goods_rule(42, f"store-{n}") for n in range(300)]
    assert drawn[0] == goods_rule(42, "store-0")
    assert all(ELASTICITY[0] <= one.elasticity <= ELASTICITY[1] for one in drawn)
    assert all(BARGAIN[0] <= one.bargain <= BARGAIN[1] for one in drawn)
    assert all(HUNTER[0] <= one.hunter <= HUNTER[1] for one in drawn)
    assert len({one.elasticity for one in drawn}) > 250


def test_the_shop_as_it_was_drawn_has_the_shoppers_its_own_prices_bring() -> None:
    goods = _goods()
    asked = [goods.priced(DAY, item, 0) for item in ITEMS]
    assert sum(asked) / len(asked) == pytest.approx(1.0)
    # A style tagged above the shop's usual markup is asked for less than one below it.
    by_markup = sorted(ITEMS, key=lambda item: goods.tags[item[0]] / goods.costs[item[0]])
    assert goods.priced(DAY, by_markup[0], 0) >= goods.priced(DAY, by_markup[-1], 0)


@pytest.mark.parametrize("policy", [KEEN, PLAIN])
def test_every_kind_of_shopper_meets_the_same_shop_after_the_tag_trick(policy: Preferences) -> None:
    """All tags up by a quarter and everything a fifth off: the menus are those of the usual day.

    Before, the tag and the markdown were two rules, and for a shopper whom a discount moved a lot
    the older rule of discounts came on top. So the trick sold more.
    """
    usual, dearer = _goods(), _goods(1.25)
    everything = {v.variant_id: 2_000 for v in ROWS}
    plain = prepare(
        42, STORE, DAY, ROWS, policy, draws=usual.draws(DAY), priced=partial(usual.priced, DAY)
    )
    trick = prepare(
        42,
        STORE,
        DAY,
        ROWS,
        policy,
        discounts=everything,
        draws=dearer.draws(DAY),
        priced=partial(dearer.priced, DAY),
    )
    for one, other in zip(plain.menus, trick.menus, strict=True):
        assert one.ids == other.ids
        assert other.conversion == pytest.approx(one.conversion, rel=1e-9)
        assert other.cumulative == pytest.approx(one.cumulative, rel=1e-9)


@pytest.mark.parametrize("policy", [KEEN, PLAIN])
def test_every_price_times_twenty_leaves_nobody_asking(policy: Preferences) -> None:
    absurd = _goods(20.0)
    menus = prepare(
        42, STORE, DAY, ROWS, policy, draws=absurd.draws(DAY), priced=partial(absurd.priced, DAY)
    ).menus
    assert all(menu.conversion < 1e-9 for menu in menus)


# --- One shoe takes a sale from another (NEW_BUYERS) ---


def _asked_for(
    goods: Goods, off: dict[str, int], share: float | None, at_usual: float | None = None
) -> dict[str, float]:
    """Of every shoe, how many of a hundred visitors ask for it first. No luck is in it."""
    more = {} if share is None else {"plain": partial(goods.plain, DAY), "new_buyers": share}
    if at_usual is not None:
        more["at_usual"] = at_usual
    offers = prepare(
        42,
        STORE,
        DAY,
        ROWS,
        PLAIN,
        discounts=off,
        draws=goods.draws(DAY),
        priced=partial(goods.priced, DAY),
        **more,
    )
    out = {}
    for size, menu in zip(offers.sizes, offers.menus, strict=True):
        scores = menu.wanted()
        total = sum(score for _, score in scores)
        for name, score in scores:
            out[name] = 100 * size / sum(offers.sizes) * menu.conversion * score / total
    return out


def _some_and_the_rest() -> tuple[list[str], list[str]]:
    some = set(sorted({v.style_id for v in ROWS})[::2])
    return (
        [v.variant_id for v in ROWS if v.style_id in some],
        [v.variant_id for v in ROWS if v.style_id not in some],
    )


def test_the_shop_as_it_was_drawn_is_not_touched_by_the_share_of_new_buyers() -> None:
    goods = _goods()
    assert _asked_for(goods, {}, 0.6) == _asked_for(goods, {}, None)
    assert _asked_for(goods, {}, 1.0) == _asked_for(goods, {}, None)


def test_a_marked_down_shoe_takes_buyers_from_the_shoes_beside_it() -> None:
    goods = _goods()
    cut, rest = _some_and_the_rest()
    off = dict.fromkeys(cut, 3_000)
    usual, alone, after = (
        _asked_for(goods, {}, None),
        _asked_for(goods, off, None),
        _asked_for(goods, off, 0.6),
    )

    def of(found: dict[str, float], names: list[str]) -> float:
        return sum(found[name] for name in names)

    # As the rule was first written the full-price rest sold what it had sold.
    assert of(alone, rest) == pytest.approx(of(usual, rest))
    # Now it loses, the marked-down shoes still win, and the shop sells more, by less than before.
    assert of(after, rest) < 0.98 * of(usual, rest)
    assert of(after, cut) > 1.2 * of(usual, cut)
    assert sum(usual.values()) < sum(after.values()) < sum(alone.values())


def test_a_dearer_shop_loses_less_than_its_parts() -> None:
    usual, dear = _goods(), _goods(1.15)
    before = sum(_asked_for(usual, {}, None).values())
    alone = sum(_asked_for(dear, {}, None).values())
    after = sum(_asked_for(dear, {}, 0.6).values())
    # The mirror of a sale on everything: what one shoe loses alone is not what the shop loses.
    assert alone < after < before


@pytest.mark.parametrize("level", [0.9, 0.98, 1.02, 1.1])
def test_dearer_and_cheaper_move_the_shop_by_the_same_share_of_what_the_tag_does(
    level: float,
) -> None:
    """No kink at the shop's own tags: the share is the same on the way up and on the way down."""
    before = sum(_asked_for(_goods(), {}, 0.6).values())
    alone = sum(_asked_for(_goods(level), {}, None).values())
    after = sum(_asked_for(_goods(level), {}, 0.6).values())
    assert (after > before) == (level < 1)
    assert math.log(after / before) == pytest.approx(0.6 * math.log(alone / before), rel=0.03)


def test_a_dearer_shoe_sends_some_of_its_buyers_to_the_shoes_beside_it() -> None:
    # Every tag a quarter up and a fifth off the rest again: only the first half is dearer.
    usual, dear = _goods(), _goods(1.25)
    up, rest = _some_and_the_rest()
    off = dict.fromkeys(rest, 2_000)
    before, alone, after = (
        _asked_for(usual, {}, None),
        _asked_for(dear, off, None),
        _asked_for(dear, off, 0.6),
    )

    def of(found: dict[str, float], names: list[str]) -> float:
        return sum(found[name] for name in names)

    # As the rule was first written the rest sold what it had sold.
    assert of(alone, rest) == pytest.approx(of(before, rest))
    # Now it wins some of those the dearer shoes lose, and the shop loses fewer than they do.
    assert of(after, rest) > 1.02 * of(before, rest)
    assert of(after, up) < of(before, up)
    assert sum(alone.values()) < sum(after.values()) < sum(before.values())
    # One shoe's own price does to it about what the plain rule says, dearer as cheaper.
    assert of(after, up) == pytest.approx(of(alone, up), rel=0.2)


def test_a_sale_on_everything_wins_less_than_its_parts() -> None:
    goods = _goods()
    off = {v.variant_id: 3_000 for v in ROWS}
    usual = sum(_asked_for(goods, {}, None).values())
    alone = sum(_asked_for(goods, off, None).values())
    after = sum(_asked_for(goods, off, 0.6).values())
    assert usual < after < alone


def test_the_tag_trick_still_wins_nothing_with_shoes_that_take_from_each_other() -> None:
    usual, dearer = _goods(), _goods(1.25)
    everything = {v.variant_id: 2_000 for v in ROWS}
    plain, trick = _asked_for(usual, {}, 0.6), _asked_for(dearer, everything, 0.6)
    assert trick == pytest.approx(plain, rel=1e-9)


# --- The kink is at the usual price, what a shoe costs elsewhere (at_usual) ---


def _dear_and_cheap(goods: Goods) -> tuple[list[str], list[str]]:
    """The sizes of the shoes this shop tags above the usual price, and of those below it."""
    dear = [v for v in ROWS if goods.plain(DAY, (v.style_id, v.color)) < 0.97 * goods.at_usual]
    cheap = [v for v in ROWS if goods.plain(DAY, (v.style_id, v.color)) > 1.4 * goods.at_usual]
    assert len({v.style_id for v in dear}) >= 3 and len({v.style_id for v in cheap}) >= 3
    return [v.variant_id for v in dear], [v.variant_id for v in cheap]


@pytest.mark.parametrize("level", [0.85, 1.0, 1.15])
def test_far_above_the_usual_price_the_whole_reaction_counts(level: float) -> None:
    """A usual price nobody comes near: every buyer lost or won was lost or won for the shop."""
    goods = _goods(level)
    off = dict.fromkeys(_some_and_the_rest()[0], 3_000)
    alone, market = _asked_for(goods, off, None), _asked_for(goods, off, 0.6, at_usual=1e9)
    assert sum(market.values()) == pytest.approx(sum(alone.values()), rel=1e-9)


@pytest.mark.parametrize("level", [0.85, 1.0, 1.15])
def test_far_below_the_usual_price_only_the_share_that_is_new_counts(level: float) -> None:
    goods = _goods(level)
    off = dict.fromkeys(_some_and_the_rest()[0], 3_000)
    assert _asked_for(goods, off, 0.6, at_usual=1e-9) == pytest.approx(
        _asked_for(goods, off, 0.6), rel=1e-9
    )


def test_a_cut_on_shoes_cheaper_than_elsewhere_is_what_it_was() -> None:
    goods = _goods()
    _, cheap = _dear_and_cheap(goods)
    off = dict.fromkeys(cheap, 2_000)
    assert _asked_for(goods, off, 0.6, at_usual=goods.at_usual) == pytest.approx(
        _asked_for(goods, off, 0.6), rel=1e-9
    )


def test_a_cut_on_shoes_dearer_than_elsewhere_wins_the_shop_more() -> None:
    """They had gone elsewhere. A cut that only comes nearer to the usual price wins them all."""
    goods = _goods()
    dear, _ = _dear_and_cheap(goods)
    off = dict.fromkeys(dear, 200)  # two in a hundred: still above the usual price
    before = sum(_asked_for(goods, {}, 0.6).values())
    alone = sum(_asked_for(goods, off, None).values())
    share = sum(_asked_for(goods, off, 0.6).values())
    market = sum(_asked_for(goods, off, 0.6, at_usual=goods.at_usual).values())
    assert before < share < market
    # All of it: what the tag alone does to these shoes is what the shop wins.
    assert market - before == pytest.approx(alone - before, rel=0.02)


@pytest.mark.parametrize("level", [0.97, 1.03])
def test_a_whole_shop_moves_by_how_much_of_it_lies_on_each_side(level: float) -> None:
    """Between the share and the whole, up and down, for a shop with tags on both sides."""
    usual, moved = _goods(), _goods(level)
    before = sum(_asked_for(usual, {}, 0.6, at_usual=usual.at_usual).values())
    alone = sum(_asked_for(moved, {}, None).values())
    share = sum(_asked_for(moved, {}, 0.6).values())
    market = sum(_asked_for(moved, {}, 0.6, at_usual=moved.at_usual).values())
    assert abs(math.log(share / before)) < abs(math.log(market / before))
    assert abs(math.log(market / before)) < abs(math.log(alone / before))
    assert (market > before) == (level < 1)


def test_the_shop_as_it_was_drawn_is_not_touched_by_the_usual_price() -> None:
    goods = _goods()
    assert _asked_for(goods, {}, 0.6, at_usual=goods.at_usual) == _asked_for(goods, {}, None)


def test_the_tag_trick_wins_nothing_on_either_side_of_the_usual_price() -> None:
    usual, dearer = _goods(), _goods(1.25)
    everything = {v.variant_id: 2_000 for v in ROWS}
    plain = _asked_for(usual, {}, 0.6, at_usual=usual.at_usual)
    trick = _asked_for(dearer, everything, 0.6, at_usual=dearer.at_usual)
    assert trick == pytest.approx(plain, rel=1e-9)


def test_the_usual_price_goes_with_the_share() -> None:
    goods = _goods()
    with pytest.raises(ValueError, match="at_usual"):
        prepare(
            42, STORE, DAY, ROWS, PLAIN, priced=partial(goods.priced, DAY), at_usual=goods.at_usual
        )
    with pytest.raises(ValueError, match="at_usual"):
        _asked_for(goods, {}, 0.6, at_usual=0.0)


def test_the_share_goes_with_the_rule_that_says_what_the_tag_alone_does() -> None:
    goods = _goods()
    with pytest.raises(ValueError, match="go together"):
        prepare(42, STORE, DAY, ROWS, PLAIN, priced=partial(goods.priced, DAY), new_buyers=0.6)
    with pytest.raises(ValueError, match="share"):
        _asked_for(goods, {}, 0.0)
    with pytest.raises(ValueError):
        GoodsRule(elasticity=2.0, bargain=1.2, weather=0.1, a_year_later=0.6, new_buyers=1.2)
    drawn = [goods_rule(42, f"store-{n}").new_buyers for n in range(200)]
    assert all(NEW_BUYERS[0] <= one <= NEW_BUYERS[1] for one in drawn)
    assert len(set(drawn)) > 150
