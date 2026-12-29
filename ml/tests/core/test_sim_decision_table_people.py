"""The policy table with settings that let people answer to what the owner did, by hand.

With these settings two policies do not hear the same requests, and not the same people walk in. The
world is still the same one. So the table goes by who set out for the store, and has lines of its
own for whoever never got to ask. Each case here is one store with a handful of shoppers. Whole
generated stores are in tests/integration/test_sim_decision_table_rules.py.
"""

from collections.abc import Mapping, Sequence
from dataclasses import dataclass, replace
from datetime import timedelta
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, DAY_TWO, SIZE_8, SIZE_9, FixtureStore, at
from test_sim_comes_again import WrittenHope, box, office
from test_sim_decision_table import saved, shop
from test_sim_measure import add_rows, ordered
from test_sim_memory import WrittenMemory
from test_sim_on_the_wall import WrittenWall
from test_sim_weekly import run

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import DayDemand, PatientDemand, Request, StoreScenario
from jambo_ml.simulate.decision_table import (
    PolicyTable,
    compare_policies,
    table_markdown,
)
from jambo_ml.simulate.observations.hidden import StoreClosing
from jambo_ml.simulate.observations.observed import ObservedPosting
from jambo_ml.simulate.truth import who_set_out


def on(name: str, **changes: object) -> StoreScenario:
    """The store of the five shoppers, in a run that says it has this setting."""
    return shop(options={name: True}, **changes)


def side_by_side(root: Path, **scenarios: StoreScenario) -> tuple[PolicyTable, Mapping]:
    runs = [saved(root, name, scenario) for name, scenario in scenarios.items()]
    table = compare_policies(runs, labels=list(scenarios))
    return table, {money.policy: money for money in table.currencies["CAD"]}


def test_the_settings_have_to_be_the_same_in_every_run(tmp_path: Path) -> None:
    one, other = saved(tmp_path, "one", on("lost_shoppers")), saved(tmp_path, "other", shop())
    with pytest.raises(ValueError, match="same world.*lost_shoppers is on in .*one.* off in .*oth"):
        compare_policies([one, other], labels=["one", "other"])


def test_a_table_without_any_of_them_says_nothing_of_them(tmp_path: Path) -> None:
    table, both = side_by_side(tmp_path, one=shop(), other=shop(units=(5, 3)))
    assert table.settings == ()
    assert "settings" not in table.to_json() and "stayed_home" not in table.to_json()
    text = table_markdown(table)
    assert "stayed at home" not in text and "## What these settings change" not in text
    assert both["one"].stayed_home_requests is None


# --- lost_shoppers ---


def test_who_stayed_at_home_is_counted_apart_and_not_as_missed(tmp_path: Path) -> None:
    """Two of the five stay at home under one owner, and nobody does under the other."""
    memory = WrittenMemory(at_home=frozenset({"r4", "r5"}))
    one = replace(on("lost_shoppers"), memory=memory)
    other = replace(on("lost_shoppers"), memory=WrittenMemory())
    table, both = side_by_side(tmp_path, one=one, other=other)
    assert table.settings == ("lost_shoppers",)
    assert table.store_days_with_other_requests == 0  # all five wanted something in both
    # r1 and r2 got theirs and r3 took a 9. In the other r4 and r5 came too and left with nothing.
    assert (both["one"].requests, both["other"].requests) == (3, 5)
    assert (both["one"].lost_requests, both["other"].lost_requests) == (0, 2)
    assert (both["one"].lost_sales_cents, both["other"].lost_sales_cents) == (0, 24000)
    assert (both["one"].stayed_home_requests, both["other"].stayed_home_requests) == (2, 0)
    # Missed is who came and left without it. So the owner who let two stay away looks better there,
    # and the rows right under it say why.
    assert both["one"].first_choices_missed_share == 1 / 3
    assert both["other"].first_choices_missed_share == 3 / 5
    assert (both["one"].stayed_home_share, both["other"].stayed_home_share) == (2 / 5, 0)
    text = table_markdown(table)
    rows = text.splitlines()
    at_missed = rows.index("| First choices missed | 33.3% | 60.0% |")
    assert rows[at_missed + 1 : at_missed + 3] == [
        "| Lost regulars, who stayed at home | 2 | 0 |",
        "| Lost regulars, as a share of those who would have come | 40.0% | 0.0% |",
    ]
    assert "no money is put on them" in text
    assert "before the owner had a say in it" in text


