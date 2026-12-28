"""A careful or careless owner as a type: the owner's own habits lean together. Off is today."""

from collections import Counter
from collections.abc import Callable
from functools import cache
from random import Random
from statistics import correlation, fmean, pstdev

import pytest

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.buying import Buyer, buyer
from jambo_ml.simulate.world.calendar import store_calendar
from jambo_ml.simulate.world.habits import owner_habits
from jambo_ml.simulate.world.late_orders import late_patience
from jambo_ml.simulate.world.level_shelves import level_shelves
from jambo_ml.simulate.world.owner_types import STRENGTH, OwnerType, owner_type, stream
from jambo_ml.simulate.world.range_drops import drop_rule
from jambo_ml.simulate.world.season_view import season_view

STORES = tuple((seed, f"store-{n}") for seed in (42, 7) for n in range(2000))


@cache
def owners() -> tuple[OwnerType, ...]:
    return tuple(owner_type(seed, store_id) for seed, store_id in STORES)


def drawn(name: str, lean: int, draw: Callable[[Random], float]) -> list[float]:
    """One draw per store from a stream of that store's own, leaning with its owner."""
    return [
        draw(stream(f"test/{seed}/{store_id}/{name}", owner, lean))
        for (seed, store_id), owner in zip(STORES, owners(), strict=True)
    ]


def careful() -> list[float]:
    return [owner.careful for owner in owners()]


# --- The hidden number ---


def test_an_owner_keeps_their_type_and_owners_differ() -> None:
    assert owner_type(42, "store-1") == owner_type(42, "store-1")
    assert owner_type(42, "store-1") != owner_type(42, "store-2")
    assert owner_type(42, "store-1") != owner_type(7, "store-1")


def test_as_many_owners_are_careless_as_careful() -> None:
    assert fmean(careful()) == pytest.approx(0, abs=0.06)
    assert pstdev(careful()) == pytest.approx(1, abs=0.06)


def test_the_type_has_dice_of_its_own() -> None:
    # It is drawn from a key that no habit uses, so it moves no draw that exists.
    assert owner_type(42, "store-1").careful == Random("owner-types-v1/42/store-1/careful").gauss(
        0.0, 1.0
    )


@pytest.mark.parametrize("store_id", ["", "  ", None, 7])
def test_a_type_needs_a_store(store_id: object) -> None:
    with pytest.raises(ValueError, match="store"):
        owner_type(42, store_id)  # type: ignore[arg-type]


@pytest.mark.parametrize("value", [float("nan"), float("inf"), 1, "0.5", None])
def test_a_type_is_a_finite_number(value: object) -> None:
    with pytest.raises(ValueError, match="owner"):
        OwnerType(value)  # type: ignore[arg-type]


# --- Off ---


@pytest.mark.parametrize(("owner", "lean"), [(None, 1), (None, -1), (None, 0), (OwnerType(2.0), 0)])
def test_without_an_owner_or_a_lean_it_is_todays_stream(owner: OwnerType | None, lean: int) -> None:
    rng, usual = stream("any/key", owner, lean), Random("any/key")
    assert type(rng) is Random
    assert [rng.random() for _ in range(5)] == [usual.random() for _ in range(5)]
    assert rng.randint(1, 600) == usual.randint(1, 600)


@pytest.mark.parametrize("lean", [2, -2, 0.5, None, "1"])
def test_a_lean_is_one_way_the_other_or_none(lean: object) -> None:
    with pytest.raises(ValueError, match="lean"):
        stream("any/key", OwnerType(0.0), lean)  # type: ignore[arg-type]


def test_an_average_owner_is_in_the_middle_of_every_habit() -> None:
    # The owner's type is half of a leaning draw. Who is average in type is nearer the middle of
    # each habit than the habit's own dice say, and on the same side of it.
    rng, usual = stream("any/key", OwnerType(0.0), 1), Random("any/key")
    for _ in range(50):
        drawn_now, before = rng.random() - 0.5, usual.random() - 0.5
        assert abs(drawn_now) < abs(before)
        assert (drawn_now > 0) == (before > 0)


# --- On: every habit keeps its spread ---


