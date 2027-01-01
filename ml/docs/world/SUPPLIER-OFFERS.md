# What a brand offers its shops (issue C16)

**In plain words:** in the simulator a brand has a price and a box size, and that is all. A real one calls with a deal that ends on Friday, gives a discount to whoever orders months ahead, and now and then takes back what did not sell. An owner who bought wrong has a way out, and one who jumps at a deal has a new way to go wrong.

**Closeouts are connected since 1 January 2027 (`closeouts` in `WorldOptions`, off by default). Booking early, swaps and returns are ready to be: `world/brand_deals.py` keeps a shop's account with its brands, and the patch `trial/brand-deals-runtime.diff` connects it (`booking_discount` and `brand_swaps`, off by default). Until the Mac applies it, nothing calls them. Losing the discount over a changed booking is on its own: no owner here changes one.** Code: `world/supplier_offers.py` and `world/brand_deals.py`. Tests: `tests/world/test_supplier_offers.py` and `tests/world/test_brand_deals.py`.

## The five rules

- **Closeout.** A brand wants to be rid of a shoe. The offer is cheap and quick, it ends on a named day, and the run of sizes is broken: the smallest and largest are left, the middle ones mostly gone.
- **Booking early.** Whoever books before the brand's deadline gets a discount and more days to pay, by the size of the whole booking. Some owners buy a little more to reach the next step, and that is a trap.
- **Changing a booking.** More than 10 of 100 units changed within 45 days of shipping, and the discount is gone.
- **Swap.** The shop asks, and the brand mostly says no. It has one answer in half a year, so asking every evening does not help. A yes means a new order that is as large as what goes back or larger.
- **Return.** Most brands take nothing back. Some do for a while after delivery, less a fee.

**All of it is only for a shop that has paid its bills** (`standing(...)` of `supplier_credit` is "credit"). So trouble with money also costs the good prices.

## Where each number is from

**Found** is one dealer's own terms, so an example and not a measurement. **Estimated** is a judgment in `docs/rebuild/evidence/suppliers.md`. **Assumed** is ours, here. Each range is drawn once for a brand or an owner.

| What | Number | From |
| --- | --- | --- |
| Discount for booking: from 3,500, 10,000, 15,000 and 30,000 dollars | 2, 4, 6 and 8 of 100, with 30, 30, 45 and 60 days to pay | **Found** (EV-002) |
| The sums of another brand, against those | 50 to 150 of 100 | Assumed |
| Brands with such a discount | 50 of 100 | Assumed |
| The deadline | When the brand's book closes, 120 to 240 days before the season (`season_orders`) | The founders. One brand: about 260 days (EV-001) |
| A late change that costs the discount | Over 10 of 100, within 45 days | **Found** (EV-003) |
| How deep a closeout is | 20, 40, 60 percent (least, usual, most) | Estimated |
| Broken sizes in a closeout | The ends are left, the middle size in 25 of 100 | The first is estimated, the number is assumed |
| Pairs of one size for one shop | 1 to 6 | Assumed |
| Brands that never offer one | 30 of 100. The others 1 to 6 a year | Assumed |
| How long one is open, and how soon it comes | 3 to 14 days, 4 to 14 days | Assumed |
| The brand agrees to a swap | 10, 25, 50 of 100 | Estimated |
| What has to be ordered for it | 100 to 150 of 100 of its worth | Assumed around the one example, 12 pairs for 10 (EV-016, old) |
| The most that goes back | 5 to 30 of 100 of a year's buying | Assumed |
| Brands that take returns | 20 of 100, for 30 to 90 days | "None by default" is found (EV-003, EV-006), the numbers are assumed |
| Fee of a return | 15 of 100, or 4 dollars a pair | **Found**, one brand each (EV-003, EV-006) |
| Owners who look at closeouts | 70 of 100, for 6 to 26 weeks of what they think they sell | Assumed. **Nothing found on when a shop refuses** |
| Added to reach the next step | At most 0 to 25 of 100 | Assumed |
| Weeks without a sale before they ask for a swap | 13 to 52 | Assumed |

**What would settle most of it:** the dealer terms of the ten largest brands of one pilot shop, their offer emails of one year, and what the owner did with each.

