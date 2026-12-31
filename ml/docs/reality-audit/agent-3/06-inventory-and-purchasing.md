# 06. Inventory and purchasing

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on. "Baseline" means the run made for this audit: seed 42, 32 shops, 480 days.

## The short answer

The simulator keeps two stock numbers for every size: what is **really on the shelf** and what **the shop's system says**. They drift apart through theft, damage, typing mistakes, wrong rings at the till and pairs put back in the wrong box, and they come back together when someone counts. This two-number design is the simulator's strongest feature and a retailer would recognise it immediately.

What a retailer would not recognise:

- **Stock has no body.** It takes no space, needs no shelf, costs nothing to hold, and never gets shop-worn. A shop in the baseline held **428 pairs of one size of one colour of one shoe**.
- **There is no back room.** Every unit is on the shelf and can be sold the instant it arrives.
- **Nothing is bought as a size run.** The owner orders individual sizes from each brand about once a week. For in-season fill-ins on core styles that is how many brands work. For a new or seasonal style the real trade buys a size run, by the case, a season ahead, at a show or with a rep, and the unwanted end sizes come with the wanted ones.
- **Two out of five pairs on the shelf at the end had not sold in 90 days.** Shops end the run with a median of half a year's stock.

## Inventory: category by category (brief section H)

