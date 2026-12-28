"""How well a store keeps its records: the same in every store, or a habit of its own.

The first part holds simulate/troubles.py to the answers it always gave. The second is about the
habits that a store draws with record_habits, in simulate/record_habits.py.
"""

import json
from collections import Counter
from collections.abc import Iterator
from dataclasses import asdict, fields, replace
from datetime import timedelta
from hashlib import sha256
from re import findall
from statistics import median

import pytest
from sim_fixture import DAY_ONE, FixtureStore

from jambo_ml.paths import ML_ROOT
from jambo_ml.simulate.core.clock import BusinessDay, business_days
from jambo_ml.simulate.core.interfaces import Delivery
from jambo_ml.simulate.record_habits import (
    BY_RATIO,
    NEVER_LATE_SHARE,
    RANGES,
    RecordHabits,
    record_habits,
)
from jambo_ml.simulate.troubles import (
    LATE_CAUSES,
    LATE_DAY_CHANCES,
    LOSS_CAUSES,
    LOSS_CHANCES,
    MOST_MINUTES_AFTER_OPENING,
    RECEIPT_ERROR_CHANCE,
    TYPED_WRONG_BY,
    DrawnTroubles,
)
from jambo_ml.simulate.world.business import business

# What went wrong in 60 stores of two seeds over 120 days, before a store had habits of its own
# (code 9ee649e).
AS_IT_WAS = "33e96d797d9d7c098c23ddab64403f59b44d5b2505c862df068c82732aa99009"

STORES = [f"store-{n}" for n in range(60)]
SHELF = {f"v{n:02d}": n % 9 * 40 for n in range(40)}


def days(count: int) -> tuple[BusinessDay, ...]:
    return business_days(FixtureStore(), DAY_ONE, count)


def delivery(number: int, units: int) -> Delivery:
    return Delivery(f"po-{number}/final", f"po-{number}", "v01", units)


def said(troubles: DrawnTroubles) -> Iterator[object]:
    """Everything one store's troubles answer, as text that does not hide a change."""
    yield json.dumps(troubles.settings())
    for number, day in enumerate(days(120)):
        yield troubles.late_spell(day)
        yield troubles.losses_on(day, SHELF)
        yield troubles.return_visit(f"r{number}", day)
        yield [troubles.typed_units(delivery(10 * number + n, n)) for n in range(10)]


# --- Switched off ---


def test_without_habits_every_answer_is_the_one_it_was() -> None:
    whole = sha256()
    for seed in (42, 7):
        for store_id in STORES:
            for answer in said(DrawnTroubles(seed=seed, store_id=store_id)):
                whole.update(f"{answer!r}\n".encode())
    assert whole.hexdigest() == AS_IT_WAS


# --- What a store draws ---

SEED = 42
MANY = [record_habits(SEED, f"store-{n}") for n in range(3000)]
NAMES = [field.name for field in fields(RecordHabits)]
# What every store has without the setting, or each of the few values it can have.
TODAY = {
    "receipt_error_chance": (RECEIPT_ERROR_CHANCE,),
    "most_units_wrong": (max(TYPED_WRONG_BY),),
    "typed_too_many_share": (0.5,),
    "late_day_chance": tuple(chance for chance in LATE_DAY_CHANCES if chance),
    "most_minutes_after_opening": (MOST_MINUTES_AFTER_OPENING,),
    "connection_down_share": (0.5,),
    "daily_loss_chance": LOSS_CHANCES,
    "theft_share": (LOSS_CAUSES["theft"],),
}
# A store with much of everything, so that a short test sees each of them often.
CARELESS = RecordHabits(
    receipt_error_chance=0.5,
    most_units_wrong=4,
    typed_too_many_share=0.25,
    late_day_chance=0.5,
    most_minutes_after_opening=30,
    connection_down_share=0.8,
    daily_loss_chance=0.0004,
    theft_share=0.4,
)


def drawn(habits: RecordHabits | None = CARELESS, **switches: bool) -> DrawnTroubles:
    return DrawnTroubles(seed=SEED, store_id="store-0", habits=habits, **switches)


def values(name: str) -> list[float]:
    """What the stores drew. The ones that are never late have no chance of it to look at."""
    found = [getattr(habits, name) for habits in MANY]
    return [value for value in found if value] if name == "late_day_chance" else found


def test_every_habit_has_a_range_and_every_range_a_habit() -> None:
    assert set(RANGES) == set(NAMES) == set(TODAY)
    assert set(RANGES) >= BY_RATIO


@pytest.mark.parametrize("name", NAMES)
def test_every_store_draws_from_the_whole_range_and_never_outside_it(name: str) -> None:
    low, high = RANGES[name]
    seen = values(name)
    assert low <= min(seen) < max(seen) <= high
    if name == "most_units_wrong":
        assert set(seen) == set(range(int(low), int(high) + 1))
        return
    assert len(set(seen)) > 100
    # Both ends are reached, and the middle store is in the middle: by ratio, or evenly.
    middle = (low * high) ** 0.5 if name in BY_RATIO else (low + high) / 2
    assert abs(median(seen) / middle - 1) < 0.1
    assert min(seen) < low * 1.05 or name not in BY_RATIO
    assert max(seen) > high * 0.95


