# What is ordered on one evening comes in one box

Without this each size on an order has a delay of its own. A shop that orders ten sizes from a brand on one evening gets them on three or four days, a week and a half apart, and as often on a Sunday as on a Tuesday.

**In life they come in one box, or in two.** It matters for whoever learns from the tables. Ten late sizes look like ten things learned about a supplier, and in truth it is one late box. And when a box is late in life, all the sizes in it are missing at once.

**The setting is `one_shipment`, off by default and not wired yet.** The code is `world/shipments.py`, and `deliveries` in `world/network.py` takes it as an argument.

## How it works

- **The day is drawn once** for a store, a supplier and an evening. All sizes ordered then have it.
- **What was missing in the first box comes in one later box.** Which sizes are missing, and how many units of them, is drawn for each size, as before.
- **A bad fortnight holds up the whole box** for one number of days. Whether it costs a size altogether is still drawn for each size.
- **All odds come from the supplier's own habits, as before.** Nothing in `supplier_habits.py` changes.

Every number is our assumption.

| What | Range | Why this range |
| --- | --- | --- |
| Suppliers that send all in one box (`ALL_IN_ONE`) | 40 of 100 | One warehouse |
| Sizes that the others send apart (`APART`) | 2 to 40 of 100 | A second warehouse, or a size that is still on its way to them |
| Suppliers without a box on a weekend, on a Sunday, and on no day at all (`NO_BOX_ON`) | 60, 30 and 10 of 100 | Most carriers bring business parcels on working days |

A box that would come on such a day comes on the nearest one that is allowed, and never on the evening of the order.

## What it does

32 stores (seeds 42, 7, 11 and 23, 480 days), with all that was wired in `49f309a` and `order_days` on, computed once. The orders counted in the first three rows have four sizes or more that came.

| | Without | With |
| --- | ---: | ---: |
| Different days on which one evening's order comes, average store | 4.4 | **1.8** |
| Orders that come on one day, average store | 10% | **59%** |
| Days between the first and the last size, middle store | 9.5 | **0** |
| Days in a year with a box, middle store | 252 | **187** |
| Sizes that come after the promised day, average store | 30% | **38%** |
| First choices missed, average store | 38.6% | 38.6% |
| Shoes on sale without a single size left, average store and day | 15.2% | 15.7% |
| Units sold in all stores | 421,513 | 418,644 |
| Stores that close | 7 | 7 |

- **More sizes are late, and it is the weekend.** With boxes on every day the odds of one size are the same as before. I checked that on 40,000 made-up orders of 400 suppliers: 34 of 100 more than two days late, with and without. What is new are boxes a day or two late, because the promised day was a weekend.
- **It moves single stores a lot, both ways:** in 12 of 32 stores more is missed, by up to 7 points, and in the others less or as much, by up to 4. One store closes that did not, and one stays open that closed.

## What the runtime has to change to switch it on

`trial/one-shipment-runtime.diff` is the copy that I ran.

1. **`WorldOptions.one_shipment`,** off by default. It needs `supplier_habits`, and without them `deliveries` refuses it.
2. **`_place`:** `deliveries(..., habits=..., one_shipment=...)`. Nothing else.
3. **`resolved["one_shipment"]`** for each supplier: `ships(seed, supplier_id)`. It is hidden.
4. **Dice:** `ships-v1/`, `shipment-v1/`, `shipment-line-v1/`. The bad fortnights keep theirs.

## What it does not do

- **Boxes with `cartons` are as they were:** `carton_habits.py` already sends a whole order together, and it can come on a Sunday.
- **The promise knows no weekends.** A supplier that brings nothing on a Sunday can still promise one.
- **The answer that there is none left** (`supplier_stock`) comes for each size, as before.
- **Freight is not billed by the box.**
- **An owner who watches a supplier still counts sizes, not boxes.**
