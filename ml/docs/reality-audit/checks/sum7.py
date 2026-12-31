"""Read-only: in the shops that run_few.py ran, how late were supplier bills paid, and was any
late enough for the supplier to want cash on delivery (supplier_credit.py)?
Run from ml/:  uv run python docs/reality-audit/checks/sum7.py <folder of .pkl files>"""
import pickle, sys
from collections import Counter
from pathlib import Path

for path in sorted(Path(sys.argv[1]).glob("*.pkl")):
    d = pickle.load(open(path, "rb"))
    o, s = d["observed"], d["settings"]
    rules = s["supplier_credit"]["rules"]
    last = max(x.day for x in o.store_days)
    inv = {p.reference: p for p in o.postings if p.kind == "invoice" and "/receipt/" in p.reference}
    paid = {}
    for p in o.postings:
        if p.kind == "payment" and p.reference in inv:
            paid[p.reference] = max(p.day, paid.get(p.reference, p.day))
    c = Counter()
    worst = 0
    for ref, bill in inv.items():
        supplier = ref.partition("/receipt/")[0]
        end = paid.get(ref, last)
        late = (end - bill.due_day).days
        if late <= 0:
            c["on time or not yet due"] += 1
            continue
        c["late (paid late, or overdue at the end)"] += 1
        worst = max(worst, late)
        if late >= rules[supplier]["cash_after"]:
            c["late enough for cash on delivery"] += 1
        if late >= rules[supplier]["stop_after"]:
            c["late enough to be cut off"] += 1
    net0 = sum(1 for b in inv.values() if b.due_day == b.day)
    print(path.stem, "bills", len(inv), dict(c), "worst", worst, "days; bills due on the day of the box:", net0,
          "; owner counts on", round(s["supplier_credit"]["weeks_ahead"], 1), "weeks of sales")