@pytest.mark.parametrize("lean", [1, -1])
def test_a_leaning_number_is_as_likely_anywhere_as_before(lean: int) -> None:
    numbers = drawn("even", lean, lambda rng: rng.random())
    assert all(0 <= number < 1 for number in numbers)
    tenths = Counter(int(number * 10) for number in numbers)
    for tenth in range(10):
        assert tenths[tenth] / len(numbers) == pytest.approx(0.1, abs=0.02)


@pytest.mark.parametrize("lean", [1, -1])
def test_whole_numbers_and_picks_keep_their_shares(lean: int) -> None:
    dice = Counter(drawn("dice", lean, lambda rng: rng.randint(1, 6)))
    assert sorted(dice) == [1, 2, 3, 4, 5, 6]
    picks = Counter(drawn("pick", lean, lambda rng: rng.choice(("a", "b", "c"))))
    steps = Counter(drawn("step", lean, lambda rng: rng.randrange(4)))
    for counted, values in ((dice, 6), (picks, 3), (steps, 4)):
        for value in counted:
            assert counted[value] / len(STORES) == pytest.approx(1 / values, abs=0.025)


@pytest.mark.parametrize("lean", [1, -1])
def test_weighted_picks_keep_their_weights(lean: int) -> None:
    picks = Counter(drawn("weighted", lean, lambda rng: rng.choices((0.0, 0.5, 1.0), (1, 3, 6))[0]))
    for value, share in ((0.0, 0.1), (0.5, 0.3), (1.0, 0.6)):
        assert picks[value] / len(STORES) == pytest.approx(share, abs=0.025)


# --- On: and they lean with the owner ---


DRAWS = {
    "random": lambda rng: rng.random(),
    "uniform": lambda rng: rng.uniform(14, 56),
    "randint": lambda rng: rng.randint(100, 170),
    "randrange": lambda rng: rng.randrange(91),
    "choice": lambda rng: rng.choice((1, 3, 7, 14)),
    "choices": lambda rng: rng.choices((0.0, 0.5, 1.0), (1, 3, 6))[0],
}


@pytest.mark.parametrize("how", sorted(DRAWS))
def test_every_kind_of_draw_leans_with_the_owner(how: str) -> None:
    up = correlation(careful(), drawn(how, 1, DRAWS[how]))
    down = correlation(careful(), drawn(how, -1, DRAWS[how]))
    none = correlation(careful(), drawn(how, 0, DRAWS[how]))
    # A pick out of three or four values shows less of the lean than a number does.
    assert 0.3 < up < STRENGTH + 0.05
    assert -STRENGTH - 0.05 < down < -0.3
    assert abs(none) < 0.05


def test_a_second_number_of_the_same_stream_leans_as_well() -> None:
    def second(rng: Random) -> float:
        rng.random()
        return rng.random()

    assert correlation(careful(), drawn("second", 1, second)) > 0.4


def test_two_leaning_habits_go_together_and_a_third_does_not() -> None:
    first = drawn("first", 1, DRAWS["random"])
    other = drawn("other", 1, DRAWS["random"])
    against = drawn("against", -1, DRAWS["random"])
    alone = drawn("alone", 0, DRAWS["random"])
    assert correlation(first, other) == pytest.approx(STRENGTH**2, abs=0.06)
    assert correlation(first, against) == pytest.approx(-(STRENGTH**2), abs=0.06)
    assert abs(correlation(first, alone)) < 0.05


@pytest.mark.parametrize("how", sorted(DRAWS))
def test_a_store_stays_close_to_what_it_drew_before(how: str) -> None:
    # The owner pulls on the store's own draw. They do not replace it, whatever kind of draw it is.
    # A pick out of three values can only move by a whole step, so it shows less of this.
    before = drawn("same", 0, DRAWS[how])
    after = drawn("same", 1, DRAWS[how])
    assert correlation(before, after) > (0.65 if how == "choices" else 0.75)


# --- The habits of an owner that lean, and those that do not ---

