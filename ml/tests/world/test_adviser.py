"""The adviser's short list, and an owner who does with it as they like."""

from dataclasses import replace
from datetime import date
from itertools import pairwise

import pytest

from jambo_ml.simulate.world.adviser import (
    A_LIST,
    LEAST_TRUST,
    LEAST_WRITTEN,
    STANDS_DAYS,
    TRUST_DOWN,
    TRUST_UP,
    WAITS_DAYS,
    Listener,
    Suggestion,
    paces,
    share_written,
    suggest,
)
from jambo_ml.simulate.world.buying import Line
from jambo_ml.simulate.world.hears import as_sales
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
    **more: object,
) -> dict[str, int]:
    names = [one.visible.variant_id for one in lines]
    found = suggest(
        lines,
        owner_orders=own or {},
        heard=heard,
        on_offer=dict.fromkeys(names, 28),
        days_left=left or {},
        prices=dict.fromkeys(names, 12000),
        **more,
    )
    return {one.variant_id: one.units for one in found}


def test_what_runs_out_is_suggested_and_what_is_there_is_not() -> None:
    assert asked(line(NINE, sold=8, there=0), line(TEN, sold=8, there=40)).keys() == {NINE}


def test_a_shelf_that_was_empty_half_the_time_means_twice_the_pace() -> None:
    full = asked(line(NINE, sold=8, there=0))
    half = asked(line(NINE, sold=8, there=0, days=14))
    assert half[NINE] > full[NINE]


def seen(name: str, sold: int, days: int | None) -> Snapshot:
    return replace(line(name, sold=sold, there=0).visible, in_stock_days_28d=days)


def pace_of(
    *sizes: Snapshot, noted: dict[str, int] | None = None, all_noted: bool = False, days: int = 28
) -> dict[str, float]:
    on_offer = {one.variant_id: days for one in sizes}
    return paces(sizes, on_offer=on_offer, noted=noted, all_noted=all_noted)


def test_a_shop_that_was_never_out_of_anything_goes_by_the_till() -> None:
    sizes = seen(NINE, 14, 28), seen(TEN, 14, 28)
    for noted in (None, {}, {NINE: 0}):
        assert pace_of(*sizes, noted=noted) == {NINE: 0.5, TEN: 0.5}


def test_the_till_alone_goes_by_the_days_in_stock_and_by_the_shoe_when_they_are_few() -> None:
    """One pair in the one day a size was there is not a size that sells 28 in four weeks."""
    pace = pace_of(seen(NINE, 1, 1), seen(TEN, 28, 28))
    assert pace[TEN] == pytest.approx(1.0, rel=0.05)
    slow = pace_of(seen(NINE, 1, 1), seen(TEN, 2, 28))
    assert slow[NINE] < 0.25  # its shoe sells one in ten days, and it was seen for a day
    # What was there for long speaks for itself.
    assert pace_of(seen(NINE, 14, 14), seen(TEN, 2, 28))[NINE] > 0.8


def test_with_everybody_in_the_notes_a_day_without_stock_is_a_whole_day() -> None:
    """3 sold in 4 days there and 9 asked for in 24 empty days: 12 in 28 days, and not 3 a day."""
    all_of_it = pace_of(seen(NINE, 3, 4), noted={NINE: 9}, all_noted=True)
    assert all_of_it[NINE] == pytest.approx((3 + 9 + 1) / (4 + 24 + 1 / 0.75))


def test_thin_notes_say_which_of_two_sizes_was_missed() -> None:
    """Both sold 4 in 14 days and were gone for 14. One of ten who asked was written down."""
    sizes = [seen(f"shop/boot/black/{n}", 4, 14) for n in range(10)]
    noted = {"shop/boot/black/0": 3, "shop/boot/black/1": 1}
    till, notes = pace_of(*sizes), pace_of(*sizes, noted=noted)
    asked_often, once, never = (f"shop/boot/black/{n}" for n in range(3))
    assert notes[asked_often] > 1.2 * till[asked_often]
    assert notes[asked_often] > notes[once] > notes[never]
    # Before, the notes had to beat the till with all the days: (4 + 3) / 28 is under 4 / 14, so
    # three people who asked changed nothing at all.
    assert as_sales(4, 3, 14, 28) == 0


