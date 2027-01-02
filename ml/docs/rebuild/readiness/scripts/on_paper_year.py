# ruff: noqa
"""The twelve months and the winters by the rules alone. No shop is run."""

from collections import Counter
from datetime import date, timedelta
from statistics import mean, median

from jambo_ml.simulate.world.climate import climate
from jambo_ml.simulate.world.place_year import place_year

from jambo_ml.simulate import assembly as A
from jambo_ml.simulate.audit.dice import REBUILT
from jambo_ml.simulate.audit.paired import options_with
from jambo_ml.simulate.world import place_year as P
from jambo_ml.simulate.world.calendar import calendar_factor, holidays, season_factor

opt = options_with(["place_year=true", "winters=true"], REBUILT)
off = options_with([], REBUILT)
F = date(2026, 1, 5)
days = [date(2026, 1, 1) + timedelta(n) for n in range(365)]


def q(x, p):
    x = sorted(x)
    return x[min(len(x) - 1, int(p * len(x)))]


rows = []
for seed in range(9201, 9301):
    for i in range(12):
        st = A._profile(seed, A._number_of_the_shop(seed, i, F, opt), opt)
        w = climate(seed, st).winter
        r = dict(
            seed=seed,
            i=i,
            w=w,
            cur=st.currency,
            tz=st.timezone,
            seg=st.segment,
            py=place_year(seed, st, w),
        )
        for name, o in (("on", opt), ("off", off)):
            c = A._calendar(seed, st, o)
            shut = holidays(st.currency, 2026)
            rule = A._traffic_rules(seed, st, o)
            import jambo_ml.simulate.world.traffic as T

            f = Counter()
            g = Counter()
            for d in days:
                if shut.get(d) in c.closed_on or d.weekday() == c.closed_weekday:
                    continue
                a = 1.0
                if rule and hasattr(T, "annual_factor"):
                    a = T.annual_factor(rule, d)
                f[d.month] += c.week[d.weekday()] * season_factor(c, st.currency, d) * a
                g[d.month] += calendar_factor(seed, st, d, c) * a
            for k, x in (("", f), ("m", g)):
                t = sum(x.values())
                r[name + k] = [x[m] / t * 12 for m in range(1, 13)]
        rows.append(r)
print(len(rows), Counter(r["tz"] for r in rows))


def months(t, sel, k="on"):
    print(
        t,
        len(sel),
        " ".join(f"{median(r[k][m] for r in sel):.2f}" for m in range(12)),
        "Dec/Jan %.2f" % median(r[k][11] / r[k][0] for r in sel),
    )


print("his Bay ", " ".join(f"{x:.2f}" for x in P.MILD))
months("mild <.15 US", [r for r in rows if r["w"] < 0.15 and r["cur"] == "USD"])
print("his Ont ", " ".join(f"{x:.2f}" for x in P.HARD))
months("Ontario", [r for r in rows if "Toronto" in r["tz"]])
months("all", rows)
months("all off", rows, "off")
for k in ("on", "onm", "off", "offm"):
    d = [r[k][11] / 12 * 100 for r in rows]
    dj = [r[k][11] / r[k][0] for r in rows]
    print(
        k,
        "Dec share mid %.1f 2.5-97.5%% %.1f-%.1f, in 8-16: %.1f%%, over16 %.1f%%, max %.1f"
        % (
            median(d),
            q(d, 0.025),
            q(d, 0.975),
            100 * mean(8 <= x <= 16 for x in d),
            100 * mean(x > 16 for x in d),
            max(d),
        ),
        "Dec/Jan mid %.2f 5-95 %.2f-%.2f" % (median(dj), q(dj, 0.05), q(dj, 0.95)),
        "Dec best %.0f%%" % (100 * mean(max(r[k]) == r[k][11] for r in rows)),
    )
for n in ("sells_for", "campus"):
    print(n, Counter(getattr(r["py"], n) for r in rows))
