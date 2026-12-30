"""Synthetic supplier contracts. Choose once, before running checkout or ordering."""

from collections.abc import Sequence
from dataclasses import dataclass
from datetime import date
from random import Random

from .catalog import Variant
from .merchant import Terms
from .supplier_habits import SupplierHabits


@dataclass(frozen=True, slots=True)
class SupplierTerms:
    """Per-size order quantities. A split pack is agreed before the first order."""

    lead_days: int
    pack: int
    minimum: int

    def __post_init__(self) -> None:
        if any(type(x) is not int or x < 1 for x in (self.lead_days, self.pack, self.minimum)):
            raise ValueError("positive whole days, pack and minimum required")

    def at_cost(self, unit_cents: int) -> Terms:
        return Terms(unit_cents, self.pack, self.minimum, self.lead_days)


def opening_cash_cents(rows: Sequence[Variant]) -> int:
    """Preserve the reference runtime's opening cash for a single store."""
    cost = retail = 0
    for row in rows:
        if (
            row.store_id != rows[0].store_id
            or any(
                type(value) is not int or value <= 0 for value in (row.cost_cents, row.price_cents)
            )
            or type(row.opening_units) is not int
            or row.opening_units < 0
        ):
            raise ValueError("invalid opening catalog")
        cost += row.opening_units * row.cost_cents
        retail += row.opening_units * row.price_cents
    return cost // 2 + 4 * retail // 13


def opening_pack_limit(rows: Sequence[Variant], first_day: date, *, cash_cents: int) -> int:
    """Cap a single-size pack by opening depth and cash across currently offered sizes."""
    if type(cash_cents) is not int or cash_cents < 0:
        raise ValueError("opening cash must be nonnegative integer cents")
    units = cost = count = 0
    seen: set[str] = set()
    store_id = None
    for row in rows:
        if row.launch > first_day:
            continue
        if store_id is None:
            store_id = row.store_id
        if row.store_id != store_id or row.variant_id in seen:
            raise ValueError("expected distinct variants of one store")
        if (
            type(row.opening_units) is not int
            or row.opening_units < 0
            or type(row.cost_cents) is not int
            or row.cost_cents < 1
        ):
            raise ValueError("invalid opening units or cost")
        seen.add(row.variant_id)
        units += row.opening_units
        cost += row.cost_cents
        count += 1
    # A supplier cannot ship a fraction of one unit. The buyer still checks affordability.
    return max(1, min(units // count, cash_cents // cost)) if count else 1


def supplier_terms(
    seed: int,
    supplier_id: str,
    *,
    pack_limit: int | None = None,
    habits: SupplierHabits | None = None,
) -> SupplierTerms:
    """Reproduce the runtime draws, optionally negotiating a divisor of the original pack.

    With habits, the lead time and the usual pack are the supplier's own.
    """
    if not isinstance(supplier_id, str) or not supplier_id.strip():
        raise ValueError("supplier identity required")
    if pack_limit is not None and (type(pack_limit) is not int or pack_limit < 1):
        raise ValueError("pack_limit must be a positive integer")
    # Match the two draws in assembly_back_office without importing the runtime.
    rng = Random(f"runtime-v1/{seed}/interim-supplier-terms/{supplier_id}")
    lead = rng.choice((7, 14, 28))
    pack = rng.choice((1, 6, 12))
    if habits is not None:
        lead, pack = habits.lead_days, habits.pack
    if pack_limit is not None:
        pack = max(n for n in range(1, min(pack, pack_limit) + 1) if pack % n == 0)
    return SupplierTerms(lead, pack, pack)