@pytest.mark.parametrize("name", NAMES)
def test_what_every_store_has_today_is_inside_the_range(name: str) -> None:
    low, high = RANGES[name]
    for value in TODAY[name]:
        assert low < value < high
        assert min(values(name)) < value < max(values(name))


def test_the_data_card_has_the_ranges_of_the_code() -> None:
    card = (ML_ROOT / "docs" / "data-card-synthetic-v1.md").read_text(encoding="utf-8")
    ends = r"\(`(\w+)`\).*? \| [^|]+ \| ([\d.]+%?) \| ([\d.]+%?) \| (By ratio|Evenly) \|"

    def number(text: str) -> float:
        return round(float(text.rstrip("%")) / (100 if text.endswith("%") else 1), 9)

    said = {name: (number(low), number(high)) for name, low, high, _ in findall(ends, card)}
    assert said == RANGES
    assert {name for name, *_, how in findall(ends, card) if how == "By ratio"} == BY_RATIO


def test_the_whole_numbers_of_today_are_drawn_themselves() -> None:
    assert MOST_MINUTES_AFTER_OPENING in values("most_minutes_after_opening")
    assert max(TYPED_WRONG_BY) in values("most_units_wrong")


def test_a_third_of_the_stores_is_never_late() -> None:
    never = sum(habits.late_day_chance == 0 for habits in MANY) / len(MANY)
    assert NEVER_LATE_SHARE == LATE_DAY_CHANCES.count(0) / len(LATE_DAY_CHANCES)
    assert abs(never - NEVER_LATE_SHARE) < 0.03


def test_the_longest_delay_is_shorter_than_any_store_is_open() -> None:
    # A sale keyed in after the close would miss that day's closing stock, so a run refuses it.
    open_for = min(store.close_hour - store.open_hour for store in map(profile, range(3000)))
    assert RANGES["most_minutes_after_opening"][1] < open_for * 60


def profile(index: int) -> object:
    return business(SEED, index)


def test_habits_follow_from_the_seed_and_the_store_and_each_from_a_draw_of_its_own() -> None:
    assert record_habits(SEED, "store-7") == MANY[7]
    assert record_habits(7, "store-7") != MANY[7]
    assert len(set(MANY)) == len(MANY)
    # Two habits that shared a draw would rise and fall together.
    ranks = {}
    for name in NAMES:
        order = sorted(range(len(MANY)), key=lambda n: getattr(MANY[n], name))
        ranks[name] = {store: rank for rank, store in enumerate(order)}
    for first in NAMES:
        for second in NAMES:
            if first < second:
                pairs = [(ranks[first][n], ranks[second][n]) for n in range(len(MANY))]
                gap = sum(abs(a - b) for a, b in pairs) / len(MANY) ** 2
                against = sum(abs(len(MANY) - 1 - a - b) for a, b in pairs) / len(MANY) ** 2
                # A third when they have nothing to do with each other, 0 when they are one.
                assert min(gap, against) > 0.3, (first, second)


@pytest.mark.parametrize("name", NAMES)
@pytest.mark.parametrize("value", [-0.1, float("nan"), None, True, "much"])
def test_an_impossible_habit_is_refused(name: str, value: object) -> None:
    with pytest.raises(ValueError, match=name):
        replace(CARELESS, **{name: value})


def test_a_share_above_one_and_a_mistake_of_nothing_are_refused() -> None:
    for name in set(NAMES) - {"most_units_wrong", "most_minutes_after_opening"}:
        with pytest.raises(ValueError, match=name):
            replace(CARELESS, **{name: 1.01})
    for wrong in ({"most_units_wrong": 0}, {"most_units_wrong": 1.5}):
        with pytest.raises(ValueError, match="most_units_wrong"):
            replace(CARELESS, **wrong)
    assert replace(CARELESS, most_minutes_after_opening=0)  # keyed in as the store opens


# --- What the habits do ---


def test_deliveries_are_typed_in_wrong_as_often_and_as_far_as_the_store_does_it() -> None:
    boxes = [delivery(n, 10) for n in range(20_000)]
    off_by = Counter(drawn().typed_units(box) - 10 for box in boxes)
    wrong = len(boxes) - off_by.pop(0)
    assert abs(wrong / len(boxes) - 0.5) < 0.015
    assert set(off_by) == {-4, -3, -2, -1, 1, 2, 3, 4}
    assert abs(sum(n for units, n in off_by.items() if units > 0) / wrong - 0.25) < 0.02
    for units in range(1, 5):  # every size as likely as any other, as it always was
        assert abs((off_by[units] + off_by[-units]) / wrong - 0.25) < 0.02
    assert [drawn().typed_units(box) for box in boxes[:200][::-1]] == [
        drawn().typed_units(box) for box in boxes[:200]
    ][::-1]


