# Store generator integration

## 2 January, 23:00 IST • `opening_bills` is measured, and single pairs are a question for the founders

- [OPENING-BILLS.md](OPENING-BILLS.md): right as told, moves no closing. So do `late_again` and `near_enough`.
- [ONE-OF-EACH.md](ONE-OF-EACH.md): shops with one pair of every size. Nothing built. Waits for questions 49 and 50.
- The independent checker tests `buys_again` and what an owner takes home in the first weeks.

## 2 January, 21:20 IST • Four patches are ready, one trial runs

In `trial/`: `opening-bills`, `late-again`, `near-enough` (in this order, on each other) and `buys-again` (on its own). All off. `late_again` and `near_enough` are measured and cost next to nothing. `buys_again` is being tested by the independent checker. Running here: `opening_bills` on 30 towns. Found today: the fall without end comes from shops that let their range run down (`KEEPS-UP.md`), and small shops close far too often, which the Mac looks at.

## 2 January, 17:45 IST • Three options wait for their trials

`opening_bills`, `late_again` and `near_enough` are written and tested here. Nothing uses them yet. Their runtime is done and tested in a copy on `7e45c777`, and the diffs come into `trial/` with the results of the trials. `old_street` and `real_rent` are joined by the checks lane. Running: 60 older shops from 60 towns over four years (seeds 12001 to 12060), then the trials of the three.

## 2 January, 10:25 IST • `year_memory` waits for the checks lane

An owner also goes by what an all-year size sold in the year before the last weeks ([YEAR-MEMORY.md](YEAR-MEMORY.md)). It was asked for as `remembers_a_year`. The runtime is `trial/year-memory-runtime.diff`, which fits `gaps-prices` after this branch is merged. After two years the middle shop holds 6% less stock and sells the same.

## 2 January, 05:00 IST • `two_sellers` is joined

- **Some shoes can be had from a second seller too** ([TWO-SELLERS.md](TWO-SELLERS.md), patch `trial/two-sellers-runtime.diff`, cut from `5b084950`). It is 2.9 after Shaurya's answer. The third cloud Claude judged it, and the checks lane joined it on 2 January (`ac1f4361`, on in `REBUILT`).
- **Where the sales of the third half-year go:** [THE-THIRD-HALF-YEAR.md](THE-THIRD-HALF-YEAR.md). No rule changed.
- **Measured: no single rule makes the shops buy more than they sell** ([OVERBUYING.md](OVERBUYING.md)). It is several small ones. The smallest order had a fault, which is mended.
- **Paying the largest brand late costs nothing in this world** ([PAYING-LATE.md](PAYING-LATE.md)). A finding for 5.7, and no change.
- The three small rules below are connected and in `REBUILT`.

## 2 January, 01:55 IST • Three small rules wait for the checks lane

- **`writes_off`** ([BROKEN-PAIRS.md](BROKEN-PAIRS.md)): most shops take a part of their broken pairs off the record, with the reason. It brings an observed table, `write_offs`, that is in the export.
- **`bad_spells`** ([BAD-SPELLS.md](BAD-SPELLS.md)): a brand's trouble begins and ends on days of its own. Needs `supplier_habits`.
- **`keeps_up`** ([KEEPS-UP.md](KEEPS-UP.md)): a shop takes in about as much new as its range loses. Needs `collections`, `core_styles` and `carry_over`.

All off by default. The patch is `trial/three-rules-runtime.diff`, cut from `c8930fef`. If `four-rules-runtime.diff` of `cloud/three-small-rules` goes in first, take `trial/three-rules-on-four-rules-runtime.diff` instead. **This branch holds `c8930fef` from today.** `worn_range`, `counts_are_work` and `supplier_ends_it` below are joined there.

## 1 January, 23:12 IST • `worn_range` waits for the checks lane too

- **What:** an old shoe is less range and keeps nobody from asking for the new ones. It halves the slide of sales in year 2 (-17.7% becomes -8.4%, 33 shops that stay open). [WORN-RANGE.md](WORN-RANGE.md), patch `trial/worn-range-runtime.diff`, cut from `d0ce9c0`.
- **Waiting with it:** `counts_are_work` and `supplier_ends_it`, below.
- **Next:** the other half of the slide. The shops that never take in a new shoe are a part of it (question 39).

## 1 January, 20:09 IST • Shoes of next year no longer change what is wanted today

What shoppers find a usual price went by the middle markup of every style of the run, also those that arrive next year (`world/goods.py`, `usual_markup` and `prices_elsewhere`). So a short run was not the beginning of a longer one in `REBUILT`. Now it goes by the styles that are there on the first day. **Every shop with `tag_price` moves a little,** and the usual price by 0.3% or less. Both reference fingerprints hold.

## 1 January, 17:19 IST • `counts_are_work` and `supplier_ends_it` wait for the checks lane

- **Counts that take hours and can be wrong, and a weekly look at the best fifth** ([COUNTS-ARE-WORK.md](COUNTS-ARE-WORK.md), patch `trial/counts-are-work-runtime.diff`, cut from `d0ce9c0`). Off by default, needs `stock_counts` and `staff_roster`.
- **`pays_first` is connected** and in `REBUILT` ([PAYS-FIRST.md](PAYS-FIRST.md)).
- **`supplier_ends_it` is ready too,** a supplier who has waited for months ([ENDS-IT.md](ENDS-IT.md), patch `trial/ends-it-runtime.diff`, cut from `d0ce9c0`, and it brings a hidden table). Off by default. **It changes very little,** because the landlord closes such a shop first. We would leave it out of `REBUILT` until question 38 is answered.

## 1 January, 12:10 IST • Nothing waits to be connected