def test_how_much_is_written_down_is_reckoned_from_the_shops_own_records() -> None:
    assert share_written(10, 98) == pytest.approx(0.11)
    assert share_written(0, 0) == 0.5  # nothing to go on
    assert share_written(0, 1000) == LEAST_WRITTEN
    assert share_written(50, 10) == 1.0  # more than the till would say: nobody was left out
    # A shop that writes down twice as much, with twice the lines, comes out at the same paces.
    sizes = [seen(f"shop/boot/black/{n}", 6, 14) for n in range(40)]
    names = [one.variant_id for one in sizes]
    thin = pace_of(*sizes, noted=dict.fromkeys(names, 1))
    full = pace_of(*sizes, noted=dict.fromkeys(names, 2))
    till = pace_of(*sizes)
    for name in names:
        assert thin[name] == pytest.approx(full[name], rel=0.01)
        assert thin[name] == pytest.approx(till[name], rel=0.01)


def test_days_before_the_size_was_for_sale_are_no_empty_days() -> None:
    new = seen(NINE, 5, 5)
    assert pace_of(new, noted={NINE: 0}, days=5)[NINE] == 1.0
    assert pace_of(new, noted={NINE: 0}, days=28)[NINE] < 1.0


def test_notes_with_nothing_in_them_are_not_the_same_as_no_notes() -> None:
    """A long time gone and nobody asked, in a shop that writes down a lot: it is not wanted."""
    sizes = seen(NINE, 1, 4), seen(TEN, 4, 14)
    pace = pace_of(*sizes, noted={TEN: 4})
    assert pace[NINE] < pace_of(*sizes)[NINE]
    assert pace[TEN] > pace_of(*sizes)[TEN]


def test_a_size_that_is_not_to_be_spoken_of_still_speaks_for_its_shoe() -> None:
    short, there = line(NINE, sold=0, there=0, days=0), line(TEN, sold=28, there=0)
    both = asked(short, there)
    assert both.keys() == {NINE, TEN}
    assert asked(short, there, not_now={TEN}) == {NINE: both[NINE]}


def test_a_notebook_can_speak_for_a_size_that_never_sold() -> None:
    silent = line(NINE, sold=0, there=0)
    assert asked(silent) == {}
    assert asked(silent, heard={NINE: 6}).keys() == {NINE}


def test_nothing_is_suggested_that_comes_when_the_season_is_over() -> None:
    assert asked(line(NINE, sold=8, there=0), left={NINE: 5}) == {}


def test_it_speaks_against_buying_more_of_what_lasts_for_months() -> None:
    assert asked(line(NINE, sold=1, there=30), own={NINE: 6}) == {NINE: 0}


def test_a_pair_that_is_on_order_is_not_asked_for_again() -> None:
    short = line(NINE, sold=28, there=0)
    # One a day, for the seven days a box takes and two weeks more.
    assert asked(short) == {NINE: 21}
    coming = replace(short, visible=replace(short.visible, on_order=9))
    assert asked(coming) == {NINE: 12}
    assert asked(replace(short, visible=replace(short.visible, on_order=21))) == {}


def test_it_goes_from_what_the_owner_orders_tonight_anyway() -> None:
    short = line(NINE, sold=28, there=0)
    assert asked(short, own={NINE: 20}) == {NINE: 21}
    assert asked(short, own={NINE: 21}) == {}


@pytest.mark.parametrize(
    "why_not",
    [
        {"marked_bps": 2000},
        {"dropped": True},
        {"out_of_season": True},
        {"announced_launch": date(2026, 6, 1)},
    ],
)
def test_it_says_nothing_of_what_the_owner_is_done_with_or_has_not_begun(
    why_not: dict[str, object],
) -> None:
    away = line(NINE, sold=28, there=0, **why_not)
    assert asked(away, line(TEN, sold=28, there=0)) == {TEN: 21}


def worth_of(*lines: Line, dear: str = "") -> list[Suggestion]:
    names = [one.visible.variant_id for one in lines]
    return suggest(
        lines,
        owner_orders={},
        heard=None,
        on_offer=dict.fromkeys(names, 28),
        days_left={},
        prices={name: 25_000 if name == dear else 12_000 for name in names},
    )


def test_the_list_is_short_and_begins_with_what_earns_most() -> None:
    lines = [line(f"shop/boot-{n}/black/9", sold=20 + 2 * n, there=0) for n in range(9)]
    found = worth_of(*lines)
    assert [one.variant_id for one in found] == [f"shop/boot-{n}/black/9" for n in (8, 7, 6, 5, 4)]
    assert len(found) == A_LIST == 5
    # The slowest of them comes first when a pair of it leaves enough. What counts is the margin.
    slow = lines[0].visible.variant_id
    first = worth_of(*lines, dear=slow)[0]
    assert first.variant_id == slow and first.worth == first.units * (25_000 - 5_000)


