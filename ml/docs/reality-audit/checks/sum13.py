"""Read-only: (a) at mornings when much of a shop is counted, how many records were wrong, of the
sizes that had any stock by the record or on the shelf the evening before; (b) the simulator's own
"does the stock add up" check on each run; (c) the first-morning figures by the builders' own
denominator.  Run from ml/:
uv run python docs/reality-audit/checks/sum13.py <folder of pickles> <opening_record_128.json>"""
import json, pickle, sys
from collections import defaultdict
from datetime import timedelta
from pathlib import Path
from statistics import median
from jambo_ml.simulate.reconcile import reconcile

T = [0, 0, 0, 0]
for path in sorted(Path(sys.argv[1]).glob("*.pkl")):
    d = pickle.load(open(path, "rb"))
    ob, hi = d["observed"], d["hidden"]
    name = path.stem.replace("_", "/")
    cause = {c.observed_event_id: c.cause for c in hi.adjustment_causes}
    rec = {(s.day, s.variant_id): s.recorded_units for s in ob.snapshots}
    phys = {(b.day, b.variant_id): b.physical_units for b in hi.balances}
    per_day = defaultdict(list)
    for a in ob.adjustments:
        if cause.get(a.event_id) == "recount":
            per_day[a.day].append(a)
    big_n = big_wrong = st_n = st_wrong = 0
    for day, rows in per_day.items():
        if len(rows) < 100:
            continue
        for a in rows:
            before = (day - timedelta(days=1), a.variant_id)
            big_n += 1; big_wrong += a.delta_units != 0
            if rec.get(before, 0) > 0 or phys.get(before, 0) > 0 or a.delta_units != 0:
                st_n += 1; st_wrong += a.delta_units != 0
    problems = reconcile(ob, hi)
    sc = d["settings"].get("stock_counts")
    print(f"{name}: counts {sc}; big mornings: {big_n} counted, {big_wrong} wrong ({100*big_wrong/max(1,big_n):.1f}%); "
          f"of sizes with any stock {st_n}, wrong {st_wrong} ({100*st_wrong/max(1,st_n):.1f}%); stock adds up: {'yes' if not problems else f'NO, {len(problems)} mismatches'}")
    for i, v in enumerate((big_n, big_wrong, st_n, st_wrong)): T[i] += v
    del d, ob, hi, rec, phys
print("all nine:", T, f"{100*T[1]/T[0]:.1f}% of all counted, {100*T[3]/T[2]:.1f}% of those with stock")

op = json.load(open(sys.argv[2]))
has = {k: v for k, v in op.items() if v["has_opening_record"]}
def share(v):  # the builders' paper: of sizes that are there (on the shelf)
    there = v["sizes_with_stock_either_way"] - v["says_some_shelf_empty"]
    return (v["wrong"] - v["says_some_shelf_empty"]) / there if there else 0
for label, keep in (("all that exist already", lambda k, v: True),
                    ("counted 44-52 weeks ago", lambda k, v: 44 <= v["weeks_since_count"] <= 52),
                    ("first 8 of each seed, exist already", lambda k, v: int(k.split("/")[1]) < 8),
                    ("first 8 of each seed, counted 44-52 weeks ago", lambda k, v: int(k.split("/")[1]) < 8 and 44 <= v["weeks_since_count"] <= 52)):
    xs = sorted(share(v) for k, v in has.items() if keep(k, v))
    print(f"first morning, {label}: n={len(xs)} least {xs[0]:.2f} middle {median(xs):.2f} most {xs[-1]:.2f}; in 35-65%: {sum(.35<=x<=.65 for x in xs)}, below 35%: {sum(x<.35 for x in xs)}, above 65%: {sum(x>.65 for x in xs)}")
