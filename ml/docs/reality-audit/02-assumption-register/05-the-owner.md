# Register part 05: the owner

Prefix in this part: **OWN** (what the simulated owner knows, and every decision they make about stock, prices and the range).

How to read an entry is in `00-README.md`. File paths are under `ml/src/jambo_ml/simulate/`. What the owner does about money trouble (cutting staff hours, asking for time, closing) is in part 07 (FIN). How the owner counts stock is in part 08 (REC).

"In the 128 shops" means the 128 audited shops, built in memory for this audit and read, not run (`checks/dump_owner.py`, `checks/sum4.py`).

---

## The short version

The simulated owner is **a fixed set of rules with personal settings**. Each owner draws about sixty numbers on day one (how far back they look, how long they wait before marking down, how deep, how careful they are, and so on) and follows them unchanged for the whole run.

Every evening, after the shop closes, the owner goes through the same routine:

1. Books the day's sales, refunds, credits and bills. Pays what is due if there is money (part 07).
2. Reads what suppliers answered today.
3. Decides whether to drop items from the range, and whether old leftovers leave the shop.
4. For every size of every item, looks at the shop's own records and decides: order more? count it? mark it down?
5. Shares out tonight's free money between the orders, most urgent first.
6. Places the orders.

Every morning, before the doors open, yesterday's decisions take effect all at once: boxes are in, new prices are on the tags, counts are done (RUN-005).

The owner **never sees the truth**: not what customers wanted, not which styles are really core, not whether the stock record is right. That is deliberate and is the main strength of this part of the simulator.

---

## What the owner knows

### OWN-001 · One person makes every decision, alone, by fixed rules

- **Assumes:** A shop is run by one owner who decides everything, has habits that never change, and takes nobody's advice.
- **How it works:** Each shop has one "back office" object holding the owner's settings and memory. It is asked twice a day. Nothing else in the program makes a decision for the shop.
- **Numbers:** About sixty personal settings per owner, all drawn on day one.
- **Variation:** Every setting differs by owner (see the entries below).
- **Over time:** The settings never change. The owner's *knowledge* grows in four ways only: sales records, how long suppliers really take (OWN-007), how a seasonal item sold last season (OWN-021), and which "seasonal" styles turn out to sell all year (OWN-020).
- **Basis:** Structural.
- **Where:** `assembly_back_office.py` · `WorldBackOffice`, `morning`, `evening`.
- **Example:** An owner who waits 52 days before marking down does so in month 1 and in month 16, whether or not it has worked.
- **May be unrealistic:** Owners learn, change their minds, copy what worked, and are advised by reps, accountants, staff and family. Many shops have a manager or a buyer who is not the owner.
- **Cannot represent:** A manager, a buyer, a partner who disagrees, a rep's recommendation, an owner who changes their approach after a bad season, an owner using a tool like Jambo.
- **If wrong, affects:** The baseline Jambo is compared with. A fixed-rule owner is easier to beat than one who adapts.
- **Validate:** High.
- **Ask:** "Who decides what to reorder and what to mark down: you alone? Has the way you decide changed in the last two years?"
- **Status:** Active.

### OWN-002 · The owner sees only the shop's own records

- **Assumes:** For each size of each item the owner knows: what the stock system says is there, what is on order, what sold in their look-back window, the days since it last sold, on how many of those evenings the system showed stock, how long that supplier has really taken, and the cash in the bank.
- **How it works:** A "snapshot" is built per item each evening from the observed records. The buying and markdown rules receive only snapshots. Hidden truth (real demand, real stock, which customer wanted what) is in separate tables the rules cannot reach.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Never changes.
- **Basis:** Structural, and enforced by automated checks.
- **Where:** `world/merchant.py` · `Snapshot`; `assembly_back_office.py` · `_line`; `core/owner_view.py`.
- **Example:** The system says 2 pairs of a size are in stock. One was stolen. The owner plans as if there were 2.
- **May be unrealistic:** A real owner also knows what they see and hear: an empty peg, a customer asking, a rep saying a style is hot. Two of these exist in a thin form: "found empty when a customer asked" (part 08) and the supplier's answers (OWN-034).
- **Cannot represent:** Anything the owner notices by walking the floor or talking to customers. This is exactly the "demand a POS never sees" that Jambo wants to capture, and the simulated owner has no version of it.
- **If wrong, affects:** How much better than the owner a records-only model can look.
- **Validate:** Medium.
- **Ask:** "What do you know about demand that is not in your till system?"
- **Status:** Active.

### OWN-003 · The owner judges how fast an item sells from the last two to eight weeks only

- **Assumes:** An owner's idea of an item's sales pace is its sales over a recent window, with no memory before it.
- **How it works:** One number per owner, the look-back in days. Sales pace = units sold in the window ÷ days in the window. Nothing earlier counts, except through the season memory (OWN-021).
- **Numbers:** 14 to 56 days, with half as likely as double. In the 128 shops: middle 28.
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/habits.py` (`look_back_days`); `assembly_back_office.py` · `_look_back_from`, `_line`.
- **Example:** An item sold 20 pairs in March and none in the last four weeks. To a 28-day owner it is an item that does not sell.
- **May be unrealistic:** Owners carry years of memory ("this always goes in September").
- **Cannot represent:** Same-weeks-last-year comparisons, which are the most common planning tool in retail.
- **If wrong, affects:** How naive the baseline owner is about seasons.
- **Validate:** Medium.
- **Ask:** "When you decide a reorder, what period of sales do you look at? Do you look at last year?"
- **Status:** Active.

### OWN-004 · The owner allows for days an item was out of stock, up to a point

- **Assumes:** An owner divides sales by the days the item was actually on the shelf (by the record), not by the whole window, so a sold-out item is not mistaken for a slow one. The correction is capped.
- **How it works:** Each evening the owner notes which sizes the system shows in stock. Pace = sales ÷ in-stock evenings, with a floor of seven evenings.
- **Numbers:** Floor of 7 days. Over a 28-day window the pace can be raised at most four-fold.
- **Variation:** None.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/merchant.py` · `Snapshot.exposure_days`; `assembly_back_office.py` · `_in_stock_days`, `_note_what_is_in_stock`.
- **Example:** A size sold 4 pairs in the 7 days it was in stock, then was empty for 21. The owner reckons 4 a week, not 1.
- **May be unrealistic:** Every simulated owner makes this correction every time. Many real owners look at "units sold last month" with no such adjustment. This makes the simulated owner *better* than many real ones at this one thing.
- **Cannot represent:** An owner who reads raw sales reports.
- **If wrong, affects:** The gap between owner and model on stockout-corrected demand, which is one of Jambo's central claims.
- **Validate:** High.
- **Ask:** "When a size was out for two weeks of the month, how do you work out what it would have sold?"
- **Status:** Active.

