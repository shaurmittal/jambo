"""Three buying rules in the same generated stores, where people answer to what the owner did."""

from dataclasses import replace
from datetime import date
from pathlib import Path

import pytest

from jambo_ml.simulate.assembly import WorldOptions
from jambo_ml.simulate.decision_table import compare_policies
from jambo_ml.simulate.generate import Settings, make_dataset
from jambo_ml.simulate.truth import who_set_out

MONDAY = date(2026, 1, 5)
RULES = ("owner", "last_month", "weeks_of_stock")
PLAIN = WorldOptions(styles=8)


def runs_of(root: Path, *names: str, stores: int = 3, days: int = 90) -> list[Path]:
    """One run for every rule, with these settings on."""
    options = replace(PLAIN, **dict.fromkeys(names, True))
    folder = root / "-".join(("with", *names))
    return [
        make_dataset(
            Settings(42, stores, days, MONDAY, replace(options, buying_rule=rule)), rule, folder
        )
        for rule in RULES
    ]


@pytest.mark.parametrize(
    "name", ["lost_shoppers", "patient_shoppers", "comes_again", "on_the_wall", "baskets"]
)
def test_the_same_people_set_out_under_every_rule_and_without_the_setting(
    name: str, tmp_path: Path
) -> None:
    runs = runs_of(tmp_path, name)
    assert compare_policies(runs).settings == (name,)
    (plain, *_) = runs_of(tmp_path)
    before = who_set_out(plain).select("store_id", "day", "visits")
    for run in runs:
        assert who_set_out(run).select("store_id", "day", "visits").equals(before), run
