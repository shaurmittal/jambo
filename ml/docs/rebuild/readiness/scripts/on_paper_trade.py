# ruff: noqa
"""What the snow does to the wishes for cold goods in real scenarios: no shop is run. Winters drawn many times by another seed."""

from collections import defaultdict
from dataclasses import replace
from datetime import date, timedelta
from statistics import mean, median

from jambo_ml.simulate import assembly as A
from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import options_with
from jambo_ml.simulate.world import winters as W
from jambo_ml.simulate.world.calendar import calendar_factor

opt = options_with(["place_year=true", "winters=true"], REBUILT)
F = date(2026, 1, 5)
n = 0
mon = defaultdict(list)
allr = []
for seed in range(9201, 9231):
    for i in range(3):
        st = A._profile(seed, A._number_of_the_shop(seed, i, F, opt), opt)
        if "Toronto" not in st.timezone and "New_York" not in st.timezone:
            continue
        sc = world_store(seed, i, F, 728, opt)
        g = sc.demand.goods
        if g is None or not g.snow:
            continue
        c = A._calendar(seed, st, opt)
        bare = replace(g, snow=None)
        cold = [it for it in g.launches if g.kinds[it[0]] == "cold"]
        if not cold:
            continue
        ap = g.appeal if hasattr(g, "appeal") else {}
        base = defaultdict(float)
        snow = defaultdict(float)
        for k in range(365 - 120, 365 * 2 - 125, 3):
            d = F + timedelta(k)
            v = calendar_factor(seed, st, d, c)
            dr = bare.draws(d)
            try:
                wi = g.wishes(sc.demand.seasons, d)
            except Exception:
                wi = {}
            # only shoes that are out already
            f = defaultdict(float)
            for it in cold:
                if g.launches[it] <= d:
                    f[g.snow[it[0]]] += v * dr[it] * (wi.get(it, 1.0) if g.worn_range else 1.0)
            for feel, x in f.items():
                base[d.month] += x
                snow[d.month] += x * mean(
                    W.snow_factor(s, "t", d, feel, g.hard) for s in range(7000000, 7000030)
                )
        t = sum(base.values())
        if not t:
            continue
        r = sum(snow.values()) / t
        allr.append((seed, i, st.timezone[8:], round(g.hard, 2), round(r, 3)))
        for m in range(1, 13):
            mon[m].append(base[m] / t * 100)
        print(
            allr[-1],
            "season share",
            [round(base[m] / t * 100) for m in (9, 10, 11, 12, 1, 2, 3, 4, 5, 6, 7, 8)],
            flush=True,
        )
        n += 1
        if n >= 14:
            break
    if n >= 14:
        break
print("middle", median(a[-1] for a in allr))
print({m: round(mean(v), 1) for m, v in mon.items()})