# Where a careful owner's draw goes. 1: higher or more often, -1: lower or less often.
HABITS = {
    "markdown_after_days": -1,
    "full_price_share": -1,
    "campaign_review_days": -1,
    "cover_pct": 1,
    "margin_pct": 1,
    "quiet_days": -1,
    "quiet_gaps_pct": -1,
    "quiet_least_days": -1,
    "recount_rest_days": -1,
    "follows_the_rule": 1,
}
BUYING = {"review_days": -1, "skip_probability": -1, "launch_packs": -1, "cash_buffer_bps": 1}
SAME_AS_BEFORE = ("markdown_bps", "campaign_bps", "look_back_days", "doubt_days")
SHOPS = tuple((seed, f"shop-{n}") for seed in (42, 7) for n in range(1500))


@cache
def types() -> tuple[OwnerType, ...]:
    return tuple(owner_type(seed, store_id) for seed, store_id in SHOPS)


@cache
def buyers(on: bool) -> tuple[Buyer, ...]:
    return tuple(
        buyer(seed, store_id, own_habits=True, owner=owner if on else None)
        for (seed, store_id), owner in zip(SHOPS, types(), strict=True)
    )


def leans(values: list[float]) -> float:
    return correlation([owner.careful for owner in types()], values)


def same_spread(before: list[float], after: list[float]) -> None:
    """The same middle and the same width, to within what 3,000 stores can show."""
    assert fmean(after) == pytest.approx(fmean(before), abs=0.08 * pstdev(before))
    assert pstdev(after) == pytest.approx(pstdev(before), rel=0.08)


def test_without_a_type_the_owner_is_todays() -> None:
    for seed, store_id in SHOPS[:200]:
        assert buyer(seed, store_id, own_habits=True) == buyer(
            seed, store_id, own_habits=True, owner=None
        )
        assert owner_habits(seed, store_id) == owner_habits(seed, store_id, None)


def test_a_type_alone_changes_no_owner_of_the_short_lists() -> None:
    # The type leans the owner's own habits. Where those are off there is nothing to lean.
    for (seed, store_id), owner in zip(SHOPS[:200], types(), strict=False):
        assert buyer(seed, store_id, owner=owner) == buyer(seed, store_id)


@pytest.mark.parametrize("name", sorted(HABITS))
def test_an_owners_habit_leans_and_keeps_its_spread(name: str) -> None:
    before = [float(getattr(made.habits, name)) for made in buyers(False)]
    after = [float(getattr(made.habits, name)) for made in buyers(True)]
    assert leans(after) * HABITS[name] > 0.2
    assert abs(leans(before)) < 0.06
    same_spread(before, after)


def test_more_of_the_careful_order_by_the_rule_and_the_others_change_as_much_as_before() -> None:
    before = [made.habits for made in buyers(False)]
    after = [made.habits for made in buyers(True)]
    # Fewer changes over all owners, because more of the careful make none at all.
    assert leans([habits.changes_share for habits in after]) < -0.1
    same_spread([h.changes_share for h in before], [h.changes_share for h in after])
    both = [(was, now) for was, now in zip(before, after, strict=True)]
    assert all(
        (was.changes_share, was.round_to) == (now.changes_share, now.round_to)
        for was, now in both
        if not was.follows_the_rule
        and not now.follows_the_rule
        and was.changes_share
        and now.changes_share
    )


@pytest.mark.parametrize("name", sorted(BUYING))
def test_the_buying_routine_leans_and_keeps_its_spread(name: str) -> None:
    before = [float(getattr(made, name)) for made in buyers(False)]
    after = [float(getattr(made, name)) for made in buyers(True)]
    assert leans(after) * BUYING[name] > 0.2
    same_spread(before, after)


@pytest.mark.parametrize("name", SAME_AS_BEFORE)
def test_what_is_no_matter_of_care_is_drawn_as_before(name: str) -> None:
    for before, after in zip(buyers(False), buyers(True), strict=True):
        assert getattr(after.habits, name) == getattr(before.habits, name)