What the rules give, 400 brands, a year, seeds 42 and 7, computed once: 2.5 to 2.8 closeouts a brand and year, 40 of 100 cheaper and with 21 pairs for one shop on average. 29 of 100 swaps are agreed to, half of the brands have a discount for booking, and 18 to 19 of 100 take returns.

## Not in it

- **"Take the whole collection to get the hot shoe."** The issue asks for bundles. The evidence file looked for it and found nothing, so there is no rule. An owner or a brand's salesperson can say in one sentence whether it happens.
- **Who is served first in a shortage.** That needs the brand's stock (`supplier_stock`), and no number was found.
- **The surcharge of 5 to 15 dollars under 6 pairs** (EV-005), yearly minimums and a brand that drops a shop.
- **Freight** of a swap or a return. The shop often pays it (EV-005 for orders). How much was not found.
- **The season of closeouts.** They come evenly over the year here. In life likely after a season, but nothing was found.
- Shops do not take closeouts from each other. Each has pairs of its own.

## How closeouts are connected

- **What is offered** is one of the brand's shoes in this shop whose season is over. A shoe the shop never had cannot be offered: in this world nobody chooses a new style (RB-084).
- **When:** the shop sees it once, on the first evening it is shown, and decides then. The money is what the usual orders of that evening left.
- **What the owner thinks they sell** is their own record of that size since the run began, a year at most. So in the first months they know little and take little.
- **An owner who is closing, or who gave the brand up, or whom the brand gives no credit** takes nothing.
- **Every offer is in the observed table `supplier_offers`,** with 0 for what was refused. An export leaves it out until the founders say whether Jambo may read a shop's email.
- **A known flaw:** the scorecard and the owner's books value a pair at the brand's list cost of the day, not at what was paid. So a cheap pair that is still there counts for too much "at cost", and less so after 26 or 13 weeks.

Tests: `tests/integration/test_sim_world_closeouts.py`.

## What it did in the whole world

16 shops of seeds 101 and 606, a year, `REBUILT` with and without `closeouts`, computed once. They saw 279 offers, 14 of the 16 saw any, and 9 took something: 55 offers
and 240 pairs, of 222,487 bought in all. What a shop earned moved by less than a point in 15 of them, and one lost 1.3 points. **So the offers are there to be judged, and as this owner handles them they
decide nothing.** The owner only takes what their own sales say they lack of a shoe whose season has just ended, and by then they mostly have enough. Whether real owners are as careful was not found.

## How booking, swaps and returns are connected

**Is there a need?** In 12 shops (seeds 42 and 7, a year, `REBUILT` of 1 January 2027, computed once) 11 had shoes that nobody had bought for 26 weeks. They were worth from nothing to 17 of 100 of what the shop buys in a year.

- **Booking** (`booking_discount`, needs `season_orders`). Orders for one brand and one half of the year count together, also when they go out on several evenings. Some owners add to them to reach the next step. The discount is a credit on each bill when the box comes, and the bill may be paid later.
- **Swap** (`brand_swaps`). For a shoe that nobody bought for as many weeks as this owner waits. An owner asks a brand once in half a year, with the dearest shoes first. Whole shoes go, in all sizes, up to the share of a year's buying that the brand allows.
- **Return** (the same setting). For a new shoe of which nothing sold, with the one brand in five that takes returns, in the last two weeks it does so.
- **What a brand agreed to leaves the next morning.** The stock record shows it like goods that are cleared out, but no bulk buyer pays for it. The shoe is then out of the range.
- **The credit is never cash.** It comes off later bills of that brand. For a swap only off what was ordered afterwards, and only in part, so the shop has to order more than it gave back.
- **A bill that the owner disputes or has not checked yet** gets its credit afterwards. A credit never pays for what is in dispute.
- **Not sent back:** what came from a closeout, what is still on order, and anything while the shop is closing. A late payer gets nothing.
- **Every question is in the observed table `brand_deals`,** the refused ones too. An export leaves it out, like the closeouts.

