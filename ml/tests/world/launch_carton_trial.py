"""Development-only first-buy experiments on the shared runtime. No model inputs."""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence, Set
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from datetime import date, timedelta
from typing import TYPE_CHECKING
from unittest.mock import patch

from jambo_ml.simulate.world.buying import Line, Plan
from jambo_ml.simulate.world.cartons import CartonOffer, CartonQuote, compare_tiers
from jambo_ml.simulate.world.supply import Order

if TYPE_CHECKING:
    from jambo_ml.simulate.assembly_back_office import WorldBackOffice
    from jambo_ml.simulate.assembly_buying_rules import CartonChoice

FIRST = date(2026, 1, 5)
MODES = ("reference", "premium", "rebalance")
SWITCHES = (
    "price_replay store_product_rules store_operation_rules store_traffic_rules "
    "cartons supplier_bills store_range low_traffic_floor cash_for_range flexible_launch "
    "partial_refills sold_is_established"
).split()


def initial_sizes(lines: Sequence[Line]) -> set[str]:
    return {
        line.visible.variant_id
        for line in lines
        if line.announced_launch is not None
        and not line.launch_ordered
        and not (line.visible.recorded or line.visible.on_order or line.visible.sold_28d)
    }


SCREEN = (
    "launch_groups",
    "other_groups",
    "launch_0",
    "other_0",
    "launch_10",
    "other_10",
    "launch_minimum",
)


def screen(
    plan: Plan, offers: Mapping[str, CartonOffer], new: set[str], stats: Counter[str]
) -> None:
    """Price each opportunity in isolation, before any swaps share the evening's spare cash."""
    groups: dict[CartonOffer, list[Order]] = defaultdict(list)
    for order in plan.orders:
        groups[offers[order.variant_id]].append(order)
    for offer, lines in groups.items():
        if len(lines) < 2:
            continue
        kind = "launch" if all(v in new for v, _ in offer.contents) else "other"
        stats[kind + "_groups"] += 1
        cost = sum(o.units * o.terms.unit_cents for o in lines)
        needs = {o.variant_id: o.units for o in lines}
        tiers = compare_tiers(offer, needs, free_cents=cost + plan.remaining_cents)
        for pct in (0, 10):
            if any(t.affordable and t.quote.total_cents * 100 <= cost * (100 + pct) for t in tiers):
                stats[f"{kind}_{pct}"] += 1
        if kind == "launch" and offer.quote(offer.minimum_cartons).total_cents <= cost:
            stats["launch_minimum"] += 1


