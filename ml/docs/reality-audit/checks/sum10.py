"""Read-only: the money of the shops that run_few.py ran: what came in, what went out, the bank
balance, what the owner took, and what owners in trouble did.
Run from ml/:  uv run python docs/reality-audit/checks/sum10.py <folder of .pkl files>"""
import pickle, sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import median

D = lambda cents: f"${cents / 100:,.0f}"
for path in sorted(Path(sys.argv[1]).glob("*.pkl")):
    d = pickle.load(open(path, "rb"))
    o, h, s = d["observed"], d["hidden"], d["settings"]
    by = defaultdict(int)
    n = Counter()
    late_first = 0
    due = {}
    for p in o.postings:
        ref = p.reference
        if p.kind == "invoice":
            who = ("goods" if "/receipt/" in ref else ref.split("/")[0] + "/" + ref.split("/")[1])
            by["bill " + who] += p.cents
            n["bill " + who] += 1
            due[ref] = (p.due_day, who)
        elif p.kind == "credit":
            who = "goods" if "/receipt/" in ref else "owner's own money for " + ref.split("/")[0]
            by["credit " + who] += p.cents
            n["credit " + who] += 1
        elif p.kind == "payment":
            if ref in due and due[ref][1] != "goods" and p.day > due[ref][0]:
                late_first += 1
        elif p.kind == "owner":
            by["owner takes " + ref.split("/")[1]] += p.cents
            n["owner takes " + ref.split("/")[1]] += 1
        elif p.kind == "loan":
            by["loan " + ref.split("/")[1]] += p.cents
            n["loan " + ref.split("/")[1]] += 1
        else:
            by[p.kind] += p.cents
            n[p.kind] += 1
    net = by["sale"] - by["refund"]
    cash = [c.cash_cents for c in o.cash]
    days = len(o.store_days)
    fc, op = s["fixed_costs"], s["owner_pay"]
    print(f"\n=== {path.stem}: days {days}, sales {D(by['sale'])}, refunds {D(by['refund'])}, net {D(net)} "
          f"({D(net / days * 7)} a week); closes {[str(x.day) for x in h.closings] or 'no'}")
    print(f"  settings: rent {D(fc['rent_cents'])}/month, wages {D(fc['wages_cents'])} every {fc['pay_every']} days, "
          f"owner {op['kind']} {D(op['pay_cents'] or 0)}/month, opening cash {D(s['opening_cash_cents'])}, "
          f"temper {s['rescues']['temper']}, efforts {s['rescues']['efforts']}")
    for k in sorted(by):
        if k in ("sale", "refund"):
            continue
        share = f" = {100 * by[k] / net:.1f}% of net sales" if net else ""
        print(f"  {k}: {n[k]} lines, {D(by[k])}{share}")
    print(f"  rent, wages and other first bills paid after their day: {late_first}")
    if cash:
        print(f"  bank: first {D(cash[0])}, lowest {D(min(cash))}, median {D(median(cash))}, last {D(cash[-1])}, "
              f"evenings below zero {sum(1 for c in cash if c < 0)}")
    steps = [(str(x.day), x.effort, x.step) for x in h.rescue_steps]
    print(f"  rescue steps ({len(steps)}): {steps[:14]}")
