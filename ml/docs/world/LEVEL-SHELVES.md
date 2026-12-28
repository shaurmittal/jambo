# Keep the stock about level over a year

Our stores ended a year with more on the shelf than they began with, and four stores of the checks lane broke. This
paper says why, and what the setting `level_shelves` changes. The code is `world/level_shelves.py`, with one new
argument of `Buyer` in `world/buying.py`.

**It is off by default.** Every number that an owner draws is our assumption. None was measured in a store.

## Why the shelves filled up

Over a year 16 wide stores bought about as many units to refill as they sold. **The growth was as large as the first
buys of new styles** (24,178 units bought, stock up by 22,800, in the 12 stores that could be split). New styles came in,
and nothing left. The wiring lane found the same from the orders, and that the depth of a size plays a small part.

- **Judge it from day 60 or 85 and not from the first day.** A third of the opening range arrives in the first 60 days.
- **Dropping a style does not clear it.** `range_drops` stops the refills. What is left hardly sells, because it is what
  nobody asks for. Cutting its price to half from that day changed next to nothing in 16 stores.
- **A limit on the money in stock is the wrong fix.** It kept the stock level and a third of all shoppers went without.

## Why four stores broke

| Store | Missed | Cause |
| --- | ---: | --- |
| Seed 107 store 2, seed 106 store 64 (very quiet) | 38% and 35% | Before they knew what sells, they bought 5 or 6 of every size of the styles that launch first, for $40,000 and $60,000. That was nearly all they had, for sizes that sell about once a year |
| Seed 113 store 24, seed 106 store 48 (busy) | 72% and 55% | Little on the shelf on the first day, and so little money too, because the money followed the shelf. Suppliers who take up to six weeks, and up to four times the demand at Christmas |

## What changes

| What | Without | With | Drawn |
| --- | --- | --- | --- |
| **First buy of a style, while nothing tells what sells** | The owner's usual number of packs, whatever the store sells | As many of a size as the store opened with | Not drawn. It follows from the store |
| Items dropped for each that arrives | 0, a half or 1, each in a third of stores | None in 10% of stores, a half in 30%, one in 60% | A stream of its own |
| **Leftovers of a dropped item** | Stay until they are sold | **Leave the store** 28 to 182 days after the drop. In 10% of stores they stay | Half as long is as likely as twice as long |
| What the store gets for them | | 5 to 50% of what they cost, from somebody who buys in bulk | Evenly |
| **Money on the first day** | Follows the opening stock | Stock and money together last 20 to 45 weeks of the sales the owner expects, or what it was, if that is more | Half as many is as likely as twice as many |

An owner who expects too little (`traffic_guess`) also puts too little money in.

## One trial

32 stores of each of the seeds 42, 7, 11 and 23 for a year from 5 January 2026, with every setting that is wired but
`fixed_costs`, `lost_shoppers` and `pays_by_record`. A changed copy of the runtime did what the last section asks for.
Computed once, by the session that built this.

| 128 stores | Without | With |
| --- | ---: | ---: |
| **Units on the shelf, day 60 and last day** | **751,000 and 885,000 (+18%)** | **781,000 and 785,000 (+1%)** |
| The same, middle store | 1.36 times | 1.25 times |
| Stores that end over 1.2 times | 83 | 67 |
| Stores that end under 0.8 times | 6 | 15 |
| First choices missed, average store | 15.0% | 15.8% |
| Stores that miss over 30% | 3 | 4 |
| The worst store | 35.3% | 34.2% |
| Units sold | 1,699,000 | 1,688,000 |
| Units cleared out | 0 | 127,000 |
| Money on the first day, all stores | $27.0M | $34.5M |
| Money on the last day, all stores | $84.2M | $91.3M |

| The four broken stores | Missed without | Missed with |
| --- | ---: | ---: |
| Seed 113 store 24 | 72% | **43%** |
| Seed 106 store 48 | 55% | **36%** |
| Seed 107 store 2 | 38% | **17%** |
| Seed 106 store 64 | 31% (35% before the new draw of quiet stores) | **16%** |

**With `fixed_costs` and `lost_shoppers` on as well,** which make stores weaker. Shoppers who stayed at home count as
missed. The first column gives the checks lane's own numbers again, apart from store 64, whose styles are drawn anew.

| Store | Missed without | Missed with | Closed for good |
| --- | ---: | ---: | --- |
| Seed 113 store 24 | 74.8% | **47.3%** | No |
| Seed 106 store 48 | 63.3% | **43.9%** | No |
| Seed 110 store 79 | 75.7% | **25.4%** | It did without, and does not with |
| Seed 107 store 2 | 54.6% | **21.4%** | No |
| Seed 106 store 64 | 39.0% | **15.9%** | No |