Added here, all **assumed**: nobody asks about fewer than 6 pairs, a swap credit is good for 180 days, and "nothing sells" for a new shoe means 28 days. A shop's year of buying is taken from its pace so far, over 91 days at least.

**Known simplifications.** The pairs are credited at what the shoe cost when the run began, also when its price has changed since. Nobody pays freight for what goes back. Booked pairs that are sent back later keep their booking discount, so a shop can gain a few dollars too much. What a real brand does there was not found.

Tests in the patch: `tests/integration/test_sim_world_brand_deals.py`.

## What booking, swaps and returns did in the whole world

16 shops of seeds 101 and 606, a year, `REBUILT` without and with each setting, computed once, on `b3f7b27a`, so before `quiet_hours` and `wall_room`. Nobody tuned anything to it. "Points" are of a year's sales, and dead stock counts as what it could fetch (the 26-week result of the scorecard).

| | Booking early | Swaps and returns |
| --- | --- | --- |
| Shops where nothing changed | 7 | 7 |
| Shops that earned more, and less | 6 and 3 | 7 and 2 |
| From worst to best | 1.2 points less to 2.5 more | 0.3 points less to 3.4 more |
| The same with every pair counted at cost | 7 more, 2 less | 1 more, 9 less |

- **Brands were asked 111 times** (one shoe or more, one brand, one evening) and agreed 71 times. 1,406 pairs went back, for credits of 55,758 dollars.
- **A swap is no present.** By cost it is a small loss in 9 shops of 10: the fee, and credit that is not used yet when the year ends, which the scorecard counts as nothing. Of the 55,758 dollars 41,607 had come off a bill by then. 14,040 dollars were only agreed to in the last 60 days. It helps because the shoes would hardly have sold.
- **Part of a change is chance.** One order that differs moves everything that comes after, so a shop that earned more did not earn it by the discount alone. 16 shops are too few to say that either setting makes shops richer.

## What the Mac has to do to connect it (1 to 6 and 8 to 10 are done or in the patch. 7 waits for an owner who changes a booking)

1. **A setting for each,** off by default: `closeouts`, `booking_discount`, `swaps`. `booking_discount` needs `season_orders`. Returns can go with swaps. They need `supplier_credit` only if a late payer is to lose them: without it pass "credit".
2. **`offer_habits(seed, supplier_id)`** and **`deal_habits(seed, store_id)`** go into the hidden record of the run.
3. **Closeouts, every evening:** `closeouts_open(...)` for each brand of the shop. An offer is shown once, so note what was taken. `closeout_style(...)` picks among the shoes the caller gives it. **Give it shoes whose season is over or which the brand has stopped, by what is known today.** Choosing by the hidden appeal of a shoe is right for the brand, but never by what will sell later. Then `closeout_sizes(...)`, sizes from small to large.
4. **`closeout_orders(...)` gets what the owner BELIEVES they sell in a week,** from the same place as their other orders, and the money left after the usual orders. It must never get the true demand.
5. **The offers are things an owner sees,** so they need an observed table: brand, shoe, sizes left, price, deadline, and whether it was taken. The adviser and later the product need the refused ones as well.
6. **Booking:** `booking_offer(habits, starts, book_of(...).closes_days)`, then `fill_up_to(...)` on the sum of the evening's orders for one brand, then `booked_step(...)`. `with_percent_off(...)` gives the price of each line. **`Terms` has no days to pay:** `Step.net_days` has to reach the billing, and None means as always.
   A booking has to be what the whole season costs with one brand. If its lines go out on several evenings, the step is worked out from all of them.
7. **If units are cancelled** (`asks_for_time`, late orders), ask `still_discounted(...)`. Units that the BRAND cancels do not count.
8. **Swap:** `swap_answer(...)`, then `swap_deal(...)`. The goods leave the stock, and the credit goes off the bill of the new order, only once that order is at least `must_order_cents`. No money comes back.
9. **Return:** `return_credit(...)` for each unsold pair. A credit on the brand's account, not cash.
10. **Pairs from a closeout go neither back nor into a swap.** That is our assumption, so the caller keeps a note of them.

**To look at once it is on:** a shop that takes every closeout should end up with more end sizes and less money for what sells. If closeouts only ever help, something is wrong.
