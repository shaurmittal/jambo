# ruff: noqa: ANN001, ANN003, ANN201, ANN202, B023, B905, E501, E731, E741
"""A coin for every shoe that an owner wants to cut: half of them keep their price. From ml/ of the base:

    python .../cuts.py run SEEDS SHOPS DAYS JOBS
    python .../cuts.py table

It asks whether what a cut does can be read from a shop's own records once somebody tosses a coin,
and how far off one is without the coin. Nothing is fitted, and no simulator file is changed.
"""

import json
import sys
from concurrent.futures import ProcessPoolExecutor, as_completed
from datetime import timedelta
from multiprocessing import get_context
from pathlib import Path
from random import Random
from statistics import mean, median

OUT = Path("data/audit/ready-cuts.jsonl")
WEEKS = 13


def live(job):
    from jambo_ml.simulate import assembly_back_office as office
    from jambo_ml.simulate.assembly import world_store
    from jambo_ml.simulate.audit.dice import REBUILT
    from jambo_ml.simulate.audit.paired import FIRST_DAY
    from jambo_ml.simulate.core.run import run_stores

    seed, index, days = job
    shop, seen = office.WorldBackOffice, {}
    asks, reviews = shop._with_a_reason, shop._review

    def kept(name):
        row = NOW[0]._row[name]
        return (row.style_id, row.color), Random(
            f"coin/{seed}/{index}/{row.style_id}/{row.color}"
        ).random() < 0.5

    NOW = [None, None]

    def review(self, today, visible):
        NOW[0], NOW[1] = self, visible
        return reviews(self, today, visible)

    def reason(self, rule, lines, today):
        proposed = asks(self, rule, lines, today)
        out = {}
        for name, bps in proposed.items():
            item, full = kept(name)
            row = seen.setdefault(
                item,
                {
                    "day": today,
                    "off": bps,
                    "kept_full": full,
                    "stock": 0,
                    "was_off": self._marked_down.get(name, 0) > 0,
                },
            )
            if row["day"] == today:
                row["stock"] += max(0, NOW[1].recorded_units(name))
            if not full:
                out[name] = bps
        return out

    shop._review, shop._with_a_reason = review, reason
    scenario = world_store(seed, index, FIRST_DAY, days, REBUILT)
    ((observed, _),) = run_stores(run_id="cuts", scenarios=[scenario])
    item = {r.variant_id: (r.style_id, r.color) for r in observed.catalog}
    cost = {item[r.variant_id]: r.cost_cents for r in observed.catalog}
    tag = {item[r.variant_id]: r.list_price_cents for r in observed.catalog}
    last = observed.store_days[-1].day
    every = {}
    for s in observed.sales:
        i = item[s.variant_id]
        every.setdefault(i, []).append((s.day, s.paid_cents))
    rows = []
    for i, r in seen.items():
        if r["day"] + timedelta(weeks=WEEKS) > last or not r["stock"]:
            continue
        mine = every.get(i, [])
        after = [c for d, c in mine if r["day"] < d <= r["day"] + timedelta(weeks=WEEKS)]
        rows.append(
            {
                "seed": seed,
                "index": index,
                "first_week": (r["day"] - FIRST_DAY).days < 7,
                "full": r["kept_full"],
                "off": r["off"],
                "was_off": r["was_off"],
                "stock": r["stock"],
                "after": len(after),
                "money": sum(after),
                "tag": tag[i],
                "cost": cost[i],
                "before": sum(r["day"] - timedelta(weeks=WEEKS) < d <= r["day"] for d, _ in mine),
            }
        )
    return rows or [{"seed": seed, "index": index, "nothing": True}]


def part(rows, top, under):
    return sum(r[top] for r in rows) / max(1, sum(r[under] for r in rows))


