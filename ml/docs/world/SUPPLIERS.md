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

## Optional mixed-size orders

This experiment replaces single-size ordering for a selected style and
colour. Leave it out of reference runs. Each quote covers one style,
colour, supplier and store in that store's currency. There is no pooling
across styles. Supply the entire run including sizes with zero stock.

1. Call `carton_offer(seed, rows)` from `world.cartons` before ordering.
   The same supplier within the store has one minimum of 1, 2 or 3 cartons,
   net terms of 0, 15, 30 or 60 days and one discount schedule. Draw those
   independently with equal probabilities. The schedules are no breaks,
   5% from four and 10% from eight, or 10% from six and 15% from twelve.
   Each size contributes 1, 2 or 3 units with probabilities 50%, 25%, 25%.
   All assumptions are synthetic. The existing lead time still applies.
2. Call `compare_tiers(offer, needs, free_cents=remaining)` with visible
   required units per variant and the remaining buying budget. Zero needs
   give no recommendations. The first quote is the smallest legal count
   covering the needs. Later quotes show the next breaks, their full cost,
   additional cash versus the first quote, affordability and excess by size.
   Excess is valued at discounted cost. It may sell later. A lower unit price
   alone is insufficient to recommend the larger order.
3. Approve one quote explicitly. Call
   `book.accept_cartons(quote, day, free_cents=remaining)` **once**.
   This checks the whole order before accepting the lines. Deduct the quote
   from the remaining buying budget once. Cash moves on payment. Do not
   call accept again for the returned lines. The existing order IDs permit
   only one order per variant on a local day.
4. Schedule `carton_deliveries(seed, quote, day)` once. It draws delays,
   splits and cancellations in whole cartons. Supplier disruptions from
   network.deliveries apply once to the shipment before splitting by size. Each event expands into
   (order ID, fulfillment) pairs for the existing per-size stock and
   invoice paths. Apply each through settle on its due day. Keep future
   events hidden. The agreed tier survives shortages. Round discounted
   cost once per unit, half up, minimum one cent.

### Worked example

A 1–2–1 pack costs 1,005 cents per unit. The owner needs five middle sizes.
Three cartons cost 12,060 cents and include seven excess units. A 5%
discount at four cartons reduces unit cost to 955 cents but raises the
bill to 15,280 cents. The extra 3,220 cents buys four more units and
takes the surplus to eleven. With 12,060 cents free the first order fits.

### Development trial

Seed 42, stores 0–999, automatic range starting 2026-01-05. Use each
catalog's first style and colour. Set needs to exactly three cartons.
For every quoted quantity use a fresh book with the quote funded and
settle every event. All 2,346 quotes ended with zero reservations and
zero units on order. Invoices plus cancelled units at the quoted price
equalled the reserved amount each time. All 673 offers with breaks
needed more cash for the next tier. Median extra cash was 80.0% and
median extra quantity was 14 units. Those numbers follow from the
chosen sizes and breaks. They are not estimates from stores.