def alternative(
    offer: CartonOffer, orders: Sequence[Order], mode: str, spare: int
) -> CartonQuote | None:
    """Try a change only when the incumbent declined an entire new run."""
    if mode not in MODES or spare < 0:
        raise ValueError("invalid trial setting")
    needs = {o.variant_id: o.units for o in orders}
    if mode == "reference" or len(needs) < 2 or set(needs) != set(dict(offer.contents)):
        return None
    ordinary = sum(o.units * o.terms.unit_cents for o in orders)
    if mode == "premium":
        budget = ordinary + min(spare, ordinary // 10)
        quotes = compare_tiers(offer, needs, free_cents=budget)
        return min(
            (t.quote for t in quotes if t.affordable), key=lambda q: q.total_cents, default=None
        )
    # Do not increase the bill or total units. Retain at least half of each
    # requested size, rounding up, with fixed carton ratios.
    qty = sum(needs.values()) // sum(n for _, n in offer.contents)
    if qty < offer.minimum_cartons:
        return None
    quote = offer.quote(qty)
    if quote.total_cents > ordinary or any(2 * n < needs[v] for v, n in quote.quantities.items()):
        return None
    return quote


def choose(
    choice: "CartonChoice",
    offers: Mapping[str, CartonOffer],
    new: set[str],
    mode: str,
    stats: Counter[str],
) -> "CartonChoice":
    groups: dict[CartonOffer, list[Order]] = defaultdict(list)
    for line in choice.orders:
        groups[offers[line.variant_id]].append(line)
    free = choice.free_cents
    spare = free - sum(q.total_cents for q in choice.quotes)
    quotes = list(choice.quotes)
    swapped = set()
    stats["ordinary_cartons"] += len(quotes)
    for offer, lines in groups.items():
        if len(lines) < 2 or not all(v in new for v, _ in offer.contents):
            continue
        usual = sum(o.units * o.terms.unit_cents for o in lines)
        q = alternative(offer, lines, mode, spare)
        if q is None:
            continue
        swapped.update(q.quantities)
        quotes.append(q)
        free += usual
        spare += usual - q.total_cents
        stats["added"] += 1
        stats["extra_cents"] += q.total_cents - usual
    if spare < 0:
        raise ValueError("carton overspend")
    # A smaller size allocation still counts as a trimmed line.
    short = {
        o.variant_id
        for o in choice.orders
        if o.variant_id in swapped
        and any(q.quantities.get(o.variant_id, o.units) < o.units for q in quotes)
    }
    return replace(
        choice,
        quotes=tuple(quotes),
        free_cents=free,
        orders=tuple(o for o in choice.orders if o.variant_id not in swapped),
        deferred=tuple(dict.fromkeys((*choice.deferred, *sorted(short)))),
    )


def measure(case: tuple[int, int, str, int]) -> dict[str, object]:
    from jambo_ml.simulate import assembly
    from jambo_ml.simulate import assembly_back_office as office

    # isort: split
    from jambo_ml.simulate.core.run import run_batch
    from jambo_ml.simulate.reconcile import reconcile

    seed, index, mode, days = case
    original = office.WorldBackOffice._decide
    standard = office.cartons_instead
    fresh: set[str] = set()
    stats: Counter[str] = Counter()

    def decide(self: "WorldBackOffice", today: date, lines: list[Line]) -> Plan:
        nonlocal fresh
        fresh = initial_sizes(lines)
        return original(self, today, lines)

    def swap(
        decided: Plan, offers: Mapping[str, CartonOffer], none_left: Set[str] = frozenset()
    ) -> "CartonChoice":
        screen(decided, offers, fresh, stats)
        # none_left is what a supplier said it has none of (supplier_stock). Empty in this trial.
        current = standard(decided, offers, none_left)
        return choose(current, offers, fresh, mode, stats)

    with (
        patch.object(office.WorldBackOffice, "_decide", decide),
        patch.object(office, "cartons_instead", swap),
    ):
        scene = assembly.world_store(
            seed, index, FIRST, days, assembly.WorldOptions(**dict.fromkeys(SWITCHES, True))
        )
        result = run_batch(
            run_id="cartontrial", seed=seed, scenarios=[scene], code_revision="cartontrial"
        )
        errors = reconcile(result.observed, result.hidden)
        if errors:
            raise ValueError(f"{case}: {errors[:2]}")
    o, h = result.observed, result.hidden
    return dict(
        seed=seed,
        index=index,
        mode=mode,
        days=days,
        currency=scene.store.currency,
        visits=sum(v.visits for v in h.traffic),
        requests=len(h.outcomes),
        misses=sum(r.first_choice != r.fulfilled_variant for r in h.outcomes),
        walks=sum(r.walked_away for r in h.outcomes),
        post_start_empty=sum(
            s.recorded_units <= 0 for s in o.snapshots if s.day >= FIRST + timedelta(days=90)
        ),
        existing=stats["ordinary_cartons"],
        added=stats["added"],
        extra_cents=stats["extra_cents"],
        ordered_cents=sum(r.units * r.unit_cost_cents for r in o.purchase_orders),
        net_sales_cents=sum(s.paid_cents for s in o.sales) - sum(r.refund_cents for r in o.returns),
        min_cash=min(r.cash_cents for r in o.cash),
        **{name: stats[name] for name in SCREEN},
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--stores", type=int, default=32)
    parser.add_argument("--days", type=int, default=365)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    if min(args.stores, args.workers, args.days) < 1:
        parser.error("positive stores, days and workers required")
    cases = ((args.seed, i, m, args.days) for i in range(args.stores) for m in MODES)
    writer = None
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for row in pool.map(measure, cases):
            if writer is None:
                writer = csv.DictWriter(sys.stdout, fieldnames=list(row))
                writer.writeheader()
            writer.writerow(row)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
