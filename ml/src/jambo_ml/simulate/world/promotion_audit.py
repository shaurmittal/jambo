"""Paired synthetic probes. No stock allocation or observed sales are simulated."""

import json
from collections import Counter
from datetime import date, timedelta

from .business import business
from .catalog import catalog
from .choice import prepare
from .promotions import Campaign, prices
from .shopper import preferences


def audit(
    seed: int = 42, stores: int = 32, visits: int = 200
) -> dict[str, dict[str, int]]:
    """Compare a style discount with no discount at fixed traffic and shopper seeds."""
    if stores <= 0 or visits <= 0:
        raise ValueError("positive store and probe counts required")
    day = date(2026, 1, 1)
    results = {
        str(bps): Counter(
            {
                "probes": 0,
                "requests": 0,
                "target": 0,
                "other": 0,
                "new": 0,
                "switched_to_target": 0,
                "switched_away": 0,
            }
        )
        for bps in (0, 1500, 2500, 4000)
    }
    for index in range(stores):
        store = business(seed, index)
        rows = catalog(seed, store, day)
        policy = preferences(seed, store)
        style = rows[0].style_id
        target = {v.variant_id for v in rows if v.style_id == style}
        menus = {}
        for level in results:
            deals = (
                [
                    Campaign(
                        store.store_id,
                        day,
                        day,
                        day + timedelta(days=1),
                        int(level),
                        style,
                    )
                ]
                if int(level)
                else []
            )
            published = prices(store.store_id, day, rows, deals)
            menus[level] = prepare(
                seed, store, day, rows, policy, discounts=published.discounts
            )
        for i in range(visits):
            probe = f"paired-{i}"
            base = menus["0"].choose(probe)
            for level, out in results.items():
                current = menus[level].choose(probe)
                if policy.markdown_response == 0 and base != current:
                    raise AssertionError("zero-response control changed")
                out["probes"] += 1
                if current is None:
                    if base is not None:
                        raise AssertionError("positive offer reduced conversion")
                    continue
                out["requests"] += 1
                selected = current.first in target
                out["target" if selected else "other"] += 1
                if base is None:
                    out["new"] += 1
                elif selected and base.first not in target:
                    out["switched_to_target"] += 1
                elif not selected and base.first in target:
                    out["switched_away"] += 1
    return {level: dict(counts) for level, counts in results.items()}


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