def test_people_who_are_nowhere_are_another_world(tmp_path: Path) -> None:
    """Fewer visits are fine when the others stayed at home, and refused when nobody knows why."""
    memory = WrittenMemory()
    one = replace(on("lost_shoppers"), memory=memory)
    runs = [
        saved(tmp_path, "one", one),
        saved(tmp_path, "other", replace(on("lost_shoppers", visits=8), memory=WrittenMemory())),
    ]
    with pytest.raises(ValueError, match="same world.*had 9 people who set out on 2026-03-02"):
        compare_policies(runs, labels=["one", "other"])


def test_who_set_out_is_the_traffic_of_a_run_without_the_settings(tmp_path: Path) -> None:
    result = run(shop(days=2))
    rows = who_set_out(saved(tmp_path, "plain", result)).select("day", "visits", "requests").rows()
    assert rows == [(row.day, row.visits, row.requests) for row in result.hidden.traffic]


# --- patient_shoppers ---


@dataclass
class WrittenWaiters:
    """These go home on the first day, and some of them come back on the third."""

    waits: frozenset[str] = frozenset()
    back: tuple[str, ...] = ()

    def fresh(self) -> "WrittenWaiters":
        return self

    def who_waits(
        self, day: BusinessDay, demand: DayDemand, discount_bps: Mapping[str, int]
    ) -> PatientDemand:
        if day.day == DAY_ONE:
            gone = tuple(r for r in demand.requests if r.request_id in self.waits)
            left = tuple(r for r in demand.requests if r.request_id not in self.waits)
            return PatientDemand(DayDemand(demand.visits - len(gone), left), waits=gone)
        if day.day == DAY_THREE:
            again = {f"{DAY_THREE}/waited/{name}": name for name in self.back}
            here = tuple(Request(name, at(DAY_THREE, 12), SIZE_8) for name in again)
            whole = DayDemand(demand.visits + len(here), (*demand.requests, *here))
            return PatientDemand(whole, comes=again)
        return PatientDemand(demand)


def test_who_went_home_to_wait_set_out_and_missed_nothing(tmp_path: Path) -> None:
    """r2, r4 and r5 wait for a lower price under one owner. r4 is back on the third day."""
    waiters = WrittenWaiters(frozenset({"r2", "r4", "r5"}), back=("r4",))
    one = replace(on("patient_shoppers"), patience=waiters)
    other = replace(on("patient_shoppers"), patience=WrittenWaiters())
    table, both = side_by_side(tmp_path, one=one, other=other)
    assert table.store_days_with_other_requests == 0
    # r1 and r3 got theirs, and by the third day there is no 8 left for r4.
    assert (both["one"].requests, both["one"].lost_requests) == (3, 1)
    assert both["one"].lost_sales_cents == 12000
    assert both["one"].first_choices_missed_share == 1 / 3
    waited = [
        (row.waited_requests, row.waited_back_requests, row.waited_gone_cents)
        for row in both.values()
    ]
    assert waited == [(3, 1, 24000), (0, 0, 0)]
    text = table_markdown(table)
    assert "| Went home to wait for a markdown | 3 | 0 |" in text
    assert "| Came back for that markdown | 1 | 0 |" in text
    assert "| List price of what the others waited for | 240.00 | 0.00 |" in text


def test_who_set_out_is_the_same_on_the_day_they_go_and_the_day_they_are_back(
    tmp_path: Path,
) -> None:
    waiters = WrittenWaiters(frozenset({"r2", "r4"}), back=("r4",))
    run_dir = saved(tmp_path, "one", replace(on("patient_shoppers", days=3), patience=waiters))
    plain = saved(tmp_path, "plain", shop(days=3))
    assert who_set_out(run_dir).equals(who_set_out(plain))


