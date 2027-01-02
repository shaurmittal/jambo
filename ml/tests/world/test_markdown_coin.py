"""The coin for first markdowns (world/markdown_coin.py)."""

from datetime import date, timedelta

from jambo_ml.simulate.world.markdown_coin import WAITS, Toss, still_waits, tossed

DAY = date(2026, 3, 2)
SHOES = {f"{s}-{z}": (f"style-{s}", "red") for s in range(2000) for z in (8, 9)}


def test_half_of_the_shoes_keep_their_price() -> None:
    coins = tossed(5003, "s", DAY, dict.fromkeys(SHOES, 2000), SHOES, ())
    assert len(coins) == 2000  # one for a shoe and not one for a size
    assert 920 < sum(c.free_on is None for c in coins) < 1080
    assert {c.free_on for c in coins} == {None, DAY + WAITS}


def test_one_shoe_has_the_same_coin_whatever_else_is_cut() -> None:
    every = {c.style_id: c for c in tossed(5003, "s", DAY, dict.fromkeys(SHOES, 2000), SHOES, ())}
    for name in ("3-8", "4-9", "5-8"):
        (alone,) = tossed(5003, "s", DAY, {name: 2000}, SHOES, ())
        assert alone == every[alone.style_id]
    other = tossed(5003, "t", DAY, dict.fromkeys(SHOES, 2000), SHOES, ())
    same = sum(c == every[c.style_id] for c in other)
    assert 920 < same < 1080  # another shop has coins of its own


def test_no_coin_for_a_shoe_that_had_one_and_none_without_a_markdown() -> None:
    proposed = {"1-8": 2000, "1-9": 3000, "2-8": 0, "3-8": 1000}
    (coin,) = tossed(5003, "s", DAY, proposed, SHOES, {("style-3", "red")})
    assert (coin.style_id, coin.color, coin.bps) == ("style-1", "red", 3000)


def test_it_waits_thirteen_weeks_and_no_longer() -> None:
    coins = [Toss("a", "red", 2000, DAY + WAITS), Toss("b", "red", 2000, None)]
    assert still_waits(coins, DAY) == {("a", "red")}
    assert still_waits(coins, DAY + timedelta(90)) == {("a", "red")}
    assert still_waits(coins, DAY + timedelta(91)) == frozenset()
