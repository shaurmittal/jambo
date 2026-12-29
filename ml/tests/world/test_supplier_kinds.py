"""How often a brand's boxes come on time, all causes together (docs/world/SUPPLIER-KINDS.md)."""

from collections import Counter
from dataclasses import replace
from datetime import date, timedelta
from math import log
from random import Random
from statistics import correlation, mean

import pytest

from jambo_ml.simulate.world.merchant import Terms
from jambo_ml.simulate.world.network import deliveries
from jambo_ml.simulate.world.supplier_habits import SupplierHabits, supplier_habits
from jambo_ml.simulate.world.supplier_kinds import (
    KINDS,
    LATE_DAYS,
    NEVER,
    SHORT_SIZES,
    SupplierKind,
    shared_out,
    supplier_kind,
)
from jambo_ml.simulate.world.supply import Order

SEED = 42
START = date(2026, 1, 5)


def brand(number: int, seed: int = SEED) -> SupplierKind:
    name = f"supplier-{number}"
    return supplier_kind(seed, name, supplier_habits(seed, name))


def order(number: int, evening: int, line: int, habits: SupplierHabits) -> Order:
    units = Random(f"{number}/{evening}/{line}").randint(2, 12)
    name = f"{number}/{evening}/{line}"
    placed = START + timedelta(days=9 * evening)
    return Order(
        name, f"store-{number}/v{line}", placed, units, Terms(1000, 1, 1, habits.lead_days)
    )


@pytest.fixture(scope="module")
def counts() -> dict[str, Counter]:
    """What becomes of 40 evenings with 6 sizes each, for 400 brands, by kind of brand."""
    found = {kind: Counter() for kind in KINDS}
    for number in range(400):
        this = brand(number)
        c = found[this.kind]
        for evening in range(40):
            short = False
            for line in range(6):
                ordered = order(number, evening, line, this.habits)
                events = deliveries(
                    SEED,
                    f"supplier-{number}",
                    ordered,
                    habits=this.habits,
                    one_shipment=True,
                    short_boxes=this.short_boxes,
                )
                short = short or len(events) > 1
                c["ordered"] += 1
                if not sum(event.received for event in events):
                    c["never"] += 1
                    continue
                days = (events[0].due - ordered.promised).days
                # Promised for a day without a box, and there on the next one.
                closed = days == 1 and ordered.promised.weekday() >= 5
                c["came"] += 1
                c["on time"] += days <= 0 or closed
                c["very late"] += days > 14
            c["boxes"] += 1
            c["short"] += short
    return found


# The founder's answer, of 100 boxes: on time, over two weeks late, never.
ANSWERS = {"established": ((80, 90), (2, 6), (1, 3)), "small": ((65, 75), (8, 13), (3, 6))}


@pytest.mark.parametrize("kind", ANSWERS)
def test_all_causes_together_make_what_the_founder_said(kind: str, counts: dict) -> None:
    c = counts[kind]
    on_time, very_late, never = ANSWERS[kind]
    assert on_time[0] < 100 * c["on time"] / c["came"] < on_time[1]
    assert very_late[0] < 100 * c["very late"] / c["came"] < very_late[1]
    assert never[0] < 100 * c["never"] / c["ordered"] < never[1]


def test_a_box_is_short_as_a_whole(counts: dict) -> None:
    good = counts["established"]
    # The founder: 10 to 15 of 100, and an assumption for the others.
    assert 10 < 100 * good["short"] / good["boxes"] < 16
    assert 18 < 100 * counts["small"]["short"] / counts["small"]["boxes"] < 28
    # Thrown for each size, as today, something is missing in most boxes.
    assert counts["badly run"]["short"] / counts["badly run"]["boxes"] > 0.6


def test_brands_of_one_kind_differ_and_the_kinds_overlap() -> None:
    late = {kind: [] for kind in KINDS}
    for number in range(400):
        this = brand(number)
        own, trouble = this.habits.late_probability, this.habits.trouble_probability
        late[this.kind].append(1 - (1 - own) * (1 - trouble))
    assert min(late["established"]) < 0.07 and max(late["established"]) > 0.24
    assert min(late["small"]) < 0.16 and max(late["small"]) > 0.42
    shares = [len(late[kind]) / 400 for kind in KINDS]
    assert shares == pytest.approx(list(KINDS.values()), abs=0.06)


def test_a_badly_run_brand_stays_as_every_brand_is_today() -> None:
    bad = [n for n in range(400) if brand(n).kind == "badly run"]
    assert len(bad) > 5
    for number in bad:
        this = brand(number)
        assert this.habits == this.carton_habits == supplier_habits(SEED, f"supplier-{number}")
        assert this.short_boxes is None


