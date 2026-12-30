"""An owner may go to the nearest number of boxes. Off, every buy is rounded up."""

from dataclasses import replace
from datetime import date, timedelta
from fractions import Fraction
from statistics import mean

import pytest

from jambo_ml.simulate.world.buying import Buyer, Line, plan
from jambo_ml.simulate.world.core_styles import SeasonBuy
from jambo_ml.simulate.world.merchant import Snapshot, Terms
from jambo_ml.simulate.world.nearest_box import nearest_boxes, one_more_share, takes_one_more

D = date(2026, 3, 1)
UP = Buyer(1, 0, 1, 0, launch_buffer_days=14, first_buy_by_sales=True)
NEAREST = replace(UP, nearest_box=0.0)
BOX = Terms(100, pack=12, minimum=12)
# One unit a week of the size.
SELLS = Line(Snapshot("s/old/x/8", D, 99, 0, 4, 0, 10**8, 28), Terms(100), at_most=0)


def bought(
    units: int, owner: Buyer, *, there: int | None = None, terms: Terms = BOX, style: str = "new"
) -> int:
    """What is ordered for a season that sells this many. there: it is an item that comes back."""
    line = Line(
        Snapshot(f"s/{style}/x/8", D, there or 0, 0, 0, 0, 10**8, 0),
        terms,
        announced_launch=D + timedelta(9) if there is None else None,
        season=SeasonBuy(D + timedelta(9), 7 * units, 1.0),
        out_of_season=there is not None,
        at_most=0,
    )
    made = plan(1, "s", D, [line, SELLS], owner, cash_cents=10**8, due_cents=0, reserved_cents=0)
    return sum(o.units for o in made.orders if o.variant_id == line.visible.variant_id)


@pytest.mark.parametrize(
    ("units", "up", "nearest"),
    [(1, 12, 12), (12, 12, 12), (14, 24, 12), (17, 24, 12), (18, 24, 24), (30, 36, 36)],
)
def test_fourteen_expected_and_twelve_in_the_box_is_one_box(
    units: int, up: int, nearest: int
) -> None:
    assert (bought(units, UP), bought(units, NEAREST)) == (up, nearest)
    # The same for a shoe that comes back and of which nothing is left.
    assert (bought(units, UP, there=0), bought(units, NEAREST, there=0)) == (up, nearest)


def test_what_the_owner_believes_of_a_shoe_comes_before_the_box() -> None:
    def first(belief: float) -> int:
        return replace(NEAREST, belief_pull=1.0).first_packs(
            belief, BOX, Fraction(14), one_more=False
        )

    # 14, 28 and 7 pairs.
    assert [first(belief) for belief in (1.0, 2.0, 0.5)] == [1, 2, 1]


def test_whoever_has_some_left_lets_a_small_rest_go() -> None:
    # Fourteen expected: with three there eleven are missing, and with nine only five.
    assert (bought(14, UP, there=3), bought(14, NEAREST, there=3)) == (24, 12)
    assert (bought(14, UP, there=9), bought(14, NEAREST, there=9)) == (24, 0)
    assert bought(14, NEAREST, there=14) == bought(14, NEAREST, there=20) == 0
    assert bought(14, NEAREST, there=3, terms=replace(BOX, minimum=36)) == 36


def test_by_the_piece_it_goes_to_the_nearest_piece() -> None:
    loose = Terms(100)
    assert bought(14, NEAREST, terms=loose) == 14
    assert bought(14, NEAREST, terms=replace(loose, minimum=20)) == 20


def everyday(owner: Buyer, styles: int = 400) -> list[int]:
    """First buys of 14 units that no season is due for."""
    lines = [
        Line(
            Snapshot(f"s/a{n}/x/8", D, 0, 0, 0, 0, 10**8, 0), BOX, announced_launch=D + timedelta(9)
        )
        for n in range(styles)
    ]
    owner = replace(owner, first_buy_by_sales=False, first_units=Fraction(14))
    made = plan(1, "s", D, lines, owner, cash_cents=10**8, due_cents=0, reserved_cents=0)
    return [order.units for order in made.orders]


def test_only_for_an_everyday_shoe_do_some_take_one_more() -> None:
    assert set(everyday(UP)) == {24}
    assert set(everyday(NEAREST)) == {12}
    some = everyday(replace(UP, nearest_box=0.2))
    assert set(some) == {12, 24} and some.count(24) / 400 == pytest.approx(0.2, abs=0.05)
    always = replace(UP, nearest_box=1)
    assert set(everyday(always)) == {24}
    assert bought(14, always) == 12


def test_all_sizes_of_a_shoe_are_rounded_the_same_way() -> None:
    owner = replace(UP, first_buy_by_sales=False, first_units=Fraction(14), nearest_box=0.5)
    lines = [
        Line(
            Snapshot(f"s/a{n}/x/{size}", D, 0, 0, 0, 0, 10**8, 0),
            BOX,
            announced_launch=D + timedelta(9),
        )
        for n in range(40)
        for size in range(5)
    ]
    made = plan(1, "s", D, lines, owner, cash_cents=10**8, due_cents=0, reserved_cents=0)
    by_shoe: dict[str, set[int]] = {}
    for order in made.orders:
        by_shoe.setdefault(order.variant_id.rpartition("/")[0], set()).add(order.units)
    assert all(len(units) == 1 for units in by_shoe.values())
    assert {24} in by_shoe.values() and {12} in by_shoe.values()


def test_an_owner_has_a_share_of_their_own() -> None:
    shares = [one_more_share(seed, f"store-{n}") for seed in range(10) for n in range(200)]
    assert 0 <= min(shares) < 0.005 and 0.195 < max(shares) <= 0.2
    assert mean(shares) == pytest.approx(0.1, abs=0.005)
    assert one_more_share(42, "store-1") == one_more_share(42, "store-1")
    assert one_more_share(42, "store-1") != one_more_share(7, "store-1")
    assert takes_one_more(42, "s/a/x", 1.0) and not takes_one_more(42, "s/a/x", 0.0)
    with pytest.raises(ValueError, match="missing store"):
        one_more_share(42, " ")


def test_half_a_box_is_a_box() -> None:
    assert [nearest_boxes(Fraction(n), 12) for n in (0, 5, 6, 17, 18, 30)] == [0, 0, 1, 1, 2, 3]


@pytest.mark.parametrize("wrong", [True, -0.1, 1.1, float("nan"), "0"])
def test_a_share_is_from_none_to_all(wrong: object) -> None:
    assert Buyer(1, 0, 1, 0).nearest_box is None
    with pytest.raises(ValueError, match="invalid buyer policy"):
        replace(UP, nearest_box=wrong)
