"""Read-only: how wrong the stock record gets in the shops that were run for this audit.
Run from ml/:  uv run python docs/reality-audit/checks/sum12.py <folder of run_few.py pickles>"""
import pickle, sys
from collections import Counter, defaultdict
from pathlib import Path

tot = Counter()
for path in sorted(Path(sys.argv[1]).glob("*.pkl")):
    d = pickle.load(open(path, "rb"))
    ob, hi = d["observed"], d["hidden"]
    name = path.stem.replace("_", "/")
    sales, units_sold = len(ob.sales), sum(s.units for s in ob.sales)
    # the four troubles and the two mistakes
    loss = Counter(l.cause for l in hi.losses for _ in range(l.units))
    rec_lines = [x for x in ob.receipts if x.received_units or True]
    came_lines = sum(1 for x in ob.receipts if x.received_units > 0)
    errs = hi.receipt_errors
    over = sum(e.typed_units - e.true_units for e in errs if e.typed_units > e.true_units)
    under = sum(e.true_units - e.typed_units for e in errs if e.typed_units < e.true_units)
    late = hi.late_entries
    late_days = len({(l.at.date()) for l in late})
    late_cause = Counter(l.cause for l in late)
    waits = sorted((l.entered_at - l.at).total_seconds() / 3600 for l in late)
    rings, boxes, asks = len(hi.wrong_rings), len(hi.wrong_boxes), len(hi.outcomes)
    # counts
    cause = {c.observed_event_id: c.cause for c in hi.adjustment_causes}
    by_cause, nonzero, moved = Counter(), Counter(), Counter()
    per_day = defaultdict(list)
    for a in ob.adjustments:
        c = cause.get(a.event_id, "?")
        by_cause[c] += 1
        nonzero[c] += a.delta_units != 0
        moved[c] += abs(a.delta_units)
        if c == "recount":
            per_day[a.day].append(a.delta_units)
    big = [v for v in per_day.values() if len(v) >= 100]
    big_n, big_wrong = sum(len(v) for v in big), sum(1 for v in big for x in v if x)
    up = sum(1 for v in per_day.values() for x in v if x > 0); down = sum(1 for v in per_day.values() for x in v if x < 0)
    # the record against the shelf, every size on every closing
    phys = {(b.day, b.variant_id): b.physical_units for b in hi.balances}
    n = wrong = ghost = unseen = below = both0 = wrong_stocked = stocked = 0
    for s in ob.snapshots:
        p = phys[(s.day, s.variant_id)]
        n += 1
        if s.recorded_units == 0 and p == 0:
            both0 += 1
        else:
            stocked += 1
            wrong_stocked += s.recorded_units != p
        wrong += s.recorded_units != p
        ghost += s.recorded_units > 0 and p == 0
        unseen += s.recorded_units <= 0 and p > 0
        below += s.recorded_units < 0
    print(f"== {name}: sales {sales}, asks {asks}")
    print(f"   lost units {sum(loss.values())} ({dict(loss)}) = {100*sum(loss.values())/max(1,units_sold):.1f}% of units sold")
    print(f"   boxes typed wrong {len(errs)} of {came_lines} lines that came ({100*len(errs)/max(1,came_lines):.1f}%), typed {over} too many and {under} too few")
    print(f"   sales keyed in late {len(late)} ({100*len(late)/max(1,sales):.2f}% of sales) on {late_days} days {dict(late_cause)}; hours late middle {waits[len(waits)//2] if waits else 0:.1f}, most {waits[-1] if waits else 0:.1f}")
    print(f"   rung up wrong {rings} ({100*rings/max(1,sales):.2f}% of sales); pairs in wrong box {boxes} ({100*boxes/max(1,asks):.2f}% of asks)")
    print(f"   record changes by cause {dict(by_cause)}; that changed something {dict(nonzero)}; units moved {dict(moved)}")
    print(f"   recounts: {sum(len(v) for v in per_day.values())} on {len(per_day)} mornings; found record too low {up}, too high {down}; mornings with 100+ counts {len(big)}: {big_n} counts, {big_wrong} wrong ({100*big_wrong/max(1,big_n):.1f}%)")
    print(f"   size-days {n}: record wrong {100*wrong/n:.2f}%; of size-days with stock either way ({stocked}) wrong {100*wrong_stocked/max(1,stocked):.2f}%; says some/shelf empty {100*ghost/n:.2f}%; says none/shelf has {100*unseen/n:.2f}%; below zero {below}")
    for k, v in dict(sales=sales, units=units_sold, lost=sum(loss.values()), errs=len(errs), came=came_lines, late=len(late), rings=rings, boxes=boxes, asks=asks,
                     recounts=sum(len(v) for v in per_day.values()), recount_wrong=up + down, n=n, wrong=wrong, ghost=ghost, unseen=unseen, below=below, big_n=big_n, big_wrong=big_wrong, stocked=stocked, wrong_stocked=wrong_stocked).items():
        tot[k] += v
    del d, ob, hi, phys
print("ALL NINE:", dict(tot))
