"""Shoppers who mind what a shoe costs (world/price_sense.py)."""

from dataclasses import replace
from datetime import date

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare_kinds
from jambo_ml.simulate.world.price_sense import (
    ELASTICITY,
    MOST_TIMES,
    NEW_BUYERS,
    PriceSense,
    price_sense,
)
from jambo_ml.simulate.world.shopper import Preferences

SENSE = PriceSense(elasticity=2.0, hunter_times=1.5)
# The same shoppers, of whom six in ten won by a cheaper shoe are new to the shop's till.
SHARED = replace(SENSE, new_buyers=0.6)
DAY = date(2026, 1, 5)
STORE = replace(business(42, 0), store_id="prices")
# Only what is on the shelves that day: a shoe that is not out yet is on no menu.
ROWS = tuple(row for row in catalog(42, STORE, DAY, None) if row.launch <= DAY)
POLICY = Preferences(0.2, 1.0, 0.5, 0.1)


def expected(sense: PriceSense, percent: dict[str, int]) -> dict[str, float]:
    """Of every shoe, how many of a hundred visitors would ask for it first, at these prices.

    percent has what is asked for a shoe as a percentage of its usual price. Worked out from the
    menus, so no luck is in it.
    """
    asked = {
        row.variant_id: (row.price_cents, row.price_cents * percent.get(row.variant_id, 100) // 100)
        for row in ROWS
    }
    offers = prepare_kinds(42, STORE, DAY, ROWS, {"a": POLICY}, price_sense=sense, asked=asked)["a"]
    sizes = sum(offers.sizes)
    out = {}
    for share, menu in zip(offers.sizes, offers.menus, strict=True):
        scores = menu.wanted()
        total = sum(score for _, score in scores)
        for name, score in scores:
            out[name] = 100 * share / sizes * menu.conversion * score / total
    return out


def some_and_the_rest() -> tuple[list[str], list[str]]:
    """Every other style of the shop, and the rest."""
    styles = sorted({row.style_id for row in ROWS})
    some = set(styles[::2])
    return (
        [row.variant_id for row in ROWS if row.style_id in some],
        [row.variant_id for row in ROWS if row.style_id not in some],
    )


def test_a_shoe_at_its_usual_price_is_wanted_exactly_as_much() -> None:
    assert SENSE.times(9999, 9999) == 1.0
    assert SENSE.times(9999, 9999, hunter=True) == 1.0


def test_a_cheaper_shoe_is_wanted_more_and_a_dearer_one_less() -> None:
    assert SENSE.times(10_000, 8_000) == pytest.approx(1.5625)
    # Dearer than usual the power is times the ratio: 1.2 to the power of minus 2.4.
    assert SENSE.times(10_000, 12_000) == pytest.approx(1.2**-2.4)
    cheaper = [
        SENSE.times(10_000, cents)
        for cents in (40_000, 20_000, 12_000, 10_001, 10_000, 9_999, 9_000, 7_000, 5_000)
    ]
    assert cheaper == sorted(cheaper)
    assert len(set(cheaper)) == len(cheaper)


def test_a_cent_either_side_of_the_usual_price_moves_the_wish_alike() -> None:
    """The two sides meet without a step or a corner, so a cent up is not a cliff."""
    up = 1 - SENSE.times(1_000_000, 1_000_100)
    down = SENSE.times(1_000_000, 999_900) - 1
    assert up == pytest.approx(down, rel=1e-3)
    assert up == pytest.approx(2.0 * 1e-4, rel=1e-3)


@pytest.mark.parametrize("elasticity", [ELASTICITY[0], ELASTICITY[2], ELASTICITY[1]])
@pytest.mark.parametrize("hunter", [False, True])
def test_nothing_is_won_by_asking_far_too_much(elasticity: float, hunter: bool) -> None:
    """Twice the price never takes in more money, and from there every rise takes in less.

    The rule this replaced fell by one power all the way and stopped at a twelfth, so a shop
    whose shoppers hardly minded took in more at twenty times the price.
    """
    sense = PriceSense(elasticity=elasticity, hunter_times=1.5)
    usual = 10_000
    takings = [
        times * sense.times(usual, int(usual * times), hunter=hunter)
        for times in (2, 3, 5, 10, 20, 100, 10_000)
    ]
    assert takings[0] <= 1.0
    assert takings == sorted(takings, reverse=True)
    assert takings[2] < 0.01
    assert takings[-1] == 0.0


@pytest.mark.parametrize("elasticity", [ELASTICITY[0], ELASTICITY[2], ELASTICITY[1]])
def test_a_tag_put_up_and_marked_back_down_sells_no_more(elasticity: float) -> None:
    """Only the price asked counts: no pump of money in a higher tag and a bigger cut."""
    sense = PriceSense(elasticity=elasticity, hunter_times=1.5)
    assert sense.times(10_000, round(12_500 * 0.8)) == 1.0


def test_a_bargain_hunter_reacts_more_both_ways() -> None:
    assert SENSE.times(10_000, 7_000, hunter=True) > SENSE.times(10_000, 7_000)
    assert SENSE.times(10_000, 13_000, hunter=True) < SENSE.times(10_000, 13_000)


def test_a_price_that_no_shop_sets_moves_nobody_beyond_the_cap() -> None:
    assert SENSE.times(10_000, 1) == MOST_TIMES
    assert SENSE.times(10_000, 0) == MOST_TIMES
    assert SENSE.times(100, 1_000_000) == 0.0


def test_at_the_usual_prices_the_share_of_new_buyers_changes_nothing() -> None:
    assert expected(SHARED, {}) == expected(SENSE, {})


def test_a_cheaper_shoe_takes_buyers_from_the_shoes_beside_it() -> None:
    cut, rest = some_and_the_rest()
    off = dict.fromkeys(cut, 60)
    usual, after = expected(SHARED, {}), expected(SHARED, off)
    alone = expected(SENSE, off)
    # As the rule was first written the rest sold what it had sold, to the last pair.
    assert sum(alone[name] for name in rest) == pytest.approx(sum(usual[name] for name in rest))
    # Now it loses, the cheaper shoes still win, and the shop sells more than before.
    assert sum(after[name] for name in rest) < 0.9 * sum(usual[name] for name in rest)
    assert sum(after[name] for name in cut) > 1.5 * sum(usual[name] for name in cut)
    assert sum(usual.values()) < sum(after.values()) < sum(alone.values())


def test_of_what_one_cheaper_style_wins_the_drawn_share_is_new() -> None:
    # One style of many, as in the studies the share is taken from. The less of the shop a style
    # is, the nearer to the drawn share: a style that is most of what its size has to offer has
    # few shoes beside it to take from.
    usual = expected(SHARED, {})
    asked_for = {
        style: sum(usual[row.variant_id] for row in ROWS if row.style_id == style)
        for style in sorted({row.style_id for row in ROWS})
    }
    new_of = {}
    for style in asked_for:
        cut = [row.variant_id for row in ROWS if row.style_id == style]
        after = expected(SHARED, dict.fromkeys(cut, 80))
        won = sum(after[name] - usual[name] for name in cut)
        new_of[style] = (sum(after.values()) - sum(usual.values())) / won
        assert SHARED.new_buyers < new_of[style] < 1
    least = min(asked_for, key=asked_for.__getitem__)
    most = max(asked_for, key=asked_for.__getitem__)
    assert new_of[least] < SHARED.new_buyers + 0.05 < new_of[most]


def test_a_dearer_shoe_sends_some_of_its_shoppers_to_the_next_one() -> None:
    dear, rest = some_and_the_rest()
    up = dict.fromkeys(dear, 115)
    usual, after = expected(SHARED, {}), expected(SHARED, up)
    alone = expected(SENSE, up)
    assert sum(after[name] for name in rest) > 1.02 * sum(usual[name] for name in rest)
    assert sum(after[name] for name in dear) < sum(alone[name] for name in dear)
    assert sum(after.values()) < sum(usual.values())


@pytest.mark.parametrize("percent", [105, 115, 150, 300])
def test_a_shop_that_raises_every_price_loses_what_it_lost_before(percent: int) -> None:
    up = {row.variant_id: percent for row in ROWS}
    after, alone = expected(SHARED, up), expected(SENSE, up)
    # Whole cents make the rise a hair different from shoe to shoe.
    assert after == pytest.approx(alone, rel=1e-3)


@pytest.mark.parametrize("percent", [90, 70, 50])
def test_a_sale_on_everything_wins_less_than_its_parts(percent: int) -> None:
    off = {row.variant_id: percent for row in ROWS}
    usual, after, alone = expected(SHARED, {}), expected(SHARED, off), expected(SENSE, off)
    assert sum(usual.values()) < sum(after.values()) < sum(alone.values())


def test_a_shop_draws_its_own_sense_and_always_the_same() -> None:
    drawn = [price_sense(42, f"store-{n}") for n in range(300)]
    assert drawn[0] == price_sense(42, "store-0")
    assert len({one.elasticity for one in drawn}) > 250
    least, most, _ = ELASTICITY
    assert all(least <= one.elasticity <= most for one in drawn)
    # Most shops are near the likeliest, and both ends happen.
    assert least >= 1.0
    assert sum(one.elasticity < 1.4 for one in drawn) > 10
    assert sum(one.elasticity > 2.6 for one in drawn) > 10
    assert all(NEW_BUYERS[0] <= one.new_buyers <= NEW_BUYERS[1] for one in drawn)
    assert len({one.new_buyers for one in drawn}) > 250
    assert 0 < NEW_BUYERS[0] < NEW_BUYERS[1] < 1


@pytest.mark.parametrize("bad", [(0, 100), (100, -1), (100.0, 100), (100, 99.5)])
def test_a_price_that_is_none_is_refused(bad: tuple[object, object]) -> None:
    with pytest.raises(ValueError):
        SENSE.times(*bad)  # type: ignore[arg-type]


def test_an_impossible_sense_is_refused() -> None:
    for elasticity, hunter in ((-0.1, 1.5), (2.0, 0.9), (float("nan"), 1.5), (2, 1.5)):
        with pytest.raises(ValueError):
            PriceSense(elasticity, hunter)  # type: ignore[arg-type]
    for new_buyers in (0.0, -0.5, 1.01, float("nan")):
        with pytest.raises(ValueError):
            PriceSense(2.0, 1.5, new_buyers)
    with pytest.raises(ValueError):
        price_sense(42, " ")
