"""By the rule alone: asks x margin at another price level, as the audit's price_rule.py does it,
for three readings of the share of new buyers. No run of a shop.

    uv run python /path/to/price_rule_levels.py [shops per seed]

Run from ml/ of a checkout of shaurya/mend-price-kink, which has at_usual. share: the share of new
buyers both ways and no usual price. market: the kink at the usual price. alone: no share at all.
The rule before the mend is not in it: the second audit counted that (07-second-audit.md).
"""

import sys
from collections import Counter
from dataclasses import replace
from datetime import date
from functools import partial
from statistics import median

from jambo_ml.simulate.assembly import world_store
from jambo_ml.simulate.audit.dice import EVERYTHING
from jambo_ml.simulate.core.interfaces import StoreScenario
from jambo_ml.simulate.world.choice import prepare_kinds
from jambo_ml.simulate.world.shopper_types import KINDS

DAY = date(2026, 1, 5)
NAMES = (
    "goods tag_price local_trade stock_costs floor_staff owner_time owner_hears sound_shops "
    "sound_returns reasoned_sales stock_is_bought trades_calendar departments size_runs "
    "carry_over next_versions"
)
JOINED = replace(EVERYTHING, **dict.fromkeys(NAMES.split(), True))
LEVELS = (0.8, 0.9, 0.95, 1.05, 1.1, 1.25)


def profit(s: StoreScenario, level: float, mode: str) -> tuple[float, float]:
    d = s.demand
    g = replace(d.goods, price_level=level)
    pol = d.types.policies(d.policy) if d.types else {"": d.policy}
    known = dict(
        price_replay=False,
        products=d.products,
        habits=d.habits,
        opening=d.opening,
        drawn_spells=d.options.drawn_spells,
        trends=d.options.trends,
    )
    known["wishes"] = d._wishes(DAY)
    known["draws"] = g.draws(DAY)
    known["priced"] = partial(g.priced, DAY)
    if mode != "alone":
        known["plain"] = partial(g.plain, DAY)
        known["new_buyers"] = g.rule.new_buyers
    if mode == "market":
        known["at_usual"] = g.at_usual
    off = prepare_kinds(d.seed, d.store, DAY, d.rows, pol, **known)
    share = dict(zip(KINDS, d.types.shares, strict=True)) if d.types else {"": 1}
    price = {r.variant_id: r.price_cents * level for r in d.rows}
    cost = {r.variant_id: r.cost_cents for r in d.rows}
    tot = asks = 0
    for k, o in off.items():
        for w, m in zip(o.sizes, o.menus, strict=True):
            if not m.ids or not m.cumulative[-1]:
                continue
            buy = share[k] * w * m.conversion / sum(o.sizes)
            for v, sc in m.wanted():
                p = buy * sc / m.cumulative[-1]
                tot += p * (price[v] - cost[v])
                asks += p
    return tot, asks


def main(n: int) -> None:
    modes = ("share", "market", "alone")
    res = {(level, m): [] for level in LEVELS for m in modes}
    asks = {k: [] for k in res}
    best = {m: [] for m in modes}
    side = []
    for seed in (42, 7, 11, 101):
        for i in range(n):
            s = world_store(seed, i, DAY, 2, JOINED)
            g = s.demand.goods
            items = sorted({(r.style_id, r.color) for r in s.demand.rows})
            side.append(sum(g.plain(DAY, it) < g.at_usual for it in items) / len(items))
            for m in modes:
                a, q = profit(s, 1.0, m)
                got = []
                for level in LEVELS:
                    b, q2 = profit(s, level, m)
                    res[level, m].append(b / a - 1)
                    asks[level, m].append(q2 / q - 1)
                    got.append((b / a - 1, level))
                top = max(got)
                best[m].append(1.0 if top[0] <= 0 else top[1])
    print(
        "shops:",
        len(side),
        "| share of a shop's shoes tagged above the usual price: least, middle, most",
        [round(x, 2) for x in (min(side), median(side), max(side))],
    )
    for m in modes:
        print(m)
        for level in LEVELS:
            r = res[level, m]
            more = f"earns more in {sum(x > 0 for x in r)}/{len(r)}, middle {median(r):+.1%}"
            print(f"  x{level}: {more}, asks {median(asks[level, m]):+.1%}")
        print("  best level:", sorted(Counter(best[m]).items()))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 12)