def table():
    rows = [json.loads(x) for x in OUT.read_text().splitlines()]
    shops = sorted({(r["seed"], r["index"]) for r in rows})
    rows = [r for r in rows if not r.get("nothing") and not r["was_off"]]
    of = {
        s: (
            [r for r in rows if (r["seed"], r["index"]) == s and not r["full"]],
            [r for r in rows if (r["seed"], r["index"]) == s and r["full"]],
        )
        for s in shops
    }
    both = {s: v for s, v in of.items() if len(v[0]) >= 10 and len(v[1]) >= 10}
    print(
        "shops",
        len(shops),
        "with ten shoes on each side",
        len(both),
        "shoes cut",
        sum(len(a) for a, _ in of.values()),
        "kept at full price by the coin",
        sum(len(b) for _, b in of.values()),
    )
    print("| | Cut | Coin said no |\n| --- | ---: | ---: |")
    cut, full = [r for a, _ in both.values() for r in a], [r for _, b in both.values() for r in b]
    print(
        f"| Pairs in stock, a shoe | {mean(r['stock'] for r in cut):.1f} | {mean(r['stock'] for r in full):.1f} |"
    )
    print(
        f"| Sold in the 13 weeks before, of 100 in stock | {100 * part(cut, 'before', 'stock'):.0f} | {100 * part(full, 'before', 'stock'):.0f} |"
    )
    print(
        f"| Sold in the 13 weeks after, of 100 | {100 * part(cut, 'after', 'stock'):.0f} | {100 * part(full, 'after', 'stock'):.0f} |"
    )
    for n in ("money",):
        print(
            f"| Money in, for a dollar of stock at cost | {sum(r[n] for r in cut) / sum(r['stock'] * r['cost'] for r in cut):.2f} | {sum(r[n] for r in full) / sum(r['stock'] * r['cost'] for r in full):.2f} |"
        )
    lift = {
        s: part(a, "after", "stock") / max(1e-9, part(b, "after", "stock"))
        for s, (a, b) in both.items()
    }
    naive = {
        s: part(a, "after", "stock") / max(1e-9, part(a, "before", "stock"))
        for s, (a, _) in both.items()
    }
    print(
        "sells this many times as much because of the cut, by shop:",
        " ".join(f"{x:.2f}" for x in sorted(lift.values())),
        "| middle",
        round(median(lift.values()), 2),
    )
    print(
        "what before-and-after says instead:",
        " ".join(f"{naive[s]:.2f}" for s in sorted(lift, key=lift.get)),
        "| middle",
        round(median(naive.values()), 2),
    )
    for lo, hi in ((0, 1999), (2000, 2999), (3000, 10000)):
        c, f = [r for r in cut if lo <= r["off"] <= hi], [r for r in full if lo <= r["off"] <= hi]
        if c and f:
            print(
                f"cuts of {lo // 100} to {hi // 100}%: shoes {len(c)} / {len(f)}, sold of 100 {100 * part(c, 'after', 'stock'):.0f} / {100 * part(f, 'after', 'stock'):.0f}"
            )
    dice, d = Random("cuts"), []
    for _ in range(2000):
        pick = dice.choices(list(both), k=len(both))
        a, b = [r for s in pick for r in both[s][0]], [r for s in pick for r in both[s][1]]
        d.append(part(a, "after", "stock") / part(b, "after", "stock"))
    d.sort()
    print(
        f"all shops together, times as much: {part(cut, 'after', 'stock') / part(full, 'after', 'stock'):.2f} ({d[100]:.2f} to {d[1899]:.2f} in 90 of 100 draws of shops)"
    )


if __name__ == "__main__":
    if sys.argv[1] == "table":
        table()
        sys.exit()
    _, _, seeds, shops, days, jobs = sys.argv
    done = (
        {(r["seed"], r["index"]) for r in map(json.loads, OUT.read_text().splitlines())}
        if OUT.exists()
        else set()
    )
    todo = [
        (int(s), i, int(days))
        for s in seeds.split(",")
        for i in range(int(shops))
        if (int(s), i) not in done
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with ProcessPoolExecutor(
        int(jobs), mp_context=get_context("spawn"), max_tasks_per_child=1
    ) as pool:
        for f in as_completed([pool.submit(live, t) for t in todo]):
            with OUT.open("a") as out:
                out.write("".join(json.dumps(r, default=str) + "\n" for r in f.result()))
    print("CUTSDONE", len(todo))
