"""Read-only: build (not run) the 128 audited shops and save, for each, how the stock record
starts on the first morning compared with what is really on the shelf.
Run from ml/:  uv run python docs/reality-audit/checks/dump_opening_record.py <out.json>"""
import json, sys, time
from datetime import date
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.world.stock_counts import stock_counts
from jambo_ml.simulate.world.wrong_boxes import weeks_since_a_count

FIRST = date(2026, 1, 5)
out = {}
t = time.time()
for seed in (42, 7, 11, 23):
    for index in range(32):
        s = world_store(seed, index, FIRST, 480, EVERYTHING)
        shelf, record = s.opening_units, s.opening_record
        row = {"segment": s.store.segment, "sizes": len(shelf), "units": sum(shelf.values()),
               "weeks_since_count": weeks_since_a_count(stock_counts(seed, s.store.store_id), FIRST),
               "has_opening_record": record is not None}
        if record is not None:
            there = [v for v in shelf if shelf[v] > 0 or record[v] > 0]
            wrong = [v for v in there if shelf[v] != record[v]]
            row |= {
                "sizes_with_stock_either_way": len(there),
                "wrong": len(wrong),
                "record_too_high": sum(record[v] > shelf[v] for v in wrong),
                "record_too_low": sum(record[v] < shelf[v] for v in wrong),
                "says_some_shelf_empty": sum(record[v] > 0 and shelf[v] == 0 for v in shelf),
                "says_none_shelf_has": sum(record[v] <= 0 and shelf[v] > 0 for v in shelf),
                "record_units": sum(record.values()),
                "biggest_gap": max((abs(record[v] - shelf[v]) for v in shelf), default=0),
            }
        out[f"{seed}/{index}"] = row
    print(seed, round(time.time() - t), file=sys.stderr)
json.dump(out, open(sys.argv[1], "w"))
