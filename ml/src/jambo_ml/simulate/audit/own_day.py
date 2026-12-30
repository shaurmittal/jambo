"""How often may a late order come on the day its neighbours came, and nothing leak?

    uv run python -m jambo_ml.simulate.audit.own_day --run <a run's name or folder> [more runs]

The check of a supplier's bad fortnight (attacks.py) sets a guess by the neighbours against the
lateness that is commonest among all suppliers. But a supplier in mild trouble is one to five days
late with everything, and then a guess by the neighbours is often right by itself. A buyer knows
that too. So this lets every box of the same supplier and fortnight draw a day of its own again,
many times, and counts how often the same guess is right.

The orders of one store, supplier and promised day may lie in one carton and come together, so
they draw one day together. It decides nothing: the check and its margin stay as they are.
"""

import argparse
import sys
from collections.abc import Sequence
from dataclasses import dataclass
from datetime import timedelta
from pathlib import Path
from random import Random
from tempfile import TemporaryDirectory
from typing import Final

import polars as pl

from jambo_ml.simulate.audit.attacks import marked_late_orders
from jambo_ml.simulate.audit.tables import Export, Truth
from jambo_ml.simulate.export import export_run
from jambo_ml.simulate.storage.parquet import read_manifest
from jambo_ml.simulate.world.network import deliveries
from jambo_ml.simulate.world.supplier_habits import supplier_habits
from jambo_ml.simulate.world.supplier_kinds import supplier_kind
from jambo_ml.simulate.world.supply import Order, Terms

DRAWS: Final = 400
BOX: Final = ("store_id", "supplier_id", "promised_day")


@dataclass(frozen=True)
class OwnDay:
    """The guess by the neighbours, and what it reaches when every box draws its own day."""

    orders: int
    right: int
    by_chance: tuple[int, ...]  # how many were right in each draw, smallest first

    def __str__(self) -> str:
        low, high = (self.by_chance[int(len(self.by_chance) * at)] for at in (0.025, 0.975))
        as_many = sum(right >= self.right for right in self.by_chance) / len(self.by_chance)
        return (
            f"{self.right} of {self.orders} right. With a day of its own for every box "
            f"{sum(self.by_chance) / len(self.by_chance):.1f} would be, and {low} to {high} in 95 "
            f"of 100 draws. As many or more in {as_many:.0%} of them"
        )


def own_day(
    marked: pl.DataFrame,
    seed: int,
    *,
    draws: int = DRAWS,
    one_shipment: bool = False,
    supplier_kinds: bool = False,
) -> OwnDay:
    """marked: marked_late_orders with each order's supplier_id. For runs with supplier_habits."""
    chance = [0] * draws
    for (_, supplier, promised), box in marked.group_by(*BOX, maintain_order=True):
        habits, short, days = supplier_habits(seed, supplier), None, []
        if supplier_kinds:
            kind = supplier_kind(seed, supplier, habits)
            habits, short = kind.habits, kind.short_boxes
        name = box["order_id"].min()
        for n in range(draws):
            # Another order, so another draw, in the same trouble. Its size does not matter here.
            terms = Terms(100, 1, 1, 14)
            # With one_shipment a box goes by the store that the size names, and the evening.
            size = f"own-day-{n}-{name.replace('/', '-')}/any"
            order = Order(f"own-day-{n}/{name}", size, promised - timedelta(days=14), 6, terms)
            came = [
                (box.due - promised).days
                for box in deliveries(
                    seed,
                    supplier,
                    order,
                    habits=habits,
                    one_shipment=one_shipment,
                    short_boxes=short,
                )
                if box.received
            ]
            # The guess is only made for what is not in by the promised day.
            if came and came[0] > 0:
                days.append(came[0])
        if not days:
            continue
        guesses = box["neighbours"].to_list()
        rng = Random(f"own-day/{seed}/{name}/{box['store_id'][0]}")
        for n in range(draws):
            chance[n] += guesses.count(rng.choice(days))
    right = int((marked["neighbours"] == marked["days"]).sum())
    return OwnDay(marked.height, right, tuple(sorted(chance)))


def of_run(run_dir: Path) -> OwnDay:
    source = read_manifest(run_dir)["scenario"]["stores"][0]["source"]
    if not source["options"].get("supplier_habits"):
        raise ValueError("This needs a run with supplier_habits")
    with TemporaryDirectory(prefix="own-day-") as folder:
        export = Export(export_run(run_dir, Path(folder) / "whole"))
        orders = export.table("purchase_orders").select("store_id", "order_id", "supplier_id")
        marked = marked_late_orders(export, Truth(run_dir)).join(
            orders, on=["store_id", "order_id"], maintain_order="left"
        )
    return own_day(
        marked,
        source["seed"],
        one_shipment=source["options"].get("one_shipment", False),
        supplier_kinds=source["options"].get("supplier_kinds", False),
    )


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Is a bad fortnight more than mild trouble?")
    parser.add_argument("--run", type=Path, nargs="+", required=True, help="folders of runs")
    for run in parser.parse_args(argv).run:
        print(f"{run.name}: {of_run(run)}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