| Topic | Status | What the simulator does | What it cannot represent | Evidence |
| --- | --- | --- | --- | --- |
| Inventory levels | Active | Units per size, physical and recorded, every day | - | `inventory/`, `core/store_run.py` |
| Receiving | Active, instant | A delivery is on the shelf and in the record at the opening instant of its day | Boxes that sit unopened for two days in December. Receiving against a packing slip | `core/store_run.py` `_receive` |
| Transfers | Absent | One shop, one location | A second shop, a warehouse, a market stall | Concept search: "transfer" appears only in a comment about a credit line |
| Stockouts | Active | A size at zero cannot be sold. Baseline: between 6% and 59% of size-days were empty, by shop | - | `inventory/checkout.py` |
| Overstock | Emerges | Nothing stops stock building. The only brake is cash | A full stockroom. A landlord's fire limit. "I have nowhere to put it" | No capacity anywhere in `simulate/` |
| Backroom inventory | Absent | - | Stock that is in the building and not on the floor, so the customer is told "we don't have it" | Concept search |
| Damaged inventory | Partial | 30% of shrinkage is called damage and the unit vanishes. 14% of returns come back damaged and are not resold | Shop-worn display pairs, sun-faded window stock, a single shoe of a pair | `troubles.py`, `world/demand_habits.py` |
| Returned inventory | Active | 72% of returns went back on the shelf in the baseline | Returns to the vendor. Returned stock sold as seconds | `assembly.py` |
| Shrinkage | Active, uniform | Each unit on the shelf vanishes with a fixed small chance per day, whatever the day, the product or the price | Theft of the expensive and the fashionable. Theft by staff. Whole cartons missing | `troubles.py`, `record_habits.py` |
| Inventory-count errors | Partial | The record drifts. A count sets it exactly right | A count that is itself wrong | `core/store_run.py` line 629 |
| Size-level inventory | Active | Yes, the core unit | Half sizes and widths | `world/catalog.py` |
| Style-level inventory | Active | Style, colour, size | Category, sex, brand name, season code | `world/catalog.py` |
| Seasonal inventory | Active | Seasonal styles with a season of 90 to 210 days, ordered ahead with `season_orders` | Seasons that line up with the calendar. See document 09 | `world/core_styles.py` |
| Deadstock | Emerges | Slow stock is marked down, then cleared to an anonymous buyer at 5% to 50% of cost after 28 to 182 days off the range | Pack-and-hold for next year. Donation. Return to vendor. Markdown money from the brand | `world/range_drops.py`, `world/level_shelves.py` |
| Inventory ageing | Partial | "Days since last sale" drives markdowns | Stock that loses value by being old (last year's colour) | `world/merchant.py` |
| Why the record differs from the shelf | Active | Five causes, all random and independent | Causes that cluster in time and by person | Document 10 |

### Measured in the baseline

| Measure | Value | Comment |
| --- | --- | --- |
| Stock held, in weeks of sales | 9.5 to 63, median 27 | The middle is believable for independent footwear (two turns a year). The top end is a shop sitting on more than a year of stock |
| Dead stock at the end (no sale in 90 days, on the range at least 90 days), share of stock at cost, 28 shops still open | 41% overall, median shop 30%, worst 79% | I could not validate this against real shops. It looks high |
| Units of a style-colour-size at its deepest | 428 (store-4), 315, 306, 300, 290 in the next four shops | A full size run for an independent is 12 to 18 pairs across all sizes |
| Largest single delivery morning | 3,399 units in 154 deliveries (store-1000016, 3 Nov 2026), all on the shelf at opening | Days of work for several people |
| Size-days on which the system's number was wrong | 12.2% overall, 0.7% to 47% by shop | See document 10 |
| "System says we have it, shelf is empty" | 1.1% of size-days | The costliest error for a shop: it stops the reorder |

The owner of store-3000023 ended the run with $1.82M of stock at cost, 73% of it dead, against sales of about $3.2M a year. No cost was charged for holding it. The evaluation tool adds an assumed 20% a year afterwards, and says itself that "no store in the run ever paid it".

## Purchasing: category by category (brief section I, first half)

| Topic | Status | What the simulator does | What it cannot represent | Evidence |
| --- | --- | --- | --- | --- |
| Lead times | Active | Promised 3 to 45 days for refills, months for season orders. Baseline promised lead: median 12 days, a tenth beyond 133 days | - | `world/supplier_habits.py`, `world/season_orders.py` |
| Minimum order quantities | Active | Smallest order by value ($100 to $1,000 at 80% of brands), smallest number of a new style at half of them. Baseline: 8,219 order attempts were too small | Minimums per colour, per delivery window, per season | `world/smallest_order.py` |
| Case packs | Partial | A pack is a number of units of ONE size (1 to 12 per supplier). With `split_packs` on (the default), "suppliers split their packs for a small shop, so it never has to buy more of one size at a time than suits its opening stock and its cash" | Pre-packed size runs (the standard 12-pair case of 1-2-3-3-2-1). See below | `world/supplier_habits.py`, `assembly.py` |
| Pre-orders | Active | `season_orders`: 80% of brands close the book 120 to 240 days before the season | The trade show calendar. Order-by dates that are the same for the whole industry | `world/season_orders.py` |
| In-season replenishment | Active | The main mechanism. "At-once" fill-ins size by size | Brands with no fill-in programme at all (most fashion brands) | `world/buying.py` |
| Order frequency | Active | Baseline: about one order per brand per week (middle value 7 days between two orders to a brand). Across all its brands the middle shop orders on 3 evenings a week | - | Document 03 |
| Purchase timing | Active | When the review says so | Buying when the rep visits, at a show, when a closeout list arrives | - |
| Cash limits | Active | Orders trimmed to the money free. Baseline: 342,060 order lines were put off for lack of money, 182,814 of them in one shop that later closed | - | `assembly_back_office.py` `_decide` |
| Cancelled orders | Active | The owner cancels a late order after 7 to 90 days (a third never do). Baseline: 3,819 cancellations, 25,524 units | Cancelling because the season turned bad. Brands refusing a cancellation | `world/late_orders.py` |
| Supplier discounts | Partial | Carton tiers at some brands (for example 10% off from 6 cartons, 15% from 12) | Early-order discounts, early-payment discounts (2% 10 net 30), end-of-season closeouts, show specials, freight allowances | `world/cartons.py`, terms in the run manifest |

### The size-run problem

In real footwear buying, the unit of purchase for a new style is a size run: a case of, say, twelve pairs spread across sizes in a fixed pattern set by the brand. The retailer chooses how many cases. Unwanted end sizes come with the wanted middle sizes whether the shop likes it or not. This single fact produces most of the broken-size dead stock that fills independents' back rooms.

In the simulator the owner orders each size by itself, for new styles as well as for fill-ins. A carton that holds several sizes exists as an option, and is taken only when it happens to cost no more than the separate sizes (`assembly_buying_rules.py` `cartons_instead`). In the baseline, by order line:

| Units on the line | Share of all order lines |
| --- | --- |
| 1 unit | 15% |
| 2 units | 15% |
| 3 to 6 units | 36% |
| 7 to 12 units | 20% |
| More than 12 | 15% |

A first version of this section read those lines as separate orders and called single-pair ordering a fault. That was unfair. Put together the way a retailer would see them, as everything sent to one brand on one evening, the orders are ordinary: the middle order has 4 lines, 24 units and is worth $752, and only 4% are for two units or fewer. Ordering a pair of 9s and two pairs of 10s as part of a weekly fill-in is normal at brands that sell open stock.

What remains is narrower, and still matters:

- **New and seasonal styles are bought size by size too.** The owner never has to take a size they do not want. In the trade that is exactly what a first order of a new style makes you do, and it is a main source of broken-size dead stock.
- **No order costs anything to place.** Freight is a percentage of the goods and there is no charge per shipment, so nothing discourages ordering a little, often.
- **The records have no order header.** Every size carries its own order number, so "the order I sent to this brand on Tuesday" has to be pieced together.

## What a retailer would recognise, dispute and say is missing

| Recognise | Dispute | Missing |
| --- | --- | --- |
| "The computer says 2, the shelf says 0" | "428 pairs of one size? I buy twelve pairs of a style" | The stockroom and its limits |
| "Middle sizes go, end sizes sit" | "For a new style I take the run, not just the sizes I want" | Size runs and case packs |
| "Late deliveries miss the season" | "Half my 'dead' stock I pack away for next year" | Returns to vendor, markdown money, swaps |
| "Brands have minimums" | "Stock arrives and it takes us two days to get it out" | Closeouts and off-price buys |
| "The stuff that didn't sell is still here in March" | "Old stock is worth less every month, not the same until I mark it" | Display pairs, mismates, singles |