### OWN-005 · Owners come as more or less "careful", and their habits lean together

- **Assumes:** Each owner has one hidden number for how careful they are. Careful owners tend to review more often, mark down sooner, keep more cash back, count more often, and so on.
- **How it works:** A bell-curve number is drawn per owner. Fifteen or so habits are pulled part of the way towards the careful or careless end by it.
- **Numbers:** Carefulness: average 0, two owners in three between −1 and 1. Pull strength 0.5, so two leaning habits go together only loosely (a correlation of about 0.25). In the 128 shops: −1.63 to 2.75.
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement ("STRENGTH is OUR ASSUMPTION").
- **Where:** `world/owner_types.py` · `owner_type`, `stream`; the `LEANS` tables in `world/habits.py`, `range_drops.py`, `level_shelves.py`, `late_orders.py`, `season_view.py`.
- **Example:** A careful owner is somewhat more likely to review orders every 2 days, hold back 30% of cash and cancel late orders.
- **May be unrealistic:** One dimension. Real owners differ in more ways: cautious with money but adventurous in buying, for example.
- **Cannot represent:** Owner experience, training, age of the business, number of staff helping.
- **If wrong, affects:** Whether shops can be grouped into "types" for advice.
- **Validate:** Low.
- **Ask:** (None.)
- **Status:** Active.

---

## Reordering

### OWN-006 · The refill rule: enough to cover the wait and the gap to the next review, plus a margin

- **Assumes:** An owner refills a size up to a target: recent pace × (the wait for a box + the days until they next look) + a safety margin. They order the difference between the target and what the record shows plus what is on order.
- **How it works:** Wait = the supplier's promised days × the owner's "cover" allowance, or the wait actually seen from that supplier if longer. The margin is a multiple of the square root of the target. Margin and allowance apply only if the size sold at least 3 units in the window. With a season view (OWN-024) the target is scaled by how busy the owner expects the coming weeks to be. The order is rounded up to the supplier's pack and minimum.
- **Numbers:** Cover allowance 100% to 170% of the promised wait (middle of the 128 shops 137%). Margin 0% to 260% of the square root (middle 128%).
- **Variation:** By owner.
- **Over time:** Fixed rule. The observed wait updates with every delivery.
- **Basis:** Engineering judgement. It is a textbook reorder-point rule.
- **Where:** `world/merchant.py` · `_target`, `decide`.
- **Example:** A size sells 1 pair a week. The supplier promises 9 days, the owner allows 137% (13 days) and reviews weekly. Target = 28-day sales of 4 × 20 ÷ 28 = 3 pairs, plus a margin of 1.28 × √3 ≈ 3 more. With 1 on the shelf, the owner orders 5.
- **May be unrealistic:** Few independent owners compute anything like this. Many reorder "what sold" or fill to a remembered level. The careful-refill limit (OWN-010) overrides this formula for nine owners in ten, which is closer to that.
- **Cannot represent:** Min/max levels set per style, a rep writing the fill-in order, automatic replenishment by the brand.
- **If wrong, affects:** The baseline that Jambo's reorder advice is measured against.
- **Validate:** High.
- **Ask:** "Talk me through your last fill-in order: how did you decide how many of each size?"
- **Status:** Active.

### OWN-007 · The owner learns how long each supplier really takes

- **Assumes:** An owner keeps the average of how long first boxes have taken from each supplier, and plans with it when it is longer than their own allowance.
- **How it works:** Each time the first box of an order arrives, the days since the order are added to that supplier's running average. Orders still open are not counted.
- **Numbers:** None.
- **Variation:** By supplier.
- **Over time:** Updates all run.
- **Basis:** Engineering judgement.
- **Where:** `assembly_back_office.py` · `_settle`, `_observed_lead_days`.
- **Example:** A supplier promises 9 days and has averaged 16. The owner plans for 16.
- **May be unrealistic:** Nothing obvious. It is an all-time average, so a supplier that has improved lately is still judged on old delays.
- **Cannot represent:** A supplier warning of a delay in advance (see OWN-034).
- **If wrong, affects:** Little.
- **Validate:** Low.
- **Ask:** (None.)
- **Status:** Active.

### OWN-008 · Owners look at reorders every 1 to 21 days, and skip some of those

- **Assumes:** Each owner has a reorder rhythm and sometimes does not get round to it. Anything selling fast is looked at weekly at least.
- **How it works:** Review interval per owner. On a review evening there is a chance the owner skips it. An item that sold 7 or more in the window, at half a unit a day or more, is reviewed at least every 7 days with at most a 10% skip.
- **Numbers:** Interval 1 to 21 days, short ones likelier (middle of the 128 shops 4). Skip chance 0% to 40% (middle 22%).
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement. A founder's answer bears on it and was given after the range was set (Ishnoor, 29 Dec 2026): everyday shoes "are ordered again weekly or even daily in fast shops, and monthly or once in mid-season in small boutiques" (`ml/docs/world/SEASON-ORDERS.md`). The 1 to 21 days here stops short of "monthly".
- **Where:** `world/habits.py` (`review_days`, `skip_probability`); `world/merchant.py` · `decide`.
- **Example:** A 4-day owner with a 22% skip looks at each item about once every 5 days.
- **May be unrealistic:** See OWN-009, which changes this for most owners.
- **Cannot represent:** An owner too busy in December to reorder at all.
- **If wrong, affects:** How quickly a stockout is noticed and refilled.
- **Validate:** Medium.
- **Ask:** "How often do you sit down to do reorders?"
- **Status:** Active.

### OWN-009 · Most owners order from a brand on a fixed evening of the week