# --- comes_again ---


def with_a_box(root: Path, name: str, scenario: StoreScenario, variant: str = SIZE_8) -> Path:
    """The run of this store with one more unit of it, which comes in on the second morning."""
    boxes = office({DAY_TWO: (box(DAY_TWO, 1, variant),)})
    result = run(replace(scenario, back_office=boxes))
    return saved(root, name, add_rows(result, ordered("po-1", day=0, promised=1, units=1)))


def test_who_comes_again_is_one_person_and_the_table_says_what_they_bought_in_the_end(
    tmp_path: Path,
) -> None:
    """r4 comes again on the third day. Under one owner there is an 8 by then."""
    one, other = (replace(on("comes_again"), hope=WrittenHope({DAY_THREE: "r4"})) for _ in "ab")
    runs = [with_a_box(tmp_path, "one", one), saved(tmp_path, "other", other)]
    table = compare_policies(runs, labels=["one", "other"])
    both = {money.policy: money for money in table.currencies["CAD"]}
    # Five people asked, and r4 and r5 left with nothing the first time, under both.
    for money in both.values():
        assert (money.requests, money.lost_requests, money.lost_sales_cents) == (5, 2, 24000)
        assert money.first_choices_missed_share == 3 / 5
    came = [
        (row.came_again_requests, row.bought_again_requests, row.bought_again_cents)
        for row in both.values()
    ]
    assert came == [(1, 1, 12000), (1, 0, 0)]
    assert both["one"].units_sold == both["other"].units_sold + 1
    text = table_markdown(table)
    assert "| Came again for what was gone | 1 | 1 |" in text
    assert "| Left with something that time | 1 | 0 |" in text
    assert "| List price of what these had wanted | 120.00 | 0.00 |" in text


def test_who_comes_again_did_not_set_out_a_second_time(tmp_path: Path) -> None:
    """They come on a day of their own under each owner, or never. It is one world all the same."""
    twice = WrittenHope({DAY_TWO: "r4", DAY_THREE: "r4"})
    runs = [
        saved(tmp_path, name, replace(on("comes_again", days=3), hope=hope))
        for name, hope in (("twice", twice), ("never", WrittenHope({})))
    ]
    first, second = map(who_set_out, runs)
    assert first.equals(second)
    twice_came, never = compare_policies(runs, labels=["twice", "never"]).currencies["CAD"]
    # One person who came two times more is one person.
    assert (twice_came.came_again_requests, never.came_again_requests) == (1, 0)


# --- on_the_wall ---


def two_shoes(*names: str, **changes: object) -> StoreScenario:
    """The size 9 is another shoe here, for the wall shows shoes. The one they want costs 200."""
    plain = shop(options=dict.fromkeys(names, True), **changes)
    wanted, other = plain.variants
    variants = (replace(wanted, list_price_cents=20000), replace(other, style_id="another"))
    return replace(plain, variants=variants, price_cents={SIZE_8: 20000, SIZE_9: 12000})


def test_what_counts_is_what_they_wanted_and_not_what_they_asked_for(tmp_path: Path) -> None:
    """There is no size 8. Under one owner everybody sees that, and under the other all ask."""

    def sees_it(wants: Request) -> Request | None:
        """r1 and r2 ask for a 9 instead, r4 leaves without a word, and the others ask anyway."""
        if wants.request_id in ("r1", "r2"):
            return replace(wants, first_choice=SIZE_9)
        return None if wants.request_id == "r4" else wants

    one = replace(two_shoes("on_the_wall", units=(0, 1)), wall=WrittenWall(sees_it))
    other = replace(two_shoes("on_the_wall", units=(0, 1)), wall=WrittenWall())
    table, both = side_by_side(tmp_path, one=one, other=other)
    assert table.store_days_with_other_requests == 0
    # One gets the only 9, and four leave with nothing. That is so whether they say a word or not.
    for money in both.values():
        assert (money.requests, money.lost_requests, money.substitutes) == (5, 4, 1)
        assert money.lost_sales_cents == 4 * 20000
        assert money.first_choices_missed_share == 1
    seen = [(row.asked_instead_requests, row.silent_requests) for row in both.values()]
    assert seen == [(2, 1), (0, 0)]
    text = table_markdown(table)
    assert "| Asked for another shoe than they wanted | 2 | 0 |" in text
    assert "| Left without a word | 1 | 0 |" in text


