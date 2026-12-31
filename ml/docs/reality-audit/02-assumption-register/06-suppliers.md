# Register part 06: suppliers

Prefix in this part: **SUP** (who the shop buys from, what is agreed, when boxes come, what a supplier has to sell, and its bills).

How to read an entry is in `00-README.md`. File paths are under `ml/src/jambo_ml/simulate/`. How the *owner* decides what to order is in part 05 (OWN). How bills are paid, and what happens when the money runs out, is in part 07 (FIN). How a box is typed into the stock record, and typing mistakes, is in part 08 (REC).

Two kinds of numbers are quoted here:

- **"In the 128 shops"** means the 128 audited shops, built in memory and read, not run (`checks/dump_owner.py`, `checks/sum5.py`). These are the settings each supplier was given. Between them the 128 shops buy from 1,041 different suppliers.
- **"In nine shops run"** means nine of those shops taken through all 480 days for this audit (`checks/run_few.py`, `checks/sum6.py`, `checks/sum7.py`): shops 42/0, 42/1, 42/6, 7/1, 7/12, 11/3, 11/20, 23/5 and 23/17. Nine shops are an illustration, not a measurement of all 128. Between them they placed 30,163 order lines for 202,960 units and received 23,973 supplier bills.

---

## The short version

A supplier here is **a brand with a fixed character**. It draws about thirty-five hidden numbers once (how long it promises, how often it is late, how often it bills wrongly, how patient it is with a late payer) and behaves that way with every shop, for the whole run. The shop is told only two things when it orders: the price and the promised day. Everything else it has to learn from what turns up.

What happens to an order, in order:

1. The owner decides to order (part 05). If the order is below the brand's smallest order, the owner fills it up or leaves it for another evening (SUP-008 to SUP-010).
2. The supplier either says "none left" within one to five days (SUP-022, SUP-023), or silently makes a plan: one box for everything ordered that evening (SUP-012), on a promised day that may slip (SUP-014 to SUP-017), with some sizes short (SUP-018) and occasionally nothing at all (SUP-019).
3. The box arrives in the morning with a bill (SUP-025), which may be wrong (SUP-026).
4. The owner pays on the due day if there is money (part 07). A supplier paid very late asks for cash on delivery and then stops sending (SUP-030).

In nine shops run, of every 100 order lines: about 42 arrived on the promised day, 25 early, 17 up to two weeks late, 2 later than that, and 15 never arrived at all. Of those 15, the owner gave up waiting for about 7, the supplier had none left for about 6, and the supplier simply never sent about 2.

**Much of the "early" and "on the day" pattern is an artefact of weekends** (SUP-013), and the founders' own estimate was applied to how often boxes are late (SUP-014). Nearly every other number in this part is the builders' own choice.

---

## Who suppliers are

### SUP-001 · A supplier is a brand, the same for every shop it sells to

- **Assumes:** "Supplier" and "brand" are one thing. A brand has one character, and treats a tiny shop and a big shop identically.
- **How it works:** Each supplier's habits are drawn from its name and the batch number only, never from the shop. Shops of one batch that share a supplier therefore see the same lead time, the same lateness, the same billing mistakes and the same bad spells (SUP-017). Four things are the shop's own: the pack size it is allowed (SUP-005), its carton terms (SUP-007), how much it is expected to buy (which sets its credit limit, SUP-029), and its own cost prices (part 04).
- **Numbers:** In the 128 shops: 1,041 different suppliers (212, 268, 287 and 274 in the four batches) and 1,631 shop-and-supplier pairs. 606 suppliers sell to one shop only; 435 sell to two to five shops. Shops in different batches never share a supplier.
- **Variation:** By supplier. Not by shop, region, size of account or length of relationship.
- **Over time:** Fixed (SUP-003).
- **Basis:** Structural. The sharing across shops is deliberate (`audit/dice.py` lists it under "what stores share on purpose").
- **Where:** `world/supplier_habits.py` · `supplier_habits`; `world/supplier_kinds.py` · `supplier_kind`; `assembly_back_office.py` · `WorldBackOffice.__post_init__` (`habits_of`, `suppliers`).
- **Example:** "supplier-114" promises nine days to every shop it sells to in batch 42, and is late for all of them in the same fortnights.
- **May be unrealistic:** Brands treat accounts very differently: a large or long-standing account gets stock first, better terms and warnings; a new small account gets minimums and prepayment. A real shop also buys some brands through a distributor with different terms from the brand itself.
- **Cannot represent:** Distributors and wholesalers, a sales rep, account tiers, a brand favouring big accounts when stock is short, a relationship that improves or sours for reasons other than late payment (SUP-030).
- **If wrong, affects:** Any advice that depends on how *this* shop is treated by a brand, as opposed to how the brand behaves on average.
- **Validate:** Medium.
- **Ask:** "Do your brands treat you the same as bigger shops? Where do you notice a difference: stock, terms, delivery, minimums?"
- **Status:** Active.

### SUP-002 · Brands come in three kinds: established, small and badly run

- **Assumes:** A little over half of brands are established and reliable, four in ten are small and less reliable, and one in twenty is badly run.
- **How it works:** Each brand draws its kind. For established and small brands the simulator first draws the *totals* (how many boxes are late, how many of those by more than two weeks, how much never comes, how many boxes are short) from that kind's range, then shares the totals out among the brand's separate causes of trouble. A badly run brand keeps its raw habits, which are worse on every count. The kind changes delivery only. Lead time, pack, payment terms, billing mistakes and how often a brand is early do not depend on the kind.
- **Numbers:** Shares: established 55%, small 40%, badly run 5%. In the 128 shops: 575 established, 430 small, 36 badly run. The ranges for each kind are in SUP-014, SUP-018 and SUP-019.
- **Variation:** By brand.
- **Over time:** Fixed.
- **Basis:** Founder: estimate, for the middle of the lateness ranges (Ishnoor, 30 December 2026, "of 10 boxes"; he called the earlier version something that "only fits a crisis year or a disorganized vendor"). The 55/40/5 split and the width of every range are engineering judgement.
- **Where:** `world/supplier_kinds.py` · `KINDS`, `supplier_kind`, `shared_out`; reasons in `ml/docs/world/SUPPLIER-KINDS.md`.
- **Example:** In shop 42/1, four of six suppliers are established and two are small.
- **May be unrealistic:** The kind is unrelated to anything else about the brand: an "established" brand is not dearer, does not have larger minimums, longer lead times or stricter payment terms, and is not a bigger share of the shop's range. In life these go together.
- **Cannot represent:** A brand's size or fame, a kind that customers care about, a link between a brand's reliability and its price or terms.
- **If wrong, affects:** How much safety stock an adviser should suggest per brand, and whether "this brand is unreliable" can be learned from a shop's history.
- **Validate:** Medium. The split between kinds has no source.
- **Ask:** "Of your suppliers, how many would you call dependable, how many hit-and-miss, and how many a constant problem?"
- **Status:** Active.

### SUP-003 · A supplier never changes during the run

- **Assumes:** A brand's habits on day 480 are those of day 1. No brand gets better or worse, goes out of business, is bought, changes its terms or its minimums.
- **How it works:** Every habit is drawn once. The only things about a supplier that move with time are its price list (PRC-006), which sizes it happens to have (SUP-022), which shoes it stops making (SUP-023), and whether it still gives this shop credit (SUP-030).
- **Numbers:** None.
- **Variation:** None over time.
- **Over time:** Fixed by construction.
- **Basis:** Structural.
- **Where:** `world/supplier_habits.py` · `supplier_habits` (cached per supplier); no code changes a habit after the draw.
- **Example:** A brand that is late with one box in three in January 2026 is late with one box in three in April 2027.
- **May be unrealistic:** Sixteen months is long enough for a brand to change warehouse, raise its minimum, tighten credit across the board, or fail.
- **Cannot represent:** A supplier going bust with orders outstanding, a brand ending its dealings with the shop, a new brand appearing, terms renegotiated after a good year.
- **If wrong, affects:** A model would learn that a supplier's past is a perfect guide to its future, which flatters any "supplier reliability" feature.
- **Validate:** Medium.
- **Ask:** "In the last two years, which suppliers changed how they deal with you, and how? Did any disappear?"
- **Status:** Active (as an absence of change).

