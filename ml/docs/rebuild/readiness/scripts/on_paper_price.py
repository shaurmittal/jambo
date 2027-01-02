# ruff: noqa
from datetime import date
from statistics import median

from jambo_ml.simulate import assembly as A
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import options_with
from jambo_ml.simulate.world import price_levels as P
from jambo_ml.simulate.world.new_openings import is_new_opening

F = date(2026, 1, 5)
opt = options_with(["price_levels=true"], REBUILT)
real = P.price_level
L = {
    "brands 2.35": P.PriceLevel("brands", 2.35),
    "brands 1.75": P.PriceLevel("brands", 1.75),
    "cheap place 1.75": P.PriceLevel("cheap place", 1.75, *P.CHEAP_PLACE),
    "self-service 1.75": P.PriceLevel("self-service", 1.75, *P.SELF_SERVICE),
    "own label 3.2": P.PriceLevel("own label", 3.2),
}
sc = A.sound_costs
cap = {}


def snd(seed, store, costs, **k):
    r = sc(seed, store, costs, **k)
    cap.update(before=costs, after=r, **k)
    return r


A.sound_costs = snd
rows = []
month = 52 / 12
for seed in range(9401, 9421):
    for i in range(6):
        row = {}
        for name, lev in L.items():
            A.price_level = lambda s, t, lev=lev: lev
            cap.clear()
            s = A.world_store(seed, i, F, 7, opt)
            if is_new_opening(seed, s.store.store_id):
                break
            w = cap["week_cents"]
            fc = s.back_office.fixed_costs
            ov = s.source["resolved"].get("overheads", {}).get("a_month_cents", 0)
            share = lambda c: 100 * (c.rent_cents / month + c.wages_cents * 7 / c.pay_every) / w
            row[name] = dict(
                week=w,
                m=100 * cap["tag_margin"],
                before=share(cap["before"]),
                after=share(cap["after"]),
                final=share(fc) + 100 * ov / month / w,
                rent=100 * fc.rent_cents / month / w,
                wages=100 * fc.wages_cents * 7 / fc.pay_every / w,
            )
        if len(row) == len(L):
            rows.append(row)
print(len(rows), "older shops")
for n in L:
    g = lambda k: median(r[n][k] for r in rows)
    left = [r[n]["m"] - r[n]["final"] for r in rows]
    print(
        f"{n:18} sells/week {g('week') / 100:8.0f} margin {g('m'):5.1f} rent+wages before {g('before'):5.1f} after trim {g('after'):5.1f} rent {g('rent'):.1f} wages {g('wages'):.1f} all fixed {g('final'):5.1f} left {median(left):5.1f} (5-95%: {sorted(left)[len(left) // 20]:.0f} to {sorted(left)[-1 - len(left) // 20]:.0f}); below 0: {sum(x < 0 for x in left)}"
    )
for n in ("cheap place 1.75", "self-service 1.75"):
    k = []
    for r in rows:
        b = r["brands 1.75"]
        c = r[n]
        d = b["before"] - c["before"]
        if d > 0.5:
            k.append((b["after"] - c["after"]) / d)
    print(
        n,
        "of the saving still there after the trim: middle %.2f" % median(k),
        "shops",
        len(k),
        "none left in",
        sum(x < 0.05 for x in k),
    )
print("shops that pay rent and wages both:")
for n in L:
    x = [r[n] for r in rows if r[n]["rent"] > 0 and r[n]["wages"] > 0]
    f = lambda k: sorted(v[k] for v in x)
    print(
        f"{n:18} {len(x)} rent middle {median(f('rent')):.1f} (5-95% {f('rent')[len(x) // 20]:.1f}-{f('rent')[-1 - len(x) // 20]:.1f}) wages {median(f('wages')):.1f} after {median(f('after')):.1f}"
    )
