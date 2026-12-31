"""Read-only: one supplier as one shop lived it, month by month, then one order line followed to its end.
Run from ml/:  uv run python docs/reality-audit/checks/supplier.py <runs folder> <shop> <supplier like supplier-303>"""
import pickle, sys, statistics as S
from collections import Counter, defaultdict
from pathlib import Path

name, sup = sys.argv[2], sys.argv[3]
d = pickle.load(open(Path(sys.argv[1]) / (name.replace("/", "_") + ".pkl"), "rb"))
ob, hi = d["observed"], d["hidden"]
D = lambda c: f"${c/100:,.0f}"
orders = {x.order_id: x for x in ob.purchase_orders if x.supplier_id == sup}
print(f"shop {name}, {sup}: {len(orders)} order lines, {sum(x.units for x in orders.values())} units, {D(sum(x.units * x.unit_cost_cents for x in orders.values()))}; styles {len({x.variant_id.split('/')[1] for x in orders.values()})} of {len({c.style_id for c in ob.catalog if c.supplier_id == sup})} listed from this supplier (all suppliers: {len({c.style_id for c in ob.catalog})})")
print("promised wait in days (order to promised day):", Counter((x.promised_day - x.day).days for x in orders.values()).most_common(6))
T = defaultdict(lambda: defaultdict(int))
for x in orders.values(): r = T[str(x.day)[:7]]; r["lines"] += 1; r["ordered"] += x.units
late = defaultdict(list)
plans = defaultdict(list)
for p in hi.delivery_plans:
    if p.order_id in orders: plans[p.order_id].append(p)
whole = part = full = 0
for oid, pl in plans.items():
    o = orders[oid]; sent = sum(p.units_to_receive for p in pl); never = sum(p.units_to_cancel for p in pl)
    r = T[str(o.day)[:7]]; r["will_send"] += sent; r["never"] += never
    whole += sent == 0; part += bool(sent and never); full += never == 0
    if sent: late[str(o.day)[:7]].append((max(p.arrives_day for p in pl if p.units_to_receive) - o.promised_day).days)
print(f"hidden plans by order line: sent in full {full}, sent in part {part}, never sent at all {whole}")
for x in ob.receipts:
    if x.order_id in orders: r = T[str(x.day)[:7]]; r["arrived"] += x.received_units; r["told_not_coming"] += x.cancelled_units
for x in ob.supplier_answers:
    if x.order_id in orders: r = T[str(x.day)[:7]]; r["answers"] += 1; r["answers_no_date"] += x.more_from_day is None
for x in hi.owner_cancellations:
    if x.order_id in orders: r = T[str(x.day)[:7]]; r["owner_gave_up_lines"] += 1; r["owner_gave_up_units"] += x.units; r["would_have_come"] += x.supplier_units
for p in ob.postings:
    r0 = p.reference.split("/")[0]
    if r0 == sup: T[str(p.day)[:7]][p.kind] += p.cents
cols = ["lines", "ordered", "will_send", "never", "arrived", "told_not_coming", "answers", "answers_no_date", "owner_gave_up_lines", "owner_gave_up_units", "would_have_come", "invoice", "payment", "credit"]
print("|".join(["month", *cols, "days late (middle, most) for orders of that month"]))
for k in sorted(T):
    l = late.get(k, [])
    print("|".join([k] + [(f"{T[k].get(c, 0)/100:,.0f}" if c in ("invoice", "payment", "credit") else str(T[k].get(c, 0))) for c in cols] + [f"{S.median(l):.0f}, {max(l)}" if l else ""]))
print("TOTAL|" + "|".join((f"{sum(T[k].get(c, 0) for k in T)/100:,.0f}" if c in ("invoice", "payment", "credit") else str(sum(T[k].get(c, 0) for k in T))) for c in cols))
alll = [x for v in late.values() for x in v]
print("days after the promised day, all orders that came:", sorted(Counter(alll).items()))
# what was never sent, by style
nv = Counter(); od = Counter()
for oid, pl in plans.items():
    st = "/".join(oid.split("/")[2:4]); od[st] += orders[oid].units; nv[st] += sum(p.units_to_cancel for p in pl)
print("styles with most units never sent:", [(k, v, od[k]) for k, v in nv.most_common(8)])
gave = sorted((x for x in hi.owner_cancellations if x.order_id in orders), key=lambda x: -x.units)[:3]
for g in gave:
    o = orders[g.order_id]
    print(f"\nFOLLOWED: order of {o.day} for {o.units} x {'/'.join(o.variant_id.split('/')[1:])}, promised {o.promised_day}")
    for p in plans[g.order_id]: print(f"   (hidden) plan: send {p.units_to_receive} on {p.arrives_day}, never {p.units_to_cancel}")
    print(f"   (hidden) owner gives up on {g.cancels_day} ({(g.cancels_day - o.promised_day).days} days after the promise); the supplier would have sent {g.supplier_units} on {g.supplier_day}")
    for x in ob.receipts:
        if x.order_id == g.order_id: print(f"   record: {x.day} delivery line in {x.received_units}, not coming {x.cancelled_units}")
    for x in ob.supplier_answers:
        if x.order_id == g.order_id: print(f"   record: {x.day} supplier answer, more from {x.more_from_day}")
    again = [x for x in ob.purchase_orders if x.variant_id == o.variant_id and x.day > o.day][:4]
    for x in again: print(f"   later order for the same size: {x.day} x{x.units}, promised {x.promised_day}")