---

## What is agreed

### SUP-004 · Each supplier promises one fixed wait, between 3 and 45 days

- **Assumes:** A brand quotes the same number of days for every order: any style, any quantity, any time of year.
- **How it works:** The promised day is the order day plus the supplier's lead days. It is the only delivery information the owner ever gets (SUP-020). Orders sent months ahead for a season work differently (OWN-023, SUP-011).
- **Numbers:** 3 to 45 days, with short waits likelier (drawn evenly on a ratio scale). In the 128 shops: a tenth of suppliers promise 4 days or less, the middle one 11, a quarter 21 or more, a tenth 34 or more.
- **Variation:** By supplier.
- **Over time:** Fixed. No season, no "busy period".
- **Basis:** Engineering judgement ("OUR ASSUMPTION, chosen to be wide").
- **Where:** `world/supplier_habits.py` · `HABIT_RANGES["lead_days"]`; `world/supply.py` · `Order.promised`.
- **Example:** An order placed on Monday 2 March with an 11-day supplier is promised for Friday 13 March.
- **May be unrealistic:** An in-stock fill-in from a domestic warehouse (days) and a make-to-order or import order (months) have the same wait here. A promised day can fall on a Sunday or a public holiday, because the promise ignores the calendar (SUP-013). Lead times do not lengthen before Christmas or back-to-school.
- **Cannot represent:** Different waits for stocked and non-stocked styles, rush orders, paying for faster shipping, a supplier quoting a longer wait when it is busy.
- **If wrong, affects:** Reorder timing and safety stock, which are the core of a replenishment recommendation.
- **Validate:** High.
- **Ask:** "For your main brands, how long from placing a fill-in order to the box arriving? Is it the same for every style and all year?"
- **Status:** Active.

### SUP-005 · Goods are sold in packs of a single size, and a small shop gets the pack cut down, mostly to single pairs

- **Assumes:** A supplier sells each size separately in packs of 1 to 12 units, and will break the pack for a shop that is too small to take it.
- **How it works:** Each supplier draws its usual pack. For each shop, one "pack limit" is worked out on day one: the smaller of (a) the shop's average opening stock per size and (b) how many of every size it could afford with its opening cash (an early planning figure, not the day-one bank balance of FIN-002). The supplier's pack for that shop is then cut to the largest divisor of its usual pack that is no bigger than the limit. The smallest order of a size is one pack. The limit is fixed for the run.
- **Numbers:** Usual pack: 1 to 12, every value equally likely. In the 128 shops: the pack limit is 1 in 46 shops, 2 in 18, 3 in 13, and above 12 in 18 shops. Of the 1,631 shop-and-supplier pairs, 1,076 get a smaller pack than the supplier's usual one, and **868 (53%) end up buying single units**.
- **Variation:** By supplier (usual pack) and by shop (limit).
- **Over time:** Fixed.
- **Basis:** Engineering judgement. The cutting-down rule was added so that a small shop could afford to reorder at all (`ml/docs/world/SUPPLIERS.md`).
- **Where:** `world/suppliers.py` · `supplier_terms`, `opening_pack_limit`; `world/supplier_habits.py` · `HABIT_RANGES["pack"]`.
- **Example:** A supplier whose usual pack is 12 sells in sixes to a shop with a limit of 7 (6 is the largest divisor of 12 not above 7), and in single pairs to a shop with a limit of 1.
- **May be unrealistic:** A pack of twelve pairs *all in size 9* is not how footwear is sold. Real case packs are a size run (one 7, two 8s, three 9s and so on), which is what "cartons" are here (SUP-007), and those are almost never chosen. So in practice every owner here picks sizes one by one, which is closer to an "at-once, open stock" programme than to pre-pack buying. The pack bears no relation to the price or kind of goods.
- **Cannot represent:** Pre-packed size runs as the normal way to buy, a supplier refusing to break a case, a surcharge for broken cases, different pack rules for different styles of one brand.
- **If wrong, affects:** The size curve of what a shop receives, and so stockouts by size, which is the heart of a size-level recommendation.
- **Validate:** High.
- **Ask:** "When you reorder, can you order any sizes you like, one pair at a time? Or do some brands make you take a full case with a set mix of sizes?"
- **Status:** Active.

### SUP-006 · The cost price is the list price, with one small exception for cartons

- **Assumes:** Nobody negotiates. There is no discount for ordering early, ordering a lot, or paying fast.
- **How it works:** An order by the piece costs units times the list cost of that day (PRC-007). The single exception in the code is the price break on cartons (SUP-007), which is rarely reached.
- **Numbers:** None for orders by the piece.
- **Variation:** None.
- **Over time:** Only the brand's price rises (PRC-006).
- **Basis:** Structural.
- **Where:** `world/suppliers.py` · `SupplierTerms.at_cost`; `world/cartons.py` · `CartonQuote.unit_cents`.
- **Example:** Twelve pairs cost exactly twelve times one pair.
- **May be unrealistic:** See PRC-007: independents live on terms.
- **Cannot represent:** See PRC-007.
- **If wrong, affects:** See PRC-007.
- **Validate:** Medium.
- **Ask:** Asked under PRC-007.
- **Status:** Absent (discounts by the piece); Active (carton breaks, SUP-007).

### SUP-007 · Every supplier also offers a fixed mixed-size carton, which owners take only when it costs nothing extra

- **Assumes:** For each style and colour a supplier offers a carton with a set number of each size. Some suppliers give a price break for many cartons. An owner swaps to a carton only if it is no dearer than the single sizes it replaces.
- **How it works:** The carton for a style and colour holds 1, 2 or 3 units of every size the shop lists (1 is twice as likely as 2 or 3), including sizes the owner did not want. Each shop-and-supplier pair draws a minimum number of cartons, a price-break ladder and its own days to pay, separately from the supplier's ordinary terms. In the evening, after deciding what to order, an owner who is ordering **two or more sizes of one style and colour** asks what the smallest number of cartons covering those needs would cost. If an affordable carton quote costs no more than the ordinary lines, it replaces them. A carton travels as one box of its own (it does not join the evening's box, SUP-012, and does not avoid weekends, SUP-013).
- **Numbers:** Minimum cartons: 1, 2 or 3, equally likely. Price breaks: none (a third of pairs), or 5% off from 4 cartons and 10% off from 8, or 10% off from 6 cartons and 15% off from 12. Days to pay for cartons: 0, 15, 30 or 60, equally likely. In the 128 shops, all 1,631 shop-and-supplier pairs have a carton offer; 553 have a minimum of one carton, 543 have no price break. **In four shops run with a counter (`checks/count_cartons.py`: shops 42/0, 42/6, 7/1, 23/5), owners took a carton 6 times, all in one shop, for 126 units, against 9,190 order lines and 61,766 units bought by the piece (0.2% of units).** Five of the six had a price break.
- **Variation:** By shop and supplier (terms), by item (mix of sizes).
- **Over time:** Fixed.
- **Basis:** Engineering judgement. The owner's rule is marked interim in the code ("the price is all it compares").
- **Where:** `world/cartons.py` · `carton_offer`, `CartonOffer.cover`, `compare_tiers`; `assembly_buying_rules.py` · `cartons_instead`, `CARTON_RULE`; `assembly_back_office.py` · `_ask_for_cartons`, `_place_cartons`; `world/carton_habits.py`.
- **Example:** An owner wants 2 pairs of size 8 and 2 of size 9. The carton holds one each of seven sizes, minimum two cartons: 14 pairs against the 4 wanted. It is dearer, so the owner orders the two sizes by the piece.
- **May be unrealistic:** The rule runs backwards from life. A real carton is usually the *only* way to buy a style, or clearly cheaper per pair, and the owner accepts the unwanted sizes as the price of getting the wanted ones. Here it is an optional extra that must beat open-stock buying on total cost, so it nearly never wins. The carton's days to pay are unrelated to the same supplier's ordinary days to pay.
- **Cannot represent:** Brands that sell only by the case, the unwanted "fringe" sizes that pre-packs push into a shop (a main real-world cause of odd-size leftovers), choosing between several case mixes.
- **If wrong, affects:** Size-level overstock. A world where pre-packs are common has far more unwanted end sizes on the shelf than this one.
- **Validate:** High, together with SUP-005.
- **Ask:** "What share of your buying is in pre-packed cases with a fixed size mix, and what share is pick-your-own sizes?"
- **Status:** Active (the offer); very rarely taken.

