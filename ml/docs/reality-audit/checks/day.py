"""Read-only: everything the saved tables hold about one day in one shop, in the order it happened.
Run from ml/:  uv run python docs/reality-audit/checks/day.py <runs folder> <shop like 7/21> <day like 2026-03-26> [more days]"""
import pickle, sys
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

name = sys.argv[2]
d = pickle.load(open(Path(sys.argv[1]) / (name.replace("/", "_") + ".pkl"), "rb"))
ob, hi = d["observed"], d["hidden"]
tz = ZoneInfo(ob.stores[0].timezone)
D = lambda c: f"${c/100:,.2f}"
short = lambda v: "/".join(v.split("/")[1:]) if v else "-"
loc = lambda t: t.astimezone(tz).strftime("%H:%M")
orders = {x.order_id: x for x in ob.purchase_orders}
salerow = {s.event_id: s for s in ob.sales}
kinds = {k.event_id: k.kind for k in hi.shopper_kinds}
cat = {c.variant_id: c for c in ob.catalog}
causes = {c.observed_event_id: c.cause for c in hi.adjustment_causes}

for arg in sys.argv[3:]:
    day = date.fromisoformat(arg)
    sd = next(x for x in ob.store_days if x.day == day)
    print(f"\n================ shop {name}, {day} {day.strftime('%A')} — {'OPEN' if sd.is_open else 'SHUT'} {loc(sd.opens_at)} to {loc(sd.closes_at)} local ({ob.stores[0].timezone})")
    prev = day - timedelta(days=1)
    cash = {c.day: c for c in ob.cash}
    if prev in cash: print(f"bank at last night's close {D(cash[prev].cash_cents)}, owed to suppliers and others {D(cash[prev].payable_cents)}")
    # ---- morning
    rec = [r for r in ob.receipts if r.day == day]
    if rec:
        by = defaultdict(lambda: [0, 0, 0, []])
        for r in rec:
            o = orders[r.order_id]; b = by[o.supplier_id]; b[0] += 1; b[1] += r.received_units; b[2] += r.cancelled_units; b[3].append(((day - o.day).days, (day - o.promised_day).days))
        print(f"MORNING deliveries keyed in at {loc(rec[0].at)}: {len(rec)} lines, {sum(r.received_units for r in rec)} units in, {sum(r.cancelled_units for r in rec)} units marked as not coming")
        for s_, b in by.items(): print(f"   {s_}: {b[0]} lines, {b[1]} units, {b[2]} not coming; ordered {min(x[0] for x in b[3])}-{max(x[0] for x in b[3])} days ago; days after promise {Counter(x[1] for x in b[3]).most_common(5)}")
        errs = {e.observed_event_id: e for e in hi.receipt_errors}
        for r in rec:
            if r.event_id in errs: print(f"   typed wrong: {short(r.variant_id)} really {errs[r.event_id].true_units}, typed {errs[r.event_id].typed_units}")
    else: print("MORNING no delivery")
    pcs = [p for p in ob.price_changes if p.day == day]
    if pcs:
        print(f"   price tickets changed at {loc(pcs[0].at)}: {len(pcs)} sizes; to a cut price {sum(1 for p in pcs if p.discount_bps)}, to full price {sum(1 for p in pcs if not p.discount_bps)}; cuts {Counter(p.discount_bps // 100 for p in pcs if p.discount_bps).most_common(6)} (percent off: sizes)")
        st = Counter("/".join(p.variant_id.split("/")[1:3]) + (f" -{p.discount_bps//100}%" if p.discount_bps else " full") for p in pcs)
        print("   by style:", st.most_common(12))
    adj = [a for a in ob.adjustments if a.day == day]
    if adj:
        rc = [a for a in adj if causes.get(a.event_id) == "recount"]; cl = [a for a in adj if causes.get(a.event_id) == "cleared"]
        print(f"   counted {len(rc)} sizes at {loc(adj[0].at)}: {sum(1 for a in rc if a.delta_units)} found wrong (record moved by {sum(a.delta_units for a in rc if a.delta_units > 0):+} and {sum(a.delta_units for a in rc if a.delta_units < 0)}); cleared-out rows {len(cl)} ({-sum(a.delta_units for a in cl)} units)")
    clr = [c for c in hi.clearances if c.day == day]
    if clr: print(f"   cleared out to a jobber: {sum(c.units for c in clr)} units of {len(clr)} sizes: {Counter('/'.join(c.variant_id.split('/')[1:3]) for c in clr).most_common(8)}")
    plc = [p for p in ob.price_list_changes if p.day == day]
    if plc: print(f"   supplier price list changes: {len(plc)} sizes")
    newc = [c for c in ob.catalog if c.at.astimezone(tz).date() == day]
    if newc and day != min(x.day for x in ob.store_days): print(f"   new lines added to the product list: {len(newc)} sizes of {len({c.style_id for c in newc})} styles, on sale from {sorted({str(c.launch_day) for c in newc})}")
    ans = [a for a in ob.supplier_answers if a.day == day]
    for a in ans: print(f"   supplier answered on order {a.order_id.split('/')[0]} {short(a.variant_id)}: more from {a.more_from_day}")
    # ---- the day
    tr = next((t for t in hi.traffic if t.day == day), None)
    sh = next((t for t in hi.stayed_home if t.day == day), None)
    wb = next((t for t in hi.won_back if t.day == day), None)
    outs = sorted((o for o in hi.outcomes if o.at.astimezone(tz).date() == day), key=lambda o: o.at)
    sl = [s for s in ob.sales if s.day == day]
    print(f"SHOP FLOOR people through the door {tr.visits if tr else '?'} (asked-for things {tr.requests if tr else '?'}); stayed away because of an earlier let-down {sh.visits if sh else 0}; won back {wb.visits if wb else 0}")
    hrs = Counter(o.at.astimezone(tz).hour for o in outs)
    print("   asks by hour:", sorted(hrs.items()))
    first = [o for o in outs if o.first_ask]
    print(f"   asks {len(outs)} (first asks {len(first)}): got exactly it {sum(o.fulfilled_variant == o.first_choice for o in outs)}, took something else {sum(o.substituted for o in outs)}, left with nothing {sum(o.walked_away for o in outs)}")
    print(f"   kinds of shopper among the asks: {Counter(kinds.get(o.event_id, '?') for o in outs).most_common()}")
    print(f"   till: {len(sl)} sales, {D(sum(s.paid_cents for s in sl))}; at a cut price {sum(1 for s in sl if s.discount_bps)}; dearest {D(max((s.paid_cents for s in sl), default=0))}, cheapest {D(min((s.paid_cents for s in sl), default=0))}")
    wr = {w.observed_event_id: w for w in hi.wrong_rings}
    lim = 70
    for o in outs[:lim]:
        s = salerow.get(o.sale_event_id)
        res = "got it" if o.fulfilled_variant == o.first_choice else ("took " + short(o.fulfilled_variant) if o.fulfilled_variant else "left with nothing")
        extra = ""
        if s:
            extra = f" paid {D(s.paid_cents)}" + (f" ({s.discount_bps//100}% off)" if s.discount_bps else "")
            if s.event_id in wr: extra += f" RUNG UP AS {short(wr[s.event_id].rung_up)}"
        print(f"     {loc(o.at)} {kinds.get(o.event_id, '?'):8s} wants {short(o.first_choice):28s} alternatives {len(o.alternatives)} -> {res}{extra}{'' if o.first_ask else '  (second thing, same person)'}")
    if len(outs) > lim: print(f"     ... and {len(outs) - lim} more asks")
    missed = Counter("/".join(o.first_choice.split("/")[1:3]) for o in outs if o.fulfilled_variant != o.first_choice)
    print("   styles missed:", missed.most_common(10))
    for nm, rows, f in (("tried on", hi.tried_on, lambda r: r.day == day), ("wanted something not on show", hi.not_on_the_wall, lambda r: r.at.astimezone(tz).date() == day),
                        ("wishes never spoken", hi.unspoken_wishes, lambda r: r.at.astimezone(tz).date() == day), ("went home to wait for a markdown", hi.waiting_shoppers, lambda r: r.day == day),
                        ("wrong rings", hi.wrong_rings, lambda r: r.at.astimezone(tz).date() == day), ("wrong boxes", hi.wrong_boxes, lambda r: r.at.astimezone(tz).date() == day),
                        ("sales keyed in late", hi.late_entries, lambda r: r.at.astimezone(tz).date() == day)):
        n = sum(1 for r in rows if f(r))
        if n: print(f"   {nm}: {n}")
    back = [w for w in hi.waiting_shoppers if w.came_back_day == day]
    if back: print(f"   came back after waiting for a markdown: {len(back)}")
    for l in hi.losses:
        if l.day == day: print(f"   lost: {l.units} of {short(l.variant_id)} ({l.cause}) at {loc(l.at)}")
    ret = [r for r in ob.returns if r.day == day]
    if ret: print(f"   returns: {len(ret)}, refunded {D(sum(r.refund_cents for r in ret))}, put back on the shelf {sum(r.restocked for r in ret)}")
    # ---- close
    phys = sum(b.physical_units for b in hi.balances if b.day == day); recd = sum(s.recorded_units for s in ob.snapshots if s.day == day)
    diff = 0
    pb = {b.variant_id: b.physical_units for b in hi.balances if b.day == day}
    for s in ob.snapshots:
        if s.day == day and pb.get(s.variant_id) != s.recorded_units: diff += 1
    print(f"CLOSE units really in the shop {phys}; units the till believes {recd}; sizes where the two differ {diff} of {len(pb)}")
    post = defaultdict(int)
    for p in ob.postings:
        if p.day == day: post[(p.kind, p.reference.split('/')[0] if p.kind in ("payment", "invoice", "credit") else "")] += p.cents
    print("   books today:", [(k[0] + (" " + k[1] if k[1] else ""), D(v)) for k, v in sorted(post.items())])
    if day in cash: print(f"   bank at close {D(cash[day].cash_cents)}; owed {D(cash[day].payable_cents)}")
    # ---- evening
    po = [x for x in ob.purchase_orders if x.day == day]
    if po:
        by = defaultdict(lambda: [0, 0, 0, set()])
        for x in po: b = by[x.supplier_id]; b[0] += 1; b[1] += x.units; b[2] += x.units * x.unit_cost_cents; b[3].add(str(x.promised_day))
        print(f"EVENING orders written: {len(po)} lines, {sum(x.units for x in po)} units, {D(sum(x.units * x.unit_cost_cents for x in po))}")
        for s_, b in by.items(): print(f"   {s_}: {b[0]} lines, {b[1]} units, {D(b[2])}, promised {sorted(b[3])[:4]}")
        print("   by style:", Counter("/".join(x.variant_id.split("/")[1:3]) for x in po).most_common(10), "| units by style", sorted(((sum(x.units for x in po if "/".join(x.variant_id.split("/")[1:3]) == k), k) for k in {"/".join(x.variant_id.split("/")[1:3]) for x in po}), reverse=True)[:6])
        newst = {x.variant_id for x in po if cat[x.variant_id].launch_day > day}
        if newst: print(f"   of which for styles not yet on sale: {len(newst)} sizes, launch days {sorted({str(cat[v].launch_day) for v in newst})}")
        pl = [p for p in hi.delivery_plans if p.day == day]
        print(f"   what the suppliers will really do (hidden): send {sum(p.units_to_receive for p in pl)}, never send {sum(p.units_to_cancel for p in pl)}; arrival days {Counter(str(p.arrives_day) for p in pl if p.units_to_receive).most_common(5)}")
    else: print("EVENING no order written")
    for nm, rows in (("orders put off for lack of money", hi.deferred_orders), ("orders left because too small for the supplier", hi.orders_too_small), ("colours dropped from the range", hi.range_drops),
                     ("orders the owner gave up waiting for (decided tonight)", hi.owner_cancellations), ("styles noticed selling fast", hi.hits_again), ("rescue steps", hi.rescue_steps), ("closings", hi.closings), ("lasting loss begins", hi.lasting_losses)):
        rr = [r for r in rows if r.day == day]
        if rr:
            detail = ""
            if nm.startswith("colours"): detail = str([(r.style_id, r.color) for r in rr])
            if nm.startswith("rescue"): detail = str([(r.effort, r.step) for r in rr])
            if nm.startswith("styles"): detail = str([(r.style_id, r.color, round(r.pace, 2), r.sold) for r in rr])
            if nm.startswith("orders the owner"): detail = str([(short(orders[r.order_id].variant_id) if r.order_id in orders else r.order_id, r.units, str(r.cancels_day)) for r in rr][:6])
            print(f"   {nm}: {len(rr)} {detail}")
    oc = [r for r in hi.owner_cancellations if r.cancels_day == day]
    if oc: print(f"   orders the owner's cancellation takes effect on today: {len(oc)} ({sum(r.units for r in oc)} units)")
