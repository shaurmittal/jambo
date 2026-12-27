"""Repeat the price counterfactual in PRICE.md. No runtime or external data needed."""

import argparse
import csv
import sys
from collections.abc import Iterable
from dataclasses import asdict, dataclass
from datetime import date, timedelta
from random import Random

from jambo_ml.simulate.world.business import business
from jambo_ml.simulate.world.catalog import catalog
from jambo_ml.simulate.world.choice import prepare
from jambo_ml.simulate.world.shopper import Intent, preferences


@dataclass
class Counts:
    visits: int = 0
    both: int = 0
    gained: int = 0
    lost: int = 0
    changed: int = 0
    to_full_price: int = 0
    changed_return: int = 0

    def compare(self, before: Intent | None, after: Intent | None, sale: dict[str, int]) -> None:
        self.visits += 1
        if before is None:
            self.gained += after is not None
        elif after is None:
            self.lost += 1
        else:
            self.both += 1
            self.changed_return += before.return_after_days != after.return_after_days
            if before.first != after.first:
                self.changed += 1
                self.to_full_price += after.first not in sale


def audit(
    seeds: Iterable[int], stores: int, days: int, visits: int
) -> dict[tuple[bool, str], Counts]:
    start = date(2026, 1, 5)
    scenarios = ("one_40", "third_25")
    results = {(enabled, name): Counts() for enabled in (False, True) for name in scenarios}
    for seed in seeds:
        for index in range(stores):
            store = business(seed, index)
            policy = preferences(seed, store)
            rows = catalog(seed, store, start, None)
            for offset in range(days):
                day = start + timedelta(days=offset)
                draw = Random(f"trial/{seed}/{index}/{day}")
                ids = [v.variant_id for v in rows if v.launch <= day]
                deals = (
                    {draw.choice(ids): 4000},
                    dict.fromkeys(draw.sample(ids, len(ids) // 3), 2500),
                )
                for replay in (False, True):
                    base = prepare(seed, store, day, rows, policy, trends=True, price_replay=replay)
                    offers = [
                        prepare(
                            seed,
                            store,
                            day,
                            rows,
                            policy,
                            discounts=d,
                            trends=True,
                            price_replay=replay,
                        )
                        for d in deals
                    ]
                    for i in range(1, visits + 1):
                        key = f"{day}/visit-{i:05d}"
                        before = base.choose(key)
                        for name, sale, menu in zip(scenarios, deals, offers, strict=True):
                            results[replay, name].compare(before, menu.choose(key), sale)
    return results


def positive(value: str) -> int:
    n = int(value)
    if n < 1:
        raise argparse.ArgumentTypeError("expected a positive count")
    return n


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--stores", type=positive, default=8)
    parser.add_argument("--days", type=positive, default=30)
    parser.add_argument("--visits", type=positive, default=100)
    args = parser.parse_args()
    results = audit((42, 7), args.stores, args.days, args.visits)
    writer = csv.DictWriter(sys.stdout, fieldnames=["method", "sale", *asdict(Counts())])
    writer.writeheader()
    for (replay, name), row in results.items():
        writer.writerow(
            {"method": "fixed" if replay else "cumulative", "sale": name, **asdict(row)}
        )
        if row.lost or row.changed_return or (replay and row.to_full_price):
            raise SystemExit(f"counterfactual failed for {name}, replay={replay}")
        if replay:
            old = results[False, name]
            if (old.both, old.gained) != (row.both, row.gained):
                raise SystemExit(f"conversion changed for {name}")


if __name__ == "__main__":
    main()
