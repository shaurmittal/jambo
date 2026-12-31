"""Read-only: what happened to the orders, boxes and bills of the shops that run_few.py ran.
Run from ml/:  uv run python docs/reality-audit/checks/sum6.py <folder of .pkl files>"""
import pickle, sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

def pct(a, b):
    return "n/a" if not b else f"{100 * a / b:.1f}%"

tot = Counter()
for path in sorted(Path(sys.argv[1]).glob("*.pkl")):
    d = pickle.load(open(path, "rb"))
    o, h, s = d["observed"], d["hidden"], d["settings"]
    orders = {x.order_id: x for x in o.purchase_orders}
    plans = defaultdict(list)
    for p in h.delivery_plans:
        plans[p.order_id].append(p)
    cancelled_by_owner = {c.order_id: c for c in h.owner_cancellations}
    refused = {a.order_id for a in o.supplier_answers}
    shut = {x.day for x in o.store_days if not x.is_open}
    on_shut = sum(1 for r in o.receipts if r.day in shut and r.received_units)
    weekdays = Counter(r.day.weekday() for r in o.receipts if r.received_units)
    lines = len(orders)
    units = sum(x.units for x in orders.values())
    evenings = len({x.day for x in orders.values()})
    by_box = defaultdict(list)              # (supplier, evening) -> lines
    for x in orders.values():
        by_box[(x.supplier_id, x.day)].append(x)
    box_dollars = sorted(sum(x.units * x.unit_cost_cents for x in ls) / 100 for ls in by_box.values())
    # What the supplier does with each line (the hidden plan, before the owner's own cancelling).
    c = Counter()
    late_days = []
    for oid, x in orders.items():
        ps = sorted(plans[oid], key=lambda p: p.arrives_day)
        got = sum(p.units_to_receive for p in ps)
        lost = sum(p.units_to_cancel for p in ps)
        c["units_got"] += got
        c["units_lost"] += lost
        if oid in cancelled_by_owner:
            c["lines_owner_cancelled"] += 1
            c["units_owner_cancelled"] += cancelled_by_owner[oid].units
        first = next((p for p in ps if p.units_to_receive), None)
        if first is None:
            c["lines_nothing_came"] += 1
            why = ("owner_gave_up" if oid in cancelled_by_owner else
                   "supplier_had_none" if oid in refused else "supplier_never_sent")
            c["nothing_" + why] += 1
            continue
        if len([p for p in ps if p.units_to_receive]) > 1:
            c["lines_in_two_boxes"] += 1
        if lost:
            c["lines_part_never_came"] += 1
        late = (first.arrives_day - x.promised_day).days
        late_days.append(late)
        key = "early" if late < 0 else "on_the_day" if late == 0 else "late_1_14" if late <= 14 else "late_15_plus"
        c["lines_" + key] += 1
        c["units_" + key] += first.units_to_receive
    came = lines - c["lines_nothing_came"]
    kinds = Counter(p.kind for p in o.postings)
    invoices = {p.reference: p for p in o.postings if p.kind == "invoice"}
    supplier_inv = {r: p for r, p in invoices.items() if "/receipt/" in r}
    pay_day = {}
    for p in o.postings:
        if p.kind == "payment" and p.reference in supplier_inv:
            pay_day[p.reference] = max(p.day, pay_day.get(p.reference, p.day))
    late_pay = [(pay_day[r] - p.due_day).days for r, p in supplier_inv.items() if r in pay_day and pay_day[r] > p.due_day]
    never_paid = sum(1 for r in supplier_inv if r not in pay_day)
    credits = [p for p in o.postings if p.kind == "credit"]
    cash = [x.cash_cents for x in o.cash] if o.cash and hasattr(o.cash[0], "cash_cents") else []
    print(f"\n=== {path.stem}  suppliers {len(s['supplier_terms'])}  pack limit {s['opening_pack_limit']}  "
          f"sales {len(o.sales)}  closes {[str(x.day) for x in h.closings] if h.closings else 'no'}")
    print(f"  order lines {lines}, units {units}, on {evenings} evenings; supplier-evenings (one box each) {len(by_box)}")
    if box_dollars:
        print(f"  dollars of one supplier-evening: min {box_dollars[0]:.0f} median {median(box_dollars):.0f} max {box_dollars[-1]:.0f}; "
              f"lines in it: median {median(len(v) for v in by_box.values())}")
    print(f"  lines: early {pct(c['lines_early'], came)}, on the day {pct(c['lines_on_the_day'], came)}, "
          f"1-14 late {pct(c['lines_late_1_14'], came)}, 15+ late {pct(c['lines_late_15_plus'], came)} (of {came} that came); "
          f"nothing came {pct(c['lines_nothing_came'], lines)}; in two boxes {pct(c['lines_in_two_boxes'], lines)}")
    print(f"  units ordered {units}: supplier never sends {pct(c['units_lost'], units)}; "
          f"owner cancels late orders: {c['lines_owner_cancelled']} lines, {c['units_owner_cancelled']} units")
    print(f"  nothing came because: owner gave up waiting {c['nothing_owner_gave_up']}, supplier had none left "
          f"{c['nothing_supplier_had_none']}, supplier never sent {c['nothing_supplier_never_sent']}")
    print(f"  receipt lines by weekday Mon..Sun {[weekdays[i] for i in range(7)]}; on a day the shop was shut: {on_shut} "
          f"(shut days {len(shut)})")
    if late_days:
        print(f"  latest first box {max(late_days)} days after the promise; earliest {min(late_days)}")
    ans = o.supplier_answers
    print(f"  'none left' answers {len(ans)} (never again: {sum(1 for a in ans if a.more_from_day is None)}); "
          f"evenings-variants put off for money {len(h.deferred_orders)}; too small for the brand {len(h.orders_too_small)} "
          f"{dict(Counter(x.too_small for x in h.orders_too_small))}")
    print(f"  postings {dict(kinds)}")
    print(f"  supplier bills {len(supplier_inv)}: paid late {len(late_pay)} (median {median(late_pay) if late_pay else 0} days, "
          f"max {max(late_pay) if late_pay else 0}), not paid by the end {never_paid}; credits {len(credits)} "
          f"worth ${sum(p.cents for p in credits) / 100:.0f}")
    for k, v in c.items():
        tot[k] += v
    tot["lines"] += lines; tot["units"] += units; tot["bills"] += len(supplier_inv)
    tot["late_pay"] += len(late_pay); tot["credits"] += len(credits)
print("\nALL SHOPS TOGETHER", dict(tot))
came = tot["lines"] - tot["lines_nothing_came"]
print("lines: early", pct(tot["lines_early"], came), "on the day", pct(tot["lines_on_the_day"], came),
      "1-14 late", pct(tot["lines_late_1_14"], came), "15+ late", pct(tot["lines_late_15_plus"], came),
      "nothing came", pct(tot["lines_nothing_came"], tot["lines"]))