### SUP-008 · Four brands in five have a smallest order, between $100 and $1,000

- **Assumes:** Most brands will not send an order below a set sum. The sum is known to every owner.
- **How it works:** Each brand draws whether it has a smallest order and how much. In the evening, everything the owner wants from that brand is added up at cost. If it is below the sum, SUP-010 applies. The amount is in the shop's own currency with no conversion (SHOP-003).
- **Numbers:** No smallest order: 20% of brands. Others: $100 to $1,000 in whole tens, with half as likely as double. In the 128 shops: 202 of 1,041 brands have none; of the rest, a quarter want $180 or less, the middle one $330, a quarter $580 or more.
- **Variation:** By brand. Not by shop.
- **Over time:** Fixed.
- **Basis:** Founder: estimate (Ishnoor, 29 December 2026, for both founders: "100 to 150 dollars at small brands and about 500 at others"). The 20% with none and the upper end are engineering judgement.
- **Where:** `world/smallest_order.py` · `NO_SUM`, `SUM_DOLLARS`, `smallest_order`; reasons in `ml/docs/world/SMALLEST-ORDER.md`.
- **Example:** A brand with a $330 minimum will not send two pairs costing $90.
- **May be unrealistic:** The smallest order has nothing to do with the brand's kind (SUP-002) or its prices: a brand selling $20 sandals can want $1,000. A real minimum is often waived for a fill-in on a style the shop already carries, or replaced by a small-order freight charge.
- **Cannot represent:** A freight charge below a threshold instead of a refusal, free freight above a threshold, a higher first order for a new account (the founders mentioned "250 dollars and 150 after that"; the builders' paper notes it was left out).
- **If wrong, affects:** How often a small shop cannot get a fill-in, and so its stockouts on proven sellers.
- **Validate:** Medium.
- **Ask:** "Which of your brands have a minimum order, and how much? Do they enforce it on a quick fill-in?"
- **Status:** Active.

### SUP-009 · Half of brands want a minimum number of pairs of a style the shop is buying for the first time

- **Assumes:** For a style the shop has never ordered, half of brands want at least so many pairs across its sizes.
- **How it works:** "New" means nothing of that style was ever ordered by this shop. The pairs wanted are counted across all sizes and colours of the style on tonight's order. A refill of a style the shop already has is never subject to it. A shop that is not a clothing shop gets the "pairs" numbers, and a clothing shop gets the "pieces" numbers, from every brand.
- **Numbers:** No such rule: 50% of brands. Of the others, four in five want 6 to 12 pairs and one in five ("larger brands") 24 to 36. Clothing: 5 to 24 pieces. In the 128 shops: 535 of 1,041 brands want none; the middle one of the rest wants 11.
- **Variation:** By brand, and by whether the shop sells clothing.
- **Over time:** Fixed.
- **Basis:** Founder: estimate (same answer as SUP-008: "6 to 12 pairs a style at established ones and 24 to 36 at larger ones, and 5 to 24 pieces a style of clothes"). The 50% with none and the one-in-five "larger" share are engineering judgement.
- **Where:** `world/smallest_order.py` · `NO_PAIRS`, `LARGER_BRAND`, `PAIRS`, `PAIRS_LARGER`, `PIECES`.
- **Example:** A brand wants 12 pairs of a new style. The owner's own sums say 7. See SUP-010 for what happens.
- **May be unrealistic:** "Larger brand" here is a second, separate coin toss, unrelated to the "established" kind of SUP-002, so a "small" brand can demand 36 pairs. The founders linked the two.
- **Cannot represent:** A minimum per colour, a minimum number of styles per season, a brand that requires its whole "core" line to be carried.
- **If wrong, affects:** The depth of first buys in small shops, and so how much money a new style ties up.
- **Validate:** Medium.
- **Ask:** "When you take a style for the first time, what is the least a brand lets you buy? Per colour or per style?"
- **Status:** Active.

### SUP-010 · An owner whose order is too small adds more up to a personal limit, or else waits

- **Assumes:** Faced with a brand's minimum, an owner pads the order with goods they will need soon, if that does not take too much extra. Otherwise nothing is sent to that brand tonight and the owner tries again another evening.
- **How it works:** Each owner has two personal numbers. The most they will add to one brand's order is the larger of (a) a share of what they needed anyway and (b) so many weeks of what the shop sells of that brand, at cost, and never more than tonight's free money. For a new style short of pairs, packs are added size by size, the most-wanted size first. For a sum that is short, packs are added of whatever of that brand will run out soonest. If the limit is not enough, the whole of that brand's order waits. The same test is made the next evening the owner looks, with no memory and no growing urgency.
- **Numbers:** Share of own need: 0 to 100% (middle of the 128 owners 55%). Weeks of the brand's sales: 4 to 26 (middle 13.5). In nine shops run: an item was held back as "too small an order" on 2,249 item-evenings, in seven of the nine shops. In shops 42/1 and 23/17, 331 of 795 such evenings were for too few pairs of a new style; in the other shops every one was for too small a sum.
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/smallest_order.py` · `takes_more`, `large_enough`, `_in_turn`, `_filled_up`; `assembly_back_office.py` · `_as_large_as_the_brands_want`.
- **Example:** The owner needs $90 from a brand with a $330 minimum. Their limit is 55% of the need ($50) or 13.5 weeks of that brand's sales ($400), so up to $400 extra. They add $240 of the brand's best sellers and send $330.
- **May be unrealistic:** Real owners handle a minimum by *timing*: they keep a running list per brand and send it when it is big enough, or when the rep visits. Here the owner re-decides from scratch each evening. An item can wait indefinitely for an order that never grows, with no rule that eventually gives in or drops the brand.
- **Cannot represent:** A standing "wish list" per brand, splitting an order with another shop, phoning to ask for an exception.
- **If wrong, affects:** Overbuying to reach minimums (a real and costly habit), and how long a small shop stays out of a size.
- **Validate:** Medium.
- **Ask:** "When you need two pairs and the brand's minimum is $300, what do you do?"
- **Status:** Active.

### SUP-011 · Four brands in five take orders for a season months ahead

- **Assumes:** Most brands have an order book for each season that closes four to eight months before it. The rest sell from stock only.
- **How it works:** Described under the owner's side in OWN-023. Each brand draws whether it has a book, how many days before a season it closes, and how many days before that it is shown. An order placed in the book is promised for shortly before the season and is refused only if the shoe has been stopped (SUP-024).
- **Numbers:** No book: 20% of brands (200 of 1,041 in the 128 shops). Book closes 120 to 240 days before the season (middle 178). Shown 14 to 45 days before it closes (middle 29).
- **Variation:** By brand. The same day for every shop of the brand.
- **Over time:** Fixed.
- **Basis:** Founder: estimate for the 4 to 8 months (Ishnoor, 29 December 2026). The share with no book and the showing window are engineering judgement.
- **Where:** `world/season_orders.py`; reasons in `ml/docs/world/SEASON-ORDERS.md`.
- **Example:** A brand's book for a season starting 1 September closes on about 6 March.
- **May be unrealistic:** No deposit, no discount for ordering early, no penalty for cancelling a pre-season order, and the brand always delivers a book order if the shoe is still made.
- **Cannot represent:** Trade shows and showroom appointments, a rep's advice, a brand cutting ("allocating") book orders it cannot fill in full.
- **If wrong, affects:** Pre-season buying advice.
- **Validate:** Medium (asked under OWN-023).
- **Ask:** Asked under OWN-023.
- **Status:** Active.

---

## When boxes come

### SUP-012 · Everything ordered from one supplier on one evening travels in one box

- **Assumes:** A supplier packs one box per shop per order evening. If anything is missing, one later box brings the rest. Some suppliers send a few lines separately, from another warehouse.
- **How it works:** Whether the box is early, on time or late is decided once for the box, so its sizes arrive together. Each supplier draws whether it ever ships lines apart and, if so, what share. A line sent apart has its own timing. The box that brings missing units (SUP-018) is also one box, at one later date.
- **Numbers:** 40% of suppliers send nothing apart (412 of 1,041 in the 128 shops). The others send 2% to 40% of lines apart (middle 22%). In nine shops run: 30,163 order lines went out as 3,780 supplier-evenings, about eight lines each.
- **Variation:** By supplier.
- **Over time:** Fixed.
- **Basis:** Engineering judgement. Added because, before it, "an order of ten sizes arrives on three or four days, a week or more apart" (`world/shipments.py`).
- **Where:** `world/shipments.py` · `ALL_IN_ONE`, `APART`, `ships`, `shipped`, `_days`; `world/network.py` · `deliveries`.
- **Example:** On Tuesday evening an owner orders nine sizes across three styles from one brand. All nine lines arrive on the same morning.
- **May be unrealistic:** Orders placed on two consecutive evenings are always two boxes with independent luck, where a real warehouse would often combine them. A large order is never split into several cartons arriving on different days.
- **Cannot represent:** Consolidated shipments across evenings, multi-carton shipments that arrive piecemeal, a carrier losing one carton of several.
- **If wrong, affects:** How lumpy receiving is, and the day-to-day pattern of stock arriving.
- **Validate:** Low.
- **Ask:** "When you place one order with a brand, does it usually arrive as one delivery?"
- **Status:** Active.

### SUP-013 · Most suppliers bring nothing at the weekend, but nobody allows for holidays or the shop's day off

- **Assumes:** Six suppliers in ten deliver Monday to Friday, three in ten Monday to Saturday, one in ten any day. A box due on a day without deliveries comes on the nearest delivery day, before or after.
- **How it works:** The *promise* ignores the calendar: it is the order day plus the lead time, even if that is a Sunday. The box is then moved to the nearest day its supplier delivers (the later one if two are equally near, and never on or before the order day). So a Saturday promise from a weekday-only supplier arrives on Friday and counts as "early", and a Sunday promise arrives on Monday and counts as "late". The rule knows weekdays only. Public holidays, the shop's weekly day off and days the shop is shut are not considered: the box is booked in on that morning anyway (RUN-008). Cartons (SUP-007) skip the weekday rule altogether.
- **Numbers:** No Saturday or Sunday: 60% of suppliers (628 of 1,041). No Sunday: 30% (307). Any day: 10% (106). In nine shops run: 26% of order lines (7,974 of 30,163) were promised for a day on which their supplier delivers nothing. **59% of all "early" lines (4,431 of 7,457) and 48% of all "late" lines (2,670 of 5,604) are this effect**, nearly all by one or two days. In eight of the nine shops, boxes arrived on days the shop was shut: 370 delivery lines in all. Three of the shops received boxes on Sundays (595, 810 and 122 lines).
- **Variation:** By supplier.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/shipments.py` · `NO_BOX_ON`, `on_a_box_day`; `world/supply.py` · `Order.promised`; `checks/sum8.py` for the counts.
- **Example:** An order placed on a Wednesday with a 10-day supplier is promised for a Saturday and arrives the Friday before. The record shows it "one day early".
- **May be unrealistic:** A real brand quotes a ship window or a business-day date, not a Sunday. Because so many promises fall on weekends, a large part of the "early or late by a day" pattern in the data is arithmetic and not supplier behaviour. A model could learn it exactly from the weekday of the promise. Boxes on Christmas Day or on the shop's closed day do not happen in life.
- **Cannot represent:** Business-day lead times, carrier holidays, a missed delivery attempt at a shut shop, a shop that receives only on certain weekdays.
- **If wrong, affects:** Any measure of "supplier punctuality" built from this data, and features that use the promised date.
- **Validate:** Medium.
- **Ask:** "Do your suppliers give you an exact date or a window? Which days of the week do deliveries actually arrive?"
- **Status:** Active.

### SUP-014 · How often a box is late depends on the kind of brand

- **Assumes:** An established brand is late with 5% to 26% of its boxes, a small brand with 14% to 44%, a badly run brand with more.
- **How it works:** For established and small brands the share of late boxes is drawn first, as one total for all causes. It is then split between the brand's own lateness and its "bad fortnights" (SUP-017) in the proportion the brand's raw habits had. For a badly run brand the raw habits stand: its own lateness of 5% to 50% of boxes, with bad fortnights on top. Lateness is decided per box (SUP-012).
- **Numbers:** In the 128 shops, share of boxes late from all causes: established 5% to 26% (middle 16%); small 14% to 44% (middle 31%); badly run 13% to 60% (middle 40%). In nine shops run, with the weekend effect of SUP-013 taken out, about 11% of the lines that arrived were late and about 12% early.
- **Variation:** By brand.
- **Over time:** Fixed. Lateness does not depend on the season, on the size of the order or on how busy the brand is.
- **Basis:** Founder: estimate for the middle (Ishnoor, 30 December 2026: established brands 8 to 9 boxes in 10 by the promised day, smaller and seasonal brands 6.5 to 7.5). The width "on both sides" is engineering judgement.
- **Where:** `world/supplier_kinds.py` · `LATE`, `supplier_kind`, `shared_out`; `world/shipments.py` · `_days`.
- **Example:** A small brand drew 31%. Of 100 boxes it sends, about 31 arrive after the promised day.
- **May be unrealistic:** Lateness is pure chance per box. In life it clusters: late at peak season, late for a hot style, late for small accounts first. The only clustering here is the bad fortnight (SUP-017).
- **Cannot represent:** Lateness that depends on what was ordered or when, a brand that is always late with new-season deliveries, late because the shop is on credit hold.
- **If wrong, affects:** Safety-stock and "order earlier" advice.
- **Validate:** High.
- **Ask:** "Out of ten deliveries from a typical brand, how many arrive after the date you were given? Is that worse at certain times of year?"
- **Status:** Active.

### SUP-015 · A late box is usually a few days late and now and then weeks late

- **Assumes:** How late a late box is follows a "mostly short, occasionally very long" pattern, with the brand's own average.
- **How it works:** Each late box draws its delay from a curve where short delays are commonest and each extra day is a little less likely (an exponential curve, cut off at 120 days). For established and small brands the average is set so that a drawn share of late boxes are more than two weeks late.
- **Numbers:** Share of late boxes that are over two weeks late: established 12% to 40%, small 22% to 50%. Resulting average delay of a brand's own late boxes, in the 128 shops: established 2 to 16 days (middle 6.8), small 2 to 20 (middle 9.9), badly run 4 to 24 (middle 11.7).
- **Variation:** By brand, then by box.
- **Over time:** Fixed.
- **Basis:** Founder: estimate for the middle (same answer as SUP-014: of 10 boxes, 0.2 to 0.6 over two weeks late for established brands and 0.8 to 1.3 for smaller ones). The shape of the curve is engineering judgement.
- **Where:** `world/supplier_kinds.py` · `VERY_LATE`, `_late_days`; `world/supplier_habits.py` · `tail_days`.
- **Example:** A brand averaging seven days late: half its late boxes are under five days late, about one in eight is over two weeks late.
- **May be unrealistic:** Real delays come in recognisable lumps (a missed weekly truck, a container a month late), not a smooth curve. In nine shops run few lines arrived more than two weeks late (2%) because most owners had cancelled by then (OWN-033).
- **Cannot represent:** Delays in whole weeks, a revised date given by the supplier.
- **If wrong, affects:** How much a late order hurts, and when to give up on it.
- **Validate:** Medium.
- **Ask:** "When a delivery is late, how late is typical? What is the worst you have had in the last year?"
- **Status:** Active.

### SUP-016 · Up to a quarter of boxes come early

- **Assumes:** Each supplier sends some share of its boxes one to seven days before the promised day.
- **How it works:** A box that is not late is early with the supplier's own chance, by 1 day up to the supplier's own most (1 to 7). Never earlier than the day after the order. The kind of brand does not change this.
- **Numbers:** Share early: 0% to 25% by supplier (middle 12%). Most days early: 1 to 7 (middle 4).
- **Variation:** By supplier.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/supplier_habits.py` · `HABIT_RANGES["early_probability"]`, `["early_days_most"]`; `world/shipments.py` · `_days`.
- **Example:** A box promised for the 20th arrives on the 17th.
- **May be unrealistic:** Plausible in kind. An early box also brings its bill early, which matters for a shop short of cash; that link is real and is kept here (SUP-025).
- **Cannot represent:** A pre-season order shipped a month early to clear the brand's warehouse.
- **If wrong, affects:** Little.
- **Validate:** Low.
- **Ask:** "Do deliveries ever come earlier than promised? Is that a problem?"
- **Status:** Active.

### SUP-017 · A supplier has bad fortnights, which hit all its shops at once

- **Assumes:** Now and then a brand has two weeks in which everything it should have delivered is held up, and some of it is cancelled.
- **How it works:** The calendar is cut into fixed 14-day blocks. Each block is "bad" for a supplier with that supplier's chance. Every box promised in a bad block is held for a number of days: one number for the block (3 to 35), multiplied by a factor of 0.25 to 1.75 for each box so that one late box does not reveal the others exactly. Each line promised in a bad block is also cancelled with the supplier's own chance. This is the only thing in the simulator that makes two shops' deliveries go wrong together.
- **Numbers:** Chance that a fortnight is bad, in the 128 shops: established 0% to 21% (middle 5%); small 0% to 36% (middle 10%); badly run 0% to 30% (middle 13%). Chance a line in a bad fortnight is cancelled: middle 4%, 7% and 17%.
- **Variation:** By supplier and fortnight.
- **Over time:** Random blocks, with no memory: a bad fortnight says nothing about the next.
- **Basis:** Engineering judgement.
- **Where:** `world/network.py` · `disruption`, `deliveries`, `_lost_to`; `world/shipments.py` · `_days` (the hold).
- **Example:** A brand has a bad fortnight from 9 to 22 March with a hold of 20 days. One shop's box promised for the 12th comes 11 days late, another shop's box 28 days late, and a few lines never come.
- **May be unrealistic:** The blocks are the same fixed two weeks for every supplier, and trouble starts and stops cleanly at their edges. There is no trouble that hits *all* suppliers together (a port strike, a carrier failure, a bad winter), which is the kind that hurts a shop most.
- **Cannot represent:** Industry-wide disruption, a long decline, a factory closure.
- **If wrong, affects:** Whether deliveries of different orders from one brand fail together, which matters for how much buffer to hold per brand.
- **Validate:** Low.
- **Ask:** "Do a brand's problems come in spells? Do several brands ever go wrong at the same time?"
- **Status:** Active.

### SUP-018 · Some boxes arrive short, and the missing pairs follow later or never

- **Assumes:** In a share of boxes something is missing. For each affected size, part comes now and the rest comes in a second box, or is cancelled.
- **How it works:** One throw per box decides whether it is short. In a short box, each line of two or more units is cut with the supplier's chance: a random number from 1 to all-but-one arrive, and the rest are due in a later box whose wait has the same "mostly short, sometimes long" shape as SUP-015. With a further chance the rest never comes. **A line of a single unit can never arrive short**, so in the many shops that order single pairs (SUP-005) this happens less. For a badly run brand every box is treated as possibly short.
- **Numbers:** Share of boxes short: established 5% to 20% (middle 12%), small 10% to 35% (middle 22%). Chance that a given size in a short box is cut: 10% to 50% (middle 30%). Average wait for the rest: 2 to 25 days (middle 13.6). Chance the rest never comes: 0% to 25% (middle 12%). In nine shops run: 624 of 30,163 lines (2.1%) arrived in two boxes, and 367 lines lost part of their units for good.
- **Variation:** By supplier, box and line.
- **Over time:** Fixed.
- **Basis:** Founder: estimate for established brands ("1 to 1.5 of 10 boxes short on the core sizes", Ishnoor, 30 December 2026). Small brands and everything else: engineering judgement.
- **Where:** `world/supplier_kinds.py` · `SHORT`, `SHORT_SIZES`; `world/shipments.py` · `shipped`; `world/supplier_habits.py` · `rest_days`, `rest_never_probability`.
- **Example:** Six pairs of size 9 were ordered. Four arrive with the box; two follow twelve days later.
- **May be unrealistic:** Which sizes are short is random. The founder's words were "short on the core sizes": in life the popular sizes are the ones that run out at the brand, which is exactly when it hurts. Here a size 12 is as likely to be short as a size 9. The shop is not told how many are still to come or when.
- **Cannot represent:** Shortage concentrated on popular sizes, a packing slip marking items "back-ordered", a substitute colour or style sent in place.
- **If wrong, affects:** Size-level stockouts after a delivery, and whether an adviser should distrust "on order" quantities.
- **Validate:** High.
- **Ask:** "When a box comes short, which sizes are usually missing? Are you told what will follow?"
- **Status:** Active.

### SUP-019 · A few orders are accepted and then never sent

- **Assumes:** A brand sometimes cancels a line without saying so in advance.
- **How it works:** For established and small brands the total share that never comes is drawn first and split between the brand's own cancellations and its bad fortnights. It is decided line by line, not box by box. The shop learns of it on the morning the box was going to arrive, as a delivery of zero with the units marked cancelled. Until then the units count as "on order" and the owner does not reorder them.
- **Numbers:** Share of ordered goods that never come, all causes, in the 128 shops: established 0% to 4% (middle 2.1%); small 0% to 9% (middle 4.7%); badly run 1% to 18% (middle 10%). In nine shops run: 609 of 30,163 lines (2.0%) were never sent with no reason given. That is separate from the 6.3% refused as "none left" (SUP-022, SUP-023) and the 6.6% the owner cancelled for lateness (OWN-033).
- **Variation:** By brand, then by line.
- **Over time:** Fixed.
- **Basis:** Founder: estimate for the middle (Ishnoor, 30 December 2026: 0.1 to 0.3 of 10 never for established brands, 0.3 to 0.6 for smaller ones).
- **Where:** `world/supplier_kinds.py` · `NEVER`; `world/shipments.py` · `shipped` (`called_off`); `world/network.py` · `_lost_to`.
- **Example:** Three pairs ordered on 1 June, promised for 12 June. On 12 June the record shows "0 received, 3 cancelled".
- **May be unrealistic:** The silent cancellation always lands exactly when the box would have come. Real cancellations come as an email at some other time, or never come and the order just hangs.
- **Cannot represent:** An order that stays open for ever with no word, a cancellation notice ahead of time.
- **If wrong, affects:** How long a shop waits before reordering something that is not coming.
- **Validate:** Medium.
- **Ask:** "How do you find out that part of an order is not coming? How long does it take?"
- **Status:** Active.

### SUP-020 · Between the order and the box, the shop is told nothing

- **Assumes:** A shop knows the promised day when it orders and nothing more until something arrives.
- **How it works:** The supplier's whole plan for an order (which day, how many, how many cancelled) is fixed on the evening of the order and kept hidden. It is revealed one delivery at a time. The single exception is the "none left" answer, which comes within one to five days (SUP-022).
- **Numbers:** None.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural. It is the builders' rule that the owner never sees the future.
- **Where:** `assembly_back_office.py` · `_place`, `_expect`, `_coming`; `observations/hidden.py` · `DeliveryPlan`.
- **Example:** A box that will be three weeks late looks, until it arrives, exactly like one that will be on time.
- **May be unrealistic:** Shops get order confirmations, ship notices, tracking numbers and "delayed" emails, and they phone the rep. A Jambo that reads the owner's inbox would know more than this owner does.
- **Cannot represent:** Confirmations, tracking, revised dates, a rep's warning.
- **If wrong, affects:** The value of any "this order looks late" alert: here it can only be built from the calendar.
- **Validate:** Medium.
- **Ask:** "After you place an order, what do you hear before it arrives? Confirmation, tracking, a changed date?"
- **Status:** Absent (any notice ahead of delivery).

### SUP-021 · No box is ever more than 120 days late

- **Assumes:** There is an upper limit to delay.
- **How it works:** A box that the separate causes would make later than 120 days is placed on a random day in the last 30 days before the limit. The rest of a short box is limited the same way.
- **Numbers:** 120 days after the promise. In nine shops run the latest first box was 83 days late.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Engineering judgement ("far enough out to be rare for every supplier").
- **Where:** `world/supply.py` · `LONGEST_DELAY_DAYS`, `LONGEST_REST_DAYS`; `world/network.py` · `_within_the_limit`; `world/shipments.py` · `_days`.
- **Example:** None needed.
- **May be unrealistic:** Harmless.
- **Cannot represent:** Nothing of note.
- **If wrong, affects:** Nothing of note.
- **Validate:** Low.
- **Ask:** None.
- **Status:** Active.

---

## What a supplier has to sell

### SUP-022 · A supplier is out of a size for part of the time between production runs

- **Assumes:** Each size of each shoe is made in runs. Some runs sell out before the next, and for a while the supplier has none of that size.
- **How it works:** For every size of every item, time is cut into cycles of 6 to 26 weeks. In each cycle, with the supplier's own chance, the run sells out, and for the last 5% to 50% of the cycle there is none. An order placed in such a gap is answered in one to five days: "none until" the first day of the next cycle. The whole line is called off. It is not kept as a back-order. The owner does not ask again before that day (OWN-034). The gaps go by the supplier, the item and the date only.
- **Numbers:** Cycle: 42 to 182 days, shorter ones likelier. Chance a run sells out: 0% to 60% by supplier (middle 29% in the 128 shops). Gap: 5% to 50% of the cycle. Averaged over all suppliers, a given size cannot be had about 8% of the time. Answer comes after 1 to 5 days. In nine shops run: 1,078 of 30,163 order lines (3.6%) were refused with a date.
- **Variation:** By supplier, item, size and cycle.
- **Over time:** Random cycles with no trend and no season.
- **Basis:** Engineering judgement ("Every number is OUR ASSUMPTION"). The builders' paper records that the founders were asked and had not answered.
- **Where:** `world/supplier_stock.py` · `RUN_DAYS`, `RUNS_OUT`, `WITHOUT`, `ANSWERS_IN_DAYS`, `none_left`, `refused`; `world/spells.py` · `spell`.
- **Example:** A size 9 is ordered on 3 May. On 6 May the brand answers "none until 20 June". The owner orders it again on or after 20 June if it is still wanted.
- **May be unrealistic:** **Whether a size is out has nothing to do with how popular it is.** In life the sizes and styles every shop wants are the ones a brand runs out of, and they run out in season. Here a slow size 12 of a poor seller is as likely to be unavailable as a size 9 of the best seller, in or out of season. Each size is out independently of its neighbours, so a brand is rarely out of a whole style. A real brand would also offer a back-order.
- **Cannot represent:** Scarcity that follows demand, back-orders, a brand's at-once stock list that the owner can check before ordering, a brand that restocks on fixed dates.
- **If wrong, affects:** The single most important supply question for a replenishment adviser: "can I get more of what is selling?" The simulator's answer is "usually yes, at random", which is kinder than life for hits and harsher for slow sellers.
- **Validate:** High.
- **Ask:** "When you try to reorder something that is selling well, how often does the brand have it? Is it different for slow items? Can you see their stock before you order?"
- **Status:** Active.

### SUP-023 · Suppliers stop making shoes, at up to 40% of their line a year, and tell nobody

- **Assumes:** Each year a supplier discontinues a share of its shoes (a style in one colour, all sizes at once). A shop finds out only when an order is refused.
- **How it works:** Each supplier draws a yearly stop rate. Each style and colour draws a hidden stop day from it, equally likely in any year after its launch. An order on or after that day is answered "not made any more" within one to five days. The owner then never orders that style and colour again (OWN-034). From the stop day customers want it less and less (DEM-016), whether or not the shop knows. The rate is the same for core and seasonal styles.
- **Numbers:** Stop rate: 0% to 40% of a supplier's shoes a year (middle 21% in the 128 shops). In the 128 shops: between 5 and 299 style-and-colours per shop are stopped during the 480 days (middle shop 50). **561 style-and-colours in 114 shops were already stopped before day one**, because the opening range was "launched" up to 180 days earlier (DEM-019); a comment in the code says this cannot happen. In nine shops run: 808 order lines (2.7%) were refused as "not made any more".
- **Variation:** By supplier, then by style and colour.
- **Over time:** A constant yearly risk. No end-of-season clear-out.
- **Basis:** Engineering judgement.
- **Where:** `world/supplier_stock.py` · `STOPS_A_YEAR`, `stops_on`, `none_left`; `assembly.py` · `_stock_settings` (the list of stopped shoes); `assembly_back_office.py` · `_read_the_answers`, `_is_given_up`.
- **Example:** A supplier with a 21% rate makes 40 shoes the shop carries. About 11 of them are stopped during the 16 months of the run.
- **May be unrealistic:** A core style (the plain black school shoe a shop reorders for years) is as likely to be stopped as a fashion colour, which is backwards. Stops happen on any day of the year and are not tied to the end of a season. Brands announce discontinuations in their catalogues and reps say so; here the shop learns only by trying to order. The owner is sold a "stopped" shoe in its opening stock in 114 shops without any sign of it.
- **Cannot represent:** A discontinued list, closeout pricing on discontinued styles (a major real opportunity), a replacement style named by the brand, core styles that run for years.
- **If wrong, affects:** How long a shop's best sellers stay available, and so the value of learning what sells. With a fifth of lines stopping each year, a shop's history goes stale quickly.
- **Validate:** High.
- **Ask:** "Of the styles you carried a year ago, how many can you still reorder? How do you find out that one is discontinued? Do your core styles change?"
- **Status:** Active.

### SUP-024 · What a supplier has never depends on what shops want, and a first buy is always available

- **Assumes:** A brand's stock is its own affair. No shop's orders, and no surge of demand, can empty it. A new style's first order, and an order placed in a season book, are "made for the store" and always available unless the shoe has been stopped.
- **How it works:** The gaps of SUP-022 and the stops of SUP-023 are fixed by dates drawn in advance. A first buy skips both tests. A season-book order is refused only if the shoe is stopped. A setting that would let a brand sell out of a seasonal hit for the rest of its season exists in the code (`seasonal_sells_out`) and is **off** in the audited set (part 09).
- **Numbers:** None.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural ("What a supplier has goes by the supplier, the item and the day alone"). The founders have said otherwise for seasonal hits (Ishnoor, 30 December 2026: of ten shops chasing a shoe that sold out early, "only 2 to 5 soon get a full run of the core sizes"); the setting built for that answer was not switched on in the 128 shops.
- **Where:** `assembly_back_office.py` · `_none_left`, `_none_this_season`; `world/hits_again.py` · `brand_has` (the unused brand side).
- **Example:** A sandal sells out everywhere in May. Every shop that reorders it gets it, subject only to the random gaps of SUP-022.
- **May be unrealistic:** This is the opposite of how fashion supply works. A hit is scarce *because* it is a hit. Combined with SUP-022 it means the simulator's owners can chase winners far more easily than real ones.
- **Cannot represent:** Allocation, a brand rationing a hit between accounts, "sold out for the season".
- **If wrong, affects:** The value of a "reorder this winner now" recommendation, which in life is often impossible to act on.
- **Validate:** High.
- **Ask:** "When something sells out early in the season, can you get more? How often, and how long does it take?"
- **Status:** Active (as an absence); the alternative is Built, off.

---

## Bills, credit and trust

### SUP-025 · The bill comes with the box, and each supplier gives between 0 and 60 days to pay

- **Assumes:** A supplier bills for what it delivered, on the day of delivery. Each supplier has one fixed number of days to pay.
- **How it works:** Each delivery of each size is billed for the units that came, at the cost agreed on the day of the order. The due day is the delivery day plus the supplier's days to pay. Units that never come are never billed. Nothing is paid when the order is placed, including orders sent months ahead for a season (OWN-023). Cartons have their own days to pay (SUP-007).
- **Numbers:** 0 to 60 days, every value equally likely. In the 128 shops: 20 of 1,041 suppliers want cash on delivery (0 days); a quarter give 15 days or less; the middle one 31; a quarter 45 or more.
- **Variation:** By supplier. Not by shop.
- **Over time:** Fixed, except when the supplier loses trust in the shop (SUP-030).
- **Basis:** Founder: estimate, in words only. Asked whether most suppliers give 30 to 60 days, Ishnoor answered "keep a mix": some strict and under 30 days, others 30 to 60, a few longer (28 December 2026). The even spread from 0 to 60 is engineering judgement; nothing here is over 60.
- **Where:** `world/supplier_habits.py` · `HABIT_RANGES["net_days"]`; `world/commitments.py` · `PurchaseLedger.accept`, `settle`; `assembly_back_office.py` · `_net_days`, `_settle`.
- **Example:** A box arrives on 10 March from a supplier that gives 31 days. Its bill is due on 10 April.
- **May be unrealistic:** Real terms cluster on a few values (cash, net 30, net 60) and pre-season orders often carry "dating", payment due months after delivery. A new account usually starts on prepayment or card. Here a brand-new shop gets the same days to pay as an old one.
- **Cannot represent:** Dating on seasonal orders, a discount for early payment, prepayment or card for new accounts, a credit limit raised over time, interest on late bills.
- **If wrong, affects:** The shop's cash cycle, and so every cash-based reason for or against a buy.
- **Validate:** High.
- **Ask:** "What payment terms do your main brands give you? Are pre-season orders different from fill-ins?"
- **Status:** Active.

### SUP-026 · About one bill in sixteen is wrong, in units or in price, and a quarter of wrong bills are too low

- **Assumes:** Suppliers make billing mistakes at their own rate: the wrong number of units, or the wrong price.
- **How it works:** Each bill line is wrong with the supplier's chance. A wrong bill has either a wrong unit count (off by 1 up to the supplier's most) or a wrong price (off by half a percent up to the supplier's most). It is too low with the supplier's own share of the time, otherwise too high. A mistake never changes what was delivered.
- **Numbers:** Chance a bill line is wrong: 0% to 12% by supplier (middle 6%). Share of mistakes that are in units: 0% to 100% (middle 53%). Most units wrong: 1 to 6. Most price error: 2% to 25%. Share of mistakes that are too low: 0% to 50% (middle 25%).
- **Variation:** By supplier, then by bill.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/billing.py` · `billing_rules`, `bill_for_receipt`, `_bill_by_habit`; `world/supplier_habits.py` (the seven billing habits).
- **Example:** Four pairs arrive at $42. The bill says five pairs at $42, $42 too much.
- **May be unrealistic:** Real billing errors are of other kinds too: a missed agreed discount, freight charged that should be free, the same invoice sent twice, a bill for a cancelled line. Six percent of lines wrong may be high for an established brand with a modern system.
- **Cannot represent:** Duplicate invoices, a bill for goods never shipped, freight and discount errors, statements that do not match invoices.
- **If wrong, affects:** Any bill-checking feature Jambo might offer, and how far purchase costs in the data can be trusted.
- **Validate:** Low.
- **Ask:** "How often is a supplier's invoice wrong? What kind of mistake is it usually?"
- **Status:** Active.

### SUP-027 · After an overcharge, most suppliers give a credit weeks later, and some never do

- **Assumes:** A supplier that billed too much gives the money back with its own likelihood, after its own delay, sometimes only in part. A supplier that billed too little never notices.
- **How it works:** Whether and when a credit comes is fixed on the day of the bill. Until then the shop holds back the disputed part and pays the rest (SUP-028). If no credit ever comes, the disputed amount simply stays unpaid for the rest of the run: the supplier does not chase it and it does not count against the shop's credit (SUP-030). A bill that is too low is paid as it stands and nobody says anything (marked interim in the code).
- **Numbers:** Chance of any credit: 40% to 100% by supplier (middle 71%). Usual wait: 0 to 45 days (middle 24), with a spread of 0 to 15 days around it. Chance a credit is partial: 0% to 40% (middle 20%); a partial credit is 10% to 95% of the overcharge. In nine shops run: 616 credits on 23,973 supplier bills.
- **Variation:** By supplier, then by bill.
- **Over time:** Fixed.
- **Basis:** Engineering judgement. The treatment of undercharges is an INTERIM rule.
- **Where:** `world/billing.py` · `scheduled_credit`; `world/commitments.py` · `PurchaseLedger.held_cents`, `payable_cents`; `assembly_back_office.py` · `_settle_with_a_bill`.
- **Example:** The $42 overcharge above is credited 24 days later. With a less helpful supplier it is never credited, and $42 sits on the books as "owed" for good.
- **May be unrealistic:** In life the shop has to ask: a credit follows a phone call or an email, and the squeaky wheel gets it. Here credits arrive unprompted or not at all, and an unresolved dispute has no ending. A supplier that undercharged usually does send a corrected invoice.
- **Cannot represent:** Chasing a credit, a dispute that is settled by negotiation, a short-shipment claim, a corrected invoice for an undercharge.
- **If wrong, affects:** Payables in the data: a slowly growing pile of never-resolved disputes inflates "what the shop owes".
- **Validate:** Low.
- **Ask:** "When an invoice is too high, what do you do, and how long until it is fixed?"
- **Status:** Active.

### SUP-028 · The owner checks every bill against the stock record, perfectly, every time

- **Assumes:** Every owner compares every bill with what was typed in when the box was received, and holds back anything billed above that.
- **How it works:** On the evening a box arrives the owner compares the bill with the received units on the record times the agreed price. Any excess is held back and the rest becomes payable. If the *record* was the thing that was wrong (a receiving mistake, part 08), the supplier "proves" it after its usual wait for a credit: the owner then owes the held amount and counts that item the next morning. An owner who sees nothing wrong asks for nothing.
- **Numbers:** No setting: every owner does this for every bill.
- **Variation:** None between owners.
- **Over time:** Fixed.
- **Basis:** Engineering judgement, marked INTERIM in the code ("a supplier who was right says so after the days it usually takes for a credit").
- **Where:** `assembly_back_office.py` · `_compare_with_the_record`, `_hear_from_suppliers`; `world/receiving.py` · `review_receipts` (the same check as a stand-alone function).
- **Example:** Five pairs came but four were typed in. The bill for five looks $42 too high, so the owner holds $42 back. Three weeks later the supplier shows five were sent; the owner pays the $42 and recounts.
- **May be unrealistic:** This is a careful, tireless owner. Many real owners pay what the statement says and never match invoices to receipts, which is exactly the gap a product like Jambo could fill. Here there is no such gap to find: no overcharge is ever paid by mistake.
- **Cannot represent:** An owner who does not check bills, checks only large ones, or checks late; a shop that loses money to unnoticed overcharges.
- **If wrong, affects:** The measurable value of an invoice-checking feature would be zero in this world.
- **Validate:** Medium.
- **Ask:** "Do you check each supplier invoice against what you received? Every one? Who does it and when?"
- **Status:** Active.

### SUP-029 · Four owners in five order against sales they have not made yet, up to a limit set by their suppliers

- **Assumes:** Most owners count some weeks of coming sales as money they can spend on stock tonight. Suppliers cap how much a shop can run up.
- **How it works:** Each evening the owner's spendable money is the cash, plus so many weeks of what the shop took in the last four weeks. That extra can never exceed the sum of the limits of all suppliers still giving the shop credit. A supplier's limit is a number of weeks of what the shop was *expected* to buy from it, a figure fixed on day one from the opening plan. It is one pool: a bill that can wait frees cash for another supplier.
- **Numbers:** Owners who never spend ahead: 20% (27 of the 128). The others count on 1 to 8 weeks of sales (middle 4.4). Supplier's limit: 4 to 16 weeks of expected buying (middle 7.7), half as likely as double. In the 128 shops, expected buying from all suppliers together runs from about $760 to $65,000 a week (middle $6,300).
- **Variation:** By owner (weeks) and by supplier (limit).
- **Over time:** The weeks and the limits are fixed. The sales they multiply move daily.
- **Basis:** Founder input for the mechanism (Ishnoor asked for it on 28 December 2026). "Every number is OUR ASSUMPTION."
- **Where:** `world/supplier_credit.py` · `NO_CREDIT`, `WEEKS_AHEAD`, `LIMIT_WEEKS`, `weeks_ahead`, `sales_of_a_week`, `credit_cents`; `assembly_back_office.py` · `_ask_who_gives_credit`.
- **Example:** A shop took $20,000 in the last four weeks ($5,000 a week). Its owner counts on 4 weeks, so may spend $20,000 beyond the cash tonight, if the suppliers' limits add up to at least that.
- **May be unrealistic:** The supplier's limit never grows with a good payment record or with the shop's real purchases, since it is tied to a day-one expectation. There is no credit application, no personal guarantee, no credit insurer pulling cover.
- **Cannot represent:** A credit limit that is reviewed, a brand asking for prepayment in a weak season, credit cards as the real source of a small shop's float.
- **If wrong, affects:** How over-extended shops get, and so how often cash is the binding reason against a buy.
- **Validate:** Medium.
- **Ask:** "When you place an order, are you counting on money you already have or on what you expect to sell? Do your brands tell you a credit limit?"
- **Status:** Active in some shops (101 of 128 owners spend ahead).

### SUP-030 · A supplier paid late asks for cash on delivery, then stops sending, and forgives slowly

- **Assumes:** Each supplier has a fixed patience. Past it, the shop must pay on delivery. Later still, the supplier sends nothing. Trust returns after some months of paying on time.
- **How it works:** Each evening every supplier looks at its oldest unpaid bill. If it is overdue by the supplier's first limit, new orders are cash on delivery (the bill is due the morning the box arrives). If it is overdue by the second limit, the owner places no more orders with that supplier at all; boxes already on order still come. Once the old bill is paid, the supplier stays on cash on delivery until a set time has passed without another such lapse. Rent and wages do not count. A disputed amount does not count.
- **Numbers:** Cash on delivery after a bill is 5 to 45 days overdue (middle 15). Cut off 10 to 60 days after that (middle 45 days overdue in all). Credit again after 30 to 180 days (middle 72). All drawn with half as likely as double. In nine shops run: 153 of 23,973 supplier bills (0.6%) were paid late or overdue at the end; 45 of them, in four shops, were late enough for cash on delivery; 10, in two shops, late enough to be cut off.
- **Variation:** By supplier. The same for every shop of that supplier.
- **Over time:** A shop's standing with each supplier moves; the rules are fixed.
- **Basis:** Founder input for the mechanism (same request as SUP-029). The numbers are engineering judgement.
- **Where:** `world/supplier_credit.py` · `CASH_AFTER`, `STOP_AFTER_MORE`, `TRUST_DAYS`, `standing`, `is_too_late`; `assembly_back_office.py` · `_ask_who_gives_credit`, `_place` (cash on delivery), `_is_given_up` (cut off).
- **Example:** A bill due 1 June is unpaid on 16 June. From that evening the supplier's new orders must be paid on arrival. Still unpaid on 16 July, the supplier is cut off. The owner pays on 20 July; orders can go again, cash on delivery, and on credit from about October.
- **May be unrealistic:** The mechanism is rarely reached, because these owners hold back orders before they miss a bill (part 07): in nine shops, 99.4% of supplier bills were paid on time. Real small shops pay late routinely and negotiate. There are no reminder letters, no late fees, no phone call, no payment plan, and one supplier's hold never becomes known to another.
- **Cannot represent:** Part payments to keep an account open, a payment plan, late fees and interest, collections, a brand closing the account for good.
- **If wrong, affects:** How cash trouble shows up in the data. In life it shows first as late-paid suppliers; here it shows as orders not placed.
- **Validate:** High.
- **Ask:** "How often do you pay a supplier late? What happens when you do? Has a brand ever put you on hold?"
- **Status:** Active; rarely triggered.

---

## What suppliers never do

### SUP-031 · Things that do not exist on the supply side

- **Assumes:** Nothing. This entry lists what was searched for and not found, so that nobody assumes it is there.
- **How it works:** Each word below was searched in every file of the simulator. "None" means no file contains it in this sense.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural (verified by search on commit `b289c9c`).
- **Where:** Searches over `ml/src/jambo_ml/simulate/` for: return to vendor, RTV, consign, sale or return, markdown money, chargeback, rebate, co-op, defect, faulty, wrong item, wrong style, backorder, tracking, ship notice, sales rep, showroom, trade show, distributor, wholesaler, drop-ship, territory, bankrupt, goes bust, new brand, shipping, customs, duty, strike. All none. "Substitut" appears only for customers choosing a second item. "Freight" appears only as one monthly bill per shop, a fixed percentage of the cost of everything received (part 07).
- **Example:** A box never contains the wrong shoe, a damaged pair, or a colour nobody ordered.
- **May be unrealistic:** See the list.
- **Cannot represent:**

| Missing | What it would be in a real shop |
| --- | --- |
| Returns to the supplier | Sending back faulty pairs or, by agreement, unsold stock |
| Stock swaps and markdown money | A brand taking back slow styles for new ones, or paying towards markdowns |
| Faulty or wrong goods in a box | Damaged pairs, mismatched pairs, the wrong style or colour sent |
| Substitutions by the supplier | "We were out of navy so we sent black" |
| Back-orders | A refused line kept open and shipped when stock returns |
| Notices before delivery | Order confirmation, ship notice, tracking, a revised date |
| The rep | Visits, advice on what is selling elsewhere, favours, pressure to buy |
| Trade shows and showrooms | Where pre-season orders are really placed |
| Distributors | Buying a brand through a middleman on different terms |
| Closeouts and off-price offers | A brand offering last season's stock cheaply (see PRC-007) |
| Allocation | A brand rationing a scarce style between accounts (SUP-024) |
| Exclusivity and territory | Being the only shop in town with a brand, or being refused a brand because a rival has it |
| Price rules set by the brand | A minimum advertised price, a ban on early markdowns |
| Freight per order | A shipping charge on a small order, free freight above a threshold. Freight exists only as a monthly bill of 1% to 8% of the cost of all goods received, the same rate for every supplier, and three shops in ten pay none (part 07) |
| Opening or closing an account | Taking on a new brand, being dropped by one, a brand going out of business (SUP-003) |
| Market-wide shocks | A port strike, a carrier failure, a bad season for every supplier at once (SUP-017) |
| Imports | Customs, duty, exchange rates. Tariffs exist only as a price rise (PRC-006) |

- **If wrong, affects:** Each item is a real lever or a real risk that a shop manager deals with. A model trained here has never seen any of them.
- **Validate:** High for returns to supplier, closeouts and the rep; medium for the rest.
- **Ask:** "Which of these matter in your shop in a normal year: sending stock back, swap deals, damaged or wrong deliveries, closeout offers, the rep's advice, freight charges, exclusivity?"
- **Status:** Absent.