def test_a_large_mistake_never_goes_below_nothing_or_makes_goods_out_of_no_delivery() -> None:
    assert {drawn().typed_units(delivery(n, 2)) for n in range(2000)} == {0, 1, 2, 3, 4, 5, 6}
    assert {drawn().typed_units(delivery(n, 0)) for n in range(2000)} == {0}


def test_sales_are_late_as_often_and_as_long_as_in_this_store() -> None:
    found = [spell for day in days(4000) if (spell := drawn().late_spell(day))]
    assert abs(len(found) / 4000 - 0.5) < 0.04
    waits = {spell.entry.after_opening for spell in found}
    assert waits == {timedelta(minutes=n) for n in range(31)}
    causes = Counter(spell.entry.cause for spell in found)
    assert set(causes) == set(LATE_CAUSES)
    assert abs(causes["connection down"] / len(found) - 0.8) < 0.04
    never = drawn(replace(CARELESS, late_day_chance=0.0))
    assert not any(never.late_spell(day) for day in days(500))


def test_units_vanish_as_often_as_in_this_store_and_for_its_reasons() -> None:
    shelf = {f"v{n:02d}": 40 for n in range(50)}
    losses = [loss for day in days(1500) for loss in drawn().losses_on(day, shelf)]
    expected = 0.0004 * 2000 * 1500
    assert abs(len(losses) - expected) < 4 * expected**0.5
    causes = Counter(loss.cause for loss in losses)
    assert set(causes) == set(LOSS_CAUSES)
    assert abs(causes["theft"] / len(losses) - 0.4) < 0.06


def test_a_store_with_habits_brings_things_back_like_any_other() -> None:
    (day,) = days(1)
    names = [f"r{n}" for n in range(200)]
    assert [drawn().return_visit(name, day) for name in names] == [
        drawn(None).return_visit(name, day) for name in names
    ]


# --- What is written down of them ---


def test_the_settings_have_the_stores_own_numbers_under_the_names_they_had() -> None:
    usual, own = drawn(None).settings(), drawn().settings()
    assert set(own) == set(usual)
    assert own["returns"] == usual["returns"]
    assert own["shrinkage"]["daily_loss_chance_per_unit"] == 0.0004
    assert own["shrinkage"]["causes"] == {"theft": 0.4, "damage": 0.6}
    assert own["receipt_errors"]["chance_per_delivery"] == 0.5
    assert own["receipt_errors"]["most_units_wrong"] == 4
    assert own["receipt_errors"]["typed_too_many_share"] == 0.25
    assert own["late_entries"]["late_day_chance"] == 0.5
    assert own["late_entries"]["most_minutes_after_opening"] == 30
    assert own["late_entries"]["causes"] == {"connection down": 0.8, "written on paper": 0.2}
    # The lists of today are not what this store drew from.
    assert "chances_drawn_from" not in own["shrinkage"] | own["late_entries"]
    assert "typed_wrong_by" not in own["receipt_errors"]
    for effect in own:
        assert own[effect]["rule"] == usual[effect]["rule"]
    assert json.loads(json.dumps(own)) == own


OF_EFFECT = {
    "receipt_errors": {"receipt_error_chance", "most_units_wrong", "typed_too_many_share"},
    "shrinkage": {"daily_loss_chance", "theft_share"},
    "late_entries": {
        "late_day_chance",
        "most_minutes_after_opening",
        "connection_down_share",
    },
}


def test_a_habit_that_can_do_nothing_in_this_store_is_written_down_as_none() -> None:
    assert drawn().habits_at_work() == asdict(CARELESS)
    for effect, names in OF_EFFECT.items():
        off = drawn(**{effect: False})
        assert off.habits_at_work() == asdict(CARELESS) | dict.fromkeys(names)
        assert effect not in off.settings()
    never = drawn(replace(CARELESS, late_day_chance=0.0))
    idle = {"most_minutes_after_opening": None, "connection_down_share": None}
    assert never.habits_at_work() == asdict(CARELESS) | {"late_day_chance": 0.0} | idle
    late = never.settings()["late_entries"]
    assert (late["late_day_chance"], late["most_minutes_after_opening"]) == (0.0, None)
    assert late["causes"] is None
    assert drawn(None).habits_at_work() is None


def test_an_effect_the_store_does_not_have_stays_off_whatever_the_habits_say() -> None:
    off = drawn(shrinkage=False, receipt_errors=False, late_entries=False)
    assert all(off.typed_units(delivery(n, 5)) == 5 for n in range(500))
    assert not any(off.late_spell(day) or off.losses_on(day, SHELF) for day in days(200))
