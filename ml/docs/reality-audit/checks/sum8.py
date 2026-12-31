"""Read-only: how much of "early" and "late" in the shops that run_few.py ran is only the weekend
rule (a promise that falls on a day the supplier brings no box)?
Run from ml/:  uv run python docs/reality-audit/checks/sum8.py <folder of .pkl files>"""
import pickle, sys
from collections import Counter, defaultdict
from pathlib import Path

c = Counter()
gap = Counter()
for path in sorted(Path(sys.argv[1]).glob("*.pkl")):
    d = pickle.load(open(path, "rb"))
    o, h, s = d["observed"], d["hidden"], d["settings"]
    no_box = {name: set(rule["no_box_on"]) for name, rule in s["one_shipment"].items()}
    plans = defaultdict(list)
    for p in h.delivery_plans:
        plans[p.order_id].append(p)
    for x in o.purchase_orders:
        c["lines"] += 1
        on_no_box_day = x.promised_day.weekday() in no_box[x.supplier_id]
        c["promised on a day its supplier brings no box"] += on_no_box_day
        c["promised on a Saturday or Sunday"] += x.promised_day.weekday() >= 5
        first = next((p for p in sorted(plans[x.order_id], key=lambda p: p.arrives_day) if p.units_to_receive), None)
        if first is None:
            continue
        late = (first.arrives_day - x.promised_day).days
        gap[max(-8, min(late, 15))] += 1
        kind = "early" if late < 0 else "on the day" if late == 0 else "late"
        c[kind] += 1
        if on_no_box_day:
            c[kind + ", promised on a no-box day"] += 1
            if abs(late) <= 2:
                c[kind + ", promised on a no-box day, within 2 days"] += 1
print(dict(c))
print("days after the promise (first box; 15 means 15 or more):", sorted(gap.items()))
