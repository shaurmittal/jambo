"""A floor that can be full (docs/world/BUSY-FLOOR.md)."""

from dataclasses import replace
from random import Random
from statistics import mean

import pytest

from jambo_ml.simulate.world.busy_floor import (
    AtWork,
    BusyFloor,
    Comes,
    Helped,
    Left,
    busy_floor,
    load_by_hour,
    serve,
)

SEED, SHOP = 42, "store-7"
RULE = BusyFloor(minutes=10, help_themselves=0.0, patience=5, hurries=0.2, less_help=0.5)
DAY = 480.0


def staff(count: int) -> list[AtWork]:
    return [AtWork(f"p{n}", 0, DAY) for n in range(count)]


def crowd(count: int, name: str = "a") -> list[Comes]:
    luck = Random(name)
    return [Comes(f"{name}-{n}", luck.uniform(0, DAY)) for n in range(count)]


def lost(count: int, people: int, rule: BusyFloor = RULE) -> float:
    """The share that leaves, over many days with so many shoppers."""
    left = 0
    for day in range(40):
        said = serve(rule, SEED, SHOP, crowd(count, f"day-{day}"), staff(people))
        assert len(said) == count
        left += sum(isinstance(how, Left) for how in said.values())
    return left / 40 / count


def test_a_quiet_floor_loses_almost_nobody_and_a_full_one_many() -> None:
    quiet, some, full = lost(5, 2), lost(40, 2), lost(120, 2)
    assert quiet < 0.02 < some < 0.3 < full
    # Two people cannot serve more than there are hours for.
    assert full > 1 - 2 * DAY / (120 * RULE.minutes * 0.8)


def test_one_more_person_helps_where_it_is_full_and_not_where_it_is_quiet() -> None:
    assert lost(5, 2) - lost(5, 3) < 0.02
    assert lost(80, 2) - lost(80, 3) > 0.15


def test_nobody_is_helped_by_two_or_by_somebody_who_is_not_there() -> None:
    works = [AtWork("early", 0, 200), AtWork("late", 180, 400)]
    comes = {who.visit_id: who.at for who in crowd(60)}
    said = serve(RULE, SEED, SHOP, crowd(60), works)
    busy: dict[str, float] = {}
    for name, how in said.items():
        if isinstance(how, Left):
            assert how.waited > 0
            continue
        begins = comes[name] + how.waited
        shift = next(one for one in works if one.person_id == how.person_id)
        assert shift.starts <= begins < shift.ends
        assert begins >= busy.get(how.person_id, 0) - 1e-9
        busy[how.person_id] = begins + how.minutes
        assert how.waited >= 0 and 0 <= how.rush <= 1
    assert not [n for n, how in said.items() if comes[n] > 400 and isinstance(how, Helped)]


def test_whoever_waits_in_vain_leaves_when_their_patience_is_over() -> None:
    # One person has the only seller all day, so whoever leaves has waited as long as they would.
    long = replace(RULE, minutes=100_000)
    said = serve(long, SEED, SHOP, [Comes("first", 0.0), *crowd(2_000)], staff(1))
    waited = [how.waited for how in said.values() if isinstance(how, Left)]
    assert mean(waited) == pytest.approx(RULE.patience, rel=0.1)


def test_the_staff_hurry_when_others_wait() -> None:
    patient = replace(RULE, patience=1_000)
    calm = serve(replace(patient, hurries=0.0), SEED, SHOP, crowd(60), staff(2))
    fast = serve(patient, SEED, SHOP, crowd(60), staff(2))
    pushed = [name for name, how in fast.items() if isinstance(how, Helped) and how.rush == 1]
    assert pushed
    for name in pushed:
        assert fast[name].minutes == pytest.approx(0.8 * calm[name].minutes)


def test_whoever_is_helped_while_others_wait_hears_less() -> None:
    waits = replace(RULE, patience=30)
    said = [
        how
        for day in range(40)
        for how in serve(waits, SEED, SHOP, crowd(70, f"d{day}"), staff(2)).values()
        if isinstance(how, Helped)
    ]
    calm = [how.offered for how in said if how.rush == 0]
    rush = [how.offered for how in said if how.rush == 1]
    assert mean(calm) == 1.0
    assert mean(rush) == pytest.approx(1 - RULE.less_help, abs=0.05)


def test_a_shopper_is_the_same_whoever_else_comes_and_whoever_works() -> None:
    """With enough people the same shopper takes the same time, in any crowd."""
    few = serve(RULE, SEED, SHOP, crowd(10), staff(30))
    more = serve(RULE, SEED, SHOP, [*crowd(10), *crowd(10, "b")], staff(40))
    assert {n: how.minutes for n, how in few.items()} == {n: more[n].minutes for n in few}


def test_those_who_help_themselves_only_need_the_till() -> None:
    alone = replace(RULE, help_themselves=1.0)
    assert {how.minutes for how in serve(alone, SEED, SHOP, crowd(5), staff(9)).values()} == {2.0}
    assert alone.minutes_each == 2.0
    took = [how.minutes for how in serve(RULE, SEED, SHOP, crowd(3_000), staff(3_000)).values()]
    assert mean(took) == pytest.approx(RULE.minutes_each, rel=0.04)


def test_the_load_is_what_there_is_to_do_for_each_pair_of_hands() -> None:
    assert load_by_hour({0: 6, 2: 12}, [1, 1, 2], 10) == (1.0, 0.0, 1.0)
    assert load_by_hour({0: 1}, [0, 0], 10) == (1.0, 0.0)


def test_a_shoe_shop_takes_longer_than_a_clothes_shop() -> None:
    shoes = [busy_floor(SEED, f"store-{n}", shoes=True).minutes_each for n in range(500)]
    clothes = [busy_floor(SEED, f"store-{n}", shoes=False).minutes_each for n in range(500)]
    assert mean(shoes) > 1.5 * mean(clothes)
    assert busy_floor(SEED, SHOP, shoes=True) == busy_floor(SEED, SHOP, shoes=True)


def test_a_shop_with_few_hands_lets_more_people_help_themselves() -> None:
    rule = replace(RULE, most_at_work=0.5)
    # 100 shoppers a week at 11 minutes are 18 hours, and half of 60 hours are there for them.
    assert rule.with_hands(shoppers=100, hours=60) == rule
    tight = rule.with_hands(shoppers=400, hours=60)
    assert tight.minutes_each * 400 / 60 == pytest.approx(30)
    assert replace(tight, help_themselves=0.0) == rule
    # Nobody can be faster than the till.
    assert rule.with_hands(shoppers=9_000, hours=60).help_themselves == 1.0
    assert rule.with_hands(shoppers=0, hours=60) == rule.with_hands(shoppers=10, hours=0) == rule


def test_what_makes_no_sense_is_refused() -> None:
    with pytest.raises(ValueError, match="identity"):
        busy_floor(SEED, "", shoes=True)
    for wrong in ({"minutes": 0}, {"patience": 0}, {"less_help": 1.1}, {"hurries": -0.1}):
        with pytest.raises(ValueError, match="impossible floor"):
            replace(RULE, **wrong)
