"""Read-only check for DEM-013: how the "range pull" moves the share of visitors who want to buy.

Builds (does not run) a few audited shops and reads, for three days of the run, how much more
there is "to want" than on day one, and what that does to the chance that a visitor asks.
Run from ml/:  uv run python docs/reality-audit/checks/check_range_pull.py
"""
from datetime import date, timedelta

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.world.choice import _pull
from jambo_ml.simulate.world.lifecycle import range_appeal

FIRST = date(2026, 1, 5)
print("shop      range_pull  styles(day1->480)  appeal x(day240) x(day480)  buyers x(day240) x(day480)")
for seed, index in [(42, i) for i in range(8)] + [(7, i) for i in range(4)]:
    s = world_store(seed, index, FIRST, 480, EVERYTHING)
    d = s.demand
    strength = d.habits.range_pull
    if d.opening is None:
        print(seed, index, "no opening appeal: no pull")
        continue
    out = []
    for n in (239, 479):
        day = FIRST + timedelta(days=n)
        now = range_appeal(d.seed, d.store, d.rows, day, d.habits)
        times = sum(now) / sum(d.opening)
        # per size, weighted by how many shoppers wear each size
        pull = sum(w * _pull(a, b, strength) for w, a, b in zip(d.store.size_weights, now, d.opening))
        pull /= sum(d.store.size_weights)
        out.append((times, pull))
    def styles(day):
        return len({(r.style_id) for r in d.rows if r.launch <= day})
    print(
        f"{seed:>2}/{index:<2}     {strength:5.2f}      {styles(FIRST):>4} -> {styles(FIRST + timedelta(days=479)):<4}"
        f"        {out[0][0]:5.2f}     {out[1][0]:5.2f}          {out[0][1]:5.2f}     {out[1][1]:5.2f}"
    )
