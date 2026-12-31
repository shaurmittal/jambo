"""Read-only: look through one saved run for the days and events worth telling (case studies).
Run from ml/:  uv run python docs/reality-audit/checks/scan.py <runs folder> <shop like 7/21>"""
import pickle, sys, statistics as S
from collections import Counter, defaultdict
from pathlib import Path

name = sys.argv[2]
d = pickle.load(open(Path(sys.argv[1]) / (name.replace("/", "_") + ".pkl"), "rb"))
ob, hi = d["observed"], d["hidden"]
D = lambda c: f"${c/100:,.0f}"
days = {x.day: x for x in ob.store_days}
vis = {t.day: (t.visits, t.requests) for t in hi.traffic}
sales = defaultdict(lambda: [0, 0, 0])
for s in ob.sales:
    r = sales[s.day]; r[0] += 1; r[1] += s.paid_cents; r[2] += bool(s.discount_bps)
asks = defaultdict(lambda: [0, 0, 0])  # first asks, missed first choice, walked away
for o in hi.outcomes:
    if o.first_ask:
        r = asks[o.at.date()]; r[0] += 1; r[1] += o.fulfilled_variant != o.first_choice; r[2] += o.walked_away
print("=====", name, "days", len(days), "open", sum(x.is_open for x in days.values()))
shut = [str(k) + k.strftime(" %a") for k, x in sorted(days.items()) if not x.is_open]
print("shut days:", shut)
opn = [k for k, x in days.items() if x.is_open]
v = sorted(vis[k][0] for k in opn)
print("visits on open days: least", v[0], "quarter", v[len(v)//4], "middle", v[len(v)//2], "three quarters", v[3*len(v)//4], "most", v[-1])
line = lambda k: f"{k} {k.strftime('%a')} visits {vis[k][0]} requests {vis[k][1]} first asks {asks[k][0]} missed {asks[k][1]} empty {asks[k][2]} sales {sales[k][0]} {D(sales[k][1])} cut {sales[k][2]}"
print("-- busiest ten days");  [print("  ", line(k)) for k in sorted(opn, key=lambda k: -vis[k][0])[:10]]
print("-- quietest five open days"); [print("  ", line(k)) for k in sorted(opn, key=lambda k: vis[k][0])[:5]]
print("-- open days with no sale:", len([k for k in opn if sales[k][0] == 0]))
print("-- worst ten by people leaving empty"); [print("  ", line(k)) for k in sorted(opn, key=lambda k: -asks[k][2])[:10]]
big = [k for k in opn if asks[k][0] >= max(8, S.median(asks[x][0] for x in opn))]
print("-- worst five by share leaving empty (days with at least the middle number of asks)"); [print("  ", line(k), f"share {asks[k][2]/asks[k][0]:.0%}") for k in sorted(big, key=lambda k: -asks[k][2] / asks[k][0])[:5]]
mid = sorted(opn, key=lambda k: abs(vis[k][0] - v[len(v)//2]))[:8]
print("-- eight days nearest the middle"); [print("  ", line(k)) for k in sorted(mid)]
# orders
ev = defaultdict(lambda: [0, 0, 0, set()])
for x in ob.purchase_orders:
    r = ev[x.day]; r[0] += 1; r[1] += x.units; r[2] += x.units * x.unit_cost_cents; r[3].add(x.supplier_id)
print("-- order evenings:", len(ev), "| biggest eight by cost")
for k in sorted(ev, key=lambda k: -ev[k][2])[:8]: print("  ", k, k.strftime("%a"), "lines", ev[k][0], "units", ev[k][1], D(ev[k][2]), "suppliers", len(ev[k][3]))
# suppliers
promised = {x.order_id: x for x in ob.purchase_orders}
late = []; short = []; never = 0
got = defaultdict(int)
for p in hi.delivery_plans:
    o = promised.get(p.order_id)
    if o is None: continue
    late.append((p.arrives_day - o.promised_day).days)
    if p.units_to_cancel: short.append((p.day, p.order_id, o.units, p.units_to_receive, p.units_to_cancel, o.supplier_id))
print("-- delivery plans", len(hi.delivery_plans), "| days after the promised day: ", Counter(min(max(x, -3), 15) for x in late).most_common(12))
print("   plans with units the supplier will not send:", len(short), "units", sum(x[4] for x in short), "| wholly unsent", sum(1 for x in short if x[3] == 0))
bysup = defaultdict(lambda: [0, 0, 0, []])
for p in hi.delivery_plans:
    o = promised.get(p.order_id)
    if o is None: continue
    r = bysup[o.supplier_id]; r[0] += 1; r[1] += p.units_to_receive; r[2] += p.units_to_cancel; r[3].append((p.arrives_day - o.promised_day).days)
for s_, r in sorted(bysup.items(), key=lambda kv: -kv[1][0]): print("   ", s_, "plans", r[0], "to come", r[1], "not sent", r[2], "late days middle", S.median(r[3]), "most", max(r[3]), "share late", f"{sum(x > 0 for x in r[3])/len(r[3]):.0%}")
print("   supplier answers:", len(ob.supplier_answers), "| owner cancellations:", len(hi.owner_cancellations), "units", sum(x.units for x in hi.owner_cancellations))
for x in sorted(hi.owner_cancellations, key=lambda x: -x.units)[:5]: print("     cancel", x.day, x.order_id, "units", x.units, "cancels", x.cancels_day, "supplier would send", x.supplier_units, "on", x.supplier_day)
print("   deferred orders by month:", sorted(Counter(str(x.day)[:7] for x in hi.deferred_orders).items()))
print("   too small by reason:", Counter(x.too_small for x in hi.orders_too_small))
# shortages: asks that met an empty shelf, by style
miss = Counter(); missv = Counter(); wants = Counter()
for o in hi.outcomes:
    if o.first_ask:
        st = "/".join(o.first_choice.split("/")[1:3]); wants[st] += 1
        if o.fulfilled_variant != o.first_choice: miss[st] += 1; missv[o.first_choice] += 1
print("-- styles (style/colour) most often not there when first asked for")
for st, n in miss.most_common(8): print("  ", st, "missed", n, "of", wants[st])
print("-- sizes most often not there:", missv.most_common(6))
# season
print("-- launches by month:", sorted(Counter(str(c.launch_day)[:7] for c in ob.catalog).items()))
print("-- range drops by month:", sorted(Counter(str(x.day)[:7] for x in hi.range_drops).items()))
print("-- clearances by month (units):", sorted((k, v_) for k, v_ in Counter({}).items()) or sorted(_ for _ in (lambda c: c.items())(sum((Counter({str(x.day)[:7]: x.units}) for x in hi.clearances), Counter()))))
pc = Counter(); 
for x in ob.price_changes: pc[(str(x.day)[:7], "cut" if x.discount_bps else "full")] += 1
print("-- price changes by month (cut/full):", [(m, pc[(m, 'cut')], pc[(m, 'full')]) for m in sorted({k[0] for k in pc})])
print("-- hits again:", [(str(x.day), x.style_id, x.color, round(x.pace, 2), x.sold) for x in hi.hits_again][:10])
# cash
cash = sorted((c.day, c.cash_cents, c.payable_cents) for c in ob.cash)
print("-- cash: lowest eight days", [(str(a), D(b), D(c)) for a, b, c in sorted(cash, key=lambda c: c[1])[:8]])
print("   rescue:", [(str(x.day), x.effort, x.step) for x in hi.rescue_steps], "closings", [str(x.day) for x in hi.closings])
own = defaultdict(int); loan = defaultdict(int)
for p in ob.postings:
    if p.kind == "owner": own[str(p.day)[:7]] += p.cents
    if p.kind == "loan": loan[str(p.day)[:7]] += p.cents
print("   owner postings by month:", [(k, D(v_)) for k, v_ in sorted(own.items())])
print("   loan postings by month:", [(k, D(v_)) for k, v_ in sorted(loan.items())])
print("   lasting losses:", [(str(x.day), round(x.share_lost, 2), x.sets_in_days, str(x.ends_day)) for x in hi.lasting_losses])
print("   stayed home by month:", sorted((k, v_) for k, v_ in sum((Counter({str(x.day)[:7]: x.visits}) for x in hi.stayed_home if x.visits), Counter()).items()))
