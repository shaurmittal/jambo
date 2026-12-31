"""Read-only: how often does an owner take a supplier's carton instead of ordering by the piece?
It runs a few audited shops and counts the calls, by wrapping two methods in THIS script's own
process. No simulator file is changed and what the shops do is the same.
Run from ml/:  uv run python docs/reality-audit/checks/count_cartons.py 42/6 7/1 ..."""
import sys, time
from collections import Counter
from datetime import date
from jambo_ml.simulate import assembly_back_office as abo
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.core.store_run import StoreRun

count = Counter()
real_cartons, real_place = abo.WorldBackOffice._place_cartons, abo.WorldBackOffice._place

def cartons(self, quote, today, free_cents):
    count["carton quotes taken"] += 1
    count["cartons in them"] += quote.cartons
    count["units in them"] += sum(quote.quantities.values())
    count["with a price break"] += bool(quote.discount_bps)
    return real_cartons(self, quote, today, free_cents)

def place(self, order):
    count["lines by the piece"] += 1
    count["units by the piece"] += order.units
    return real_place(self, order)

abo.WorldBackOffice._place_cartons = cartons
abo.WorldBackOffice._place = place
for name in sys.argv[1:]:
    seed, index = (int(x) for x in name.split("/"))
    count.clear()
    t = time.time()
    StoreRun(f"audit-{seed}", world_store(seed, index, date(2026, 1, 5), 480, EVERYTHING)).run()
    print(name, dict(count), "seconds", round(time.time() - t))