- **Assumes:** 45% of owners do all their ordering on one evening. 40% have an evening per brand. 15% order whenever they notice something is gone.
- **How it works:** The owner's review interval is rounded to whole weeks. Each brand (or all brands) gets a fixed weekday. A new style goes on the brand's next order if that still arrives in time.
- **Numbers:** In the 128 shops: one evening 60, by brand 48, as they notice 20. Weekly 88, fortnightly 17, three-weekly 3.
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement. The builders' paper says the founders were asked how often an owner orders again from one brand "and have no answer yet" (`ml/docs/world/ORDER-DAYS.md`); the later answer quoted in OWN-008 is about how often, not about fixed days.
- **Where:** `world/order_days.py` · `order_days`, `phase_of`, `days_until`; `world/buying.py` · `plan`.
- **Example:** An owner orders from every brand on Tuesday evenings. A size that sells out on Wednesday waits six days to be ordered.
- **May be unrealistic:** Nothing obvious. It is a reasonable picture and no source is recorded for the shares.
- **Cannot represent:** A rep's visit setting the day, a brand's own order deadline in the week.
- **If wrong, affects:** Order frequency and the size of each order, which matter for supplier minimums.
- **Validate:** Medium.
- **Ask:** "Do you order from each supplier on a set day, or as needed?"
- **Status:** Active.

### OWN-010 · Nine owners in ten refill cautiously until an item proves itself

- **Assumes:** An owner puts back only what was sold, and no more, until an item has sold fast for a sustained period. Only then do they buy ahead for it.
- **How it works:** For a careful owner, the most that can be ordered of a size is (units sold so far − units already put back), or 1 if the size is empty with nothing coming. So a size never grows above what the shop started with. The limit is lifted when the item (all its sizes together) sold "fast" in both halves of the owner's proof period. "Fast" is a number of units a week, or a multiple of the shop's average item if that is lower.
- **Numbers:** Never careful: 10% of owners (11 of the 128). Proof period 7 to 42 days, likeliest 14 (middle 15). Fast: 0.5 to 4 units a week, low values likelier (middle 1.4), or 1 to 2.5 times the average item.
- **Variation:** By owner.
- **Over time:** Fixed rule.
- **Basis:** Founder: estimate. Ishnoor, 28 Dec 2026: "initially the shopkeeper should be sceptical and reorder back in lesser quantities. if it is a fast mover and that too for a sustained period, only then does the owner increase reorder number", with the period "about 2 weeks". The two weeks are his. The other numbers are engineering judgement.
- **Where:** `world/careful_refills.py` · `careful_refills`, `fast_items`, `most_to_order`; `assembly_back_office.py` · `_most_to_refill`, `_what_sells_fast`.
- **Example:** A shop opened with 2 pairs of a size and has sold 2. A careful owner orders 2, however fast they went. After the style has sold 3 a week for two weeks running, the owner uses the full formula of OWN-006.
- **May be unrealistic:** "A size never grows above what the shop began with" means opening mistakes are permanent for slow items.
- **Cannot represent:** An owner who cuts a size's level after a slow season.
- **If wrong, affects:** How much stock builds up, and how much room there is for reorder advice.
- **Validate:** High.
- **Ask:** "When a new style starts selling, how soon do you order more than you sold? What makes you confident?"
- **Status:** Active in some shops (117 of 128).

### OWN-011 · A size that has ever sold is kept at one pair or more

- **Assumes:** An owner keeps at least one of every size that has sold before, even with no recent sales.
- **How it works:** For an established item the refill target is never below 1.
- **Numbers:** 1 unit.
- **Variation:** None. It stops when the item is dropped, marked down under some owners (OWN-029), out of its season (OWN-021), or doubted (OWN-013).
- **Over time:** Fixed.
- **Basis:** Engineering judgement ("Zero recorded sales may reflect an empty shelf throughout the window").
- **Where:** `world/merchant.py` · `decide` (`keep_stocked`).
- **Example:** A size 12 that sold one pair last spring is refilled to one pair whenever it reaches zero.
- **May be unrealistic:** Owners let fringe sizes run out on purpose.
- **Cannot represent:** A deliberate decision to stop carrying a size.
- **If wrong, affects:** Stock in slow sizes, which is where dead stock collects.
- **Validate:** Medium.
- **Ask:** "When the last pair of an end size sells, do you replace it?"
- **Status:** Active.

### OWN-012 · Three owners in four change some orders by hand

- **Assumes:** A quarter of owners order exactly what the rule says. The others alter a share of their orders: to a round number they like, or one pack more or less.
- **How it works:** On a changed order, if the owner has a "liked number" the quantity goes to the nearest multiple of it. Otherwise it is one pack up or down, which can cancel a one-pack order.
- **Numbers:** Follows the rule exactly: 25% of owners. Others change 0% to 50% of orders (middle of the 128 shops 16%). Liked numbers: 5, 6, 10 or 12, or none.
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/habits.py` · `owner_habits`; `world/merchant.py` · `by_hand`.
- **Example:** The rule says 7 pairs. An owner who likes sixes orders 6.
- **May be unrealistic:** The changes are random noise. Real overrides carry information ("I know this customer is coming back").
- **Cannot represent:** An override that reflects knowledge.
- **If wrong, affects:** Little.
- **Validate:** Low.
- **Ask:** (None.)
- **Status:** Active in some shops.

### OWN-013 · Some owners stop believing in a slow item for a while

- **Assumes:** Among owners who change orders by hand, half go through spells of not reordering some slow items.
- **How it works:** For an item that sold fewer than 3 in the window, in spells of fixed length, a die decides whether the owner "doubts" it. A doubted item is not reordered during the spell.
- **Numbers:** Doubting owners: 54 of the 128. Share of slow items doubted per spell: 0% to 30%. Spell length 14 to 90 days.
- **Variation:** By owner and item.
- **Over time:** Changes by spell.
- **Basis:** Engineering judgement.
- **Where:** `world/merchant.py` · `_doubts`.
- **Example:** An owner leaves a slow sandal off the order for six weeks, then starts reordering it again for no recorded reason.
- **May be unrealistic:** The doubt is random and not linked to anything the owner saw.
- **Cannot represent:** Reasoned loss of confidence in a style.
- **If wrong, affects:** Little.
- **Validate:** Low.
- **Ask:** (None.)
- **Status:** Active in some shops.

### OWN-014 · Tonight's money is shared out in a fixed order of urgency

- **Assumes:** An owner spends only money that is free: cash, less bills due, less orders already promised, less a share they always hold back. Sellers are funded first.
- **How it works:** Free money = (cash + supplier credit − everything owed − set aside for rent and wages − open orders) × (1 − the owner's buffer). Orders are funded in this order: refills of items that are selling, fastest first; first buys of new styles that can still arrive on time; first buys that are already late; refills of items with no recent sales. A refill the money cannot cover in full is cut down to what it covers. Each new style gets one minimum lot before any gets more. What is not funded is not remembered: it is asked for again tomorrow.
- **Numbers:** Buffer 0% to 40% of free money (middle of the 128 shops 22%).
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/buying.py` · `plan`; `assembly_back_office.py` · `_ask_the_world`, `_decide`.
- **Example:** With $900 free and $1,500 of orders wanted, the three fastest sellers are refilled, a new style gets its minimum lot, and the slow refills wait.
- **May be unrealistic:** Real owners plan purchases against a season's budget ("open to buy"), not night by night against the bank balance.
- **Cannot represent:** A buying budget by month or by brand. Spending tomorrow's expected takings.
- **If wrong, affects:** Cash advice and the realism of cash-starved shops.
- **Validate:** High.
- **Ask:** "How do you decide how much you can spend on stock this month?"
- **Status:** Active.

