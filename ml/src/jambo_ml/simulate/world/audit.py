"""Stream a component coverage check without materializing training rows."""

import json
from collections import Counter
from datetime import date, timedelta

from .business import business
from .catalog import catalog
from .environment import environment
from .scenarios import conditions
from .shopper import preferences, shopper


def audit(seed: int = 42, stores: int = 32, days: int = 365) -> dict[str, int]:
    """Probe one visit per open day, independent of expected traffic."""
    start = date(2026, 1, 1)
    totals: Counter[str] = Counter()
    for index in range(stores):
        store = business(seed, index)
        rows = catalog(seed, store, start)
        policy = preferences(seed, store)
        totals[store.segment] += 1
        totals[store.currency] += 1
        totals["variants"] += len(rows)
        totals["future_launch"] += sum(v.launch > start for v in rows)
        totals["empty_at_start"] += sum(
            v.launch <= start and not v.opening_units for v in rows
        )
        for offset in range(days):
            day = start + timedelta(days=offset)
            event = conditions(seed, store, day)
            expected = environment(seed, store, day, event)
            totals["store_days"] += 1
            if event.closed:
                if any(expected.expected_visits):
                    raise AssertionError("visits during closure")
                totals["closed"] += 1
                continue
            totals["probes"] += 1
            totals["open_shock_days"] += int(event.shock_factor != 1)
            request = shopper(seed, store, day, "audit", rows, policy)
            if request:
                totals["requests"] += 1
                totals["willing_to_switch"] += int(bool(request.alternatives))
                totals["conditional_return"] += int(
                    request.return_after_days is not None
                )
    return dict(totals)


if __name__ == "__main__":
    print(json.dumps(audit(), sort_keys=True, indent=2))
