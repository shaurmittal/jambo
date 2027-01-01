# ruff: noqa: ANN001, ANN201, ANN202, B023, B905, E501
"""Does the rent really go down by what a usual stock costs to keep? From ml/. Nothing is run."""

from dataclasses import replace
from statistics import median

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.audit.paired import FIRST_DAY

new = replace(
    EVERYTHING, goods=True, tag_price=True, local_trade=True, floor_staff=True, stock_costs=True
)
paid_twice, sellers, all_shops = [], [], 0
for seed in (313, 577, 911):
    for index in range(24):
        with_it = world_store(seed, index, FIRST_DAY, 365, new)
        without = world_store(seed, index, FIRST_DAY, 365, replace(new, stock_costs=False))
        rule = with_it.back_office.stock_rule
        cost = {v.variant_id: v.cost_cents for v in with_it.variants}
        there = {v for v, day in with_it.launch_day.items() if day <= FIRST_DAY}
        at_cost = sum(n * cost[v] for v, n in with_it.opening_units.items() if v in there)
        keeping = at_cost * rule.keeping_bps // 120_000
        before, after = without.back_office.fixed_costs, with_it.back_office.fixed_costs
        all_shops += 1
        off = before.rent_cents - after.rent_cents
        if off < 0.95 * keeping:
            paid_twice.append((keeping - off) / keeping)
        wages = before.wages_cents * 365 / 12 / before.pay_every
        sellers.append((with_it.staff.rule.sellers, wages / 100, with_it.store.currency))
print(
    f"{len(paid_twice)} of {all_shops} shops pay some of it twice; of what they pay, middle {median(paid_twice):.0%}"
)
print(
    "shops with no wages at all, and the sellers on their floor:",
    sorted(s for s, w, _ in sellers if w == 0),
)
per = sorted(w / s for s, w, _ in sellers if w)
print(
    f"wages a month for each seller on the floor: from {per[0]:,.0f} to {per[-1]:,.0f}, middle {median(per):,.0f}"
)
print("tenths:", [round(per[len(per) * n // 10]) for n in range(10)])