### OWN-015 · Orders go to the nearest whole box, and rarely one more

- **Assumes:** When expected sales do not fill a whole box, the owner rounds to the nearest number of boxes. For a few everyday shoes they take the extra box.
- **How it works:** For first buys and season buys, quantity ÷ box size is rounded to nearest (half a box rounds up). For a share of core shoes the owner rounds up.
- **Numbers:** Share of everyday shoes rounded up: 0% to 20% per owner (middle 9%).
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Founder: estimate for the behaviour ("Both founders said so"; and "1 box, 2 boxes rarely and only for evergreen staples"). How often is engineering judgement.
- **Where:** `world/nearest_box.py`; `world/buying.py` · `Buyer.first_packs`, `_bought_again`.
- **Example:** 14 pairs expected, 12 to a box: the owner buys one box.
- **May be unrealistic:** Nothing obvious.
- **Cannot represent:** Negotiating a broken box.
- **If wrong, affects:** Depth of first buys.
- **Validate:** Low.
- **Ask:** (None.)
- **Status:** Active.

---

## New styles and seasons

### OWN-016 · A new style is ordered just in time for its launch, sight unseen

- **Assumes:** The owner hears of a new style some weeks or months before it goes on sale and places its first order so that it arrives two weeks ahead of the launch day.
- **How it works:** The first buy is placed when the launch is within (supplier's wait + 14 days). The owner cannot decline a style: every style in every collection is bought. A first buy is "made for the shop", so the supplier always has it.
- **Numbers:** Arrival buffer 14 days. Notice 30 to 120 days (CAT-009).
- **Variation:** By supplier wait.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/buying.py` · `plan` (the `launch` branch), `buyer` (`launch_buffer_days=14`); `assembly_back_office.py` · `_none_left`.
- **Example:** A style launches on 27 June. Its supplier takes 9 days. The owner orders it on about 4 June.
- **May be unrealistic:** **The owner never chooses which new styles to take.** The collection is given, and the only decision is how many. In life, choosing the styles is the heart of buying.
- **Cannot represent:** Selecting from a brand's range, passing on a style, a trade show, a showroom appointment, samples.
- **If wrong, affects:** Any assortment-selection advice. The simulator has no ground truth for "should you have bought this style at all" beyond its sales.
- **Validate:** High.
- **Ask:** "Of the styles a brand shows you for a season, what share do you take?"
- **Status:** Active.

### OWN-017 · How many to buy of a new style follows what the shop sells of that size, scaled by the owner's belief

- **Assumes:** For a style with no history, the owner buys per size what an average item of that size sells in the shop over the wait plus the review interval, then more or less by how much they believe in it.
- **How it works:** Pace of the size = all recent sales of that size across established items ÷ their in-stock days. Units = pace × days to cover. That is multiplied by belief to the power of the owner's eye (so a poor judge stays near average), capped at 6 times, and divided by the average over the range. If the shop has no sales to go by, the first buy per size is the average opening depth per size.
- **Numbers:** Cap 6 times the usual buy. Fallback depth: in the 128 shops 0.9 to 47.5 units per size (middle 3).
- **Variation:** By owner (eye, CAT-008) and by style (belief).
- **Over time:** Pace follows recent sales.
- **Basis:** Engineering judgement.
- **Where:** `world/buying.py` · `_pace_by_size`, `Buyer.first_packs`, `Buyer._times`; `assembly_back_office.py` · `_judge_the_styles`; `world/catalog_habits.py` · `believed_appeal`.
- **Example:** Size 9s sell 0.1 a day per item in this shop. Covering 20 days means 2 pairs. The owner believes this style is twice as good as usual and has an eye of 0.5: 2 × 2^0.5 ≈ 3 pairs.
- **May be unrealistic:** That the owner knows nothing about a new style beyond a private hunch: no price, brand record or resemblance to last year's seller enters (and none could: DEM-001, DEM-020).
- **Cannot represent:** Buying more of a style because the same brand's last style sold, or because it is a new colour of a proven shoe (DEM-004).
- **If wrong, affects:** First-order advice, one of Jambo's hardest and most valuable problems.
- **Validate:** High.
- **Ask:** "How do you decide the quantity for a style you have never carried?"
- **Status:** Active.

### OWN-018 · The owner's idea of which styles are "core" is mostly right

- **Assumes:** Owners sort styles into core and seasonal, and get some wrong.
- **How it works:** The owner's list is the true list (DEM-012) with a share of styles flipped.
- **Numbers:** Flipped: 0% to 20% of styles per owner (middle of the 128 shops 11%).
- **Variation:** By owner.
- **Over time:** Corrected in one direction only (OWN-020).
- **Basis:** Engineering judgement.
- **Where:** `world/core_styles.py` · `style_seasons` (`called_core`).
- **Example:** An owner treats a truly seasonal sandal as core and refills it all winter.
- **May be unrealistic:** The mistake is random. It ignores the life-shape, so the owner is as likely to call an obvious fad "core" as anything else.
- **Cannot represent:** The owner *knowing* the kind of product (a snow boot is seasonal).
- **If wrong, affects:** How much dead seasonal stock builds up.
- **Validate:** Medium.
- **Ask:** "Do you ever find you treated a seasonal style as an all-year one, or the reverse?"
- **Status:** Active.

### OWN-019 · A seasonal style is bought once, just before its season, for part of what it is expected to sell

- **Assumes:** For a style the owner calls seasonal, there is one buy per season, sized to cover a share of the season. It is not refilled unless it becomes a hit (OWN-022).
- **How it works:** The buy is due when a box ordered tonight would land 14 days before the season starts. Units per size = pace × days of the season left × the owner's depth, adjusted by the memory of last season (OWN-021) or the belief (OWN-017), and by the season view (OWN-024). What is already on the shelf or on order is subtracted. An owner who is late buys for what is left, and not at all for the last 14 days. A season begins at full price, whatever was marked down before.
- **Numbers:** Depth 50% to 110% of the expected season (middle of the 128 shops 80%).
- **Variation:** By owner.
- **Over time:** Repeats each season.
- **Basis:** Founder: estimate for the behaviour (Ishnoor: seasonal styles are "mostly bought once before the season, exceptions are always there"). Depth and timing are engineering judgement.
- **Where:** `world/core_styles.py` · `season_buy`; `world/buying.py` · `_for_the_season`, `_bought_again`; `assembly_back_office.py` · `_season_buy`, `_is_bought_again`.
- **Example:** A 141-day season, a size that sells 0.05 a day in season, depth 0.8: the owner buys 6 pairs of that size for the season, less what is left from last year.
- **May be unrealistic:** Leftover seasonal stock stays on the shelf all year and is counted towards next season's buy. Real shops pack it away, clear it, or return it.
- **Cannot represent:** Packing stock away, returning unsold goods to the brand, swapping stock with another shop.
- **If wrong, affects:** Seasonal buy advice and end-of-season decisions.
- **Validate:** High.
- **Ask:** "What do you do with seasonal stock left at the end of its season?"
- **Status:** Active.

### OWN-020 · An owner notices when a "seasonal" style keeps selling out of season

- **Assumes:** If a style the owner took for seasonal goes on selling at full price well outside its season, the owner starts calling it core.
- **How it works:** Once the style would have sold 8 units in season over the same stocked evenings, the owner compares. If it sold at least half as much out of season, it becomes core for good. There is no reverse rule.
- **Numbers:** Judged from 8 units. Threshold 50%.
- **Variation:** None.
- **Over time:** One-way learning.
- **Basis:** Engineering judgement.
- **Where:** `world/core_styles.py` · `sells_all_year`; `assembly_back_office.py` · `_notice_what_sells_all_year`.
- **Example:** A canvas shoe filed as "summer" sells steadily in November. By January the owner refills it like a core shoe.
- **May be unrealistic:** A core style wrongly called core is never corrected the other way.
- **Cannot represent:** Demoting a style to seasonal.
- **If wrong, affects:** Little.
- **Validate:** Low.
- **Ask:** (None.)
- **Status:** Active.

### OWN-021 · The owner remembers how a seasonal item sold last season, fairly well

- **Assumes:** For an item the shop has had through a season before, the owner sizes the next buy by how it sold then. Their memory is good but not exact.
- **How it works:** For items whose season ended before the run began, the "memory" is a noisy copy of the item's true appeal. For seasons that end during the run, it is worked out from the shop's own records: units sold over the evenings a size was in stock, against what an average size sold, blended with the earlier belief (records count as much as the belief after 14 stocked days per size).
- **Numbers:** Memory accuracy 0.70 to 0.97, where 1 is exact (middle of the 128 shops 0.83), or the owner's eye if that is higher. Cap 6 times usual.
- **Variation:** By owner.
- **Over time:** Updated at the end of each season.
- **Basis:** Engineering judgement.
- **Where:** `assembly_back_office.py` · `_remember_last_season`, `_look_back_on_seasons`; `world/buying.py` · `how_a_season_went`, `TRUSTS_AFTER`.
- **Example:** A boot sold twice as well as the average item last winter. The owner buys about twice the usual depth this year.
- **May be unrealistic:** The pre-run memory is built from the hidden truth, not from simulated history, so it is cleaner than a real memory of a season muddied by stockouts and markdowns.
- **Cannot represent:** A memory distorted by one bad week of weather.
- **If wrong, affects:** How good the baseline owner is at repeat seasonal buys.
- **Validate:** Medium.
- **Ask:** "When you rebuy a seasonal style, do you look up last year's numbers or go from memory?"
- **Status:** Active.

### OWN-022 · Owners chase a seasonal hit, the more so the bigger it is, and the brand may have none left

- **Assumes:** An owner tries to get more of a seasonal item that is selling faster than planned, with a chance that rises steeply with how much faster. Whether the brand still has it is a separate matter.
- **How it works:** For a seasonal item that has proved fast (OWN-010), or is gone in every size after selling 3 or more, the owner works out its pace against plan. One die per item and season decides whether they want more. The chance is the owner's own "hit share" at 1.25 times plan, and its odds multiply by 8 each time the pace doubles. It shrinks when fewer than 56 selling days would remain. Whether the brand can supply is built but switched off in the audited set (part 09: `seasonal_sells_out`), so here the brand has it as often as any other shoe.
- **Numbers:** Owner's hit share: 5% to 75%, likeliest 30% (middle of the 128 shops 33%).
- **Variation:** By owner.
- **Over time:** Fixed rule.
- **Basis:** Founder: estimate. 30 Dec 2026: "9 to 10 of 10 owners try to get more of the first shoe [gone in four weeks with twenty to go] and 2 to 4 of 10 of one that sells 10 to 25% faster than planned"; "Over all hits, 30 to 40% are ordered again." The curve between those points is engineering judgement.
- **Where:** `world/hits_again.py` · `pace`, `chance_to_ask`, `asks_again`, `gone_early`; `assembly_back_office.py` · `_think_of_the_hits`, `_is_refilled_now`.
- **Example:** A sandal bought for a 20-week season is gone in 4. Its pace is about 4 times plan. Nearly every owner asks for more. One selling 15% ahead of plan is chased by about one owner in four.
- **May be unrealistic:** With the brand-side shortage switched off, a chased hit is supplied as easily as a staple. The founders' own answer says only "2 to 5 of 10 soon get a full run of the core sizes".
- **Cannot represent:** (In the audited set) a hit that cannot be had.
- **If wrong, affects:** The value of spotting a hit early. If supply is easy, being late costs little.
- **Validate:** High.
- **Ask:** "The last time a seasonal style flew, could you get more? How long did it take and which sizes came?"
- **Status:** Active (the owner's side). The brand's side is built and off.

### OWN-023 · Orders for a season are sent four to eight months ahead, with no money down

- **Assumes:** Four brands in five take orders for a season only until their "book" closes, months before. Owners send those orders in the last days before the close, limited by how much they dare to have on order.
- **How it works:** A brand's book closes a set number of days before each item's season. The brand shows its new styles a few weeks before the close. On the evening an order is due, the owner sizes it as in OWN-019 with what they know that night. No cash is needed: the bill comes with the box. The owner caps total forward orders at a number of weeks of goods, and starts counting an order against spending money only shortly before its box is due.
- **Numbers:** Brands that send from stock at any time: 20% (310 of 1,631 shop-and-brand pairs in the 128 shops). Book closes 120 to 240 days before the season (middle 178). Styles shown 14 to 45 days before the close. Owner sends 0 to 14 days before the close. Cap: 4 to 26 weeks of recent goods sold, at cost (middle 16). Counted against spending from 14 to 60 days before the box.
- **Variation:** By brand and owner.
- **Over time:** Fixed.
- **Basis:** Founder: estimate. 29 Dec 2026: "orders for a season go out about twice a year, 4 to 8 months ahead, and some lines every quarter." The rest is engineering judgement.
- **Where:** `world/season_orders.py` · `book_of`, `orders_ahead`, `ahead_terms`, `as_many_as_they_dare`, `not_counted_yet`; `assembly_back_office.py` · `_order_ahead`, `_line_ahead`.
- **Example:** A boot's season starts 1 October. Its brand's book closes 178 days before, on 6 April. The owner sends the order on 1 April, sized by what size 9s were selling in March.
- **May be unrealistic:** The "season" being ordered for is the item's private season (DEM-012), which can start in any month, so pre-season orders trickle out all year instead of in two buying seasons. The size of a pre-season order uses the shop's sales pace on the night it is sent, months before, and the owner cannot cancel or cut it later.
- **Cannot represent:** Two buying seasons a year, trade-show buying, cancelling or reducing a forward order, a brand cutting an order ("allocations"), paying a deposit.
- **If wrong, affects:** Pre-season buying advice, which is where most of an independent's money is committed.
- **Validate:** High.
- **Ask:** "For next autumn, when do you place orders, with how many brands, and can you change them afterwards?"
- **Status:** Active.

### OWN-024 · Seven owners in ten expect the trading seasons, with varying accuracy

- **Assumes:** Some owners buy as if every coming month will be like the last. Others expect Christmas, Black Friday and the rest, with an idea of their strength that lies between a generic guess and the truth for their shop.
- **How it works:** The owner knows the dates. For each of the five trading seasons (ENV-008) they hold a believed strength = truth weighted by their "sight" + a guess weighted by the rest. When sizing a refill or a buy, the target is scaled by (how busy they expect the days ahead) ÷ (how busy the days they have just seen were).
- **Numbers:** Sees no season: 30% of owners (37 of the 128). Sight of the others: 0 to 0.9 (middle 0.40).
- **Variation:** By owner.
- **Over time:** Fixed. The owner does not improve after living through a Christmas.
- **Basis:** Engineering judgement.
- **Where:** `world/season_view.py` · `season_view`, `SeasonView.percent`; `world/merchant.py` · `_target`.
- **Example:** In mid-November an owner who believes December is 1.7 times as busy orders 1.7 times the usual refill. An owner who sees nothing orders the November amount and runs short.
- **May be unrealistic:** That three owners in ten do not anticipate Christmas, and that nobody learns after the first one. Also, the view is about *footfall* only: no owner expects particular products to sell in particular seasons, because none do (DEM-019).
- **Cannot represent:** Learning from last year, a product-specific seasonal plan.
- **If wrong, affects:** The baseline owner's seasonal skill, and so how impressive a seasonal forecast looks beside it.
- **Validate:** High.
- **Ask:** "How do you plan stock for your busiest weeks? From last year's figures, from feel, or not specially?"
- **Status:** Active in some shops (91 of 128).

---

## Markdowns and offers

### OWN-025 · An item is marked down after it has not sold for a set number of days

- **Assumes:** The trigger for a markdown is silence: no sale for the owner's waiting time, while the record shows stock.
- **How it works:** The owner looks at a shoe (a style in a colour) on its review evenings. If enough of its in-stock sizes have been quiet for the waiting time, it is marked down. For most shoes the markdown covers every size. For the rest, only the quiet sizes. The new price starts the next morning. The clock restarts at the start of an item's season.
- **Numbers:** Waiting time 20 to 180 days, short ones likelier (middle of the 128 shops 52). Share of in-stock sizes that must be quiet: 30% to 100% (middle 66%). Share of shoes marked down in every size: 50% to 100% (middle 76%).
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement. The founders' answer ("unsold 2 to 3 months before markdown") falls inside the range and near the middle.
- **Where:** `world/habits.py` (`markdown_after_days`); `world/style_markdowns.py` · `markdowns_by_shoe`; `world/buying.py` · `plan`.
- **Example:** A loafer in four sizes. Three have not sold for 52 days. The owner marks the whole shoe down tomorrow.
- **May be unrealistic:** The only trigger is days without a sale. Owners also mark down by the calendar (end-of-season sale), by how much stock is left, by cash need, and by what is arriving. An item selling one pair a month with 30 pairs left is never marked down here.
- **Cannot represent:** An end-of-season sale on a date, markdown by weeks of cover, markdown to make room or raise cash (except the rescue "clear", part 07).
- **If wrong, affects:** Markdown-timing advice and how much old stock simulated shops carry.
- **Validate:** High.
- **Ask:** "What makes you decide to mark a style down: a date, how many are left, how long since it sold?"
- **Status:** Active.

### OWN-026 · The size of a markdown is drawn per item from the owner's own range, and a quarter of items are never marked down

- **Assumes:** Each owner has a mildest and a deepest first markdown, and a share of items they will not reduce at all.
- **How it works:** When an item's time comes, a die fixed for that item decides: keep full price, or a whole-percent discount drawn evenly between the owner's limits. The same item always gets the same answer.
- **Numbers:** Never marked down: 0% to 50% of items per owner (middle 27%). Mildest 5% to 30% off (middle 18%). Deepest up to 70% (middle 43%).
- **Variation:** By owner and item.
- **Over time:** Fixed.
- **Basis:** Engineering judgement. The founders' "markdown 40 to 60% off" sits at the deep end of most owners' first markdown and inside the range of later steps (OWN-027).
- **Where:** `world/merchant.py` · `markdown_of`; `world/habits.py` · `HabitDraws.limits`, `full_price_share`.
- **Example:** An owner's range is 10% to 21%. One slow style gets 14% off, another 20%, and a third is never reduced.
- **May be unrealistic:** The depth is random within the range. It does not depend on how old the item is, how many are left, what it cost or how it responds. Odd percentages (17%, 23%) are as likely as round ones.
- **Cannot represent:** Standard markdown steps (20/30/50), pricing to a price point ($49.99), protecting margin above cost.
- **If wrong, affects:** Markdown-depth advice.
- **Validate:** High.
- **Ask:** "What are your usual markdown steps? Do you ever go below cost?"
- **Status:** Active.

### OWN-027 · Three owners in four go deeper if a marked-down item still does not sell

- **Assumes:** After a further quiet period at the lower price, most owners take more off, in steps, to a floor of their own.
- **How it works:** On a review evening, if enough of a marked-down shoe's sizes have not sold at the current price for the owner's "again after" days, the discount rises by the owner's step, never beyond their deepest. Most owners judge by the shoe: it is quiet only if none of its sizes sold.
- **Numbers:** Never go deeper: 25% of owners (24 of the 128). Again after 14 to 60 days (middle 41). Step 10% to 30% of full price (middle 19%). Deepest 40% to 80% off (middle 62%). Judge by the shoe: 80% of owners (104 of the 128).
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/markdown_steps.py` · `markdown_steps`, `deeper`, `as_one_shoe`.
- **Example:** 20% off on 1 March. No sale by 11 April. Now 39% off. No sale by 22 May. Now 58% off.
- **May be unrealistic:** A markdown can go below cost with no check (a 2.3 markup breaks even at 57% off).
- **Cannot represent:** A floor at cost, a final "clearance" price point.
- **If wrong, affects:** Markdown cadence advice.
- **Validate:** Medium.
- **Ask:** "If a marked-down style still doesn't move, how long before you cut again, and where do you stop?"
- **Status:** Active in some shops (104 of 128).

### OWN-028 · A markdown ends only when the record says the last pair is gone

- **Assumes:** Once marked down, an item stays marked down until the system shows zero. One owner in five restores the full price when a large refill arrives.
- **How it works:** Each evening, markdowns on items whose record is at zero are removed. For "full price" owners, a shoe goes back to full price when at least half of its in-stock sizes received new stock that day. The owner accepts every markdown the rule proposes (the code marks this as interim).
- **Numbers:** None beyond OWN-029.
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Placeholder for the acceptance rule ("INTERIM: the owner accepts every markdown the policy proposes"; "INTERIM: a markdown ends when the system says the last unit is gone").
- **Where:** `assembly_back_office.py` · `_review`, `_mark_down`; `world/markdown_steps.py` · `back_to_full_price`.
- **Example:** A size with a wrong record (system says 1, shelf has 0) stays "on markdown" indefinitely with nothing to sell.
- **May be unrealistic:** Sales end on dates. Here a markdown has no end date. A founder said (Ishnoor, 29 Dec 2026) that "a shoe never goes back to the full price at the end of its season". Here it can: once the record says the last marked-down pair is gone, a later delivery goes on sale at full price. The builders counted 92 shoes that went back to full price in 32 shops, 49 of them seasonal shoes restocked for their next season, and changed nothing (`ml/docs/world/MARKDOWN-STEPS.md`).
- **Cannot represent:** A two-week sale that ends, bringing prices back up.
- **If wrong, affects:** Tests of markdown-end timing.
- **Validate:** Medium.
- **Ask:** "Do your markdowns ever come back up?"
- **Status:** Active.

### OWN-029 · Half of owners stop reordering a shoe once it is marked down

- **Assumes:** Owners differ in what they do about refills of a marked-down shoe.
- **How it works:** Three ways: "runs out" (nothing more is ordered until the marked-down pairs are gone), "tag stays" (it is refilled and the new pairs carry the lower price too), "full price" (it is refilled, and returns to full price when many sizes arrive at once).
- **Numbers:** Runs out 50% of owners, tag stays 30%, full price 20%. In the 128 shops: 57, 43 and 28.
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/markdown_steps.py` (`REFILLS`); `world/buying.py` · `plan`.
- **Example:** A "tag stays" owner keeps buying a shoe at full cost to sell at 30% off.
- **May be unrealistic:** "Tag stays" for three owners in ten: reordering at full cost to sell at a markdown is hard to believe as a standing habit.
- **Cannot represent:** Not applicable.
- **If wrong, affects:** Margin in those shops.
- **Validate:** Medium.
- **Ask:** "Would you ever reorder a style that is on markdown?"
- **Status:** Active.

### OWN-030 · Every few weeks the owner may run a short offer on a random item or the whole shop

- **Assumes:** On a fixed rhythm the owner considers an offer. What it covers, how long it runs and how deep it is are drawn at random.
- **How it works:** Every so many days, a die picks: no offer, the whole shop, one style, or one style in one colour (each equally likely). The style is picked at random from everything on sale. It lasts 1, 3, 7 or 14 days, at a discount from the owner's offer range. Where an offer and a markdown overlap, the larger discount applies.
- **Numbers:** Rhythm 14 to 56 days (middle of the 128 shops 26). Offer range: mildest 5% to 30% (middle 18%), deepest up to 60% (middle 39%). First offer no earlier than a drawn day in the first weeks.
- **Variation:** By owner.
- **Over time:** Fixed rhythm, unrelated to the calendar.
- **Basis:** Placeholder ("INTERIM: now and then the owner may put something on offer").
- **Where:** `world/promotions.py` · `campaign`, `prices`; `assembly_back_office.py` · `_maybe_start_a_campaign`.
- **Example:** On a Tuesday in February an owner takes 32% off the whole shop for three days, for no reason. A quarter of all offer decisions are storewide.
- **May be unrealistic:** Offers are not tied to Black Friday, Boxing Day, back to school or the end of a season, and not aimed at slow stock. A storewide sale roughly every 100 days at random is not how shops promote. And an offer brings nobody in (CUST-005).
- **Cannot represent:** Event sales, promotions planned around the calendar, brand-funded promotions, "buy one get one", clearance events, any advertising.
- **If wrong, affects:** Any model learning the effect of promotions, and seasonal sales patterns (the simulated Black Friday is a footfall peak with no offers attached).
- **Validate:** High.
- **Ask:** "List the sales and offers you ran last year, with dates. What triggered each?"
- **Status:** Active.

---

## The range

### OWN-031 · When new styles arrive, most owners drop as many slow ones

- **Assumes:** On the evening a collection goes on sale, an owner drops old items to make room: one for each arrival (six owners in ten), one for every two (three in ten), or none (one in ten). In a shop with no collections, the owner trims a twentieth of the range every 13 weeks.
- **How it works:** Candidates are the slower-selling half of the range over the last 13 weeks, on sale for at least 8 weeks. They are ranked by sales pace times the owner's personal liking, and the lowest go. The last six items are never dropped. A seasonal item out of season is judged by its last season. Sales pace here is *not* corrected for days out of stock.
- **Numbers:** Per arrival: 1 (82 of the 128 owners), 0.5 (30), 0 (16). Liking: an owner's "taste" of 0 to 1 means a loved item counts as if it sold up to 2.7 times as much and a hated one 2.7 times less (middle taste 0.54).
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/range_drops.py` · `drop_rule`, `is_review`, `drops`; `world/level_shelves.py` (`PER_ARRIVAL`); `assembly_back_office.py` · `_look_at_the_range`, `_range_items`.
- **Example:** Ten new items arrive. The owner drops the ten slowest old ones by their own reckoning, including one that sold little only because it was out of stock for most of the 13 weeks. The code says this is intended: "it is the demand that a till never sees."
- **May be unrealistic:** The trigger is arrivals, not seasons or space. A dropped item can never come back.
- **Cannot represent:** Space limits forcing drops, bringing a style back, a brand discontinuing a style being the reason (that is separate: OWN-034).
- **If wrong, affects:** Range-pruning advice and the "wrongly dropped" cases Jambo wants to catch.
- **Validate:** High.
- **Ask:** "How do you decide which styles not to carry again? Have you dropped one and regretted it?"
- **Status:** Active in some shops (112 of 128 drop something).

### OWN-032 · Leftovers of a dropped item are sold to a jobber after one to six months, for a fraction of cost

- **Assumes:** A dropped item's remaining pairs stay on sale. After a while most owners clear whatever is left in bulk.
- **How it works:** After the owner's clearing delay, every remaining unit of the dropped item leaves the shop the next morning. The shop receives a share of what the units cost. It is booked as money in, on a line of its own, and not as a sale.
- **Numbers:** Never clears: 10% of owners (16 of the 128). Delay 28 to 182 days, shorter likelier (middle 76). Proceeds 5% to 50% of cost (middle 26%).
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/level_shelves.py` · `level_shelves`, `is_cleared`, `clearing_cents`; `assembly_back_office.py` · `_leftovers`, `_sell_the_leftovers`; `core/store_run.py` · `_clear_out`.
- **Example:** 14 pairs that cost $40 each are sold to a clearance buyer for $146 in total.
- **May be unrealistic:** A buyer is always available, at once, for any quantity, at a fixed share of cost.
- **Cannot represent:** Donating, returning to the supplier, selling online, a jobber refusing odd sizes.
- **If wrong, affects:** The modelled cost of dead stock.
- **Validate:** Medium.
- **Ask:** "How do you get rid of what will not sell even on markdown, and what do you get for it?"
- **Status:** Active.

### OWN-033 · Two owners in three cancel an order that is too late

- **Assumes:** An owner waits a set number of days past the promised date, then cancels what has not come. A third never cancel.
- **How it works:** On the day an order is placed, the supplier's hidden delivery plan is cut off at the owner's patience. Anything that would have come later becomes a cancellation on that last day, with nothing to pay.
- **Numbers:** Never cancels: a third of owners (34 of the 128). Others wait 7 to 90 days past the promise, shorter likelier (middle 22).
- **Variation:** By owner.
- **Over time:** Fixed.
- **Basis:** Engineering judgement. The one owner's answer on record, "cancels after 15 days" (Shop A), is inside the range.
- **Where:** `world/late_orders.py` · `late_patience`, `cancel_late`.
- **Example:** An order promised for 1 May has not come by 23 May. The owner cancels it.
- **May be unrealistic:** The supplier always accepts the cancellation at no cost. The same patience applies to a fill-in and to a pre-season order placed six months earlier.
- **Cannot represent:** A supplier refusing a cancellation, a cancellation fee, patience that depends on how badly the item is needed.
- **If wrong, affects:** Late-delivery advice.
- **Validate:** Medium.
- **Ask:** "How late does an order have to be before you cancel it? Does the supplier always accept?"
- **Status:** Active in some shops (94 of 128).

### OWN-034 · The owner acts on what suppliers say about availability

- **Assumes:** When a supplier answers that it has none of an item until a date, the owner stops ordering it until then. When it says the item is no longer made, the owner gives it up.
- **How it works:** The answer comes one to five days after the order, as a row in the shop's records. The owner reads the records, not the supplier's hidden plan.
- **Numbers:** In part 06 (SUP).
- **Variation:** By supplier.
- **Over time:** Fixed.
- **Basis:** Structural.
- **Where:** `assembly_back_office.py` · `_read_the_answers`, `_is_given_up`, `_line` (`dropped`).
- **Example:** "None until 12 March." The owner does not reorder that size until 12 March, and loses the sales in between.
- **May be unrealistic:** The owner never looks for the item from another source.
- **Cannot represent:** A second source for the same product, buying from another retailer, a substitute style suggested by the rep.
- **If wrong, affects:** Supply-gap advice.
- **Validate:** Low.
- **Ask:** (None.)
- **Status:** Active.

---

### OWN-035 · What the owner never does

- **Assumes:** The owner's decisions are: how many to order, when to mark down and by how much, random offers, which items to drop, when to clear leftovers, when to cancel a late order, what to count, and the money steps of part 07.
- **How it works:** Checked by reading the owner's morning and evening routine and the buying, markdown and range rules it calls, and by searching the code for the words (part 01 lists the searches). No decision was found to: change an item's full price (only brands do, PRC-006); choose which new styles to take (OWN-016); add or drop a supplier; add a size to a style; negotiate cost, terms or delivery; return goods to a supplier; move stock to or from another shop; pack stock away for next year; change opening hours; advertise (the one exception is the rescue step "win back", part 07); display or merchandise; take a special order; or hire, train or schedule staff (hours can be cut in a loss, part 07).
- **Numbers:** None.
- **Variation:** None.
- **Over time:** Never changes.
- **Basis:** Structural.
- **Where:** `assembly_back_office.py` · `morning`, `evening`, `_review`.
- **Example:** An owner with too many size 12s cannot send them back, swap them or move them. They sit until they sell, are marked down or are cleared.
- **May be unrealistic:** Several of these are everyday tools for an independent: returns to vendor, swaps with a friendly shop, special orders, choosing what to buy.
- **Cannot represent:** Each item in the list above.
- **If wrong, affects:** The set of recommendations Jambo can test here. Anything outside "order, mark down, drop, count" has no simulated consequence.
- **Validate:** High.
- **Ask:** "Apart from reordering and markdowns, what do you do to fix a stock problem?"
- **Status:** Absent.
