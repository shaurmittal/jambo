"""What an assistant believes a size sells, from the till and from the book (paces)."""

from datetime import date

import pytest

from jambo_ml.simulate.assembly import WorldOptions
from jambo_ml.simulate.assembly_buying_rules import LEAST_WRITTEN, PRIOR_DAYS, paces, refills
from jambo_ml.simulate.world.buying import Line
from jambo_ml.simulate.world.merchant import Snapshot, Terms

D = date(2026, 3, 2)
SIZES = ("36", "37", "38", "39", "40", "41")


def line(
    name: str, sold: int, days_in: int, *, noted: int = 0, stock: int = 0, wanted: int | None = None
) -> Line:
    seen = Snapshot(
        name,
        D,
        stock,
        0,
        sold,
        0,
        10_000_000,
        in_stock_days_28d=days_in,
        noted_28d=noted,
        wanted_28d=wanted,
    )
    return Line(seen, Terms(4000))


def shop(first: Line, *, styles: int = 8, sold: int = 2) -> list[Line]:
    """A shop of steady sizes that were always there, and one size that is looked at."""
    rest = [
        line(f"s/style-{n}/black/{size}", sold, 28)
        for n in range(styles)
        for size in SIZES
        if f"s/style-{n}/black/{size}" != first.visible.variant_id
    ]
    return [first, *rest]


def test_a_steady_size_is_believed_at_what_it_sold() -> None:
    name = "s/style-0/black/38"
    got = paces(shop(line(name, 2, 28)), book=False)
    assert got[name] == pytest.approx(2 / 28)
    # And a size that sells three times as much as its style keeps most of that.
    fast = paces(shop(line(name, 6, 28)), book=False)[name]
    assert 0.8 * 6 / 28 < fast < 6 / 28


def test_one_pair_in_the_one_week_it_was_there_is_not_four_a_month() -> None:
    name = "s/style-0/black/38"
    got = paces(shop(line(name, 1, 7)), book=False)[name]
    # The first rule believed 1 / 7. The style sells 2 in 28 days.
    assert 2 / 28 < got < 0.8 * (1 / 7)
    # And a size that was never there is believed to sell as its style does.
    never = paces(shop(line(name, 0, 0)), book=False)[name]
    assert never == pytest.approx(2 / 28, rel=0.05)


def test_with_no_day_without_stock_the_book_says_nothing() -> None:
    lines = shop(line("s/style-0/black/38", 2, 28))
    assert paces(lines, book=True) == pytest.approx(paces(lines, book=False))


@pytest.mark.parametrize("written", [0.1, 0.3, 1.0])
def test_a_thin_book_is_read_as_thin(written: float) -> None:
    """Twenty sizes sell 4 a fortnight and are out for a fortnight. A share of the 4 is written."""
    out = [f"s/style-{n}/black/{size}" for n in range(4) for size in SIZES[:5]]
    lines = [line(name, 4, 14, noted=round(4 * written)) for name in out]
    lines += [line(f"s/style-{n}/black/41", 4, 28) for n in range(4)]
    lines += [line(f"s/style-{n}/black/{size}", 8, 28) for n in range(4, 8) for size in SIZES]
    till, book = paces(lines, book=False), paces(lines, book=True)
    true = 4 / 14
    for name in out:
        # The till alone is already near, since it reads the days in stock.
        assert till[name] == pytest.approx(true, rel=0.05)
        # The book does not push it off, however thin it is: a line stands for 1 / written people.
        assert book[name] == pytest.approx(true, rel=0.12)
    # What the first rule believed with the same book: the higher of the till's pace and
    # (sold + lines) over all 28 days. A book with every miss in it then said exactly the till.
    assert max(4 / 14, (4 + round(4 * written)) / 28) == 4 / 14


