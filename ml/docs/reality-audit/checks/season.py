"""Read-only: one change of season in one saved run: the styles that came in that month, the ones dropped, and the weeks around it.
Run from ml/:  uv run python docs/reality-audit/checks/season.py <runs folder> <shop> <month like 2026-10>"""
import pickle, sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

name, month = sys.argv[2], sys.argv[3]
d = pickle.load(open(Path(sys.argv[1]) / (name.replace("/", "_") + ".pkl"), "rb"))
ob, hi = d["observed"], d["hidden"]
D = lambda c: f"${c/100:,.0f}"
sc = lambda v: tuple(v.split("/")[1:3])
cat = {c.variant_id: c for c in ob.catalog}
new = {sc(c.variant_id) for c in ob.catalog if str(c.launch_day)[:7] == month}
drops = {(x.style_id, x.color): x.day for x in hi.range_drops if str(x.day)[:7] == month}
print(f"shop {name}, {month}: {len(new)} style-colours go on sale ({len({s for s, _ in new})} styles, {sum(1 for c in ob.catalog if sc(c.variant_id) in new)} sizes); {len(drops)} style-colours dropped")
y, m = map(int, month.split("-")); first = date(y, m, 1)
last_bal = max(b.day for b in hi.balances)
endstock = defaultdict(int)
for b in hi.balances:
    if b.day == last_bal: endstock[sc(b.variant_id)] += b.physical_units
def life(keys, label):
    T = defaultdict(lambda: defaultdict(int)); dates = defaultdict(dict)
    for c in ob.catalog:
        k = sc(c.variant_id)
        if k in keys: T[k]["sizes"] += 1; dates[k]["launch"] = c.launch_day; dates[k]["listed"] = c.at.date(); dates[k]["cost"] = c.cost_cents; dates[k]["ticket"] = c.list_price_cents; dates[k]["sup"] = c.supplier_id
    for x in ob.purchase_orders:
        k = sc(x.variant_id)
        if k in keys:
            T[k]["ordered"] += x.units; dates[k].setdefault("first_order", x.day); dates[k]["first_order"] = min(dates[k]["first_order"], x.day)
            if x.day == dates[k]["first_order"]: dates[k]["promised"] = x.promised_day
    for x in ob.receipts:
        k = sc(x.variant_id)
        if k in keys:
            T[k]["received"] += x.received_units; T[k]["not_coming"] += x.cancelled_units
            if x.received_units: dates[k]["first_in"] = min(dates[k].get("first_in", x.day), x.day)
    for s in ob.sales:
        k = sc(s.variant_id)
        if k in keys:
            T[k]["sold"] += 1; T[k]["sold_cut"] += bool(s.discount_bps); T[k]["takings"] += s.paid_cents
            dates[k]["first_sale"] = min(dates[k].get("first_sale", s.day), s.day); dates[k]["last_sale"] = max(dates[k].get("last_sale", s.day), s.day)
            if "launch" in dates[k] and s.day < dates[k]["launch"] + timedelta(days=28): T[k]["sold_4wk"] += 1
    for o in hi.outcomes:
        if o.first_ask and sc(o.first_choice) in keys: T[sc(o.first_choice)]["asks"] += 1; T[sc(o.first_choice)]["missed"] += o.fulfilled_variant != o.first_choice
    for x in hi.clearances:
        k = sc(x.variant_id)
        if k in keys: T[k]["cleared"] += x.units; dates[k]["cleared_on"] = x.day
    for b in hi.opening_balances:
        if sc(b.variant_id) in keys: T[sc(b.variant_id)]["opening"] += b.physical_units
    cuts = defaultdict(set)
    for x in ob.price_changes:
        k = sc(x.variant_id)
        if k in keys and x.discount_bps: cuts[k].add((x.day, x.discount_bps // 100))
    print(f"\n-- {label}")
    print("style/colour|supplier|sizes|cost|ticket|listed|first order|promised|first in|on sale|opening|ordered|received|not coming|asks|missed|sold|in first 4 wks|sold at a cut|takings|cleared|cleared on|left at end|price cuts (day, % off)|dropped")
    for k in sorted(keys, key=lambda k: -T[k]["sold"]):
        t, dt = T[k], dates[k]
        cc = sorted(cuts[k])
        print("|".join(str(z) for z in ["/".join(k), dt.get("sup"), t["sizes"], D(dt.get("cost", 0)), D(dt.get("ticket", 0)), dt.get("listed"), dt.get("first_order", ""), dt.get("promised", ""), dt.get("first_in", ""), dt.get("launch"),
              t["opening"], t["ordered"], t["received"], t["not_coming"], t["asks"], t["missed"], t["sold"], t["sold_4wk"], t["sold_cut"], D(t["takings"]), t["cleared"], dt.get("cleared_on", ""), endstock.get(k, 0),
              (str([(str(a), b) for a, b in cc[:3]]) + (f" +{len(cc)-3} more" if len(cc) > 3 else "")), drops.get(k, next((x.day for x in hi.range_drops if (x.style_id, x.color) == k), ""))]))
    tot = Counter()
    for k in keys: tot.update(T[k])
    print("TOTAL", dict(tot))
life(new, "styles that went on sale this month")
life(set(drops), "style-colours dropped this month")
# weeks around
a, b = first - timedelta(days=35), first + timedelta(days=70)
wk = lambda x: str(x - timedelta(days=x.weekday()))
W = defaultdict(lambda: defaultdict(int))
for s in ob.sales:
    if a <= s.day <= b:
        k = sc(s.variant_id); g = "new" if k in new else "dropped" if k in drops else "rest"
        W[wk(s.day)][g] += 1; W[wk(s.day)][g + "_cut"] += bool(s.discount_bps); W[wk(s.day)]["takings"] += s.paid_cents
for x in ob.receipts:
    if a <= x.day <= b: W[wk(x.day)]["in_new" if sc(x.variant_id) in new else "in_rest"] += x.received_units
for x in hi.clearances:
    if a <= x.day <= b: W[wk(x.day)]["cleared"] += x.units
for t in hi.traffic:
    if a <= t.day <= b: W[wk(t.day)]["visits"] += t.visits
print("\n-- the weeks around it")
cols = ["visits", "new", "new_cut", "dropped", "dropped_cut", "rest", "rest_cut", "takings", "in_new", "in_rest", "cleared"]
print("|".join(["week from", *cols]))
for k in sorted(W): print("|".join([k] + [(D(W[k][c]) if c == "takings" else str(W[k][c])) for c in cols]))
print("\ndrop days:", Counter(str(v) for v in drops.values()), "| clearing days in the run:", sorted(Counter(str(x.day) for x in hi.clearances).items()))
print("all range-drop days:", sorted(Counter(str(x.day) for x in hi.range_drops).items()))