- **The total is level. The middle store still grows by a quarter.** Large stores shrink a little and small ones grow.
  In a small store one sale is taken for a pace. See `one_back` below.
- **It costs 0.8 points more missed first choices** in the average store.
- **Two busy stores still miss over 40% with every setting on,** and a store that draws nearer to 20 weeks could still
  break. They are short of money while their demand grows. We leave that: some real
  stores are, and stores that do badly are data too.

## One back after a single sale (`one_back`)

**A setting of its own, off by default.** Shaurya decided on 28 December that it is built. In a small store one sale is
taken for a pace, and the owner buys two or three back. **With this setting half of the owners buy one back and no more.**
Each store has a draw of its own. For a size that sold twice or more, and for one that did not sell, nothing changes.

128 stores (32 of each of the seeds 42, 7, 11 and 23) for 365 days, in the wired runtime with every setting on but
`pays_by_record`, `late_patience` and `shopper_types`. Those who stayed at home count as missed. Computed once.

| | All 128, without | All 128, with | The 66 whose owner does it, without | The same 66, with |
| --- | ---: | ---: | ---: | ---: |
| Units on the shelf, day 85 to day 365, middle store | 1.12 times | 1.09 times | 1.09 times | 1.04 times |
| The same from day 60 | 1.22 times | 1.17 times | 1.26 times | 1.08 times |
| Stores that end over 1.2 times day 85 | 58 | 52 | 29 | 23 |
| First choices missed, average store | 18.8% | 20.6% | 18.3% | 22.0% |
| **Stores that miss over 30%** | **11** | **18** | 7 | 14 |
| **Stores that miss over 50%, which the gate calls broken** | **0** | **1** | 0 | 1 |
| Stores that close | 2 | 2 | 1 | 1 |
| Units sold | 1,613,000 | 1,600,000 | 738,000 | 725,000 |

- **It levels the small stores and it costs more than we first thought.** With fewer settings on, 9 stores missed over
  30% where 4 did. With all of them on, 18 do where 11 did, and one store breaks: seed 42 store 13, at 52%.
- **Of the weak stores three do it:** 113/24 goes from 47.0% to 49.7%, 106/48 from 42.4% to 41.2%, and 107/2 from 26.1%
  to 29.4%.
- **The total was level before it** (0.96 times from day 85) and falls a little further with it (0.94).

## What it does not do

- **Clearing happens in one evening,** with the count and the shelf both at zero after it.
- **Shoppers go on asking** for a cleared item, as for any that is dropped, and count as missed.
- **No owner learns** to buy less after a clearance.
- **Money put in on the first day is not a loan.** `fixed_costs` draws other money on top.

## What the runtime has to change to switch it on

**`level_shelves` is wired** on `shaurya/wire-level-shelves`. **For `one_back`:** a setting in `WorldOptions`, off by
default, and `replace(policy, one_back=puts_one_back(seed, store_id))`. It works alone, and is meant to go with
`level_shelves`. Write the answer into the manifest. Its dice are `level-shelves-v1/.../one-back`. The steps for
`level_shelves` were:

1. **A setting `level_shelves`** in `WorldOptions`, off by default. It needs `range_drops` and `catalog_habits`. The
   rule is `rule = level_shelves(seed, store_id)`.
2. **The buyer.** `replace(policy, first_units=usual_depth(opening, first_day))`, with the catalog of the first day
   and before collections are added.
3. **The drop rule.** Where the store has one, `replace(drop_rule, per_arrival=rule.per_arrival)`.
4. **Clearing, in the evening after the decisions.** For every item that was dropped and is on sale, if
   `is_cleared(rule, dropped_day, today)`: take what is on the shelf out of the stock, set the record to 0, and post
   `clearing_cents(rule, cost, units)` as money that came in. What comes back later (a return, a late box) leaves on
   the next evening. **It is no sale:** it needs a kind of its own in the stock movements and in the books, or every
   forecast learns from it.
   The owner sees it in the observed tables.
5. **The money on the first day.** `max(opening_cash_cents(rows), start_cents(rule, opening, first_day, expected))`, where
   `expected` is the store's weekly requests times `CatalogHabits.traffic_guess`.
6. **Checks.** The stock of an item now also ends by clearing, so the sum of stock movements needs that term.
7. **Papers.** The data card, `fixed_costs` (it reads the opening money), and the list of dice in
   `simulate/audit/dice.py`: `level-shelves-v1/`.