def test_a_pack_that_costs_more_than_it_saves_is_left_out() -> None:
    def in_packs_of(pack: int, cents: int = 5000) -> dict[str, int]:
        short = line(NINE, sold=4, there=0)
        return asked(replace(short, terms=Terms(cents, pack, 1, 7)))

    # Three pairs are needed, and each of them leaves 7,000.
    assert in_packs_of(1) == {NINE: 3}
    assert in_packs_of(4) == {NINE: 4}
    assert in_packs_of(9) == {NINE: 9}  # not more than three times what is needed
    assert in_packs_of(12) == {}
    assert in_packs_of(12, cents=100) == {NINE: 12}  # so cheap that it does not matter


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


def test_a_no_stands_when_the_adviser_asks_again() -> None:
    """Asked every day for eight weeks, an owner changes between yes and no at most twice a size."""
    owner = Listener(42, "store-1")
    days = [date.fromordinal(TODAY.toordinal() + n) for n in range(2 * STANDS_DAYS)]
    ever, first = 0, 0
    for n in range(200):
        refused = [owner.answers(one(f"v{n}"), day, own=1).answer == "skip" for day in days]
        assert sum(a != b for a, b in pairwise(refused)) <= 2
        first += not refused[0]
        ever += not all(refused[: WAITS_DAYS * 3])
    # Asked again for a fortnight, a no becomes a yes only where the size's four weeks ended in it.
    # With new dice on every evening nearly every no would.
    assert first / 200 == pytest.approx(owner.trust, abs=0.1)
    assert ever / 200 < first / 200 + (1 - owner.trust) * 0.6


def test_what_the_owner_cut_is_not_brought_up_again_while_that_stands() -> None:
    owner = Listener(42, "store-1")
    said = [owner.answers(one(f"v{n}"), TODAY, own=1) for n in range(400)]
    cut = [advice.variant_id for advice in said if advice.answer == "edit"]
    taken = [advice.variant_id for advice in said if advice.answer == "approve"]
    last = date.fromordinal(TODAY.toordinal() + STANDS_DAYS - 1)
    assert cut and not any(owner.wants_to_hear(name, last) for name in cut)
    assert all(owner.wants_to_hear(name, date.fromordinal(last.toordinal() + 1)) for name in cut)
    # What they took whole may come up again the next evening, if the size needs still more.
    assert all(owner.wants_to_hear(name, TODAY) for name in taken)


def test_what_they_put_off_or_refuse_rests_for_some_days() -> None:
    owner = Listener(42, "store-1")
    said = [owner.answers(one(f"v{n}"), TODAY, own=1) for n in range(400)]

    def rests(answer: str) -> list[int]:
        return [
            next(
                n
                for n in range(400)
                if owner.wants_to_hear(a.variant_id, date.fromordinal(TODAY.toordinal() + n))
            )
            for a in said
            if a.answer == answer
        ]

    assert set(rests("skip")) == {WAITS_DAYS}
    assert set(rests("put off")) == set(range(1, 2 * WAITS_DAYS + 1))
    assert set(rests("edit")) == {STANDS_DAYS} == {28}


def test_owners_begin_with_a_trust_of_their_own_from_a_quarter_to_three_quarters() -> None:
    begin = [Listener(42, f"store-{n}").trust for n in range(1000)]
    assert min(begin) >= 0.25 and max(begin) <= 0.75
    assert min(begin) < 0.27 and max(begin) > 0.73


def test_an_owner_who_trusts_more_takes_what_they_took_before_and_more() -> None:
    owner = Listener(42, "store-1")
    names = [f"v{n}" for n in range(300)]

    def taken() -> set[str]:
        return {name for name in names if owner.answers(one(name), TODAY, 1).answer != "skip"}

    owner.trust = 0.3
    few = taken()
    owner.trust = 0.7
    many = taken()
    assert few < many
    assert len(few) / 300 == pytest.approx(0.3, abs=0.08)
    assert len(many) / 300 == pytest.approx(0.7, abs=0.08)


def test_trust_goes_up_slowly_and_down_twice_as_fast() -> None:
    owner = Listener(42, "store-1")
    before = owner.trust
    owner.memory._verdicts = [True]
    owner.looks_back()
    assert owner.trust == pytest.approx(before + TRUST_UP)
    owner.looks_back()  # nothing new became clear
    assert owner.trust == pytest.approx(before + TRUST_UP)
    owner.memory._verdicts = [False]
    owner.looks_back()
    assert owner.trust == pytest.approx(before + TRUST_UP - TRUST_DOWN)
    owner.memory._verdicts = [False] * 40
    owner.looks_back()
    assert owner.trust == LEAST_TRUST


def test_only_for_a_diagnosis_is_everything_done() -> None:
    owner = Listener(42, "store-1", always=True)
    assert all(owner.answers(one(f"v{n}"), TODAY, 0).ordered == 4 for n in range(50))
