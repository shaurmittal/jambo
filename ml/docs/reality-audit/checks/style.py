"""Read-only: the whole life of one style and colour in one saved run, week by week, then its events in order.
Run from ml/:  uv run python docs/reality-audit/checks/style.py <runs folder> <shop> <style like style-17> <colour> [from] [to]"""
import pickle, sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

name, style, colour = sys.argv[2], sys.argv[3], sys.argv[4]
a = date.fromisoformat(sys.argv[5]) if len(sys.argv) > 5 else date(2000, 1, 1)
b = date.fromisoformat(sys.argv[6]) if len(sys.argv) > 6 else date(2100, 1, 1)
d = pickle.load(open(Path(sys.argv[1]) / (name.replace("/", "_") + ".pkl"), "rb"))
ob, hi = d["observed"], d["hidden"]
tz = ZoneInfo(ob.stores[0].timezone)
mine = lambda v: v is not None and v.split("/")[1] == style and v.split("/")[2] == colour
wk = lambda x: str(x - timedelta(days=x.weekday()))
D = lambda c: f"${c/100:,.2f}"
rows = [c for c in ob.catalog if mine(c.variant_id)]
print(f"shop {name} {style}/{colour}: {len(rows)} sizes {[c.size for c in rows]}; supplier {rows[0].supplier_id}; on sale from {rows[0].launch_day}; first listed {rows[0].at.date()}; cost {D(rows[0].cost_cents)}; ticket {D(rows[0].list_price_cents)}")
print("stock on day one (real):", {b_.variant_id.split('/')[-1]: b_.physical_units for b_ in hi.opening_balances if mine(b_.variant_id)}, "| the till's opening record:", {b_.variant_id.split('/')[-1]: b_.recorded_units for b_ in ob.opening_stock if mine(b_.variant_id)})
T = defaultdict(lambda: defaultdict(int))
for o in hi.outcomes:
    dd = o.at.astimezone(tz).date()
    if not (a <= dd <= b): continue
    if mine(o.first_choice):
        r = T[wk(dd)]; r["asks"] += 1; r["got"] += o.fulfilled_variant == o.first_choice; r["other"] += o.substituted; r["empty"] += o.walked_away
    elif mine(o.fulfilled_variant): T[wk(dd)]["as_second_choice"] += 1
paid = defaultdict(list)
for s in ob.sales:
    if mine(s.variant_id) and a <= s.day <= b: T[wk(s.day)]["sold"] += 1; paid[wk(s.day)].append((s.paid_cents, s.discount_bps))
for x in ob.returns:
    if mine(x.variant_id) and a <= x.day <= b: T[wk(x.day)]["returned"] += 1
for x in ob.purchase_orders:
    if mine(x.variant_id) and a <= x.day <= b: T[wk(x.day)]["ordered"] += x.units
for x in ob.receipts:
    if mine(x.variant_id) and a <= x.day <= b: T[wk(x.day)]["received"] += x.received_units; T[wk(x.day)]["not_coming"] += x.cancelled_units
for x in hi.clearances:
    if mine(x.variant_id) and a <= x.day <= b: T[wk(x.day)]["cleared"] += x.units
for x in hi.losses:
    if mine(x.variant_id) and a <= x.day <= b: T[wk(x.day)]["lost"] += x.units
ph = defaultdict(int); rc = defaultdict(int); zero = defaultdict(int)
for x in hi.balances:
    if mine(x.variant_id) and a <= x.day <= b: ph[x.day] += x.physical_units; zero[x.day] += x.physical_units == 0
for x in ob.snapshots:
    if mine(x.variant_id) and a <= x.day <= b: rc[x.day] += x.recorded_units
for dd in sorted(ph): r = T[wk(dd)]; r["shelf"] = ph[dd]; r["till_says"] = rc[dd]; r["sizes_empty"] = zero[dd]
cols = ["asks", "got", "other", "empty", "as_second_choice", "sold", "returned", "ordered", "received", "not_coming", "cleared", "lost", "shelf", "till_says", "sizes_empty"]
print("|".join(["week from", *cols, "prices paid"]))
for k in sorted(T):
    pp = paid.get(k, [])
    ps = f"{D(min(p[0] for p in pp))}-{D(max(p[0] for p in pp))} cuts {sorted({p[1]//100 for p in pp})}" if pp else ""
    print("|".join([k] + [str(T[k].get(c, 0)) for c in cols] + [ps]))
