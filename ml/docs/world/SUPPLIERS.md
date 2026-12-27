# Single-size supplier packs

The optional split-pack scenario represents a smaller retailer negotiating
smaller lots of one size before placing orders. It changes the line minimum
and the pack together. It does not model an assorted carton, a supplier-wide
minimum, or an increase in unit price for breaking a carton.

## Runtime handoff

Use the original catalog before stock_multiplier and the corresponding
opening cash, once per store. Keep both stable when replaying the same
contract under different opening stock shocks.

```python
from jambo_ml.simulate.world.suppliers import (
    opening_cash_cents,
    opening_pack_limit,
    supplier_terms,
)

opening_cash = opening_cash_cents(rows)

limit = opening_pack_limit(rows, first_day, cash_cents=opening_cash)
contracts = {
    key: supplier_terms(seed, key, pack_limit=limit)
    for key in sorted({row.supplier_id for row in rows})
}
terms = {row.variant_id: contracts[row.supplier_id].at_cost(row.cost_cents) for row in rows}
```

Use `pack_limit=None` for the original contract. It reproduces the same
lead times and packs as assembly_back_office.supplier_terms at de6379a.
Pass the same contracts to the run manifest and the owner, including the
fresh office used on replay. Record the pack mode and limit. Supplier IDs
stay shared across stores for network disruptions. Split permissions can
differ across stores. Neither payment days nor the opening cash formula
changes.

The opening cash calculation is unchanged. Take half the catalog cost,
rounded down, plus four thirteenths of list value, also rounded down.
Both are in cents. Use the same catalog before any stock multiplier for
both the limit and this calculation.

## Assumptions

Include only variants offered by the first morning, even those with zero
stock. Divide opening units by active variants and opening cash by the sum
of one unit cost per active variant. Take the smaller whole number with a
floor of one, including an empty assortment. A store with 40 units over
10 active variants and cash for three complete sets has a limit of three.
It gets a 12-pack as lots of three. A limit of five gives lots of four,
the largest divisor no greater than five. A supplier offering single units
continues to do so.

The limit is an onboarding heuristic. It cannot guarantee affordability
of even a single unit. The buyer still checks per-line and store budgets,
reservations, bills and cash buffers. The resulting terms can affect both
the first buy and refills. In particular a policy ordering two launch
packs now buys fewer units. Recheck availability and stock cost together.
No demand, visits, realized receipts, private appeal or future sales enter
the limit.