def test_who_comes_again_for_the_other_shoe_had_wanted_the_first(tmp_path: Path) -> None:
    """r2 wants the 8, asks for the 9 when the last one is just sold, and gets one later.

    So the money is that of the 8 both times, and not that of the shoe they went home with.
    """
    asks = WrittenWall(lambda wants: replace(wants, first_choice=SIZE_9))
    wants = (Request("r1", at(DAY_ONE, 11), SIZE_8), Request("r2", at(DAY_ONE, 12), SIZE_8))
    scenario = two_shoes("comes_again", "on_the_wall", units=(0, 1), shoppers=wants, days=3)
    scenario = replace(scenario, wall=asks, hope=WrittenHope({DAY_THREE: "r2"}))
    run_dir = with_a_box(tmp_path, "one", scenario, SIZE_9)
    money, _ = compare_policies([run_dir, run_dir], labels=["one", "other"]).currencies["CAD"]
    assert (money.requests, money.substitutes) == (2, 1)
    assert (money.lost_requests, money.lost_sales_cents) == (1, 20000)
    assert (money.came_again_requests, money.bought_again_cents) == (1, 20000)


# --- baskets ---


def pair(name: str, hour: int, second: str, *alternatives: str) -> Request:
    """Somebody who wants an 8, and would ask for a second thing once they have the first."""
    also = Request(f"{name}/2", at(DAY_ONE, hour), second)
    return Request(name, at(DAY_ONE, hour), SIZE_8, alternatives, second=also)


def test_a_second_wish_that_was_never_spoken_is_lost_too(tmp_path: Path) -> None:
    """Under one owner there is no 8, so both leave and nobody hears that they want a 9 as well."""
    wants = [pair("r1", 11, SIZE_9), pair("r2", 12, SIZE_9)]
    one = two_shoes("baskets", units=(0, 1), shoppers=wants)
    other = two_shoes("baskets", units=(1, 1), shoppers=wants)
    table, both = side_by_side(tmp_path, one=one, other=other)
    assert table.store_days_with_other_requests == 0
    # Two people with two wishes each, whatever the store has.
    assert [money.requests for money in both.values()] == [4, 4]
    assert [money.lost_requests for money in both.values()] == [4, 2]
    assert both["one"].lost_sales_cents == 2 * 20000 + 2 * 12000
    assert both["other"].lost_sales_cents == 20000 + 12000
    assert [money.unspoken_requests for money in both.values()] == [2, 1]
    assert [money.unspoken_cents for money in both.values()] == [24000, 12000]
    assert both["one"].first_choices_missed_share == 1
    assert both["other"].first_choices_missed_share == 0.5
    text = table_markdown(table)
    assert "| Second wishes that nobody heard | 2 | 1 |" in text
    assert "| List price of these | 240.00 | 120.00 |" in text


def test_a_second_wish_for_the_shoe_they_left_with_is_not_lost(tmp_path: Path) -> None:
    """They see that the 8 is gone and ask for the 9 at once, which was their second wish."""
    asks = WrittenWall(lambda wants: replace(wants, first_choice=SIZE_9, second=None))
    scenario = two_shoes("baskets", "on_the_wall", units=(0, 1), shoppers=[pair("r1", 11, SIZE_9)])
    run_dir = saved(tmp_path, "one", replace(scenario, wall=asks))
    money, _ = compare_policies([run_dir, run_dir], labels=["one", "other"]).currencies["CAD"]
    assert (money.requests, money.substitutes, money.lost_requests) == (1, 1, 0)
    assert (money.lost_sales_cents, money.unspoken_requests) == (0, 0)