def test_a_brand_keeps_its_character_and_all_that_has_nothing_to_do_with_boxes() -> None:
    before, after = [], []
    changed = (
        "late_probability late_days trouble_probability trouble_cancel_probability "
        "cancel_probability split_probability"
    ).split()
    for number in range(200):
        this, old = brand(number), supplier_habits(SEED, f"supplier-{number}")
        if this.kind == "badly run":
            continue
        assert replace(old, **{name: getattr(this.habits, name) for name in changed}) == this.habits
        assert LATE_DAYS[0] <= this.habits.late_days <= LATE_DAYS[1]
        for habits, shares in ((old, before), (this.habits, after)):
            both = habits.late_probability + habits.trouble_probability
            shares.append(habits.trouble_probability / both)
        # A carton is a box by itself.
        assert this.carton_habits == replace(this.habits, split_probability=this.short_boxes)
    assert correlation(before, after) > 0.98


def test_the_whole_is_shared_out_as_before_and_is_the_whole_again() -> None:
    for whole in (0.0, 0.05, 0.4, 0.9):
        for first, second in ((0.3, 0.1), (0.05, 0.3), (0.2, 0.0), (0.0, 0.2)):
            one, two = shared_out(whole, first, second)
            assert (1 - one) * (1 - two) == pytest.approx(1 - whole)
            assert (one == 0) is (first == 0 or whole == 0)
            assert (two == 0) is (second == 0 or whole == 0)
    assert shared_out(1 - 0.7 * 0.9, 0.3, 0.1) == pytest.approx((0.3, 0.1))
    assert shared_out(0.2, 0.0, 0.0) == (0.2, 0.0)
    for wrong in ((1.0, 0.1, 0.1), (0.1, 1.0, 0.1), (0.1, 0.1, -0.1)):
        with pytest.raises(ValueError, match="impossible chances"):
            shared_out(*wrong)


def test_a_late_box_is_a_box_that_was_late_before() -> None:
    """The same dice with other chances. So the setting changes a run no more than it has to."""

    def more_punctual(number: int) -> bool:
        was = supplier_habits(SEED, f"supplier-{number}").late_probability
        return brand(number).habits.late_probability < was - 0.1

    good = next(n for n in range(50) if more_punctual(n))
    this, name = brand(good), f"supplier-{good}"
    old = supplier_habits(SEED, name)

    def late(habits: SupplierHabits) -> set[int]:
        quiet = replace(habits, trouble_probability=0.0, late_days=9.0)
        return {
            evening
            for evening in range(200)
            if deliveries(
                SEED, name, o := order(good, evening, 0, quiet), habits=quiet, one_shipment=True
            )[0].due
            > o.promised + timedelta(days=2)
        }

    assert late(this.habits) < late(old)


def test_short_boxes_belong_to_one_shipment_and_none_changes_nothing() -> None:
    this = brand(1)
    ordered = order(1, 3, 0, this.habits)

    def sent(**told: object) -> tuple:
        return deliveries(SEED, "supplier-1", ordered, habits=this.habits, **told)

    assert sent(one_shipment=True) == sent(one_shipment=True, short_boxes=1.0)
    assert len(sent(one_shipment=True, short_boxes=0.0)) == 1
    with pytest.raises(ValueError, match="one_shipment"):
        sent(short_boxes=0.1)
    with pytest.raises(ValueError, match="share of short boxes"):
        sent(one_shipment=True, short_boxes=1.1)
    with pytest.raises(ValueError, match="share of short boxes"):
        replace(this, short_boxes=-0.1)
    with pytest.raises(ValueError, match="kind of supplier"):
        replace(this, kind="good")
    with pytest.raises(ValueError, match="identity"):
        supplier_kind(SEED, " ", this.habits)
    assert brand(1, seed=7) != brand(1)


def test_a_brand_that_is_mostly_held_up_by_trouble_is_late_for_as_long_as_that() -> None:
    days = [brand(n).habits.late_days for n in range(400) if brand(n).kind != "badly run"]
    assert min(days) == LATE_DAYS[0] and max(days) <= LATE_DAYS[1]
    assert 6 < mean(days) < 11


def test_what_never_comes_is_shared_out_too_and_reaches_the_ends_of_its_range() -> None:
    never: dict[str, list[float]] = {"established": [], "small": []}
    for number in range(400):
        this = brand(number)
        if this.kind == "badly run":
            continue
        h, old = this.habits, supplier_habits(SEED, f"supplier-{number}")
        dropped = h.trouble_probability * h.trouble_cancel_probability
        never[this.kind].append(1 - (1 - h.cancel_probability) * (1 - dropped))
        assert SHORT_SIZES[0] <= h.split_probability <= SHORT_SIZES[1]
        # As much of it goes to the bad fortnights as they had before, now that there are fewer. A
        # bad fortnight cannot cost more than all that was ordered for it.
        if h.trouble_cancel_probability < 1:
            before = h.trouble_probability * old.trouble_cancel_probability, old.cancel_probability
            now = dropped, h.cancel_probability
            assert _odds(*now) == pytest.approx(_odds(*before))
    for kind, shares in never.items():
        low, high = NEVER[kind]
        assert low <= min(shares) < low + 0.002 and high - 0.002 < max(shares) <= high + 1e-9


def _odds(first: float, second: float) -> float:
    return log(1 - first) / log(1 - second)
