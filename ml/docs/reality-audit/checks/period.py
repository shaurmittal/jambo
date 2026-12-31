"""Read-only: a day-by-day, week-by-week or month-by-month table for one saved run.
Run from ml/:  uv run python docs/reality-audit/checks/period.py <runs folder> <shop> <day|week|month> <from> <to>"""
import pickle, sys
from collections import defaultdict
from datetime import date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

name, step = sys.argv[2], sys.argv[3]
a, b = date.fromisoformat(sys.argv[4]), date.fromisoformat(sys.argv[5])
d = pickle.load(open(Path(sys.argv[1]) / (name.replace("/", "_") + ".pkl"), "rb"))
ob, hi = d["observed"], d["hidden"]
tz = ZoneInfo(ob.stores[0].timezone)
def key(x):
    if step == "day": return str(x) + x.strftime(" %a")
    if step == "week": return str(x - timedelta(days=x.weekday()))
    return str(x)[:7]
T = defaultdict(lambda: defaultdict(int))
ok = lambda x: a <= x <= b
for x in ob.store_days:
    if ok(x.day): T[key(x.day)]["open"] += x.is_open
for t in hi.traffic:
    if ok(t.day): T[key(t.day)]["visits"] += t.visits
for t in hi.stayed_home:
    if ok(t.day): T[key(t.day)]["away"] += t.visits
for o in hi.outcomes:
    dd = o.at.astimezone(tz).date()
    if ok(dd) and o.first_ask:
        r = T[key(dd)]; r["asks"] += 1; r["missed"] += o.fulfilled_variant != o.first_choice; r["empty"] += o.walked_away
for s in ob.sales:
    if ok(s.day): r = T[key(s.day)]; r["sales"] += 1; r["gross"] += s.paid_cents; r["cut"] += bool(s.discount_bps)
for x in ob.returns:
    if ok(x.day): r = T[key(x.day)]; r["returns"] += 1; r["refunds"] += x.refund_cents
for x in ob.purchase_orders:
    if ok(x.day): r = T[key(x.day)]; r["ord_units"] += x.units; r["ord_cost"] += x.units * x.unit_cost_cents
for x in hi.deferred_orders:
    if ok(x.day): T[key(x.day)]["put_off"] += 1
for x in ob.receipts:
    if ok(x.day): r = T[key(x.day)]; r["recv"] += x.received_units; r["not_coming"] += x.cancelled_units
for x in hi.losses:
    if ok(x.day): T[key(x.day)]["lost"] += x.units
for x in hi.clearances:
    if ok(x.day): T[key(x.day)]["cleared"] += x.units
for x in hi.range_drops:
    if ok(x.day): T[key(x.day)]["drops"] += 1
for x in ob.price_changes:
    if ok(x.day): T[key(x.day)]["cuts" if x.discount_bps else "to_full"] += 1
for p in ob.postings:
    if not ok(p.day): continue
    r = T[key(p.day)]
    if p.kind == "payment":
        r0 = p.reference.split("/")[0]; r["pay_" + ("supplier" if r0.startswith("supplier") else r0)] += p.cents
    elif p.kind in ("owner", "loan", "invoice", "clearing", "credit"): r[p.kind] += p.cents
for c in ob.cash:
    if ok(c.day): r = T[key(c.day)]; r["cash"] = c.cash_cents; r["owed"] = c.payable_cents
st = defaultdict(int); rc = defaultdict(int)
for x in hi.balances:
    if ok(x.day): st[x.day] += x.physical_units
for x in ob.snapshots:
    if ok(x.day): rc[x.day] += x.recorded_units
for dd in sorted(st): T[key(dd)]["stock"] = st[dd]; T[key(dd)]["record"] = rc[dd]
money = {"gross", "refunds", "ord_cost", "pay_supplier", "pay_landlord", "pay_staff", "pay_bank", "pay_carrier", "owner", "loan", "invoice", "clearing", "credit", "cash", "owed"}
cols = ["open", "visits", "away", "asks", "missed", "empty", "sales", "gross", "cut", "returns", "refunds", "ord_units", "ord_cost", "put_off", "recv", "not_coming", "lost", "cleared", "drops", "cuts", "to_full",
        "invoice", "pay_supplier", "pay_landlord", "pay_staff", "pay_bank", "pay_carrier", "owner", "loan", "clearing", "cash", "owed", "stock", "record"]
cols = [c for c in cols if any(T[k].get(c) for k in T)]
print("shop", name, step, a, "to", b)
print("|".join(["period"] + cols))
for k in sorted(T):
    print("|".join([k] + [(f"{T[k].get(c, 0)/100:,.0f}" if c in money else str(T[k].get(c, 0))) for c in cols]))
tot = {c: sum(T[k].get(c, 0) for k in T) for c in cols if c not in ("cash", "owed", "stock", "record")}
print("|".join(["TOTAL"] + [(f"{tot[c]/100:,.0f}" if c in money else str(tot[c])) if c in tot else "" for c in cols]))
for nm, rows in (("rescue", [(str(x.day), x.effort, x.step) for x in hi.rescue_steps]), ("closing", [str(x.day) for x in hi.closings]), ("lasting loss", [(str(x.day), round(x.share_lost, 2), x.sets_in_days, str(x.ends_day)) for x in hi.lasting_losses])):
    if rows: print(nm, rows)