print("TOTAL|" + "|".join(str(sum(T[k].get(c, 0) for k in T)) if c not in ("shelf", "till_says", "sizes_empty") else "" for c in cols))
ev = []
for x in ob.purchase_orders:
    if mine(x.variant_id): ev.append((x.day, 3, f"ORDER {x.variant_id.split('/')[-1]} x{x.units} from {x.supplier_id} at {D(x.unit_cost_cents)}, promised {x.promised_day}"))
for x in hi.delivery_plans:
    if mine(x.order_id.split('/', 1)[1] if False else "/".join(x.order_id.split("/")[1:])): ev.append((x.day, 4, f"  (hidden) supplier will send {x.units_to_receive} on {x.arrives_day}, never send {x.units_to_cancel} [{x.delivery_id.split('/')[-1]}]"))
for x in ob.receipts:
    if mine(x.variant_id): ev.append((x.day, 1, f"DELIVERY {x.variant_id.split('/')[-1]} in {x.received_units}, marked not coming {x.cancelled_units} (order of {x.order_id.split('/')[0]})"))
for x in ob.supplier_answers:
    if mine(x.variant_id): ev.append((x.day, 1, f"SUPPLIER ANSWER {x.variant_id.split('/')[-1]} order of {x.order_id.split('/')[0]}: more from {x.more_from_day}"))
for x in hi.owner_cancellations:
    if mine("/".join(x.order_id.split("/")[1:])): ev.append((x.day, 5, f"  (hidden) owner will give up on {x.order_id.split('/')[-1]} x{x.units} on {x.cancels_day}; supplier would have sent {x.supplier_units} on {x.supplier_day}"))
for x in hi.range_drops:
    if x.style_id == style and x.color == colour: ev.append((x.day, 6, "DROPPED from the range (hidden decision)"))
for x in hi.hits_again:
    if x.style_id == style and x.color == colour: ev.append((x.day, 6, f"noticed as selling fast: pace {x.pace:.2f}, sold {x.sold}, season began {x.season_began}"))
for x in hi.deferred_orders:
    if mine(x.variant_id): ev.append((x.day, 7, f"order for {x.variant_id.split('/')[-1]} put off for lack of money"))
for x in hi.orders_too_small:
    if mine(x.variant_id): ev.append((x.day, 7, f"order for {x.variant_id.split('/')[-1]} left: too small for the supplier ({x.too_small})"))
pc = defaultdict(list)
for x in ob.price_changes:
    if mine(x.variant_id): pc[(x.day, x.discount_bps // 100, x.price_cents)].append(x.variant_id.split("/")[-1])
for (dd, cut, cents), sizes in pc.items(): ev.append((dd, 2, f"PRICE {len(sizes)} sizes to {D(cents)}" + (f" ({cut}% off)" if cut else " (full)")))
for x in ob.price_list_changes:
    if mine(x.variant_id) and x.variant_id == rows[0].variant_id: ev.append((x.day, 2, f"supplier's price list: cost {D(x.cost_cents)}, ticket {D(x.list_price_cents)}"))
cl = defaultdict(int)
for x in hi.clearances:
    if mine(x.variant_id): cl[x.day] += x.units
for dd, u in cl.items(): ev.append((dd, 1, f"CLEARED OUT {u} units to a jobber"))
ev = [e for e in ev if a <= e[0] <= b]
# fold the put-off and too-small lines
fold = Counter((e[0], e[2].split(" for ")[0] + " … " + e[2].split(" ", 4)[-1] if e[1] == 7 else None) for e in ev if e[1] == 7)
print(f"\nEVENTS ({len(ev)}; put-off and too-small lines are counted per evening)")
seen = set()
for e in sorted(ev):
    if e[1] == 7:
        k = (e[0], "put off" if "put off" in e[2] else "too small")
        if k in seen: continue
        seen.add(k); n = sum(1 for z in ev if z[0] == e[0] and z[1] == 7 and (("put off" in z[2]) == ("put off" in e[2])))
        print(f"{e[0]} {e[0].strftime('%a')}  {n} sizes: {k[1]}")
    else: print(f"{e[0]} {e[0].strftime('%a')}  {e[2]}")