# --- cuts_hours ---


def owed(reference: str, cents: int, kind: str = "invoice") -> ObservedPosting:
    when = at(DAY_THREE, 20)
    name, day = f"{kind}/{reference}", DAY_THREE
    return ObservedPosting(
        "run-1", "store-0", name, 0, when, when, day, kind, reference, cents, due_day=None
    )


def test_the_wages_have_a_line_and_the_margin_is_before_them(tmp_path: Path) -> None:
    rows = [
        owed("staff/wages/1", 70000),
        owed("staff/wages/2", 60000),
        owed("staff/wages/1", 70000, kind="payment"),
        owed("landlord/rent/1", 300000),
    ]
    result = run(on("cuts_hours"))
    paid = replace(result, observed=replace(result.observed, postings=tuple(rows)))
    runs = [saved(tmp_path, "one", paid), saved(tmp_path, "other", result)]
    table = compare_policies(runs, labels=["one", "other"])
    one, other = table.currencies["CAD"]
    assert (one.wages_cents, other.wages_cents) == (130000, 0)
    assert one.gross_margin_cents == other.gross_margin_cents
    text = table_markdown(table)
    assert "| Wages that fell due | 1,300.00 | 0.00 |" in text
    assert "Gross margin is before wages" in text


# --- Stores that closed for good ---


def two_stores(root: Path, name: str, *, closes: bool) -> Path:
    """Two stores in dollars of one currency. The second one can close on the third day."""
    stores = (shop(options={}, store=FixtureStore(f"store-{n}"), days=5) for n in range(2))
    result = run(*stores)
    if not closes:
        return saved(root, name, result)
    row = StoreClosing("run-1", "store-1", "closed", 0, at(DAY_THREE, 22), DAY_THREE)

    def until_then(rows: Sequence[object]) -> tuple[object, ...]:
        return tuple(r for r in rows if r.store_id != "store-1" or r.day <= DAY_THREE)

    hidden = replace(
        result.hidden,
        closings=(row,),
        traffic=until_then(result.hidden.traffic),
        balances=until_then(result.hidden.balances),
    )
    return saved(root, name, replace(result, hidden=hidden))


def test_a_store_that_closed_under_one_policy_is_in_the_money_of_none(tmp_path: Path) -> None:
    runs = [two_stores(tmp_path, name, closes=name == "ruins") for name in ("ruins", "keeps")]
    table = compare_policies(runs, labels=["ruins", "keeps"])
    ruins, keeps = table.currencies["CAD"]
    assert (table.stores, ruins.stores, keeps.stores, table.store_days) == (1, 1, 1, 5)
    assert (ruins.closed_stores, keeps.closed_stores) == (1, 0)
    assert ruins.revenue_cents == keeps.revenue_cents == 3 * 12000  # of the first store alone
    assert [(row.policy, row.closed_on, row.until) for row in table.left_out] == [
        ("ruins", DAY_THREE, DAY_THREE),
        ("keeps", None, DAY_ONE + timedelta(days=4)),
    ]
    assert {row.store_id for row in table.left_out} == {"store-1"}
    assert {row.revenue_cents for row in table.left_out} == {3 * 12000}
    assert {row.gross_margin_cents for row in table.left_out} == {3 * (12000 - 5000)}
    text = table_markdown(table)
    assert text.split("|---|", 1)[1].splitlines()[1] == "| Stores that closed for good | 1 | 0 |"
    assert f"- **ruins**: 1. store-1 on {DAY_THREE}\n- **keeps**: 0.\n" in text
    assert f'"closed_on": "{DAY_THREE}"' in table.to_json()


def test_the_other_store_says_nothing_of_it_when_none_closed(tmp_path: Path) -> None:
    runs = [two_stores(tmp_path, name, closes=False) for name in ("one", "other")]
    table = compare_policies(runs, labels=["one", "other"])
    assert table.stores == 2
    assert "closed" not in table.to_json()
    assert "closed for good" not in table_markdown(table)
