"""Read-only: a business profile of each shop that was run for this audit, from its saved tables.
Run from ml/:
uv run python docs/reality-audit/checks/profile.py <runs folder> <resolved_128.json> <owner_128.json> <out folder> [shop ...]
For a shop that is not in the two JSON files' 128 the traits part is skipped."""
import json, pickle, sys
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

runs, out = Path(sys.argv[1]), Path(sys.argv[4])
R = json.load(open(sys.argv[2])); O = json.load(open(sys.argv[3]))
names = sys.argv[5:] or sorted(p.stem.replace("_", "/") for p in runs.glob("*.pkl"))
D = lambda c: round(c / 100)

for name in names:
    d = pickle.load(open(runs / (name.replace("/", "_") + ".pkl"), "rb"))
    ob, hi = d["observed"], d["hidden"]
    res, own, st = R[name]["resolved"], O[name]["settings"], R[name]["store"]
    P = {"shop": name}
    dh = res["demand_habits"]
    P["traits"] = dict(
        kind=st["segment"], place=st["timezone"], currency=st["currency"], open=st["open_hour"], close=st["close_hour"],
        weekly_visits=st["weekly_visits"], weekly_requests=round(res["weekly_requests"]),
        new_opening=bool(res["costs_of_sales"]["new_opening"]), new_rule=res.get("new_openings"),
        range=res["range"], styles_open=res["styles"], styles_added=res["collections"]["styles_added"] if res.get("collections") else 0,
        collections_a_year=res["collections"]["rule"]["a_year"] if res.get("collections") else 0,
        core=res["core_styles"], shopper_kinds={k: round(v, 2) for k, v in res["shopper_types"]["shares"].items()},
        tries_on=round(res["shopper_types"].get("tries", 0), 2),
        demand={k: (round(v, 3) if isinstance(v, float) else v) for k, v in dh.items()},
        traffic=res["traffic_rules"], calendar={k: v for k, v in res["store_calendar"].items() if k != "week"},
        lost_shoppers=res["lost_shoppers"], comes_again=res["comes_again"], patient=res["patient_shoppers"], lasting_loss=res["lasting_loss"],
        baskets=res["baskets"], trends=res["trends"], product_rules=res["product_rules"],
        catalog={k: v for k, v in res["catalog_habits"].items() if k != "suppliers"}, suppliers=len(res["catalog_habits"]["suppliers"]),
        record_habits=res["record_habits"], wrong_rings=round(res["wrong_rings"], 4), wrong_boxes=round(res["wrong_boxes"], 4),
        operation_rules=res["operation_rules"],
    )
    P["owner"] = {k: own.get(k) for k in ("owner_types", "owner_habits", "owner_pay", "fixed_costs", "other_costs", "rescues", "cuts_hours", "level_shelves",
                                           "range_drops", "late_patience", "markdown_steps", "style_markdowns", "order_days", "careful_refills", "stock_counts", "season_view")}
    P["owner"]["opening_cash"] = D(own["opening_cash_cents"]) if own.get("opening_cash_cents") is not None else None
    P["owner"]["supplier_kinds"] = Counter(v if isinstance(v, str) else v.get("kind") for v in (own.get("supplier_kinds") or {}).values()) if isinstance(own.get("supplier_kinds"), dict) else own.get("supplier_kinds")
    # --- what happened
    first = min(x.day for x in ob.store_days); last = max(x.day for x in ob.store_days)
    open_days = sum(x.is_open for x in ob.store_days)
    visits = sum(t.visits for t in hi.traffic)
    firsts = [o_ for o_ in hi.outcomes if o_.first_ask]
    got = sum(o_.fulfilled_variant == o_.first_choice for o_ in firsts)
    sub = sum(o_.substituted for o_ in firsts); walked = sum(o_.walked_away for o_ in firsts)
    gross = sum(s.paid_cents for s in ob.sales); refunds = sum(x.refund_cents for x in ob.returns)
    cut = sum(1 for s in ob.sales if s.discount_bps)
    cost = {c.variant_id: c.cost_cents for c in ob.catalog}; listp = {c.variant_id: c.list_price_cents for c in ob.catalog}
    cogs = sum(cost[s.variant_id] for s in ob.sales) - sum(cost[x.variant_id] for x in ob.returns if x.restocked)
    kinds = defaultdict(int); refs = defaultdict(int)
    for p in ob.postings:
        kinds[p.kind] += p.cents
        if p.kind == "payment":
            r0 = p.reference.split("/")[0]
            refs["supplier" if r0.startswith("supplier") else r0] += p.cents
    cash = sorted((c.day, c.cash_cents, c.payable_cents) for c in ob.cash)
    low = min(cash, key=lambda c: c[1]); high = max(cash, key=lambda c: c[1])
    phys_open = sum(b.physical_units for b in hi.opening_balances)
    last_bal = max(b.day for b in hi.balances)
    phys_end = sum(b.physical_units for b in hi.balances if b.day == last_bal)
    P["run"] = dict(first=str(first), last=str(last), days=len(ob.store_days), open_days=open_days, closed_for_good=[str(c.day) for c in hi.closings],
        visits=visits, requests=len(hi.outcomes), first_asks=len(firsts), got_first=got, took_other=sub, left_empty=walked,
        sales=len(ob.sales), gross=D(gross), refunds=D(refunds), net=D(gross - refunds), returns=len(ob.returns), restocked=sum(x.restocked for x in ob.returns),
        sold_at_a_cut=cut, avg_price=round(gross / max(1, len(ob.sales)) / 100, 2), goods_cost_of_net_sales=D(cogs),
        order_lines=len(ob.purchase_orders), units_ordered=sum(x.units for x in ob.purchase_orders), ordered_cost=D(sum(x.units * x.unit_cost_cents for x in ob.purchase_orders)),
        units_received=sum(x.received_units for x in ob.receipts), suppliers_used=len({x.supplier_id for x in ob.purchase_orders}),
        sizes_listed=len(ob.catalog), styles_listed=len({(c.style_id) for c in ob.catalog}),
        stock_open=phys_open, stock_end=phys_end, stock_end_day=str(last_bal),
        cash_open=D(cash[0][1]), cash_end=D(cash[-1][1]), cash_low=(str(low[0]), D(low[1])), cash_high=(str(high[0]), D(high[1])), unpaid_end=D(cash[-1][2]),
        postings={k: D(v) for k, v in kinds.items()}, paid_to={k: D(v) for k, v in refs.items()},
        lost_units=sum(l.units for l in hi.losses), wrong_rings=len(hi.wrong_rings), wrong_boxes=len(hi.wrong_boxes), late_sales=len(hi.late_entries), typed_wrong=len(hi.receipt_errors),
        counts=sum(1 for c in hi.adjustment_causes if c.cause == "recount"), dropped=len(hi.range_drops), cleared_units=sum(c.units for c in hi.clearances),
        deferred=len(hi.deferred_orders), too_small=len(hi.orders_too_small), owner_cancelled=len(hi.owner_cancellations), hits_again=len(hi.hits_again),
        stayed_home=sum(x.visits for x in hi.stayed_home), won_back=sum(x.visits for x in hi.won_back), waiting=len(hi.waiting_shoppers), tried_on=len(hi.tried_on),
        lasting=[(str(x.day), round(x.share_lost, 2), x.sets_in_days, str(x.ends_day)) for x in hi.lasting_losses],
        rescue=[(str(x.day), x.effort, x.step) for x in hi.rescue_steps],
        price_changes=len(ob.price_changes), price_list_changes=len(ob.price_list_changes))
    # --- month by month
    m = defaultdict(lambda: defaultdict(int))
    for t in hi.traffic: m[str(t.day)[:7]]["visits"] += t.visits
    for o_ in firsts:
        k = str(o_.at.date())[:7]; m[k]["asks"] += 1; m[k]["missed"] += o_.fulfilled_variant != o_.first_choice; m[k]["empty"] += o_.walked_away
    for s in ob.sales: k = str(s.day)[:7]; m[k]["units"] += 1; m[k]["gross"] += s.paid_cents; m[k]["cut"] += bool(s.discount_bps)
    for x in ob.returns: m[str(x.day)[:7]]["refunds"] += x.refund_cents
    for x in ob.purchase_orders: m[str(x.day)[:7]]["ordered"] += x.units
    for x in ob.receipts: m[str(x.day)[:7]]["received"] += x.received_units
    for c in cash: m[str(c[0])[:7]]["cash_end"] = c[1]; m[str(c[0])[:7]]["unpaid_end"] = c[2]
    stock = defaultdict(int)
    for b in hi.balances: stock[b.day] += b.physical_units
    for dday, u in stock.items(): 
        k = str(dday)[:7]
        if dday >= date.fromisoformat(m[k].get("_last", "0001-01-01")): m[k]["_last"] = str(dday); m[k]["stock_end"] = u
    P["months"] = {k: {a: (D(b) if a in ("gross", "refunds", "cash_end", "unpaid_end") else b) for a, b in v.items() if a != "_last"} for k, v in sorted(m.items())}
    json.dump(P, open(out / (name.replace("/", "_") + ".json"), "w"), default=str, indent=1)
    r = P["run"]
    print(f"== {name}: {st['segment']} {st['timezone']} {'NEW' if P['traits']['new_opening'] else 'existing'}; visits {visits}, first asks {len(firsts)} (got {got}, other {sub}, empty {walked}); sales {r['sales']} net ${r['net']:,}; "
          f"stock {phys_open}->{phys_end}; cash ${r['cash_open']:,}->${r['cash_end']:,} low ${r['cash_low'][1]:,} on {r['cash_low'][0]}; closed {r['closed_for_good']}; rescue {len(r['rescue'])}")
    del d, ob, hi
