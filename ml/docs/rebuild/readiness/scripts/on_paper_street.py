# ruff: noqa
from datetime import date, timedelta
from statistics import mean, median

from jambo_ml.simulate.world.old_street import people_by

F = date(2026, 1, 5)
ys = [[] for _ in range(6)]
mx = []
mn = []
ups = 0
for s in range(9501, 9601):
    for k in range(40):
        v = [
            [people_by(s, f"shop-{k}", F, F + timedelta(364 * y + d)) for d in range(0, 364, 26)]
            for y in range(6)
        ]
        for y in range(6):
            ys[y].append(mean(v[y]))
        f = [x for y in v[:4] for x in y]
        mx.append(max(f))
        mn.append(min(f))
n = len(mx)
q = lambda x, p: sorted(x)[int(p * (len(x) - 1))]
for y in range(6):
    r = [b / a for a, b in zip(ys[0], ys[y])]
    print(
        "year",
        y + 1,
        "mean %.3f middle %.3f 5-95%% %.2f-%.2f | against year 1 of the same shop: middle %.3f down>5%%: %.0f up>5%%: %.0f; all visits together %.3f"
        % (
            mean(ys[y]),
            median(ys[y]),
            q(ys[y], 0.05),
            q(ys[y], 0.95),
            median(r),
            100 * mean(x < 0.95 for x in r),
            100 * mean(x > 1.05 for x in r),
            sum(ys[y]) / sum(ys[0]),
        ),
    )
for t in (1.25, 1.5, 2):
    print("ever over", t, "times in 4 years: %.1f of 100" % (100 * mean(x > t for x in mx)))
for t in (0.75, 0.5):
    print("ever under", t, ": %.1f of 100" % (100 * mean(x < t for x in mn)))
