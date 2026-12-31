"""What an owner gets to in an evening, held to evenings written by hand (assembly_evenings.py)."""

from dataclasses import dataclass, field, replace
from datetime import date, timedelta

import pytest

from jambo_ml.simulate import assembly_evenings
from jambo_ml.simulate.assembly_evenings import OnTheList, OwnersTime, shoe_of
from jambo_ml.simulate.world.buying import Buyer
from jambo_ml.simulate.world.owner_evenings import OwnerEvenings

MONDAY = date(2026, 1, 5)
DAY = timedelta(days=1)
# Nothing tires this owner, and they pay first. So a test can say how many minutes there are.
RULE = OwnerEvenings(
    minutes=30,
    tired=0,
    full_day=0,
    first="the money",
    sticks_to_it=1.0,
    looks=1.0,
    orders=4.0,
    tags=2.0,
    checks=3.0,
    pays=2.0,
    counts=1.0,
    reminded_after=7,
)


@dataclass
class NoRecords:
    """An evening after a day on which the owner was not in the shop and nothing was sold."""

    def shifts_on(self, _: date) -> tuple[()]:
        return ()

    def sales_on(self, _: date) -> tuple[()]:
        return ()


@dataclass
class Evening:
    time: OwnersTime
    sizes: list[OnTheList] = field(default_factory=list)

    def sit_down(self, day: date, **given: object) -> None:
        self.time.sit_down(day, NoRecords(), self.sizes, **({"to_check": [], "bills": []} | given))


@pytest.fixture(autouse=True)
def never_away(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(assembly_evenings, "owner_away", lambda *_: None)


def owner(minutes: float = 30, every: int = 14, **rule: float) -> OwnersTime:
    policy = Buyer(every, 0.0, 1, 0)
    return OwnersTime(replace(RULE, minutes=minutes, **rule), 42, "store-0", policy, MONDAY)


def shoe(number: int, sold: int = 0, brand: str = "brand-a", **more: bool) -> list[OnTheList]:
    given = {"is_carried": True, "buy_is_due": False} | more
    return [OnTheList(f"store-0/style-{number}/red/{size}", brand, sold, **given) for size in "SM"]


def seen(evening: Evening, day: date) -> set[str]:
    evening.sit_down(day)
    return set(evening.time._seen)


def test_every_shoe_comes_round_once_in_a_while_and_not_every_evening() -> None:
    evening = Evening(owner(minutes=500, every=14), [one for n in range(40) for one in shoe(n)])
    looks = [seen(evening, MONDAY + n * DAY) for n in range(28)]
    for n in range(40):
        when = [day for day, shoes in enumerate(looks) if f"store-0/style-{n}/red" in shoes]
        assert len(when) == 2 and when[1] - when[0] == 14
    assert max(map(len, looks)) < 12


def test_what_there_was_no_time_for_waits_and_what_sells_goes_first() -> None:
    sizes = shoe(1) + shoe(2, sold=9) + shoe(3)
    # Enough for one brand's order and one look. Everything is due on the last evening of the two.
    evening = Evening(owner(minutes=5), sizes)
    looks = [seen(evening, MONDAY + n * DAY) for n in range(13, 16)]
    assert looks[0] == {"store-0/style-2/red"}
    assert all(len(shoes) == 1 for shoes in looks) and len(set.union(*looks)) == 3
    assert evening.time.spent().shoes_due == 1


def test_a_buy_that_is_due_is_on_their_mind_from_that_day_and_only_once() -> None:
    evening = Evening(owner(), shoe(1, is_carried=False))
    assert seen(evening, MONDAY + 13 * DAY) == set()
    evening.sizes = shoe(1, is_carried=False, buy_is_due=True)
    assert seen(evening, MONDAY + 14 * DAY) == {"store-0/style-1/red"}
    assert seen(evening, MONDAY + 15 * DAY) == set()


def test_all_the_bills_of_one_supplier_are_paid_in_one_go_the_oldest_first() -> None:
    bills = [("a", MONDAY), ("a", MONDAY + DAY), ("b", MONDAY + DAY), ("c", MONDAY + 2 * DAY)]
    time = owner(minutes=4)  # for two suppliers
    Evening(time).sit_down(MONDAY + 3 * DAY, bills=bills)
    assert time.not_tonight(bills, MONDAY + 3 * DAY) == {"c"}
    assert (time.spent().bills_left, time.spent().minutes_used) == (1, 4)


def test_whoever_has_called_is_paid_even_by_an_owner_who_looks_at_the_stock_first() -> None:
    late, today = MONDAY, MONDAY + 20 * DAY
    bills = [("called", late), ("not yet", today - DAY)]
    time = owner(minutes=2, first="the stock")
    Evening(time, [one for n in range(50) for one in shoe(n)]).sit_down(today, bills=bills)
    assert time.not_tonight(bills, today) == {"not yet"}


def test_the_piles_that_are_not_checked_are_left_for_another_evening() -> None:
    time = owner(minutes=7)  # for two piles
    waiting = ["a", "a", "b", "c", "a"]
    Evening(time).sit_down(MONDAY, to_check=waiting)
    assert time.checks_now(waiting) == {"a", "b"}
    assert time.spent().checks_left == 1


def test_tags_and_counts_get_what_is_left() -> None:
    time = owner(minutes=7)
    Evening(time).sit_down(MONDAY)
    wanted = {f"store-0/style-{n}/red/{size}": 2_000 for n in range(5) for size in "SM"}
    done = time.tags_now(wanted)
    # A tag is for the shoe in all its sizes. 7 minutes are three of them and one minute more.
    assert {shoe_of(name) for name in done} == {f"store-0/style-{n}/red" for n in range(3)}
    assert len(done) == 6
    assert time.counts_now(4) == 1
    spent = time.spent()
    assert (spent.tags_left, spent.counts_left, spent.minutes_used) == (2, 3, 7)


def test_an_owner_who_is_away_does_nothing(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(assembly_evenings, "owner_away", lambda *_: "holiday")
    time = owner(minutes=500)
    evening = Evening(time, shoe(1, sold=9))
    bills = [("a", MONDAY - 30 * DAY)]
    evening.sit_down(MONDAY + 13 * DAY, bills=bills, to_check=["a"])
    assert time.not_tonight(bills, MONDAY + 13 * DAY) == {"a"}
    assert time.checks_now(["a"]) == set()
    assert time.tags_now({"store-0/style-1/red/S": 1_000}) == {}
    spent = time.spent()
    assert (spent.away, spent.minutes, spent.minutes_used, spent.shoes_seen) == ("holiday", 0, 0, 0)
