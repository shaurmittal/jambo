"""A supplier's own habits: what is drawn, and that each one stays inside its range."""

from dataclasses import asdict, fields, replace

import pytest

from jambo_ml.simulate.world.supplier_habits import HABIT_RANGES, SupplierHabits, supplier_habits

DRAWN = [supplier_habits(seed, f"supplier-{n}") for seed in range(100) for n in range(4)]

# What every supplier does today, or the different values today's suppliers have.
TODAY = {
    "lead_days": (7, 14, 28),
    "pack": (1, 6, 12),
    "net_days": (30,),
    "late_probability": (0.25,),
    "late_days": (14.5,),  # the middle of 1 to 28
    "early_probability": (0.0,),
    "early_days_most": (1,),
    "split_probability": (0.2,),
    "rest_days": (7.5,),  # the middle of 1 to 14
    "rest_never_probability": (0.0,),
    "cancel_probability": (0.05,),
    "trouble_probability": (0.0, 0.08, 0.25),
    "trouble_cancel_probability": (0.15,),
    "bill_error_probability": (0.0, 0.01, 0.05, 0.10),
    "unit_error_share": (0.0, 0.5, 1.0),
    "undercharge_share": (0.0,),
    "wrong_units_most": (1,),
    "wrong_price_most_bps": (500,),
    "credit_probability": (0.5, 0.9, 1.0),
    "part_credit_probability": (0.0,),
    "credit_days": (0.0, 7.0, 14.0, 30.0),
    "credit_spread_days": (0.0,),
}
NAMES = [field.name for field in fields(SupplierHabits)]


def test_every_habit_has_a_range_that_holds_todays_values() -> None:
    assert list(HABIT_RANGES) == NAMES == list(TODAY)
    for name, (low, high) in HABIT_RANGES.items():
        assert low < high
        assert all(low <= value <= high for value in TODAY[name]), name


@pytest.mark.parametrize("name", NAMES)
def test_a_habit_is_in_its_range_and_differs_between_suppliers(name: str) -> None:
    low, high = HABIT_RANGES[name]
    drawn = [getattr(habits, name) for habits in DRAWN]
    assert all(low <= value <= high for value in drawn)
    whole = type(low) is int
    assert all(type(value) is (int if whole else float) for value in drawn)
    # A whole number takes every value there is, or nearly. Any other number never repeats.
    assert len(set(drawn)) >= (min(high - low + 1, 40) * 0.9 if whole else len(drawn))
    # Both ends are really used.
    assert min(drawn) < low + (high - low) / 5 and max(drawn) > high - (high - low) / 5


def test_habits_are_drawn_apart_from_each_other() -> None:
    """Knowing one habit of a supplier says next to nothing about another."""
    ranks = {}
    for name in NAMES:
        values = [getattr(habits, name) for habits in DRAWN]
        middle = sorted(values)[len(values) // 2]
        ranks[name] = [value > middle for value in values]
    for a in NAMES:
        for b in NAMES:
            both = [x for x, y in zip(ranks[a], ranks[b], strict=True) if y]
            if a < b and both:
                expected = sum(ranks[a]) / len(DRAWN)
                assert abs(sum(both) / len(both) - expected) < 0.2, (a, b)


def test_the_same_supplier_always_has_the_same_habits() -> None:
    names = [(seed, f"supplier-{n}") for seed in range(20) for n in range(4)]
    forwards = {key: supplier_habits(*key) for key in names}
    assert forwards == {key: supplier_habits(*key) for key in reversed(names)}
    assert supplier_habits(1, "x") != supplier_habits(2, "x") != supplier_habits(2, "y")


@pytest.mark.parametrize("name", ["", "  ", None])
def test_a_supplier_needs_a_name(name: str) -> None:
    with pytest.raises(ValueError):
        supplier_habits(42, name)


@pytest.mark.parametrize(
    "bad",
    [
        {"late_probability": 1.1},
        {"split_probability": -0.1},
        {"cancel_probability": True},
        {"late_probability": 0.6, "early_probability": 0.5},
        {"lead_days": 0},
        {"pack": 2.5},
        {"net_days": -1},
        {"early_days_most": 0},
        {"wrong_units_most": 0},
        {"wrong_price_most_bps": 10_000},
        {"late_days": 0.5},
        {"rest_days": float("nan")},
        {"credit_days": -1.0},
        {"credit_spread_days": float("inf")},
    ],
)
def test_impossible_habits_are_refused(bad: dict[str, object]) -> None:
    with pytest.raises(ValueError):
        replace(DRAWN[0], **bad)


def test_habits_can_be_written_to_a_manifest() -> None:
    assert SupplierHabits(**asdict(DRAWN[0])) == DRAWN[0]
