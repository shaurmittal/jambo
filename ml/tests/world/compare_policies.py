"""Development experiment with the shared runtime. Run as a script from ml/.

The temporary adapters live only in a trial's process. No log or model data
is exported. Each row is a synthetic store for up to 365 days. Longer runs use
consecutive 52-week windows with a possible shorter tail. Always compare matching
seed, store and window.
"""

import argparse
import csv
import sys
from collections.abc import Iterator, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import asdict, dataclass, replace
from datetime import date, timedelta
from importlib.util import find_spec
from typing import TYPE_CHECKING
from unittest.mock import patch

from jambo_ml.simulate.world.business import Store, business
from jambo_ml.simulate.world.buying import Buyer, buyer
from jambo_ml.simulate.world.catalog import Variant, catalog
from jambo_ml.simulate.world.choice import Offers, prepare
from jambo_ml.simulate.world.demand_habits import USUAL, DemandHabits
from jambo_ml.simulate.world.lifecycle import market
from jambo_ml.simulate.world.operations import operation_rules
from jambo_ml.simulate.world.owner_types import OwnerType
from jambo_ml.simulate.world.product import ProductRules, product_rules
from jambo_ml.simulate.world.shopper import Preferences
from jambo_ml.simulate.world.supplier_habits import SupplierHabits
from jambo_ml.simulate.world.suppliers import (
    SupplierTerms,
    opening_cash_cents,
    opening_pack_limit,
    supplier_terms,
)

if TYPE_CHECKING:
    from jambo_ml.simulate.core.run import RunResult

FIRST = date(2026, 1, 5)
SEEDS = (42, 7, 11, 23)


@dataclass(frozen=True)
class Settings:
    traffic_range: bool = False
    floor: bool = False
    informed: bool = False
    split_packs: bool = False
    trends: bool = True
    flexible: bool = False
    legacy_spikes: bool = True
    traffic_rules: bool = False
    replay: bool = False
    product_rules: bool = False
    operation_rules: bool = False


COMBINED = Settings(traffic_range=True, floor=True, informed=True)
TRAFFIC = replace(COMBINED, legacy_spikes=False, split_packs=True, traffic_rules=True)
FIXED_TASTES = replace(TRAFFIC, replay=True)
PRODUCTS = replace(FIXED_TASTES, product_rules=True)
MODES = {
    "traffic": TRAFFIC,
    "fixed_tastes": FIXED_TASTES,
    "products": PRODUCTS,
    "operations": replace(PRODUCTS, operation_rules=True),
    "original": Settings(),
    "informed_range": Settings(traffic_range=True, informed=True),
    "capped": replace(COMBINED, legacy_spikes=False),
    "capped_packs": replace(COMBINED, legacy_spikes=False, split_packs=True),
    "range": Settings(traffic_range=True),
    "floor": Settings(floor=True),
    "mix": Settings(informed=True),
    "packs": Settings(split_packs=True),
    "combined": COMBINED,
    "fixed": replace(COMBINED, traffic_range=False, split_packs=True),
    "negotiated": replace(COMBINED, split_packs=True),
    "calm": replace(COMBINED, trends=False),
    "flexible": replace(COMBINED, flexible=True),
    "both": replace(COMBINED, split_packs=True, flexible=True),
}


@dataclass(frozen=True)
class Case:
    mode: str
    seed: int
    index: int
    days: int


