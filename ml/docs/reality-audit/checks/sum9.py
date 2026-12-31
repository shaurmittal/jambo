"""Read-only: tabulate the money settings of the 128 audited shops.
Inputs: the JSON files written by dump_owner.py and dump_resolved.py.
Run from ml/:  uv run python docs/reality-audit/checks/sum9.py <owner_128.json> <resolved_128.json>"""
import json, sys
from collections import Counter
from statistics import median

d = json.load(open(sys.argv[1]))
r = json.load(open(sys.argv[2]))

def q(xs, digits=2):
    xs = sorted(x for x in xs if x is not None)
    if not xs:
        return "none"
    n = len(xs)
    f = lambda p: round(xs[min(n - 1, int(p * n))], digits)
    return f"n={n} min={round(xs[0], digits)} p10={f(.1)} p25={f(.25)} med={round(median(xs), digits)} p75={f(.75)} p90={f(.9)} max={round(xs[-1], digits)}"

S = {k: v["settings"] for k, v in d.items()}
new = {k: r[k]["resolved"]["costs_of_sales"]["new_opening"] for k in d}
print("new openings:", sum(new.values()), "of", len(new), " by seed:",
      {seed: sum(v for k, v in new.items() if k.startswith(seed + "/")) for seed in ("42", "7", "11", "23")})
no = [r[k]["resolved"]["new_openings"] for k in d if new[k]]
print("  come_at_first", q([x["come_at_first"] for x in no]), "\n  known_after_days", q([x["known_after_days"] for x in no], 0),
      "\n  no_pay_days == 0:", sum(1 for x in no if x["no_pay_days"] == 0), " others", q([x["no_pay_days"] for x in no if x["no_pay_days"]], 0))

fc = [s["fixed_costs"] for s in S.values()]
print("\n-- fixed costs")
print("no rent:", sum(1 for f in fc if f["rent_cents"] == 0), " no wages:", sum(1 for f in fc if f["wages_cents"] == 0))
print("rent a month $:", q([f["rent_cents"] / 100 for f in fc if f["rent_cents"]], 0))
print("wages a month $:", q([f["wages_cents"] / 100 * 365 / 12 / f["pay_every"] for f in fc if f["wages_cents"]], 0))
print("rent day 1:", sum(1 for f in fc if f["rent_day"] == 1), " pay every:", Counter(f["pay_every"] for f in fc))
print("set_aside", q([f["set_aside"] for f in fc]))
print("own money: none", sum(1 for f in fc if f["own_money_months"] == 0), " months", q([f["own_money_months"] for f in fc if f["own_money_months"]]))
print("patience days", q([f["patience_days"] for f in fc], 0))
wk = {k: d[k]["weekly_visits"] for k in d}
print("opening cash $:", q([s["opening_cash_cents"] / 100 for s in S.values()], 0))
month = {k: (S[k]["fixed_costs"]["rent_cents"] + S[k]["fixed_costs"]["wages_cents"] * 365 / 12 / S[k]["fixed_costs"]["pay_every"]) for k in S}
print("opening cash in months of rent and wages:", q([S[k]["opening_cash_cents"] / month[k] for k in S if month[k]], 1))

oc = [s["other_costs"] for s in S.values()]
print("\n-- other costs")
print("card fee %", q([o["card_fee_bps"] / 100 for o in oc]))
print("no freight:", sum(1 for o in oc if o["freight_bps"] == 0), " freight %", q([o["freight_bps"] / 100 for o in oc if o["freight_bps"]]))
print("loan: none", sum(1 for o in oc if o["loan_cents"] == 0), " $ a month", q([o["loan_cents"] / 100 for o in oc if o["loan_cents"]], 0),
      " payments left", q([o["loan_payments"] for o in oc if o["loan_cents"]], 0))
print("rent rise: none", sum(1 for o in oc if o["rise_bps"] == 0), " % a year", q([o["rise_bps"] / 100 for o in oc if o["rise_bps"]]))

ch = [s["cuts_hours"] for s in S.values()]
print("\n-- cuts hours")
print("never looks:", sum(1 for c in ch if c["look_every_days"] is None), " look every", q([c["look_every_days"] for c in ch], 0))
print("step %", q([c["step_bps"] / 100 for c in ch if c["step_bps"]]), " least %", q([c["least_bps"] / 100 for c in ch if c["least_bps"]]))

rs = [s["rescues"] for s in S.values()]
print("\n-- rescues")
print("temper", Counter(x["temper"] for x in rs))
for t in ("paranoid", "early", "when they must", "late"):
    xs = [x for x in rs if x["temper"] == t]
    print(" ", t, "look every", q([x["look_every_days"] for x in xs], 0), " short weeks", q([x["short_weeks"] for x in xs], 1))
print("efforts:", Counter(e for x in rs for e in x["efforts"]))
print("number of efforts:", Counter(len(x["efforts"]) for x in rs))
print("closes on purpose:", sum(1 for x in rs if x["closes_on_purpose"]))
print("own pay kept", q([x["own_pay"] for x in rs]))
for name in ("loan_months", "loan_payments", "loan_interest", "sale_bps", "sale_days", "clears_after_days", "clearing_bps", "narrows_by", "season_cut", "closing_bps", "closing_days"):
    print("  ", name, q([x[name] for x in rs]))

op = [s["owner_pay"] for s in S.values()]
print("\n-- owner pay")
print("kind", Counter(o["kind"] for o in op))
print("no pay:", sum(1 for o in op if not o["pay_cents"]), " pay $ a month", q([o["pay_cents"] / 100 for o in op if o["pay_cents"]], 0))
print("home_on count", Counter(len(o["home_on"] or []) for o in op))
print("cushion weeks", q([o["cushion_weeks"] for o in op]))
print("stops in a loss:", sum(1 for o in op if o["stops_in_a_loss"]))
print("more stock", q([o["more_stock"] for o in op]))

for name in ("wins_back", "asks_for_time"):
    xs = [s.get(name) for s in S.values() if s.get(name)]
    print("\n--", name, len(xs), "shops")
    if xs:
        for key in xs[0]:
            print("  ", key, q([x[key] for x in xs]))
print("\nlower_rent key present:", sum(1 for s in S.values() if s.get("lower_rent") is not None), list(S["42/0"].keys())[-8:])
