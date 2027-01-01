# ruff: noqa: ANN001, ANN201, ANN202, B023, B905, E501
"""What sending everybody home does, by how many sellers the shop has. From ml/, after run_all.sh."""

import json
from dataclasses import replace
from statistics import median

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.audit.paired import FIRST_DAY, FOLDER

new = replace(
    EVERYTHING, goods=True, tag_price=True, local_trade=True, floor_staff=True, stock_costs=True
)


def rows(plan, seed):
    text = (FOLDER / f"chk-{plan}-{seed}.jsonl").read_text()
    return {r["index"]: r for r in map(json.loads, text.splitlines())}


groups = {}
for seed in (313, 577, 911):
    usual, home = rows("none", seed), rows("no_staff", seed)
    for index, was in usual.items():
        if was["wages"] == 0:
            continue
        sellers = world_store(seed, index, FIRST_DAY, 365, new).staff.rule.sellers
        now, sales = home[index], max(1, was["sales"] - was["refunds"])
        group = "1 seller" if sellers == 1 else "2 sellers" if sellers == 2 else "3 or more"
        groups.setdefault(group, []).append(
            (
                100 * (now["earned"] - was["earned"]) / sales,
                100 * (now["units"] / was["units"] - 1),
                100 * was["wages"] / sales,
                100 * (now["margin"] / was["margin"] - 1) if was["margin"] > 0 else 0,
            )
        )
for group, found in sorted(groups.items()):
    earned, units, wages, margin = zip(*found)
    print(
        f"{group}: {len(found)} shops, {sum(e > 0 for e in earned)} earn more, middle {median(earned):+.1f} points; "
        f"pairs {median(units):+.0f}%, worst {min(units):+.0f}%; margin {median(margin):+.0f}%; wages were {median(wages):.0f} of 100 of sales"
    )