- **`price_elsewhere` is connected** in `ishnoor/realism-rebuild` `b4f6f64` and in `REBUILT` ([PRICE-ELSEWHERE.md](PRICE-ELSEWHERE.md)). So are the two mends of the first day below. The patches in `trial/` are kept as they were made and need not be applied again.
- **A finding, and no change:** why never marking down still wins ([WHY-MARKDOWNS-LOSE.md](WHY-MARKDOWNS-LOSE.md)). It waits for shop owners, question 37 in [NOTES-FOR-SHAURYA.md](NOTES-FOR-SHAURYA.md).
- **Open with the checks lane:** sold-out shoes count in the window of `sale_draws` (issue #1, 1 January, 08:27 and 11:11 IST).
- **Open for the founders:** questions 29, 31 to 37.

## 1 January, 00:43 IST • Two mends of the first day, to be connected

1. **A shop has saved for a large buy that is near** ([OWNER-PAY.md](OWNER-PAY.md), last section).
2. **A shop that opens today has nothing of last summer,** and still has the money ([NEW-OPENINGS.md](NEW-OPENINGS.md), last section).

One patch of `assembly.py` for both: [trial/opening-runtime.diff](trial/opening-runtime.diff). Without it nothing changes. No new setting.

**Not to be connected, only to be joined:** sales of the whole shop no longer begin on the same two dates everywhere ([PROMOTIONS.md](PROMOTIONS.md), last section), and tests for what the second audit could break in `adviser.py` and `reasoned_sales.py`.

## 31 December, evening IST • `size_runs`, `departments` and `climate`, to be wired

Branch `shaurya/world`. **From today this branch holds `ishnoor/realism-rebuild` and goes back there only, no longer into `shaurya/simulation`.** All off by default. Connected since, see the papers.

- **Sizes** ([SIZE-RUNS.md](SIZE-RUNS.md)): half sizes, wide fits, and runs for men, women and children. Tried on 32 stores: missed wishes stay the same, shoe shops have 13 of 100 more pairs left.
- **`goods.py` is changed:** shoppers knew the coming winter. Runs with `goods` on from before this carry the fault.
- **Departments, school and winters** ([DEPARTMENTS.md](DEPARTMENTS.md)): on top of `goods` and `place`, which have tests for the seasons and the weather now. Tried on 32 stores.

- **The trade's calendar** ([TRADES-CALENDAR.md](TRADES-CALENDAR.md)): with `goods` on, 40 of 100 seasonal items were wanted at the wrong time of the year. One part of the mend holds as soon as `goods` is on, the other needs a setting. Tried on 32 stores: the year has seasons now, missed wishes stay the same, two more shops close.

- **People get used to a sale** ([USED-TO-A-SALE.md](USED-TO-A-SALE.md)): it needs a memory in `WorldDemand`. The branch holds `shaurya/port-price-2` from this commit on. `c56d0ab` is the last one without it.

Each paper ends with what the runtime has to change.

## 30 December, 08:05 IST • Everything below down to `new_openings` is wired

Nothing of this lane waits for the runtime. In `shaurya/simulation` `518aa31` are `supplier_kinds`, `credit_line`, `steady_start`, `season_orders` (held to the smallest order too), `runs_small`, `price_rises`, `smallest_order`,
`wrong_boxes` and `new_openings`. The headings below say how they were when they were written.

- **`hits_again`** is of the wiring lane (`HITS-AGAIN.md`, branch `shaurya/hits-again`), read and tried here: 35.6 to 32.4 of 100 missed on 32 stores. It is in the round that runs.
- **`seasonal_sells_out`** is wired and stays off. It waits for a store owner's answer. Written down before: if a brand nearly always has a seasonal shoe that sells as planned, the rule should touch only shoes that are wanted far more than usual. If it is about 6 of 10 times, it stands.
- **Why wishes are still missed** is counted in [WHY-MISSED.md](WHY-MISSED.md), last table. The questions for the founders are in [NOTES-FOR-SHAURYA.md](NOTES-FOR-SHAURYA.md), up to 28.

## 30 December, 06:22 IST • `hits_again` and `seasonal_sells_out`, to be wired

Branch `shaurya/hits-again`, by the wiring lane for the world lane. Both off by default ([HITS-AGAIN.md](HITS-AGAIN.md)). `hits_again` needs `core_styles`: whether a seasonal hit is ordered again goes by how far it is ahead of its owner's plan. `seasonal_sells_out` needs `supplier_stock` too: in the season a brand often has only some sizes of a seasonal shoe left.

## 30 December, 04:52 IST • `supplier_kinds`, to be wired

Branch `shaurya/world`. Off by default, needs `supplier_habits` and `one_shipment` ([SUPPLIER-KINDS.md](SUPPLIER-KINDS.md)). Brands are established, small or badly run, and all causes of a late box together come to what a founder said. `deliveries` and `shipped` have one argument more, `short_boxes`.

## 30 December, 03:55 IST • `credit_line`, to be wired

Branch `shaurya/world`. Off by default, needs `owner_pay` ([CREDIT-LINE.md](CREDIT-LINE.md)). A card or a line that pays a bill which the bank does not cover, for one or two months, at 10 to 30% a year.

## 30 December, 02:10 IST • `steady_start`, to be wired

Branch `shaurya/world`. Off by default, needs `collections` ([STEADY-START.md](STEADY-START.md)). In a run every shop renewed a third of its range in the first 60 days, whatever its habits. With this only its own collections are new. `sales_of_a_week` in `supplier_credit.py` belongs to it: the credit of the first four weeks counts the days before the run by the owner's plan.

## 30 December, 01:21 IST • `season_orders`, to be wired

Branch `shaurya/world`. Off by default, needs `core_styles` ([SEASON-ORDERS.md](SEASON-ORDERS.md)). Orders for a season go out 4 to 8 months ahead, before the brand closes its book. It touches the owner's evening in several places, so it is more than one call.

## 30 December, 00:03 IST • `runs_small`, to be wired

Branch `shaurya/world`. Off by default ([RUNS-SMALL.md](RUNS-SMALL.md)). A quarter of the shoe styles run small or large, so they sell larger or smaller sizes than the others and come back more often. `WorldDemand._shoppers` and `WorldExchanges.asks_instead` each need one call.

## 29 December, 23:00 IST • `price_rises`, to be wired

Branch `shaurya/world`. Off by default ([PRICE-RISES.md](PRICE-RISES.md)). Brands send a new list once or twice a year, and some styles are 3 to 7% dearer on it, cost and tag together. The `catalog` table needs a day from which a price is good.

## 29 December, 20:25 IST • `smallest_order`, to be wired

Branch `shaurya/world`. Off by default ([SMALLEST-ORDER.md](SMALLEST-ORDER.md)). Most brands send nothing below a sum, and some want a number of pairs of a new style. Owners fill an order up with what sells, or wait. The middle order goes from 479 to 754 dollars, and the average store misses as much as before.

## 29 December, 19:38 IST • `wrong_boxes`, to be wired

Branch `shaurya/world`. Off by default ([WRONG-BOXES.md](WRONG-BOXES.md)). Pairs go back into the wrong box, and a shop that exists already begins with a till that is wrong. In shops that last counted everything about a year ago 56 of 100 records are wrong on the first day, and the founders said 35 to 65. `Inventory` has to learn that the record can start at another number than the shelf.

## 29 December, 19:00 IST • `new_openings`, and owners who stop their pay in a loss

Branch `shaurya/world`. Both are to be wired.

- **`new_openings`** ([NEW-OPENINGS.md](NEW-OPENINGS.md)), off by default: fewer people know a new shop, and its owner takes nothing for a while. Whoever has had a shop for years knows how many come. 3 of 8 new shops close, and 2 of 24 others.
- **`owner_pay`:** `takes_nothing(rule, days, left_cents)` says when an owner takes neither pay nor what is over, since the shop loses money ([OWNER-PAY.md](OWNER-PAY.md)). Until the runtime asks it nothing changes, but for one more field in the draw.

## 29 December, 18:17 IST • `costs_of_sales`: rent and staff to the founders' numbers

Branch `shaurya/world`. Off by default, to be wired. Rent and wages are now shares of what a shop sells ([COSTS-OF-SALES.md](COSTS-OF-SALES.md)). The middle existing shop pays 7 of 100 dollars for rent and not 24, and 20 for staff. 2 of 32 shops close and not 7, which may be too few. It also says which shops are new openings (`is_new_opening`). So far only their rent is another one.

## 29 December, 17:41 IST • `one_shipment`, to be wired

Branch `shaurya/world`. Off by default. What a store orders from a supplier on one evening now comes in one box, and one later box for what was missing ([SHIPMENTS.md](SHIPMENTS.md)). It is one argument of `deliveries`. 59 of 100 larger orders come on one day, and not 10. The odds of a single size are as before, but for boxes that would have come on a weekend.

## 29 December, 16:53 IST • `stock_counts` and `wrong_rings`, to be wired

Branch `shaurya/world`. Both are off by default.

- **`stock_counts`** ([STOCK-COUNTS.md](STOCK-COUNTS.md)): the whole shop is counted once a year or so, and a few odd sizes in between. Before, every quiet size was counted again and again, so the till was nearly always right. Now it is wrong on 3.7 of 100 days in the middle store, and not on 1.
- **`wrong_rings`** ([WRONG-RINGS.md](WRONG-RINGS.md)): now and then a pair is rung up as another size or colour of the same shoe.
- **`lower_rent`:** `asks_for_less` says when an owner asks, and a rent never becomes 0. The wiring lane has to use the first.
- **`owner_pay`:** an owner who takes money as it comes has none lying there for the shelves on the first day. The runtime needs nothing.

## 29 December, 15:39 IST • `order_days`, and money for the shelves stays in the shop

Branch `shaurya/world`. Off by default.

- **`order_days`** ([ORDER-DAYS.md](ORDER-DAYS.md)) is to be wired: most owners order everything from a brand on one evening. The middle shop now sends 272 orders a year and not 646, and the average store misses 37.1 and not 35.0%.
- **`owner_pay`:** `shelves_short_cents`, and `over_cents` takes `shelves_cents`. Left out, nothing changes, so the wired branch goes on working. [OWNER-PAY.md](OWNER-PAY.md) says what to pass.
- **Open, for the founders:** how high rents are, how often an owner orders, and whether a brand asks for a smallest order.

## 29 December, 14:17 IST • Shop limits, one box, a lower rent, and `owner_pay` once more

Branch `shaurya/world`. All of it is off by default. Each paper ends with its list for the runtime.

- **`smallest_shop` and `largest_shop`** ([SHOP-LIMITS.md](SHOP-LIMITS.md)) and **`nearest_box`** ([NEAREST-BOX.md](NEAREST-BOX.md)): decided by both founders. The audit lane wires them.
- **`owner_pay`** ([OWNER-PAY.md](OWNER-PAY.md)) is new from the ground up: a pay to live on that comes last, three kinds of owner, a realistic bank on the first day. The integrator wires it.
- **`lower_rent`** ([LOWER-RENT.md](LOWER-RENT.md)) is a part of `ask for time`. The wiring lane has it.
- **`rescues`** is wired. `cannot`, `acting_since` and the order of closing on purpose are new since then.
- **Open, for the founders:** with `owner_pay` 7 of 32 shops close within 16 months and 15 lose money. Nothing was tuned.

## 29 December, 12:35 IST • `owner_pay` and `rescues`, to be wired

Branch `shaurya/world`. Both are off by default, and nothing uses them yet. The lists for the runtime are at the end of [OWNER-PAY.md](OWNER-PAY.md) and [RESCUES.md](RESCUES.md).

- **`owner_pay`:** a monthly pay, and what is over goes home a few times a year. Without it shops have far too much money.
- **`rescues`:** four kinds of owner, by the bank balance and the books, with a short list of efforts each. Two of the efforts are in files of a helper of the integrator, `asks_for_time.py` and `wins_back.py`.
- **`baskets`:** the range for clothes is wider. **`operations`:** three shops in ten take nothing back with `exchanges`, and each run draws its share.
- **Open, for the founders:** `rescues` saves few shops, and `owner_pay` empties the bank of half of them. Nothing was tuned.

## 29 December, 10:55 IST • `fair_beliefs`, to be wired

Branch `shaurya/world`. An owner's belief in a new shoe was counted from the middle shoe and multiplied with the sales of the average one, so hits counted twice.
[FAIR-BELIEFS.md](FAIR-BELIEFS.md) has the mend, off by default, and the lines that the runtime needs. It is right and small: 6% fewer units are ordered for a season, and nothing else moves much.

## 29 December, 09:50 IST • `supplier_stock` mended: nobody says "never" of a shoe that is still made

Branch `shaurya/world`. It was found by the helper who wired it. A size was out, the shoe would stop before its next run, and the supplier said "never" at once. So the owner stopped
ordering all the other sizes weeks too early. Now the supplier names the next run, and says "never" from the day the shoe stops. One function changed, `none_left`, and the runtime needs nothing.

## 29 December, 09:20 IST • Half of a season's buy is left, and `exchanges` mended in its paper

Branch `shaurya/world`. No behaviour changed.

- **In the middle store 46% of what is bought for a season is left when it ends** (32 stores, computed once), while half of the sizes run out at some time. See [WHY-MISSED.md](WHY-MISSED.md).
- **The wired `exchanges` gives what my trial gives,** once my script lets these sales be keyed in late too. The table in [EXCHANGES.md](EXCHANGES.md) is corrected.
- **One store of the 32 made four tenths of the units and half of the gap** between what owners thought and what sold. It has a column of its own now. No fault was found.

## 29 December, 07:50 IST • Why shoppers do not get what they wanted

Branch `shaurya/world`. No code. A count on 48 stores with every wired setting on but `one_back`, in [WHY-MISSED.md](WHY-MISSED.md), computed once.

- **Three quarters of the misses are a shoe that is there with that one size gone.** A tenth are for a shoe that was dropped or whose season is over.
- **41% are a seasonal shoe that the owner buys once, and 41% a size that is on order.** Hardly any come from money or wrong records.

## 29 December, 07:10 IST • Shoppers who exchange a pair for another size

Branch `shaurya/world`. **`exchanges`**, off by default and used by nothing yet, in [EXCHANGES.md](EXCHANGES.md).

- **One return in five now ends in an ask for the size beside it,** and 87% of those get it (32 stores, computed once).
- **Fewer stores lose money with it, 11 and not 16,** because part of the returns are no longer a sale undone. That is a side effect to know about.
- **`on_the_wall` and `next_size` are wired** (`shaurya/wire-next-size-and-wall`, read by this lane). By what people *wanted* stores miss as much with them as without.
- **Open for the founders:** of 10 pairs that come back, how many are for the size? Does the till book an exchange as one thing or as two?

## 29 December, 06:45 IST • Suppliers who have none left

Branch `shaurya/world`. **`supplier_stock`**, off by default and used by nothing yet, in [SUPPLIER-STOCK.md](SUPPLIER-STOCK.md).

- **An order for a size that the supplier has none of is refused,** today and tomorrow, until there is more. Some shoes are stopped for good.
- **It makes stores miss more:** 29.7% of what people wanted and not 25.9% (32 stores with everything wired, computed once, 08:15). All of it is wishes for
  stopped shoes. A stopped shoe is wanted less and less, which was added after the first trial. It goes with `on_the_wall` only.
- **Open for the founders:** of 10 times that a shop orders a size again, how often does the supplier have none? Of 10 shoes, how many can still be ordered
  next year?

## 29 December, 06:10 IST • Owners who look at the books

Branch `shaurya/world`. **`cuts_hours`**, off by default and used by nothing yet, in [CUTS-HOURS.md](CUTS-HOURS.md). It needs `fixed_costs`.

- **After a loss most owners pay for fewer hours.** Opening times stay, so it is a cost and nothing else.
- **16 of 32 stores lose money without it and 13 with it. 3 close without it and 1 with it** (computed once, too few stores to settle it).
- **Only the founders switch it on:** it changes how many stores lose money.
- **Open for the founders:** when a shop loses money for some months, what does the owner do first?

## 29 December, 05:15 IST • The next size, and tags that went up and down

Branch `shaurya/world`. **`next_size`**, off by default and used by nothing yet, in [NEXT-SIZE.md](NEXT-SIZE.md), and a mend of `markdown_steps`.

- **1.7% of all sales are now of the size beside the one that somebody came for** (32 stores, computed once). First choices missed hardly move.
- **`markdown_steps`:** one refilled pair put a whole shoe back to the full price, 208 times a year in one small store. Now at least half of the
  sizes that are there have to come at once.
- **Open for the founders:** when a size is gone, how many people of 10 take the next size of the same shoe?

## 29 December, 04:20 IST • Shoppers who choose from what is there

Branch `shaurya/world`. One setting, **`on_the_wall`**, off by default and used by nothing yet, in [ON-THE-WALL.md](ON-THE-WALL.md), and
`SizeMenu.wanted()` in `choice.py`, which changes no answer.

- **30% of the missed first choices were for a shoe that the shop did not have in any size** (12 stores with `core_styles`, computed once).
- **With it the average store misses 26.5% and not 29.7%,** and sells 1.9% more (32 stores, computed once).
- **What they wanted is kept beside what they asked for.** A forecast is scored on the first, and the gate should print both.
- **Open for the founders:** of 10 people who leave because the shop does not have it, how many asked for a shoe that was not on the wall?

## 29 December, 03:20 IST • When a shoe is marked down, and what follows

Branch `shaurya/world`. One setting, **`markdown_steps`**, off by default and used by nothing yet, in [MARKDOWN-STEPS.md](MARKDOWN-STEPS.md). It needs
`style_markdowns`.

- **A fault of `style_markdowns`:** a third of the shoes that were marked down had sold a pair within the days that the owner waits,
  because each size was asked by itself. Now most owners ask the shoe.
- **47% of the shelf is on sale without it and 41% with it** (32 stores, computed once). Sales and misses hardly move.
- **Open for the founders:** on an ordinary day, how many shoes of 10 carry a sale price?

## 29 December, 02:00 IST • Shoppers who come back for their size

Branch `shaurya/world`. One setting, **`comes_again`**, off by default and used by nothing yet, in [COMES-AGAIN.md](COMES-AGAIN.md).

- **6 in 100 of those who left with nothing buy it later** (32 stores, computed once). Sales rise by 0.4%.
- **Count persons and not asks,** as the checks lane decided. `lost_shoppers` must hear of each person once.
- **Open for Ishnoor:** of 10 people whose size is gone, how many come back, and does the shop call them? The ranges are wide until then.

**Found in `core_styles`** (the checks lane's branch) and mended there: a markdown went on into the next season, styles were dropped
with their next season already bought, and owners remembered against the middle shoe and not the average one.

## 29 December, 01:10 IST • Shoppers who wait for a markdown

Branch `shaurya/world`. One setting, **`patient_shoppers`**, off by default and used by nothing yet, in
[PATIENT-SHOPPERS.md](PATIENT-SHOPPERS.md). It has to be wired **after** `lost_shoppers`.

- **Sales fall by 1% over 32 stores,** by 5 to 11% in four of them, and in 22 nobody waits. Computed once.
- **`shopper_types` was mended:** a discount moves bargain hunters in every store. Stores where no discount moves anybody go from
  32% to 10%, and not to the 8% that the paper said.
- **`one_back` stays off** in the first dataset. `careful_refills` (built by the checks lane) does what Ishnoor described.
- **Everything else of this lane is wired** in `shaurya/simulation`.

**Open for the founders:** more than half of the shelf carries a sale price on an ordinary day from June on. Is that right?

## 28 December, 20:51 IST • One back after a single sale

Branch `shaurya/world`. One setting, **`one_back`**, off by default and not wired: half of the owners buy one back after a
single sale and no more. Shaurya decided that it is built. [LEVEL-SHELVES.md](LEVEL-SHELVES.md#one-back-after-a-single-sale-one_back)
has the table and the one line to wire.

- **It costs more than Shaurya was told before the decision.** With every setting on, 18 of 128 stores miss over 30% and not 11, and
  one is over the 50% that the gate calls broken. The middle store grows 1.09 times from day 85 and not 1.12.
- **For the founders to judge:** is it still worth it, or should fewer owners do it than half?

## 28 December, 19:32 IST • Kinds of shoppers, and owners who cancel a late order

Branch `shaurya/world`. Two settings, both off by default and used by nothing yet. Neither needs another setting.

| Setting | What | Paper |
| --- | --- | --- |
| `shopper_types` | Bargain hunters, who wants one exact shoe, who takes something else easily, who brings a lot back, and who only tries on | [SHOPPER-TYPES.md](SHOPPER-TYPES.md) |
| `late_patience` | Two owners of three cancel what is 7 to 90 days late. One line to wire | [LATE-ORDERS.md](LATE-ORDERS.md) |

- **"Nobody takes another shoe" is true in 8% of stores** and not in 50%.
- **Owners cancel 11% of orders.** Those who wait up to three weeks cancel one in four and miss 18.1% of first choices
  and not 14.5%.
- `choice.prepare` now calls the new `prepare_kinds`. The menus of a store with one policy are the same to the last digit.
- All trials were computed once, by the session that built this.

**For Ishnoor to judge:** is it right that one owner in three never cancels a late order? And that of the visitors who buy
nothing, 5% to 60% try a shoe on?

**Open in this lane:** nothing, until a wired piece shows a fault. The checks lane builds the three reasons why shops
struggle.

## 28 December, 19:26 IST • Level shelves, the broken stores, and quiet stores

Branch `shaurya/world`. One new setting, off by default and used by nothing yet: **`level_shelves`** (needs `range_drops`
and `catalog_habits`), in [LEVEL-SHELVES.md](LEVEL-SHELVES.md). And `shop_sizes` draws two things differently.

- **The stock of 128 stores ends the year where it was on day 60** (+1%, and +18% without). The middle store still grows
  by a quarter. The average store misses 15.8% of first choices and not 15.0%.
- **The broken stores have two causes,** a first buy that eats all the money and an opening with too little money. With
  every setting on, the five known ones miss 16% to 47% and not 39% to 76%, and none closes.
- **Quiet stores:** the limit of 40 weeks is a part of the draw now, so no store is cut and none pile up.
- **Exceptions:** 7 stores of 100 with under 50 styles and 7 with over 170, as the founders said.
- 3,204 tests pass, 6 are skipped, both reference fingerprints are unchanged. All trials were computed once.

**For the founders to judge:** are 15 and 300 styles the right ends for the exceptions?

**Next here:** `shopper_types` and `late_patience`, in the entry above.

## 28 December, 13:31 IST • Breadth, by Ishnoor's numbers

Branch `shaurya/world`, with `7a52b60` merged. Two settings, both off by default and used by nothing yet. 2,827
tests pass, 6 are skipped and none fails, ruff is clean, both reference fingerprints are unchanged, and no
dice are shared.

| Proposed setting | What | Paper |
| --- | --- | --- |
| `shop_sizes` (needs `store_range`) | 65% smaller shops with 50 to 100 styles, 35% mid-sized with 85 to 170, one in ten an exception | [BREADTH.md](BREADTH.md) |
| `many_suppliers` (needs `catalog_habits`) | 1 to 60 suppliers a store | The same |

- One size of the middle store sells 6 times a year and not 37. First choices missed go from 14.1% to 15.0%.
- The middle store holds 2 of a normal size and 12 of its best shoe. The owner who was asked said 2 and 15. We did not
  aim at either.
- **Five times the rows and 4.4 times the time.** Plan the runs of 1,000 stores with that.
- All numbers were computed once, by the session that built this.

**For Ishnoor to judge:** is one exception in ten right, with 15 to 50 and 170 to 300 styles?

**Answered:** a busier shop is more often a mid-sized one (Shaurya, 28 December). It is built that way.

**Open in this lane:** nothing, until a wired piece shows a fault.

## 28 December, 12:49 IST • Papers: baskets, the bad fortnight, and both money pieces together

Branch `shaurya/world`. Papers only since the entry below.

- **[BASKETS-PROPOSAL.md](BASKETS-PROPOSAL.md)** is for the integrator, and nothing is built. Our advice is to
  leave it until after breadth.
- **The rest of a supplier's bad fortnight stays.** Short troubles make boxes meet on one day, and an owner sees
  that too. The numbers are in [SUPPLIER-HABITS.md](SUPPLIER-HABITS.md#what-a-bad-fortnight-still-gives-away).
- **`fixed_costs` and `lost_shoppers` together:** the same four stores close, two of them sooner.

**Every task given to this lane is done.** Waiting for: Ishnoor's answer on breadth, and the integrator's on baskets.

## 28 December, 12:44 IST • Rent and wages, stores that go broke, and shoppers who stay away

Branch `shaurya/world`, with `2d937fc` merged. Both pieces are off by default and nothing uses them yet. 2,759
tests pass, 6 are skipped and none fails, ruff is clean, both reference fingerprints are unchanged, and no
dice are shared with every piece on.

| Piece | Proposed setting | Paper |
| --- | --- | --- |
| Rent and wages, and a store that cannot pay closes | `fixed_costs` | [FIXED-COSTS.md](FIXED-COSTS.md) |
| Shoppers who stay away after an empty shelf | `lost_shoppers` | [LOST-SHOPPERS.md](LOST-SHOPPERS.md) |

- **Going broke:** 4 of 128 stores close within 480 days, and in most of them the shelves empty for months
  before. The version in `68cff11`, where the owner always paid, is replaced.
- **Staying away:** 3% of requests stay at home and sales fall by 2%, yet the share of first choices missed
  looks better (13.8% to 13.6%). Two buying rules must not be compared by that share with this on.
- All numbers were computed once, by the session that built the pieces.

**For Ishnoor to judge:**

1. Do 4 of 128 independent shops closing in 16 months sound right, too few or too many?
2. Do half of all owners have no money of their own left to put in?
3. How long does a landlord wait? Here it is 30 to 90 days.
4. Does a shopper who found nothing stay away for weeks, or for months?

## 28 December, 11:37 IST • A question about breadth for the founders, and where this lane stands

Branch `shaurya/world`, pushed. Papers only since the entry below.

- **[BREADTH-PROPOSAL.md](BREADTH-PROPOSAL.md) is one page and nothing is built.** In the middle store with
  about 100 requests a week, 12 styles have 16 pairs behind every size. The proposal: an owner first decides how many of a size
  to hold, and the number of styles follows. **Ishnoor or a shop owner has to give the two ends,** because
  this session has read the comparison with real stores.
- `OWNER-HABITS.md` and `SUPPLIER-HABITS.md` say now that they are wired.
- **Not touched, on purpose:** a third box per order (it needs the purchase ledger, which is the
  integrator's) and the share of stores that react to a markdown (the founders').

**The brief is done up to the answers.** Open here: the ends of the depth, the three questions of the entry
below, and whether a store may open with stock for half its customers (asked by the checks lane).

## 28 December, 11:36 IST • Two more pieces: owners who drop slow items, and one markdown for a whole shoe

Branch `shaurya/world`, with `9ee649e` merged. The world's folders only. Both are off by default. 2,716
tests pass, 6 are skipped and none fails, ruff is clean, both reference fingerprints are `eb5db267` and
`5ac9bc26`, and no dice are shared, also with all four new pieces on.

| Piece | Proposed setting | How it is switched on | Paper |
| --- | --- | --- | --- |
| An owner who drops slow items | `range_drops` | `range_drops.py` says when and what. `Line(..., dropped=True)` | [RANGE-DROPS.md](RANGE-DROPS.md) |
| One markdown for a style in a colour | `style_markdowns` | `Buyer.style_markdowns`, and `Line(..., marked_bps=...)` | [STYLE-MARKDOWNS.md](STYLE-MARKDOWNS.md) |

- **Drops:** 79 of 128 stores drop something in a year, 637 of 5,950 items. First choices missed go from
  13.6% to 13.8%. Shoppers go on asking for what is gone.
- **Markdowns by the shoe:** two sizes of a shoe have different prices in 6.4% of the audit's cases and
  not in 68.3%. That was finding H3. Shelves, stock and money hardly move.
- All of these numbers were computed once, by the session that built the pieces.
- **New files:** `world/range_drops.py`, `world/style_markdowns.py` and a test file for each. Changed:
  `world/buying.py`, `world/merchant.py` (`_markdown` is now `markdown_of`).

**What the integrator has to add for `range_drops`:** a hidden table of what was dropped and when.

**For Ishnoor to judge:**

1. An owner drops none, half or as many items as come in, each as likely. Is one in three who never drop
   anything too many?
2. Does an owner reorder a shoe that is marked down? Here they do, as before.
3. When a shoe is marked down, are at least half of all shops really reducing every size of it?

**Next:** the one-page proposal about breadth, and the smaller things of the brief.

## 28 December, 11:17 IST • Shaurya's web Claude has the world, and two pieces are ready to wire

Branch `shaurya/world`, cut from `20b9399` and merged with `c1e46be`. The world's folders only. All of it
is off by default. 2,554 tests pass, 6 are skipped and none fails, ruff is clean, both reference
fingerprints are `eb5db267` and `5ac9bc26`, and no dice are shared, also with both pieces on.

| Piece | Proposed setting | How it is switched on | Paper |
| --- | --- | --- | --- |
| First buys sized by what the store sells of the size | `first_buys_by_sales` | `Buyer.first_buy_by_sales=True`, and `sales_from=lines` in the second call of `plan` | [CATALOG-HABITS.md](CATALOG-HABITS.md#first-buys-that-follow-what-the-store-sells) |
| An owner who sees the seasons coming | `season_view` | `Buyer.seasons=season_view(seed, store, calendar)`. Needs `store_calendar` | [SEASON-VIEW.md](SEASON-VIEW.md) |

- **First buys by sales help less than their first trial said.** With every habit on, a launch's first 28
  days miss 38.6% of first choices and not 41.9% (128 stores). The older trial, with the usual owners,
  had 41.9% against 61.3%. More stores miss a little more (50) than miss fewer (41).
- **The season view does its work.** 30 November to 27 December: 18.8% missed and not 23.0%. January and
  February get a little worse, 9.1% and not 7.9%.
- All of these numbers were computed once, by the session that built the pieces.
- **New files:** `world/season_view.py`, `tests/world/test_season_view.py`, `test_plan_golden.py` and
  `test_first_buys_by_sales.py`. Changed: `world/buying.py`, `world/merchant.py`.
- **`e4dcc47` of `shaurya/world-first-buys` was left out,** as the brief says. Nothing else on that branch
  is needed.

**For whoever wires.** Set both on the policy in `WorldBackOffice.__post_init__`. A run starts with a
fresh copy of the owner, and a policy changed later is lost without a word.

**For Ishnoor to judge:** do about 3 in 10 owners of a small shop really order for December as for any
other month? And does an owner who does plan for it order a few weeks ahead, or already in summer? Here
nobody orders in summer.

**Next:** an owner who drops slow items (`range_drops`), then a markdown for the whole shoe.

## 28 December • Invoice-time evidence on the thirteen settings

The shared runtime at `4a1cfc9` includes the weekend switch. The
[invoice audit](INVOICE-AUDIT.md) on 128 store-years caught 98.93% of
overcharges but also flagged 2,004 correct invoices. All 153,478 payment
totals exposed the cost of the units actually delivered. Exclude settlement
outcomes from pre-payment predictions, even at the same timestamp.
This is an offline check only. It does not change the generation settings.

## 28 December • Supplier balances at a cutoff

[Open bill audit](COMMITMENTS.md#which-supplier-balances-need-review)
matched 384 closing balances on the same twelve options as the carton trial.
All 119 stores with past-due invoices could cover them at year-end. Avoid
labeling late bills as cash shortages. The new helper reads observed records
only and changes no buying, payment, generation or model behavior.

## 28 December • First-buy carton decision

[Matched trial](CARTON-TRIAL.md) on 406f9d5 with the original weekend draw.
Keep the existing buying rule. Allowing 10% extra affected only 17 of 128
stores. Accepting a different size mix lowered commitments but added 1,681
walkaways across four seeds. No runtime edits or new training settings.
The checks lane independently reproduced the new flat weekend counts.

## 28 December • Weekend target ready for wiring

Codex owns world again from 406f9d5. Pass `flat_weekends_27=True` to
`business` in the runtime and in any reconstruction of the store.
Use `--flat-weekends-27` with `--store-traffic-rules` and weekend
effects enabled. False is the historical default. No change to the
traffic rule itself. This is the founder's target, not a fit to retail data.

The new draw retains 21/80 of the original flat third, yielding 7/80
(8.75%) raw flat factors. It changes only formerly flat factors, using
an independent stream to choose the slower or faster band equally.
The weekly-off switch then gives 20% + 80% × 8.75% = 27% in expectation.
Without per-store rules only 8.75% are expected flat. Forcing weekends
off makes every store flat. This describes neutral weekend intensity,
not identical observed sales.

First 1,000 profiles per seed with the low floor and per-store rules.
The right column counts the union, with no overlap counted twice.

| Seed | Previously flat | Weekly off | Raw flat now | Raw flat with weekly on | Effective flat now |
| --- | ---: | ---: | ---: | ---: | ---: |
| 42 | 489 | 203 | 94 | 77 | 280 |
| 7 | 482 | 209 | 104 | 81 | 290 |
| 11 | 489 | 185 | 92 | 81 | 266 |
| 23 | 471 | 212 | 83 | 73 | 285 |

These are profile counts, not a new variety verdict. Shaurya wires
the runtime option and the checks session reruns the four seeds.
The first-buy carton experiments are independent and do not block this.


## A visible receipt check for both sessions

[Store 27's 312-day stockout](COMMITMENTS.md#a-recount-signal-from-visible-records-only)
included 280 evenings with a unit physically present. The order, typed
receipt and gross bill disagreed on the receipt evening. The new
`receiving.review_receipts` works offline from those three observed
tables at a cutoff. No runtime field changes. Keep it advisory, since
a supplier error alone can produce the same flag. The existing Visible
interface lacks these three tables, so no live count trigger is wired.

## Follow-up for the checks team, 27 December

[Optional rule distributions and visibility](OPTIONAL-RULES.md) are
ready for the shared data card.

[Return scenarios](RETURNS.md) tested the empty-shelf association.
Ordinary returns versus refunding with no restocking reduced recorded
empty shares in all 32 stores. Against no returns, 31 improved and
store 3 worsened. [Catalog endpoints](RESULTS.md#why-the-same-two-catalog-counts-appear-so-often)
affected 698 seed-42 stores, with 658 counts changed by the bounds.
Neither check changes the reference rules.

## Interface settled for Shaurya's 17:30 handoff

Yes, integrate cartons and matching behind separate default-off switches.
Use the public calls below. The complete executable example is
`tests/world/carton_audit.py`. Keep the accepted quantity and bill
separate from the recorded stock count, which may itself contain errors.

1. `cartons.carton_offer(seed, rows)` for one complete style-colour run.
   Pass required **units** by variant to `compare_tiers(offer, needs, free_cents=remaining)`.
   Empty results mean no order. Choose at most one affordable quote.
2. `book.accept_cartons(quote, day, free_cents=remaining)` returns the
   accepted Order lines. Subtract quote.total_cents from the free budget
   once. Bypass per-line acceptance and use `carton_deliveries(seed, quote, day)`
   in place of individual schedules. Keep the order objects for matching.
3. For either pack type, optional [supplier billing](COMMITMENTS.md#synthetic-billing-errors-and-credits)
   supplies the bill for `book.settle(order_id, event, day=day, bill=bill)`.
   Schedule the possible credit privately. Limit payment to the open
   undisputed amount. Gross payable includes unresolved holds.
4. For the other switches use `prepare(..., price_replay=True, products=profile)`
   and `OperationRules.allowed_by` as documented below. The development
   adapters already accept both new prepare keywords.

The 32-store seed 42 reference run from 2026-01-05 for 365 days on Linux
x86-64 with Python 3.13.5 and four jobs produced 5,781,799 rows twice
with the Mac fingerprint
`eb5db26777670cae759e9a472fdf957116db558f8dd458dcb979f3ec9f25e97d`.
The runtime measured 83.3 MB on disk and 603.5 MB peak memory.
This used the runtime from e05db6b with world through 6f67035.

## Paired annual results, 27 December

[Four cumulative configurations](MECHANISMS.md#paired-year-with-all-four-settings)
on 32 stores reconciled across 128 store-years. Daily visitor counts
matched exactly. The range of store effects supports keeping the
switches explicit. Use fixed tastes on both sides of every price trial.
For the short price test, run `PYTHONPATH=src python tests/world/price_audit.py`.

## Optional supplier invoice checks, 27 December

Explicit bills can now be [matched to orders and receipts](COMMITMENTS.md#optional-supplier-bill-matching).
The existing settle call is unchanged. Only enable explicit bills with
a payment loop that limits payments to payable_cents and preserves
disputes. Cartons now use the shared disruption draw as of a9f50cb.

## Mixed-size cartons available for experiments, 27 December

See [supplier quotes](SUPPLIERS.md#optional-mixed-size-orders) for
minimums, all-unit price breaks, excess sizes, reservations and whole
carton deliveries. This path requires an explicit decision to accept
one quote. Keep it out of the default owner and comparison rules.
The ledger still posts invoices by size and receipt.

## Optional operating rules ready, 27 December

Use [operation_rules](MECHANISMS.md#optional-operating-rules) to restrict
the four existing DrawnTroubles switches per store. No changes to the
event generators are needed. Keep the feature off for reference data.

## Store product rules ready, 27 December

Optionally pass `products=product_rules(seed, store.store_id)` from
`world.product` to `prepare`. See [the controls](MECHANISMS.md#store-product-rules-ready-for-integration).
Keep them off in the reference runs. All 163 world tests passed with
the wired runtime.

## Price replay ready for the runtime, 27 December

The 17:10 blocker is fixed in 5308e44, one push after 2b65efb. All 145
world tests passed on the wired runtime there. Keep the adapters for
historical trials including fixed-size informed openings and legacy spikes.
The adapter also accepts the new price_replay keyword and holds it off.

Pass `price_replay=True` to `choice.prepare` on **both** sides of a
price comparison. Record the switch in the manifest. Default False keeps
historical rows. Hold the seed, local day, store, visitor ID, catalog,
market and policy fixed. Apply markdowns with `discounts`, never by
rewriting list prices. Keep visitor IDs tied to arrivals, including
visitors who do not request an item. See [the experiment](PRICE.md).

For complete blocked order counts in the next version, return
`decided.unfunded` from `assembly_back_office._review` in place of
`decided.deferred`. The property already includes the pre-allocation
cap failures exactly once. The simple rules clear `capped_refills` in
`_decide`, so this works for all three rules. It changes the deferred
table and its fingerprint. Keep the old field for baseline reproduction.

## Coordination for the three sessions, 27 December

- Shaurya can integrate the four comparison adapters here and the two Markdown
  fixes in 2b65efb. Please keep the three buying rules and dollars table in the runtime.
- Keep store traffic rules opt-in until the other mechanisms land and the checks
  session compares them against observed data. Preserve the reference fingerprints.
- Codex owns price replay via an optional `prepare(..., price_replay=True)`.
  Leave it off for existing runs. Product and shopper response follow in world.

- The checks session can continue independently with the pinned runtime and
  original defaults. Please route discrepancies through Shaurya's handoff.

## Earlier integration steps

This handoff covers the five requests from 27 December at 12:18 IST.
The shared runtime owns options, exports, manifests and training. The
changes here stay inside world source, tests and documentation.

## Calls in the shared runtime

| Step | Runtime change | Comparison key |
| --- | --- | --- |
| 1 | Allow WorldOptions.styles to be an integer or None and default to None. Pass None to catalog for automatic breadth. Explicit integers remain fixed. | range |
| 2 | With styles=None the catalog now also redistributes opening units. Set informed_opening=False to test step 1 alone. | informed_range |
| 3 | Use the longer of the observed wait and ceil(1.3 × promise) on adaptive refills with at least three sales. Call `buyer(seed, store_id, allowance_floor=True)` when creating and replaying the owner. | combined |
| 4 | Pass `trends=True` to choice.prepare or False for the no-trends control. Upward shocks now stop at 5×. Use lifecycle.trend_factor for each requested variant given the local day's market. | capped |
| 5 | Replace the temporary supplier and cash functions with world.suppliers. Set one opening pack limit per store, then draw each supplier's terms with that limit. | capped_packs |

The runtime at 6e5529c passes an explicit 24 and supplies its own
contracts. Existing calls to buyer and prepare retain the old behaviour
until the runtime passes the new keywords. Keep small explicit catalog
sizes for fixtures. Set all five options together for the new run. To reproduce the first three comparisons after the trend
change, select the historical spikes in the development script.

### Compatibility check

Seed 42, store 6, 90 days from 2026-01-05 has two counts before a delayed
sale is entered in the original scenario. Applying only the cap and wait
floor to the original 24-style store removes this coincidence. Using all
five changes restores it with four such counts. Keep the existing
late-entry check, and run it again on the complete configuration. Shelf
and ledger reconciliation must also pass independently of how many such
counts occur.

### Contracts and records

- The [opening mix](V2.md#an-established-shops-opening-mix) moves stock
  only among already stocked rows of the same size. Opening value can
  change even though every size keeps its total unit count.
- Keep the existing first-27-day exposure count and the cumulative
  first-box mean. A billed first box counts even with zero typed units.
  Exclude unreceived orders and full cancellations. The
  [receipt rules](BUYING.md#receipt-history-and-the-planning-allowance)
  explain each decision.
- Compute the [pack limit](SUPPLIERS.md) before the stock multiplier.
  A 12-pack can split into lots of four, for example, with the same
  unit price, supplier identity and promised lead time. This is an
  assumption to test with merchants. A split pack is still one size.
- Preserve the current deferred table for comparison. To count all
  blocked purchases in a later schema, use Plan.unfunded. Keep that
  field and [trend attribution](LIFECYCLE.md#isolating-fortnightly-trends)
  in the hidden audit only. Leave the optional flexible_launch experiment
  off when reproducing the five steps.
- Include resolved style count, mix, allowance, trend setting, opening
  cash and per-supplier terms in the run manifest. Never expose seed,
  latent appeal, trend group or private supplier events to the forecaster.

## Reproduce the comparisons

Run from ml/ with Python 3.13 and the shared simulator at 6e5529c plus
these world files. The script uses scoped, process-local adapters so the
runtime's files stay unchanged. It checks reconciliation before writing a
store's summary. Results go to standard output and contain evaluation
aggregates only. Use an unused output path.

```bash
PYTHONPATH=src python tests/world/compare_policies.py \
  --seeds 42 7 11 23 --stores 32 --days 365 --workers 4 \
  --modes original range informed_range combined capped capped_packs \
  > /tmp/jambo-development-steps.csv
```

| Extra comparison | Change against original unless specified |
| --- | --- |
| floor | Keep a floor on the observed lead time. |
| mix | Redistribute stock with the same 24 styles. |
| packs | Change only supplier pack sizes. |
| fixed | Hold 24 styles, enable informed stock, the delivery floor and split packs. |
| negotiated | Add split packs to combined. |
| flexible | Add minimum-first launch ordering to combined. |
| both | Add minimum-first launch ordering and split packs to combined. |
| calm | Disable trends in combined while retaining price pressure. |

Only capped and capped_packs use the new 5× cap in this comparison
script. The other development modes retain the old shock draws for
attribution, except calm which removes them. Use --days 728 with modes
original, combined, negotiated and calm to reproduce the two 52-week
windows. Each store runs continuously without a reset between windows.
The second starts on 2027-01-04. The opening columns count requests
before 2026-03-01 in store time and are zero in the second window.

These four development seeds have been inspected. Keep them out of
unseen evaluation. The initial days measure startup behaviour and are
not forecast test windows. This work does not validate a real retailer's
catalog, cash balance, gross margins or lost demand.

## Next research step

See [per-store traffic mechanisms](MECHANISMS.md) for the first optional
ML-4 rules, their reproducibility checks, and the proposed sequence for
the remaining mechanisms. These are separate from the five-step comparison.
Training remains on hold.

See the [development comparisons](RESULTS.md) for the one-year trials and two continuous 52-week windows.
