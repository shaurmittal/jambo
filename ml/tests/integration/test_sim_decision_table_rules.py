"""Three buying rules in the same generated stores, where people answer to what the owner did."""

from dataclasses import replace
from datetime import date
from pathlib import Path

import polars as pl
import pytest

from jambo_ml.simulate import decision_table
from jambo_ml.simulate.assembly import WorldOptions
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.decision_table import compare_policies, table_markdown
from jambo_ml.simulate.generate import Settings, make_dataset
from jambo_ml.simulate.truth import who_set_out

MONDAY = date(2026, 1, 5)
RULES = ("owner", "last_month", "weeks_of_stock")
PLAIN = WorldOptions(styles=8)
DAYS = 90


def runs_of(root: Path, name: str, stores: int) -> list[Path]:
    """One run for every rule, with this setting on."""
    options = replace(PLAIN, **{name: True})
    return [
        make_dataset(
            Settings(42, stores, DAYS, MONDAY, replace(options, buying_rule=rule)), rule, root
        )
        for rule in RULES
    ]


@pytest.fixture(scope="module")
def without(tmp_path_factory: pytest.TempPathFactory) -> pl.DataFrame:
    """Who walks in to these stores when no setting lets the owner have a say in it."""
    settings = Settings(42, 8, DAYS, MONDAY, PLAIN)
    run = make_dataset(settings, "plain", tmp_path_factory.mktemp("plain"))
    return who_set_out(run).select("store_id", "day", "visits")


PEOPLE = ("lost_shoppers", "patient_shoppers", "comes_again", "on_the_wall", "baskets")


@pytest.mark.parametrize("name", PEOPLE)
def test_the_same_people_set_out_under_every_rule_and_without_the_setting(
    name: str, without: pl.DataFrame, tmp_path: Path
) -> None:
    # In the first three stores hardly any shopper is moved by a discount, so nobody waits.
    stores = 8 if name == "patient_shoppers" else 3
    runs = runs_of(tmp_path, name, stores)
    table = compare_policies(runs)
    assert table.settings == (name,)
    # It did happen here, or this test would say nothing.
    first = next(line for line in decision_table._MORE_LINES if line.setting == name)
    assert sum(getattr(m, first.field) for rows in table.currencies.values() for m in rows) > 0
    ours = [f"store-{number}" for number in range(stores)]
    before = without.filter(pl.col("store_id").is_in(ours))
    for run in runs:
        assert who_set_out(run).select("store_id", "day", "visits").equals(before), run


def test_all_of_them_together_are_still_one_world(tmp_path: Path) -> None:
    """Also with what the six lean on: a store that owes rent, and shoppers who see the wall."""
    # Not rescues: there what an owner tries goes by how the shop does, and the table says so in a
    # line of its own. The audit's list has it, so it is switched off here and not left to the list.
    options = replace(
        EVERYTHING,
        **dict.fromkeys(
            (*PEOPLE, "cuts_hours", "owner_pay", "exchanges", "supplier_stock", "price_rises"), True
        ),
        # The line on those whom nobody was free for (WP-05).
        staff_roster=True,
        busy_floor=True,
        rescues=False,
    )
    runs = [
        make_dataset(
            Settings(42, 3, 90, MONDAY, replace(options, buying_rule=rule)), rule, tmp_path / "all"
        )
        for rule in RULES
    ]
    table = compare_policies(runs)
    assert table.settings == (*PEOPLE, "busy_floor", "cuts_hours", "price_rises", "owner_pay")
    # supplier_stock needs the wall, so it goes off with it.
    alone = dict.fromkeys((*PEOPLE, "cuts_hours", "exchanges", "supplier_stock"), False)
    plain = make_dataset(Settings(42, 3, 90, MONDAY, replace(options, **alone)), "off", tmp_path)
    before = who_set_out(plain).select("store_id", "day", "visits")
    for run in runs:
        assert who_set_out(run).select("store_id", "day", "visits").equals(before), run
    text = table_markdown(table)
    for line in decision_table._MORE_LINES:
        assert f"| {line.name} |" in text and f"- **{line.name}.**" in text
