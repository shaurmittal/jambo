"""The adviser's short list, and an owner who does with it as they like."""

from datetime import date, timedelta

from jambo_ml.simulate.world.adviser import LEAST_TRUST, Listener, Suggestion, suggest
from jambo_ml.simulate.world.buying import Line
from jambo_ml.simulate.world.merchant import Snapshot, Terms

TODAY = date(2026, 5, 1)
TERMS = Terms(5000, 1, 1, 7)
NINE, TEN = "shop/boot/black/9", "shop/boot/black/10"


def line(name: str, *, sold: int, there: int, days: int = 28, **more: object) -> Line:
    seen = Snapshot(
        variant_id=name,
        as_of=TODAY,
        recorded=there,
        on_order=0,
        sold_28d=sold,
        days_since_sale=2,
        budget_cents=10**9,
        in_stock_days_28d=days,
    )
    return Line(seen, TERMS, supplier_id="brand", **more)


def asked(
    *lines: Line,
    own: dict[str, int] | None = None,
    heard: dict[str, int] | None = None,
    left: dict[str, int] | None = None,
) -> dict[str, int]:
    names = [one.visible.variant_id for one in lines]
    found = suggest(
        lines,
        owner_orders=own or {},
        heard=heard or {},
        days_left=left or {},
        prices=dict.fromkeys(names, 12000),
    )
    return {one.variant_id: one.units for one in found}


def test_what_runs_out_is_suggested_and_what_is_there_is_not() -> None:
    assert asked(line(NINE, sold=8, there=0), line(TEN, sold=8, there=40)).keys() == {NINE}


def test_a_shelf_that_was_empty_half_the_time_means_twice_the_pace() -> None:
    full = asked(line(NINE, sold=8, there=0))
    half = asked(line(NINE, sold=8, there=0, days=14))
    assert half[NINE] > full[NINE]


def test_what_was_asked_for_on_empty_days_is_not_divided_by_the_days_in_stock() -> None:
    """3 sold in 4 days there and 9 asked for in 24 empty days is 12 in 28 days, not 3 a day."""
    short = line(NINE, sold=3, there=0, days=4)
    wanted = asked(short, heard={NINE: 9})[NINE]
    # The same shoe, had it been there all 28 days and sold all 12.
    assert wanted == asked(line(NINE, sold=12, there=0))[NINE]
    # Before, the 12 were divided by the week that 4 days count as: 48 in 28 days.
    assert wanted < asked(line(NINE, sold=48, there=0))[NINE]
    # What was heard never lowers a pace that the sales alone show.
    assert wanted >= asked(short)[NINE]


def test_a_notebook_can_speak_for_a_size_that_never_sold() -> None:
    silent = line(NINE, sold=0, there=0)
    assert asked(silent) == {}
    assert asked(silent, heard={NINE: 6}).keys() == {NINE}


def test_nothing_is_suggested_that_comes_when_the_season_is_over() -> None:
    assert asked(line(NINE, sold=8, there=0), left={NINE: 5}) == {}


def test_it_speaks_against_buying_more_of_what_lasts_for_months() -> None:
    assert asked(line(NINE, sold=1, there=30), own={NINE: 6}) == {NINE: 0}


def one(name: str) -> Suggestion:
    return Suggestion(name, 4, "will run out", 100.0)


def test_owners_do_all_four_things_and_a_skip_leaves_their_own_order() -> None:
    owner = Listener(42, "store-1")
    said = [owner.answers(one(f"v{n}"), TODAY, own=1) for n in range(400)]
    assert {advice.answer for advice in said} == {"approve", "edit", "put off", "skip"}
    assert all(advice.ordered == 1 for advice in said if advice.answer in ("skip", "put off"))
    assert not owner.wants_to_hear(
        next(advice.variant_id for advice in said if advice.answer == "skip"), TODAY
    )


def test_trust_follows_what_became_of_the_advice() -> None:
    later = TODAY + timedelta(days=40)
    for sold, better in ((3, True), (0, False)):
        owner = Listener(42, "store-1")
        before = owner.trust
        owner.ordered("v", 4, TODAY)
        owner.looks_back(later, {("v", TODAY): sold})
        assert (owner.trust > before) is better
        assert owner.due(later) == []


def test_one_unit_sold_of_a_large_order_is_a_disappointment() -> None:
    """Half of what was ordered on the adviser's word has to go. One unit of twelve is not it."""
    later = TODAY + timedelta(days=40)
    for units, sold, better in ((12, 1, False), (12, 5, False), (12, 6, True), (1, 1, True)):
        owner = Listener(42, "store-1")
        before = owner.trust
        owner.ordered("v", units, TODAY)
        owner.looks_back(later, {("v", TODAY): sold})
        assert (owner.trust > before) is better


def test_an_adviser_that_orders_what_does_not_sell_loses_the_owner() -> None:
    """Twenty orders of which one unit sold each: before, trust went up every time."""
    owner = Listener(42, "store-1")
    before = owner.trust
    for n in range(20):
        day = TODAY + timedelta(days=n)
        owner.ordered(f"v{n}", 8, day)
    later = TODAY + timedelta(days=60)
    owner.looks_back(later, {(f"v{n}", TODAY + timedelta(days=n)): 1 for n in range(20)})
    assert owner.trust < before
    assert owner.trust == LEAST_TRUST


def test_only_for_a_diagnosis_is_everything_done() -> None:
    owner = Listener(42, "store-1", always=True)
    assert all(owner.answers(one(f"v{n}"), TODAY, 0).ordered == 4 for n in range(50))