def test_the_book_finds_the_size_that_the_till_cannot_see() -> None:
    """A size that was out all month has no sales. Only the book says that people came for it."""
    name = "s/style-0/black/38"
    out = [f"s/style-{n}/black/39" for n in range(1, 8)]

    def lines(noted: int) -> list[Line]:
        gone = [line(one, 1, 14, noted=1) for one in out]  # a book that holds half
        rest = [
            line(f"s/style-{n}/black/{size}", 2, 28)
            for n in range(8)
            for size in SIZES
            if f"s/style-{n}/black/{size}" not in {name, *out}
        ]
        return [line(name, 0, 0, noted=noted), *gone, *rest]

    till = paces(lines(4), book=False)[name]
    asked, silent = paces(lines(4), book=True)[name], paces(lines(0), book=True)[name]
    assert asked > 1.5 * till
    # And a month without stock and without one line is a size that few came for.
    assert silent < till


def test_a_book_is_never_taken_to_hold_less_than_the_least() -> None:
    name = "s/style-0/black/38"
    lines = shop(line(name, 0, 0, noted=1), sold=40)
    lines += [line(f"s/style-9/black/{size}", 40, 1) for size in SIZES]
    got = paces(lines, book=True)[name]
    style = paces(lines, book=False)[name]
    assert got <= (1 + PRIOR_DAYS * style) / (LEAST_WRITTEN * 28 + PRIOR_DAYS) + 1e-9


def test_the_hidden_number_is_never_read() -> None:
    name = "s/style-0/black/38"
    without = shop(line(name, 2, 14, noted=1))
    known = shop(line(name, 2, 14, noted=1, wanted=99))
    for book in (False, True):
        assert paces(known, book=book) == paces(without, book=book)


@pytest.mark.parametrize("rule", ["assist_sales", "assist_requests"])
def test_the_rule_orders_six_weeks_at_the_pace_it_believes(rule: str) -> None:
    name = "s/style-0/black/38"
    lines = shop(line(name, 4, 28, stock=1))
    got = refills(rule, lines, day=D, first_day=D, free_cents=10**9)
    units = {order.variant_id: order.units for order in got.orders}
    believed = paces(lines, book=rule == "assist_requests")[name]
    assert 4 <= units[name] == -(-round(believed * 42, 9) // 1) - 1 <= 6


RULES = ["weeks_of_stock", "assist_sales", "assist_requests", "assist_truth"]


def ordered(rule: str, **more: int) -> dict[str, int]:
    """What a rule orders of a shop in which every size sold and one has a known wish."""
    lines = [
        line(f"s/style-{n}/black/{size}", 2 + n % 3, 28, stock=1, wanted=3)
        for n in range(4)
        for size in SIZES
    ]
    got = refills(rule, lines, day=D, first_day=D, free_cents=10**9, **more)
    return {order.variant_id: order.units for order in got.orders}


@pytest.mark.parametrize("rule", RULES)
def test_six_weeks_is_what_a_rule_aims_for_unless_told(rule: str) -> None:
    assert ordered(rule) == ordered(rule, weeks=6)
    assert WorldOptions().rule_weeks == 6


@pytest.mark.parametrize("rule", RULES)
def test_fewer_weeks_of_stock_is_a_smaller_order_of_every_size(rule: str) -> None:
    deep, shallow = ordered(rule), ordered(rule, weeks=3)
    assert deep and all(shallow.get(name, 0) <= units for name, units in deep.items())
    assert sum(shallow.values()) < sum(deep.values())
    # Half the weeks is half the target, and the unit on the shelf is taken off both.
    assert sum(shallow.values()) <= sum(deep.values()) * 0.55


def test_the_truth_at_three_weeks_is_three_weeks_of_what_was_wanted() -> None:
    # 3 wanted in 28 days is 2.25 in three weeks: 3 units, less the one on the shelf.
    assert set(ordered("assist_truth", weeks=3).values()) == {2}


@pytest.mark.parametrize("weeks", [0, 27, 4.0, True])
def test_weeks_that_are_not_a_whole_number_from_1_to_26_are_refused(weeks: object) -> None:
    with pytest.raises(ValueError, match="whole weeks of stock"):
        ordered("weeks_of_stock", weeks=weeks)  # type: ignore[arg-type]
    with pytest.raises(ValueError, match="whole weeks of stock"):
        WorldOptions(rule_weeks=weeks)  # type: ignore[arg-type]