def test_fewer_of_the_careful_never_cancel_a_late_order() -> None:
    before = [late_patience(seed, store_id) for seed, store_id in SHOPS]
    after = [
        late_patience(seed, store_id, owner)
        for (seed, store_id), owner in zip(SHOPS, types(), strict=True)
    ]
    assert before[:200] == [late_patience(seed, store_id, None) for seed, store_id in SHOPS[:200]]
    assert leans([float(patience.days is None) for patience in after]) < -0.2
    never = [fmean(patience.days is None for patience in drawn) for drawn in (before, after)]
    assert never[1] == pytest.approx(never[0], abs=0.03)
    # Who cancels with and without a type waits the same number of days.
    both = [(was.days, now.days) for was, now in zip(before, after, strict=True)]
    assert all(was == now for was, now in both if was is not None and now is not None)
    same_spread(
        [float(was) for was, _ in both if was is not None],
        [float(now) for _, now in both if now is not None],
    )


def test_the_careful_keep_their_shelves_level() -> None:
    before = [level_shelves(seed, store_id) for seed, store_id in SHOPS]
    after = [
        level_shelves(seed, store_id, owner)
        for (seed, store_id), owner in zip(SHOPS, types(), strict=True)
    ]
    assert before[:200] == [level_shelves(seed, store_id, None) for seed, store_id in SHOPS[:200]]
    assert leans([rule.per_arrival for rule in after]) > 0.2
    same_spread([rule.per_arrival for rule in before], [rule.per_arrival for rule in after])
    # The same owners never clear. The others clear sooner the more careful they are.
    for was, now in zip(before, after, strict=True):
        assert (now.clears_after_days is None) == (was.clears_after_days is None)
    clears = [
        (owner.careful, float(was.clears_after_days), float(now.clears_after_days))
        for owner, was, now in zip(types(), before, after, strict=True)
        if now.clears_after_days is not None and was.clears_after_days is not None
    ]
    care, days_before, days_after = (list(column) for column in zip(*clears, strict=True))
    assert correlation(care, days_after) < -0.3
    same_spread(days_before, days_after)
    # What a clearer pays and what the store opens with are no matter of care.
    for was, now in zip(before, after, strict=True):
        assert (now.clearing_pct, now.start_weeks) == (was.clearing_pct, was.start_weeks)


def test_the_careful_drop_more_and_go_less_by_their_own_taste() -> None:
    before = [drop_rule(seed, store_id) for seed, store_id in SHOPS]
    after = [
        drop_rule(seed, store_id, owner)
        for (seed, store_id), owner in zip(SHOPS, types(), strict=True)
    ]
    assert before[:200] == [drop_rule(seed, store_id, None) for seed, store_id in SHOPS[:200]]
    assert leans([rule.per_arrival for rule in after]) > 0.2
    assert leans([rule.taste for rule in after]) < -0.2
    same_spread([rule.per_arrival for rule in before], [rule.per_arrival for rule in after])
    same_spread([rule.taste for rule in before], [rule.taste for rule in after])
    assert [rule.phase for rule in after] == [rule.phase for rule in before]


def test_fewer_of_the_careful_see_no_season_coming() -> None:
    stores = [(seed, business(seed, index)) for seed in (42, 7) for index in range(1500)]
    kinds = [owner_type(seed, store.store_id) for seed, store in stores]
    calendars = [store_calendar(seed, store) for seed, store in stores]
    before = [
        season_view(seed, store, calendar)
        for (seed, store), calendar in zip(stores, calendars, strict=True)
    ]
    after = [
        season_view(seed, store, calendar, owner)
        for (seed, store), calendar, owner in zip(stores, calendars, kinds, strict=True)
    ]
    assert before[:200] == [
        season_view(seed, store, calendar, None)
        for (seed, store), calendar in zip(stores[:200], calendars, strict=False)
    ]
    care = [owner.careful for owner in kinds]
    assert correlation(care, [float(view is None) for view in after]) < -0.2
    blind = [fmean(view is None for view in drawn) for drawn in (before, after)]
    assert blind[1] == pytest.approx(blind[0], abs=0.03)
    # Who sees a season with and without a type sees it equally well, and believes the same.
    both = [(was, now) for was, now in zip(before, after, strict=True) if was and now]
    assert len(both) > 1000
    assert all(was == now for was, now in both)
    same_spread(
        [view.sight for view in before if view is not None],
        [view.sight for view in after if view is not None],
    )