def simulate(case: Case) -> "RunResult":
    from jambo_ml.simulate import assembly, assembly_back_office

    # isort: split
    # Keep imports of the optional core separate in a world-only checkout.
    from jambo_ml.simulate.core.run import run_batch
    from jambo_ml.simulate.reconcile import reconcile

    settings = MODES[case.mode]
    seed, index = case.seed, case.index
    store = business(seed, index)
    styles = None if settings.traffic_range else 24
    profile = product_rules(seed, store.store_id) if settings.product_rules else None

    # Accept the runtime defaults, but the experiment owns all four controls.
    # partial() would let the runtime silently override our trial.
    def draw(
        seed: int,
        store: Store,
        start: date,
        styles: int | None,
        *,
        informed_opening: bool | None = None,
    ) -> tuple[Variant, ...]:
        return catalog(seed, store, start, styles, informed_opening=settings.informed)

    rows = draw(seed, store, FIRST, styles)
    limit = None
    if settings.split_packs:
        cash = opening_cash_cents(rows)
        limit = opening_pack_limit(rows, FIRST, cash_cents=cash)

    def terms(
        seed: int,
        supplier_id: str,
        *,
        pack_limit: int | None = None,
        habits: SupplierHabits | None = None,
    ) -> SupplierTerms:
        return supplier_terms(seed, supplier_id, pack_limit=limit, habits=habits)

    def owner(
        seed: int,
        store_id: str,
        *,
        allowance_floor: bool = False,
        own_habits: bool = False,
        owner: OwnerType | None = None,
    ) -> Buyer:
        return replace(
            buyer(seed, store_id, own_habits=own_habits, owner=owner),
            allowance_floor=settings.floor,
            flexible_launch=settings.flexible,
        )

    def offers(
        seed: int,
        store: Store,
        day: date,
        rows: Sequence[Variant],
        policy: Preferences,
        *,
        trends: bool | None = None,
        price_replay: bool = False,
        products: ProductRules | None = None,
        discounts: Mapping[str, int] | None = None,
        habits: DemandHabits = USUAL,
        drawn_spells: bool = False,
        opening: tuple[float, ...] | None = None,
        minds: float = 0.0,
    ) -> Offers:
        if drawn_spells:
            raise ValueError("this experiment sets the market itself, on the fixed grid")
        state = market(
            seed, store.timezone, day, trends=settings.trends, legacy_spikes=settings.legacy_spikes
        )
        return prepare(
            seed,
            store,
            day,
            rows,
            policy,
            discounts=discounts,
            state=state,
            price_replay=settings.replay,
            products=profile,
            habits=habits,
            opening=opening,
            minds=minds,
        )

    # Keep the same settings when the runtime makes a fresh office for replay.
    with (
        patch.object(assembly, "catalog", draw),
        patch.object(assembly_back_office, "buyer", owner),
        patch.object(assembly_back_office, "supplier_terms", terms),
        patch.object(assembly, "prepare", offers),
    ):
        options = assembly.WorldOptions(styles=styles)
        if settings.traffic_rules:
            options = replace(options, store_traffic_rules=True)
        if settings.operation_rules:
            options = replace(options, **asdict(operation_rules(seed, store.store_id)))
        scene = assembly.world_store(seed, index, FIRST, case.days, options)
        result = run_batch(
            run_id="comparison", seed=seed, scenarios=[scene], code_revision=case.mode
        )
    errors = reconcile(result.observed, result.hidden)
    if errors:
        raise ValueError(f"{case}: {errors[:2]}")
    return result


def measure(case: Case) -> list[dict[str, object]]:
    from jambo_ml.simulate.core.clock import local_day

    result = simulate(case)
    observed, hidden = result.observed, result.hidden
    costs = {v.variant_id: v.cost_cents for v in observed.catalog}
    store = business(case.seed, case.index)
    rows = []
    window = case.days if case.days <= 365 else 364
    for offset in range(0, case.days, window):
        start = FIRST + timedelta(days=offset)
        stop = min(start + timedelta(days=window), FIRST + timedelta(days=case.days))
        demand = [o for o in hidden.outcomes if start <= local_day(o.at, store.timezone) < stop]
        opening = [o for o in demand if local_day(o.at, store.timezone) < date(2026, 3, 1)]
        deferred = {o.day for o in hidden.deferred_orders if start <= o.day < stop}
        cash = [c for c in observed.cash if start <= c.day < stop]
        if len(cash) != (stop - start).days:
            raise ValueError(f"missing daily cash for {case}")
        rows.append(
            {
                **asdict(case),
                "currency": store.currency,
                "start": start.isoformat(),
                "window_days": (stop - start).days,
                "variants": len(costs),
                "visits": sum(r.visits for r in hidden.traffic if start <= r.day < stop),
                "requests": len(demand),
                "misses": sum(o.first_choice != o.fulfilled_variant for o in demand),
                "walks": sum(o.walked_away for o in demand),
                "opening_requests": len(opening),
                "opening_misses": sum(o.first_choice != o.fulfilled_variant for o in opening),
                "deferral_days": len(deferred),
                "inventory_cent_days": sum(
                    costs[b.variant_id] * b.physical_units
                    for b in hidden.balances
                    if start <= b.day < stop
                ),
                "min_cash_cents": min(c.cash_cents for c in cash),
                "closing_cash_cents": cash[-1].cash_cents,
                "payable_cents": cash[-1].payable_cents,
            }
        )
    return rows


def positive(value: str) -> int:
    number = int(value)
    if number < 1:
        raise argparse.ArgumentTypeError("must be positive")
    return number


def cases(args: argparse.Namespace) -> Iterator[Case]:
    for index in range(args.stores):
        for seed in dict.fromkeys(args.seeds):
            for mode in dict.fromkeys(args.modes):
                yield Case(mode, seed, index, args.days)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--modes", nargs="+", choices=MODES, default=["original", "combined"])
    parser.add_argument("--seeds", nargs="+", type=int, choices=SEEDS, default=[42])
    parser.add_argument("--stores", type=positive, default=2)
    parser.add_argument("--days", type=positive, default=90)
    parser.add_argument("--workers", type=positive, default=1)
    args = parser.parse_args()

    if find_spec("jambo_ml.simulate.assembly") is None:
        parser.error("run this comparison in a checkout with the shared simulator")
    writer = None
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        for rows in pool.map(measure, cases(args)):
            if writer is None:
                writer = csv.DictWriter(sys.stdout, fieldnames=list(rows[0]))
                writer.writeheader()
            writer.writerows(rows)
            sys.stdout.flush()


if __name__ == "__main__":
    main()
