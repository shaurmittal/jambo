# ruff: noqa
from collections import Counter
from datetime import date, timedelta
from statistics import mean, median

from jambo_ml.simulate.world import winters as W

ws = [(s, y) for s in range(9201, 9301) for y in range(2026, 2066)]
REG = "Ontario"


def kind(s, y, h):
    w = W.winter_of(s, REG, y)
    return "none" if w.first.year > y else "light" if w.warmer > 1 - W.little_snow(h) else "full"


for h in (0.7, 0.85, 1.0):
    c = Counter(kind(s, y, h) for s, y in ws)
    print("hard", h, {k: round(100 * v / len(ws), 1) for k, v in c.items()})
f = sorted(
    (W.winter_of(s, REG, y).first - date(y, 11, 18)).days
    for s, y in ws
    if W.winter_of(s, REG, y).first.year == y
)
print("first snow days from 18 Nov: 5,50,95%", f[len(f) // 20], f[len(f) // 2], f[-len(f) // 20])


def strength(h, feel):
    out = {k: [] for k in ("full", "light", "dec")}
    for s, y in ws[::4]:
        w = W.winter_of(s, REG, y)
        k = kind(s, y, h)
        if k == "none":
            out["dec"].append(
                mean(W.snow_factor(s, REG, date(y, 12, d), feel, h) for d in range(1, 32))
            )
        if k in ("full", "light"):
            out[k].append(
                mean(W.snow_factor(s, REG, w.first + timedelta(n), feel, h) for n in range(21))
            )
    return {
        k: (round(min(v), 2), round(median(v), 2), round(max(v), 2)) for k, v in out.items() if v
    }


for feel in (1.0, 0.6, 0.2):
    print("feels", feel, "hard .85 (least, middle, most times)", strength(0.85, feel))
# trade: weighted by the months of his Ontario year, over a whole year / Sept to March
from jambo_ml.simulate.world.place_year import HARD, _level, month_factor

hm = _level(HARD)
for span, name in (
    ((1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12), "all year"),
    ((9, 10, 11, 12, 1, 2, 3), "Sep-Mar"),
    ((10, 11, 12, 1, 2), "Oct-Feb"),
):
    for h in (0.0, 0.7, 0.85, 1.0):
        res = []
        for feel in (1.0, 0.6, 0.2):
            a = b = 0
            for s, y in ws[::8]:
                d = date(y, 8, 1)
                for n in range(365):
                    x = d + timedelta(n)
                    if x.month in span:
                        v = month_factor(hm, x)
                        a += v * W.snow_factor(s, REG, x, feel * (W.RAIN + (1 - W.RAIN) * h), h)
                        b += v
            res.append(round(a / b, 3))
        print(name, "hard", h, "with/without, feels 1,.6,.2:", res)
