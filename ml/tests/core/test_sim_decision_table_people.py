"""The policy table with settings that let people answer to what the owner did, by hand.

With these settings two policies do not hear the same requests, and not the same people walk in. The
world is still the same one. So the table goes by who set out for the store, and has lines of its
own for whoever never got to ask. Each case here is one store with a handful of shoppers. Whole
generated stores are in tests/integration/test_sim_decision_table_rules.py.
"""

from collections.abc import Mapping
from dataclasses import dataclass, replace
from pathlib import Path

import pytest
from sim_fixture import DAY_ONE, DAY_THREE, SIZE_8, at
from test_sim_decision_table import saved, shop
from test_sim_memory import WrittenMemory
from test_sim_weekly import run

from jambo_ml.simulate.core.clock import BusinessDay
from jambo_ml.simulate.core.interfaces import DayDemand, PatientDemand, Request, StoreScenario
from jambo_ml.simulate.decision_table import (
    PolicyTable,
    compare_policies,
    table_markdown,
)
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


def test_who_stayed_at_home_set_out_and_counts_as_missed(tmp_path: Path) -> None:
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
    # The three who did not get their first choice are three either way.
    assert both["one"].first_choices_missed_share == 3 / 5
    assert both["other"].first_choices_missed_share == 3 / 5
    text = table_markdown(table)
    assert "| Would have asked, and stayed at home | 2 | 0 |" in text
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
