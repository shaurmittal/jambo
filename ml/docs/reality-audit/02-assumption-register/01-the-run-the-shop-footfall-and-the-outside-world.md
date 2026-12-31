# Register part 01: the run, the shop, footfall and the outside world

Prefixes in this part: **RUN** (how a simulated day works), **SHOP** (what a shop is), **TRAF** (how many people come and when), **ENV** (weather, holidays, seasons, shocks, the street).

How to read an entry is in `00-README.md`. File paths are under `ml/src/jambo_ml/simulate/`.

---

## RUN: how a simulated day works

### RUN-001 · Every shop is a world of its own

- **Assumes:** Nothing that happens in one shop can reach another shop. There is no market in which shops compete.
- **How it works:** Each shop is built from its own settings and run by itself from its first day to its last. The program finishes one shop before it starts the next.
- **Numbers:** 128 shops in the audited set, in 4 batches of 32. Each batch has its own starting number ("seed").
- **Variation:** Shops in one batch share three things by design: the weather of their time zone (ENV-001), the fashion trends of their region, and the suppliers' own habits. They share no customers, no stock and no money.
- **Over time:** Never changes.
- **Basis:** Structural. The builders chose it so that each shop can be made again exactly.
- **Where:** `core/run.py` · `run_stores`; `generate.py` · `_make_store`.
- **Example:** If the shop "across the street" sells out of a popular boot, none of its disappointed customers walk into your shop. There is no shop across the street.
- **May be unrealistic:** Real independents lose and win customers to named neighbours, chains and online sellers every day.
- **Cannot represent:** A competitor opening or closing, a competitor's sale, customers comparing prices between shops, two shops fighting over a supplier's limited stock.
- **If wrong, affects:** Markdown and pricing advice (no competitor to undercut you), any forecast that should react to a rival's promotion.
- **Validate:** High.
- **Ask:** "When a nearby shop or a chain runs a sale, how much of your week's sales do you lose, and how fast do you notice?"
- **Status:** Active (it is how the program is built).

### RUN-002 · A business is exactly one shop

- **Assumes:** Every owner has one location. There are no second showrooms, warehouses or sister shops.
- **How it works:** The record of a shop has one stock, one till, one bank balance and one owner.
- **Numbers:** One location per business, always.
- **Variation:** None.
- **Over time:** A shop never opens a second location and never moves.
- **Basis:** Structural. The one real shop the founders described ("Shop A") has two showrooms, so the world does not contain the kind of shop that the one interview was about.
- **Where:** `core/interfaces.py` · `StoreScenario`; `world/business.py` · `Store`.
- **Example:** An owner with a downtown shop and a mall shop cannot send the last size 9 from one to the other.
- **May be unrealistic:** Many established independents run two or three doors.
- **Cannot represent:** Transfers between locations, a shared stockroom, one owner splitting attention across shops.
- **If wrong, affects:** Any "move stock from A to B" recommendation cannot be trained or tested here at all.
- **Validate:** Medium (depends on whether pilot shops have more than one door).
- **Ask:** "How many doors do you run, and how often do you move stock between them?"
- **Status:** Absent (multi-location).

### RUN-003 · Time moves one day at a time, and a day has an opening and a closing hour

- **Assumes:** A shop's life is a row of calendar days. On each day it opens at one hour and closes at another, in its own time zone.
- **How it works:** For each day the program gathers everything that will happen, sorts it by the clock, and works through it once. Customers get a time of arrival to the millionth of a second.
- **Numbers:** 480 days in the audited set, starting Monday 5 January 2026.
- **Variation:** Opening hours differ by shop (SHOP-004), not by day.
- **Over time:** The clock change in spring and autumn is handled, so 10 AM stays 10 AM.
- **Basis:** Structural.
- **Where:** `core/clock.py` · `business_days`; `core/store_run.py` · `StoreRun.run`.
- **Example:** A sale is stamped "Tuesday 14:07:31".
- **May be unrealistic:** Nothing important. This part is sound.
- **Cannot represent:** Anything that happens while the shop is shut (see RUN-006).
- **If wrong, affects:** Little.
- **Validate:** Low.
- **Ask:** None needed.
- **Status:** Active.

### RUN-004 · When two things happen at the same instant, a fixed order decides

- **Assumes:** A late sale is typed in first, then deliveries go on the shelf, then prices change, then returns are taken back, then customers are served, then stock goes missing, then counts are made, then the day closes.
- **How it works:** Each kind of event has a rank from 0 to 7. Ties on the clock are broken by rank.
- **Numbers:** Late entry 0, delivery 1, price change 2, return 3, customer request 4, loss 5, count 6, close 7.
- **Variation:** None.
- **Over time:** Never changes.
- **Basis:** Engineering judgement, with reasons written in the code ("an honest shopper gets to the last pair before a thief does").
- **Where:** `core/ordering.py` · `EventKind`.
- **Example:** A box that arrives at 10:00 is on the shelf for the customer who walks in at 10:00.
- **May be unrealistic:** Only matters in ties, which are rare.
- **Cannot represent:** A delivery that sits unopened in the back while customers are told "we don't have it" (see RUN-005).
- **If wrong, affects:** Little by itself.
- **Validate:** Low.
- **Ask:** None needed.
- **Status:** Active.

### RUN-005 · Everything the owner arranged for today happens at the moment the doors open

- **Assumes:** Deliveries are received, unpacked, counted into the system and put on the shelf at the opening instant. New prices are on every tag at the opening instant. Stock counts and clear-outs also happen then.
- **How it works:** The owner's "morning" hands the program a list of deliveries, prices, counts and clear-outs. All of them are scheduled at the shop's opening time.
- **Numbers:** Time needed to receive and shelve a delivery: zero. Time needed to re-tag a markdown on 200 pairs: zero.
- **Variation:** None between shops. A delivery can be typed in with the wrong quantity (covered later under record keeping), but never late in the day and never left in its box.
- **Over time:** Never changes.
- **Basis:** Structural simplification. No source.
- **Where:** `core/store_run.py` · `_mornings_events`.
- **Example:** A 40-carton spring delivery that arrives on the Saturday before Easter is fully on the shelf for the first customer at 10:00.
- **May be unrealistic:** In a real shop a big delivery on a busy day may sit for days. Carriers arrive mid-afternoon. Re-tagging takes hours.
- **Cannot represent:** Stock that is "in the building but not sellable yet", a backlog of unopened boxes, deliveries that interrupt selling.
- **If wrong, affects:** Replenishment timing (the simulator's lead time ends at the door, a real one ends on the shelf), inventory reconciliation (no "received but not put away" state).
- **Validate:** High.
- **Ask:** "From the carrier's knock to the pair being findable by staff, how long does it take on a quiet day and on a busy one?"
- **Status:** Active.

### RUN-006 · The owner thinks twice a day: before opening and after closing

- **Assumes:** All of an owner's decisions happen in two sittings. In the morning: prices, what arrives, what to count, what to clear out. In the evening: orders, bills, the books.
- **How it works:** The program asks the owner's side two questions a day and never between them.
- **Numbers:** 2 decision moments a day, 7 days a week.
- **Variation:** What an owner does in a sitting differs a great deal (owner habits, in a later part). That they sit down twice every day does not.
- **Over time:** Never changes.
- **Basis:** Structural.
- **Where:** `core/interfaces.py` · `BackOffice.morning`, `BackOffice.evening`.
- **Example:** A shoe sells out at noon. The owner cannot phone the supplier at 12:05. The earliest reaction is that evening.
- **May be unrealistic:** The opposite problem is larger: the simulator's owner is at the desk every single evening, including Christmas Day (RUN-007).
- **Cannot represent:** A quick mid-day decision, a decision put off for a week because the owner was busy.
- **If wrong, affects:** How fast a real owner would act on a Jambo recommendation. Here every recommendation could be acted on the same night.
- **Validate:** Medium.
- **Ask:** "On which days of the week do you actually sit down to order and pay bills?"
- **Status:** Active.

### RUN-007 · The owner is never ill, never away and never too tired

- **Assumes:** The owner's morning and evening happen on every calendar day of the run, including days the shop is shut.
- **How it works:** On a closed day "the owner's side goes on as usual" (the code's words). Orders can be placed and bills paid.
- **Numbers:** Owner attendance: 100% of days.
- **Variation:** Some owners review an item less often by habit, and some skip a share of reviews at random (later part). No owner has a stretch of days off.
- **Over time:** Never changes.
- **Basis:** Structural. No source.
- **Where:** `core/store_run.py` · module note and `_evening`.
- **Example:** An owner on a two-week holiday in August still reviews every size every evening.
- **May be unrealistic:** Real owners fall ill, travel to trade shows, take holidays and have family emergencies. Ordering often stops for a week or two.
- **Cannot represent:** Owner absence, delegation to a manager, what staff do when the owner is away.
- **If wrong, affects:** The value of Jambo is partly "it keeps watching when you cannot". The simulator has no period in which nobody is watching, so that value cannot be measured here.
- **Validate:** High.
- **Ask:** "How many weeks a year is nobody placing orders, and what breaks when that happens?"
- **Status:** Absent (owner absence).

### RUN-008 · On a closed day nobody comes, nothing is returned and nothing goes missing, but boxes still arrive

- **Assumes:** A shut shop has no customers, no returns and no theft or damage. Deliveries still land and are booked in.
- **How it works:** Customers who would have returned something come on the next open day. Deliveries are processed at the usual opening instant even though the shop is shut.
- **Numbers:** In the 128 shops the number of closed days in 480 ranges from 3 to 82. The middle shop has 11. Shops with a weekly day off have about 70 to 80.
- **Variation:** Caused by the shop's calendar (ENV-005 to ENV-007).
- **Over time:** No.
- **Basis:** Engineering judgement. The builders' own log notes that deliveries on closed days were left because moving them needed a change in another lane.
- **Where:** `core/store_run.py` · `_troubles_of`, `_shoppers_and_close`; `ml/docs/overnight-log.md` decision 20.
- **Example:** A carton "arrives" on Christmas Day at a shop that is shut, and is on the record that morning.
- **May be unrealistic:** Carriers do not deliver to a locked shop. Most suppliers bring nothing on a weekend (SUP-013), which softens this, but public holidays and the shop's own day off are not treated the same way: the supplier's rule knows weekdays only. Confirmed in nine shops run for this audit: in eight of them boxes were booked in on days the shop was shut, 370 delivery lines in all (`checks/sum6.py`).
- **Cannot represent:** A missed delivery attempt, a break-in while shut.
- **If wrong, affects:** Small errors in delivery dates around holidays.
- **Validate:** Low.
- **Ask:** "What happens to a delivery that comes on your day off?"
- **Status:** Active.

### RUN-009 · A customer asks for one exact item and takes the first acceptable one that is physically there

- **Assumes:** Each buying customer arrives wanting one unit of one style, colour and size, with an ordered list of substitutes (possibly empty). They get the first on the list that is really on the shelf. If none is, they leave with nothing.
- **How it works:** The checkout walks down the customer's list and sells the first item with at least one physical unit.
- **Numbers:** One unit per request. With the "baskets" setting some customers make a second request in the same visit.
- **Variation:** The length of the substitute list is drawn per shop and per customer (customer part).
- **Over time:** No.
- **Basis:** Structural.
- **Where:** `inventory/checkout.py` · `checkout`.
- **Example:** "Brown oxford, size 9. If not, the black one in 9. If not, I'll leave."
- **May be unrealistic:** A real customer's choice is shaped by the salesperson ("we don't have that, but try this"). Here the list is fixed before the customer walks in and nobody in the shop can change it.
- **Cannot represent:** Selling skill, up-selling, a customer talked into a different brand, a customer who came in with no idea and was sold something.
- **If wrong, affects:** Estimates of lost sales (a good salesperson rescues many of them), substitution patterns a model learns.
- **Validate:** High.
- **Ask:** "When the size is missing, how many of ten customers does a good salesperson turn into a sale of something else, and how many does a new hire?"
- **Status:** Active.

### RUN-010 · Every customer is served at once, however many arrive

- **Assumes:** There is no queue, no waiting for a salesperson, no limit on how many customers can be helped in an hour.
- **How it works:** Each request is answered at the instant the customer arrives. The number of staff on the floor does not exist as a quantity.
- **Numbers:** Service time: zero. Customers lost to a busy floor: zero.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural. No source.
- **Where:** `core/store_run.py` · `_serve`, `_sell`. A search of every file of the simulator finds no "employee", "queue" or "commission" at all. "Staff" exists only as a wage bill (money part) and as the unnamed "somebody" who corrects a stock record.
- **Example:** On the Saturday before Christmas a shop with one person on the floor serves 200 customers with the same success as on a quiet Tuesday.
- **May be unrealistic:** In shoe retail every sale needs a person to fetch sizes from the back. On peak days customers walk out unserved.
- **Cannot represent:** Lost sales from under-staffing, the link between the staff schedule and sales, a busy day being chaotic.
- **If wrong, affects:** Jambo's Schedule page is about staffing. The simulator says staffing has no effect on sales, so no staffing recommendation can be trained or tested on it. Forecasts of peak days will be too high for an under-staffed real shop.
- **Validate:** High.
- **Ask:** "On your busiest day, how many people leave because nobody could help them?"
- **Status:** Absent (service capacity).

### RUN-011 · The price paid is the price on the till that day

- **Assumes:** Nobody bargains. No salesperson gives a discount on their own authority. No coupon, loyalty discount or price match exists.
- **How it works:** The sale is recorded at the published price of the item on that day, which already includes any markdown.
- **Numbers:** Bargaining: 0% of sales. Unrecorded discounts: 0%.
- **Variation:** Prices differ by shop and day (pricing part). The gap between tag and till is always zero.
- **Over time:** No.
- **Basis:** Structural. No source.
- **Where:** `core/store_run.py` · `_sell` ("They pay what the till says, on the day they buy it").
- **Example:** A regular who always gets "ten percent for you" pays full price here.
- **May be unrealistic:** Independent shops give informal discounts to regulars, for a second pair, for cash, or to close a sale.
- **Cannot represent:** Staff-authorised discounts, haggling, friends-and-family prices, a discount keyed in as a price override.
- **If wrong, affects:** Margin forecasts (real margins leak), markdown models (real data has discounts no rule explains).
- **Validate:** Medium.
- **Ask:** "What share of your sales go out at something other than the tag price, and who is allowed to decide?"
- **Status:** Absent (informal discounts).

### RUN-012 · A return is planned on the day of the sale, and the refund is always the full amount paid

- **Assumes:** Whether a customer will bring an item back, and after how many days, is fixed (hidden) at the moment they buy. If the shop takes returns, the refund is in full, in money, at the price paid. The item goes back on the shelf if it is still sellable, and is written off there and then if it is not.
- **How it works:** The customer's hidden plan carries a number of days. On that day (or the next open day) they come in at a random time of the opening hours.
- **Numbers:** Refund: 100% of the price paid. Returns after the run ends are dropped.
- **Variation:** How many return, when, and how many are sellable are drawn per shop (customer part).
- **Over time:** No.
- **Basis:** Engineering judgement. The code marks the rule as interim.
- **Where:** `core/store_run.py` · `_return_of`, `_take_back`.
- **Example:** A customer who bought boots at 30% off on the 3rd brings them back on the 17th and gets exactly what she paid.
- **May be unrealistic:** Real shops refuse returns after a window, give store credit, refuse worn pairs, or accept a return with no receipt at the current (lower) price.
- **Cannot represent:** A return the shop refuses, store credit, a return window, a return that is never keyed in, a customer returning to a different shop.
- **If wrong, affects:** Net demand forecasts, the cash forecast after a busy season.
- **Validate:** Medium.
- **Ask:** "Of ten returns, how many are money back, how many store credit, how many an exchange, and how many do you refuse?"
- **Status:** Active. An exchange for another size exists as a separate rule (customer part).

### RUN-013 · Stock is two numbers: what is on the shelf and what the system says

- **Assumes:** For every size of every shoe the world keeps the true count and the recorded count. They start equal (except in shops with "wrong boxes") and drift apart for six named reasons.
- **How it works:** A sale and a delivery move both numbers. Six things move only one: a recount or typing mistake (record only), theft or unrecorded damage (shelf only), a delivery typed in wrong, a sale typed in a day late, a sale rung up as the wrong size, and a pair put back in the wrong box.
- **Numbers:** See the record-keeping part for the chances of each.
- **Variation:** By shop.
- **Over time:** The gap grows until someone counts.
- **Basis:** Engineering judgement. The mechanism is a strength of this simulator.
- **Where:** `inventory/ledger.py` · `Inventory`.
- **Example:** The system says 2 pairs of the black loafer in 10. One was stolen in March. A customer asks, staff look, and find one.
- **May be unrealistic:** The list of reasons is short. Missing from it: stock on display or in the window, a pair held for a customer, a pair out on approval, a mate missing from a pair, stock in a second location.
- **Cannot represent:** A unit that is physically present but not for sale.
- **If wrong, affects:** Inventory reconciliation features and "phantom stock" detection.
- **Validate:** Medium.
- **Ask:** "When the system says you have a pair and you cannot sell it, what are the five commonest reasons?"
- **Status:** Active.

### RUN-014 · The recorded stock can go below zero

- **Assumes:** The stock system allows negative numbers, "as in a real system".
- **How it works:** A sale keyed in after a count can take the record below zero. The next count puts it right.
- **Numbers:** No floor.
- **Variation:** Only happens where late entries or wrong rings occur.
- **Over time:** No.
- **Basis:** Engineering judgement.
- **Where:** `inventory/ledger.py` · `adjust_record`, `enter_sale`.
- **Example:** The record shows -1 pair of a size for half a day.
- **May be unrealistic:** Some POS systems block negative stock. Then staff cannot ring the sale and use a "misc" key instead, which is a worse data problem the simulator does not have.
- **Cannot represent:** A POS that refuses the sale.
- **If wrong, affects:** File readers and reconciliation logic that assume or forbid negatives.
- **Validate:** Low.
- **Ask:** "Does your POS let stock go negative?"
- **Status:** Active.

### RUN-015 · A pair that is in the shop is instantly found

- **Assumes:** The shop has one pool of stock. There is no stockroom, no display wall as a place, no time to search. If a unit exists and is in the right box, the customer gets it.
- **How it works:** The checkout asks only whether the physical count is above zero.
- **Numbers:** Search failures: none, except through the "wrong box" rule (a pair in the box of the next size).
- **Variation:** Wrong boxes differ by shop (record-keeping part).
- **Over time:** No.
- **Basis:** Structural.
- **Where:** `inventory/checkout.py`; `inventory/ledger.py`.
- **Example:** A new part-timer finds the last size 7 in a 3,000-pair back room in zero seconds.
- **May be unrealistic:** "We have it but I can't find it" is a daily event in shoe shops, and a new employee loses more sales this way than an old hand.
- **Cannot represent:** Stockroom layout, capacity, display pairs, staff skill at finding stock.
- **If wrong, affects:** The gap between "in stock" and "sold" in real data will be larger than a model trained here expects.
- **Validate:** Medium.
- **Ask:** "How often is a sale lost because the pair was there but not found in time?"
- **Status:** Partial (only via wrong boxes).

### RUN-016 · When a shop closes for good, its story simply stops

- **Assumes:** On the evening a shop fails, its records end. Orders on the way never arrive. Nothing is liquidated and nobody is paid.
- **How it works:** The owner's side sets a flag and the run for that shop ends that evening.
- **Numbers:** In the audited set 26 of 128 shops close within 480 days (17 of 97 existing shops, 9 of 31 new ones). That figure is from the builders' own count on the coordination thread and was confirmed by a second count there; it was not recomputed for this audit.
- **Variation:** Caused by unpaid rent or wages (money part).
- **Over time:** One-way.
- **Basis:** Engineering judgement.
- **Where:** `core/store_run.py` · `_evening` (`closes_for_good`).
- **Example:** A shop's last row is an ordinary Tuesday. There is no closing-down sale in the data.
- **May be unrealistic:** Real closures are preceded by weeks of going-out-of-business sales, returns to vendors and unpaid supplier bills.
- **Cannot represent:** Liquidation, a sale of the business, a closure for a reason other than money (retirement, lease lost, illness).
- **If wrong, affects:** Anything that tries to recognise a shop in its final months.
- **Validate:** Medium.
- **Ask:** "What did the last three months look like in shops you saw close?"
- **Status:** Active.

### RUN-017 · The same starting number always makes the same world

- **Assumes:** All chance comes from named, repeatable streams of random numbers. One customer's luck never changes another's.
- **How it works:** Every use of chance has a name such as "arrivals / shop 3 / 2 March". The name plus the seed fixes the numbers.
- **Numbers:** The audited set uses seeds 42, 7, 11 and 23. A training dataset draws a 128-bit random seed per batch.
- **Variation:** This is what makes shops differ from each other at all: each draws its own values.
- **Over time:** No.
- **Basis:** Structural. Sound engineering.
- **Where:** `core/streams.py` · `stream`; `make_dataset.py` · `_draw_seed`.
- **Example:** Making shop 3 of seed 42 twice gives the same 480 days, row for row.
- **May be unrealistic:** One consequence matters: most traits of a shop are drawn **independently of each other** from separate streams. A shop's opening hours know nothing of its traffic, its weekend pattern knows nothing of its type, and so on. Entries below flag each case.
- **Cannot represent:** Traits that go together for a common hidden reason (a mall shop is open late AND busy at weekends AND pays high rent).
- **If wrong, affects:** A model sees combinations that do not occur in life and never sees the correlations that do.
- **Validate:** High (as a theme; see SHOP-012).
- **Ask:** See SHOP-012.
- **Status:** Active.

### RUN-018 · The first 90 days of every shop are not scored

- **Assumes:** A shop "finds its feet" in its first 90 days, so models are neither trained nor tested on them.
- **How it works:** The dataset index carries a number of start-up days. The loader hands out the first scored day.
- **Numbers:** 90 days.
- **Variation:** None.
- **Over time:** Not applicable.
- **Basis:** Engineering judgement, confirmed by Shaurya (builders' log, recommendation 12).
- **Where:** `make_dataset.py` · `START_UP_DAYS`.
- **Example:** A shop that starts on 5 January is first scored on 5 April.
- **May be unrealistic:** It hides the simulator's weakest stretch from scoring. That is a reasonable choice, but a real pilot shop's first uploaded file is not a start-up period, it is the middle of a long history.
- **Cannot represent:** A shop with years of history before the first row.
- **If wrong, affects:** How well models handle a shop on day one of using Jambo.
- **Validate:** Low.
- **Ask:** None needed.
- **Status:** Active (in the dataset tooling).

### RUN-019 · What customers want does not depend on what is on the shelf

- **Assumes:** The people who come and what each wants are fixed by the date and the published prices alone, before anybody looks at stock. A separate set of add-on rules then lets the shelf matter in a few named ways.
- **How it works:** The demand generator is never shown the stock. Four add-ons adjust the day's customers afterwards: some stay home after bad experiences, some change what they ask for when a shoe is not on the wall, some wait for a markdown, some come again for a missing size.
- **Numbers:** See the customer part.
- **Variation:** By shop.
- **Over time:** The add-ons carry memory from day to day.
- **Basis:** Structural. The builders chose it so that the same customers can be replayed against a different buying policy.
- **Where:** `core/interfaces.py` · `DemandSource`; `core/store_run.py` · `_shoppers_and_close`.
- **Example:** A shop with a full wall and a shop with a half-empty wall get the same number of people through the door, unless one of the add-ons says otherwise.
- **May be unrealistic:** In life a full, fresh shop pulls more walk-ins. A window display sells. Empty shelves put people off before they ask.
- **Cannot represent:** Stock attracting footfall, the window, merchandising.
- **If wrong, affects:** The measured value of being in stock is understated or overstated depending on the add-ons.
- **Validate:** Medium.
- **Ask:** "Does a fuller shop bring more people in, or only sell more to those who come?"
- **Status:** Active.

### RUN-020 · The owner sees only the shop's own records, plus two things somebody saw with their eyes

- **Assumes:** The owner's decisions can use the stock record, sales, returns, deliveries booked in and suppliers' answers. They cannot use the true shelf, customers who left with nothing, or suppliers' plans. Two exceptions: what the owner cleared out, and which sizes were found missing when a customer asked although the record showed some.
- **How it works:** The owner's side is handed a read-only view built from the observed records. A row counts as seen only after the moment it became available.
- **Numbers:** Not applicable.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural. This discipline is a strength: the simulated owner does not cheat.
- **Where:** `core/owner_view.py` · `OwnerView`; `core/interfaces.py` · `Visible`.
- **Example:** The owner cannot know that six people asked for a size 11 that was never stocked.
- **May be unrealistic:** A real owner knows much more than the records: they stand on the floor, hear what people ask for, see competitors, talk to reps. The simulated owner knows less than a real one about demand and nothing about the outside world.
- **Cannot represent:** The owner's own eyes and ears, staff telling the owner "everyone is asking for the white one".
- **If wrong, affects:** The simulated owner's buying is blinder than a real owner's, so the simulated shop may miss more demand than a real one, which makes Jambo's help look bigger than it would be.
- **Validate:** High.
- **Ask:** "How do you find out what people asked for and could not buy? How much of it reaches you?"
- **Status:** Active.

---

## SHOP: what a shop is

A shop's identity is nine facts, drawn once and fixed for the whole run: an id, footwear or apparel, currency, time zone, opening hour, closing hour, usual visits a week, how the weekend compares with weekdays, and the mix of sizes its customers wear. Everything else about a shop is layered on by later rules.

### SHOP-001 · There are two kinds of shop: footwear or apparel

- **Assumes:** A shop sells shoes or it sells clothes. Never both.
- **How it works:** A coin toss per shop.
- **Numbers:** 50% each when drawn. Of the 128 audited shops, 78 are footwear and 50 apparel (the size limits in SHOP-009 change the mix).
- **Variation:** The type changes the number of sizes (7 or 5), how strong back-to-school is, and a few rules about boxes.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/business.py` · `business`.
- **Example:** "store-3, footwear."
- **May be unrealistic:** Real independents are mixed (shoes plus socks, bags, care products) or specialised (running, kids, work boots, dancewear, bridal, western, orthopaedic). Specialisation drives everything: customer, season, supplier, price.
- **Cannot represent:** A kids' shoe shop, a running specialist, a boutique with accessories, a sit-and-fit comfort shop.
- **If wrong, affects:** Models learn one generic footwear pattern. A specialist pilot shop may look like nothing in the training world.
- **Validate:** High.
- **Ask:** "What kind of shop are you, in the words you would use? What share of sales is not shoes?"
- **Status:** Active.

### SHOP-002 · A shop's location is one of four time zones

- **Assumes:** A shop is in Los Angeles time, New York time, Toronto time or Vancouver time. That is all that is known of where it is.
- **How it works:** One of four pairs of (currency, time zone) is drawn with equal chance.
- **Numbers:** 25% each. In the 128: Toronto 42, New York 34, Los Angeles 27, Vancouver 25.
- **Variation:** The time zone decides which shops share weather and trends. The currency decides the holiday calendar (US or Canadian) and nothing about prices.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/business.py` · `business`.
- **Example:** A "New York time" shop could be in Manhattan, rural Georgia or Miami. The simulator does not know or care.
- **May be unrealistic:** Miami and Maine share a time zone and nothing else that matters to a shoe shop. There is no Central or Mountain time, so Chicago, Texas, Calgary and Winnipeg do not exist.
- **Cannot represent:** City, suburb, small town, tourist town, mall, high street, strip mall; climate; local income; how many people live nearby.
- **If wrong, affects:** Every seasonal and weather pattern a model learns is detached from place.
- **Validate:** High.
- **Ask:** "Describe your street and who walks down it. What would be different about your business ten miles away?"
- **Status:** Partial (time zone only).

### SHOP-003 · Prices are not converted between US and Canadian dollars

- **Assumes:** A Canadian shop's prices are drawn on the same scale as a US shop's. The currency label is the only difference.
- **How it works:** The catalog draws costs and prices in "cents" with no regard to currency. The currency is used for three things: which national holidays apply, a 1.4 conversion when checking the shop against the size limits (SHOP-009), and the label on the sale.
- **Numbers:** Exchange rate used for the size limits: 1.4 Canadian dollars per US dollar.
- **Variation:** None.
- **Over time:** The exchange rate never moves.
- **Basis:** Engineering judgement.
- **Where:** `world/shop_limits.py` · `CAD_PER_USD`, `made_to_sell_cents`.
- **Example:** A shoe that costs $90 in a US shop costs C$90 in a Canadian one.
- **May be unrealistic:** Canadian shelf prices run higher in dollars, and Canadian shops that buy from US brands feel the exchange rate in their costs.
- **Cannot represent:** Currency swings, cross-border shopping, sales tax differences (no sales tax exists at all).
- **If wrong, affects:** Small. Matters only if models compare shops in money terms across the border.
- **Validate:** Low.
- **Ask:** None needed now.
- **Status:** Active.

### SHOP-004 · Opening hours are one opening hour and one closing hour, the same every day

- **Assumes:** A shop opens at the same hour and closes at the same hour on every day it is open, all year.
- **How it works:** The opening hour is drawn from 8, 9, 10 or 11. The closing hour is drawn from 17 to 21. The two draws are independent.
- **Numbers:** Open for 6 to 13 hours. In the 128: 6 hours in 9 shops, 7 in 12, 8 in 15, 9 in 23, 10 in 26, 11 in 21, 12 in 15, 13 in 7.
- **Variation:** Pure chance. Not linked to the kind of shop, its traffic, its weekend pattern or its country.
- **Over time:** Never changes: no short Sundays, no late Thursdays, no extended hours in December, no early closing.
- **Basis:** Engineering judgement. No source.
- **Where:** `world/business.py` · `business` (`open_hour`, `close_hour`).
- **Example:** A quiet shop with 50 visitors a week can be open 8 AM to 9 PM seven days a week.
- **May be unrealistic:** Independents nearly always have shorter Sunday hours, and many extend hours before Christmas. A shop with 50 visitors a week cannot afford 91 opening hours. An 8 AM opening is unusual for a shoe shop.
- **Cannot represent:** Different hours by weekday, seasonal hours, opening late or closing early on a given day, a lunch closure.
- **If wrong, affects:** Hour-of-day patterns, and anything in Jambo's Schedule page that uses hours.
- **Validate:** Medium.
- **Ask:** "What are your hours on each day of the week, and when in the year do they change?"
- **Status:** Active.

### SHOP-005 · How busy a shop is comes from one of three equally likely bands

- **Assumes:** A shop's usual footfall is a number of visits a week drawn from a quiet band, a middle band or a busy band, each as likely as the others.
- **How it works:** A band is picked at random, then a whole number inside it.
- **Numbers:** Quiet 30 to 149 visits a week, middle 150 to 599, busy 600 to 2,400. In the 128 (after the size limits removed the smallest): lowest 49, one in ten below 122, middle 595, one in ten above 1,900, highest 2,390.
- **Variation:** Pure chance. The comment in the code says equal bands were chosen to "stress both sparse and busy stores", which is a testing reason and not a claim about real shops.
- **Over time:** This base number is fixed. Seasons, drift and losses multiply it (ENV entries).
- **Basis:** Engineering judgement. The code header says "All ranges are experimental assumptions."
- **Where:** `world/business.py` · `business`.
- **Example:** 595 visits a week is about 85 people a day through the door.
- **May be unrealistic:** The real mix of independents is unlikely to be one third in each band. "Visits" has no agreed real-world counterpart, because most independents have no door counter.
- **Cannot represent:** A shop whose footfall is set by its location.
- **If wrong, affects:** The share of sparse versus busy sales histories in the training data, which decides what a forecasting model is good at.
- **Validate:** High.
- **Ask:** "On an ordinary weekday and an ordinary Saturday, how many people come through the door, and how many buy?"
- **Status:** Active.

### SHOP-006 · No shop is quieter than a floor of 4 to 6 buying customers a week

- **Assumes:** A shop whose draw would give it fewer buying customers than a floor has its visits lifted to the floor.
- **How it works:** A floor is drawn per shop between 4 and 6 "requests" (customers who ask for something) a week. Visits are raised until visits times the shop's buying share reaches it.
- **Numbers:** Floor 4 to 6 requests a week in the audited configuration (the default of 30 to 40 is replaced by the `low_traffic_floor` setting). In the 128 audited shops the floor moved nobody, because the smallest-shop limit (SHOP-009) had already removed every shop that small.
- **Variation:** By shop.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/business.py` · `business`; `assembly.py` · `LOW_FLOOR_REQUESTS`.
- **Example:** Not triggered in the audited set.
- **May be unrealistic:** Not applicable while the size limit is on.
- **Cannot represent:** Not applicable.
- **If wrong, affects:** Nothing in the audited set.
- **Validate:** Low.
- **Ask:** None needed.
- **Status:** Active, but has no effect in the audited set.

### SHOP-007 · A third of shops are busier at weekends, a third quieter, and the rest are redrawn

- **Assumes:** Each shop has one number that says how a Saturday or Sunday compares with a weekday.
- **How it works:** Three options are drawn with equal chance: weekends equal to weekdays, quieter (0.4 to 0.95 times a weekday), or busier (1.1 to 3.0 times). In the audited configuration most of the "equal" shops are redrawn as quieter or busier, leaving 8.75% equal. Separately, a fifth of shops have the whole weekly pattern switched off (TRAF-004).
- **Numbers:** In the 128: weekends busier in 67 shops, **quieter in 53**, equal in 8. Of all 128, 37 then have the weekly pattern switched off altogether.
- **Variation:** Pure chance. Not linked to the kind of shop or its location.
- **Over time:** Fixed.
- **Basis:** Founder: estimate for the share with no weekly pattern (27%, Ishnoor, 28 Dec 2026, recorded in the code as "comes from no real store"). The shop owner interviewed said Friday to Sunday are "usually busier". The founders were shown that weekends are quieter in about 3 of 10 shops and decided it "stays as it is".
- **Where:** `world/business.py` · `business`.
- **Example:** A shop where Saturday brings 0.45 times a Tuesday's visitors.
- **May be unrealistic:** **41% of audited shops (53 of 128) have weekends quieter than weekdays.** For independent shoe and clothing shops Saturday is normally the biggest day. Quieter weekends fit a shop in an office district, which the world has no way to say.
- **Cannot represent:** Why a shop's week looks the way it does.
- **If wrong, affects:** Day-of-week forecasting, weekend staffing advice.
- **Validate:** High.
- **Ask:** "Rank your seven days by sales. Do you know any shoe shop where Saturday is slower than Tuesday?"
- **Status:** Active.

### SHOP-008 · Each shop's customers wear a fixed mix of sizes

- **Assumes:** A shop has one curve that says how its customers' sizes are spread, across 7 sizes for footwear and 5 for apparel.
- **How it works:** A centre and a width are drawn, and one of three shapes: flat (every size equally common), peaked (a bell around the centre), or split (two bells, mirrored).
- **Numbers:** 7 footwear sizes or 5 apparel sizes. Centre between the 2nd and the 2nd-last size. Width 0.65 to 2.2 sizes. Shape: one third each.
- **Variation:** Per shop. With the `demand_habits` setting each style can lean small or large on top (later part).
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/business.py` · `business` (`size_weights`).
- **Example:** A "split" shop sells most in sizes 7 and 11 and least in 9.
- **May be unrealistic:** A third of shops have a **flat** size curve, where the smallest and largest sizes sell as often as the middle ones. A third have a **two-humped** curve. Real size curves are bell-shaped with well-known middles, unless a shop serves men and women from one run, which the world does not model. Seven whole sizes with no half sizes and no widths is a narrow run: US men's alone commonly runs 7 to 13 with halves.
- **Cannot represent:** Half sizes, widths, men's, women's and children's ranges, a size curve that differs by gender or category.
- **If wrong, affects:** Size-level forecasting and the "broken size run" logic. A model would learn that edge sizes are often as safe as middle sizes.
- **Validate:** High.
- **Ask:** "For your best-selling men's style, how many pairs of each size do you sell out of 100?"
- **Status:** Active.

### SHOP-009 · No shop is made to sell less than about $120,000 a year

- **Assumes:** A shop too small to pay a normal rent would not exist, so it is replaced by another draw.
- **How it works:** Before a shop is used, the program works out what it "is made to sell" in a year: visits a week times the share who buy, times the average tag price of its opening range, times 52, times 0.7 (an allowance for missing sizes and markdowns). If that is under the batch's line, a different shop is drawn in its place.
- **Numbers:** The line is drawn per batch between $100,000 and $140,000. The 0.7 allowance is fixed.
- **Variation:** One line per batch of 32.
- **Over time:** Applied once, before day one. A shop that later sells less stays.
- **Basis:** Founder: estimate. Both founders agreed "about 120,000" as "the absolute minimum viable floor" (29 Dec 2026). The 100,000 to 140,000 spread and the 0.7 are engineering judgement.
- **Where:** `world/shop_limits.py` · `is_left_out`, `SMALLEST_DOLLARS`, `SOLD_OF_ASKED`.
- **Example:** A draw with 60 visits a week at a $70 average price is thrown away and drawn again.
- **May be unrealistic:** The floor is on planned sales, not on real ones, so shops that sell far less still appear. That is intended.
- **Cannot represent:** A hobby shop, a market stall, a shop that survives because the owner owns the building and has other income.
- **If wrong, affects:** The smallest pilot shops may be smaller than anything in training.
- **Validate:** Medium.
- **Ask:** "What is the smallest annual sales figure at which you have seen a shoe shop survive, and how did it?"
- **Status:** Active.

### SHOP-010 · No shop is made to sell more than $3 to 5 million a year

- **Assumes:** Very large shops are outside what Jambo serves first.
- **How it works:** The same test as SHOP-009 at the top end.
- **Numbers:** The line is drawn per batch between $3,000,000 and $5,000,000.
- **Variation:** One line per batch.
- **Over time:** Applied once.
- **Basis:** Founder: estimate (Ishnoor, 29 Dec 2026, Shaurya agreeing).
- **Where:** `world/shop_limits.py` · `LARGEST_DOLLARS`.
- **Example:** The one real shop described to the founders (5,000 styles, two showrooms) would be over this line.
- **May be unrealistic:** Reasonable as a scope decision.
- **Cannot represent:** Large independents and small chains.
- **If wrong, affects:** Nothing if pilots stay small.
- **Validate:** Low.
- **Ask:** None needed.
- **Status:** Active.

### SHOP-011 · A shop is either "existing" or a "new opening" on day one

- **Assumes:** Between 1 and 3 shops in 10 opened on the first day of the run. The others already existed, with no stated age.
- **How it works:** Each batch draws its share of new openings. Each shop then draws whether it is new.
- **Numbers:** Share of new openings per batch: 10% to 30%. In the 128: 31 new, 97 existing.
- **Variation:** A new opening differs in four ways: fewer people come at first (ENV-015), the owner has half the "eye" for what sells and has not seen the real traffic, the rent was signed for hoped-for sales, and the owner takes little or no pay for a while.
- **Over time:** A new shop's footfall ramps up. Nothing else about being new wears off on a schedule.
- **Basis:** Founder: estimate that the shops are "a mix of the two". The 10% to 30% is engineering judgement.
- **Where:** `world/costs_of_sales.py` · `is_new_opening`, `NEW_OPENINGS`; `world/new_openings.py`.
- **Example:** In a batch of 32, about 8 shops are in their first year.
- **May be unrealistic:** An "existing" shop has no age, no loyal customer base and no accumulated old stock. Whether it is 2 years old or 40 makes no difference. Its first recorded day starts with stock drawn fresh, so it begins with no dead stock from earlier seasons.
- **Cannot represent:** Shop age and maturity, a second-generation business, a shop with ten years of dead stock in the basement.
- **If wrong, affects:** Dead-stock identification: a real shop's first uploaded file contains years of leftovers, and a simulated existing shop's first day contains none.
- **Validate:** High.
- **Ask:** "When you look at your stock today, what share of it is more than a year old? More than three years?"
- **Status:** Active.

### SHOP-012 · A shop's traits are drawn independently of each other

- **Assumes:** How busy a shop is, its hours, its weekend pattern, its type, its country, its seasons, its weather sensitivity and its customers' habits are separate rolls of the dice.
- **How it works:** Each trait has its own random stream. A few traits are linked by later rules (the number of styles follows traffic, rent follows sales, the owner's habits come in "careful" or "bold" bundles). Most are not.
- **Numbers:** Not applicable.
- **Variation:** This is the source of nearly all variety between shops.
- **Over time:** Fixed.
- **Basis:** Structural.
- **Where:** `world/business.py`, `world/traffic.py`, `world/calendar.py`, `world/demand_habits.py` (each uses its own named stream).
- **Example:** Possible in this world: an apparel shop in Los Angeles time that feels no Christmas, loses 40% of visitors in bad weather, is quieter at weekends, opens 8 AM to 9 PM and has a strong back-to-school peak.
- **May be unrealistic:** Real shops come in recognisable types where traits go together: the mall shop, the downtown comfort-shoe shop, the resort-town boutique. Independent draws make many shops that no retailer would recognise, and make the recognisable types no commoner than chance.
- **Cannot represent:** Shop archetypes.
- **If wrong, affects:** Models trained here cannot learn "shops like yours usually...", which is one of the things a pooled model is supposed to bring to a new store.
- **Validate:** High.
- **Ask:** "If I tell you a shop is in a mall, what else can you tell me about it without being told?"
- **Status:** Active.

### SHOP-013 · Nothing else about the shop exists

- **Assumes:** The list in this section is complete. A shop has no floor area, no stockroom size, no display capacity, no neighbourhood, no local income level, no nearby competitors, no parking, no landlord type, no lease term, no website and no online sales.
- **How it works:** The shop's profile holds the nine facts named at the top of this section. A search of every file of the simulator for "square f", "floor space", "capacity", "stockroom", "back room", "competitor", "parking", "online", "e-commerce", "website", "display" and "warehouse" finds no mechanism. Eleven of the twelve words appear nowhere at all; "warehouse" appears once, in a comment about a supplier's second warehouse.
- **Numbers:** Not applicable.
- **Variation:** Not applicable.
- **Over time:** Not applicable.
- **Basis:** Structural.
- **Where:** `world/business.py` · `Store` (the whole definition).
- **Example:** An owner can order 10,000 pairs for a shop that sells 30 a week and nothing in the world says "there is no room".
- **May be unrealistic:** Physical space is one of the hardest limits on a real buyer. Online and marketplace sales are a growing share of many independents' business.
- **Cannot represent:** Storage limits, carrying cost of space, online orders, ship-from-store, a website that shows stock.
- **If wrong, affects:** Purchasing recommendations have no space limit to respect. Any pilot shop that also sells online will have sales with no footfall behind them.
- **Validate:** High.
- **Ask:** "How many pairs can your back room hold, and how often is that what stops you buying? What share of sales come from online?"
- **Status:** Absent.

---

## TRAF: how many people come, and when

### TRAF-001 · Customers arrive independently of each other

- **Assumes:** Each visitor comes on their own. Nobody comes in a group, and one person's arrival says nothing about the next.
- **How it works:** For each open hour the world has an expected number of visits. Actual arrival times are drawn so that the gaps between people are random (a "Poisson process").
- **Numbers:** If an hour expects 6 visitors, the actual number is usually between 2 and 11.
- **Variation:** Pure chance within the hour.
- **Over time:** No.
- **Basis:** Engineering judgement. A standard textbook choice.
- **Where:** `demand/arrivals.py` · `arrival_times`.
- **Example:** 9 visitors between 2 and 3 PM, spread unevenly.
- **May be unrealistic:** People shop in families and pairs. A mother with three children in August is one visit that buys three pairs. A bus tour is 20 people at once.
- **Cannot represent:** Groups, families, a rush after a nearby event ends.
- **If wrong, affects:** Basket-size patterns and the "lumpiness" of real sales.
- **Validate:** Medium.
- **Ask:** "What share of your sales are to people shopping together, and how many pairs does a family buy in one go?"
- **Status:** Active.

### TRAF-002 · Each shop has its own yearly wave, peaking on a random day of the year

- **Assumes:** Besides the named retail seasons (ENV-008), two thirds of shops have a smooth yearly rise and fall in visits.
- **How it works:** A wave (a cosine curve) is added to or multiplied into daily visits. Its peak day is drawn anywhere in the year. Its size is drawn per shop.
- **Numbers:** One third of shops have no wave, one third an "additive" one (the same number of extra people on a weekday as at a weekend), one third a "multiplicative" one. Size 10% to 65% above and below the average. Peak day: any day of the year, equally likely. In the 128: none 37, additive 52, multiplicative 39.
- **Variation:** Per shop. Not linked to climate, shop type or the named seasons.
- **Over time:** Repeats every year.
- **Basis:** Engineering judgement. No source.
- **Where:** `world/traffic.py` · `traffic_rules`, `traffic_day`.
- **Example:** A footwear shop in New York time whose visits peak on 20 February and bottom out on 21 August, by up to 65% each way.
- **May be unrealistic:** The peak can fall anywhere, so many shops have a large yearly wave that contradicts their own Christmas and back-to-school seasons. Real yearly patterns come from causes (weather, tourism, school) that fix when the peak is.
- **Cannot represent:** A tourist season, a ski season, a college town emptying in summer, as things with reasons.
- **If wrong, affects:** Seasonal forecasting. A model learns that the yearly shape is arbitrary per shop, which is safe but teaches it nothing transferable.
- **Validate:** Medium.
- **Ask:** "Draw your year: which months are your best and worst, and why?"
- **Status:** Active in some shops (91 of 128).

### TRAF-003 · In two thirds of shops, some days are busy or dead for no stated reason

- **Assumes:** Day-to-day footfall varies by more than the luck of who walks in.
- **How it works:** Each shop draws one of three behaviours. "Plain": only arrival luck. "Uneven": each day's expected visits are multiplied by a random factor that averages 1. "Dead days": on a random share of days nobody at all comes, and the other days are a little busier to make up.
- **Numbers:** One third each. For "uneven" shops the day-to-day swing (as a share of the average) is 100%, 50% or 25%, one third each. For "dead day" shops, 2% to 20% of open days have zero visitors. In the 128: plain 38, uneven 45, dead days 45.
- **Variation:** Per shop and per day. Each day is independent of the day before.
- **Over time:** No pattern.
- **Basis:** Engineering judgement. These are standard statistical shapes used to stress forecasting methods.
- **Where:** `world/traffic.py` · `_daily_multiplier`.
- **Example:** A shop with 600 visits a week has 37 days a year on which the door never opens for a customer, scattered at random, with the shop recorded as open.
- **May be unrealistic:** **35% of audited shops (45 of 128) have random days with zero visitors while open, up to one day in five.** A real shop on a real street does not have that. Real bad days have causes (a storm, a road closure) and cluster.
- **Cannot represent:** Why a day was dead.
- **If wrong, affects:** Forecast accuracy scores (dead days are unforecastable noise), and any model that learns to expect them.
- **Validate:** High.
- **Ask:** "How many days a year do you take zero sales while open? What caused the last one?"
- **Status:** Active in some shops (90 of 128 have more than arrival luck).

### TRAF-004 · One shop in five has no weekly pattern and one in five no hourly pattern

- **Assumes:** In some shops every day of the week is alike, and in some every hour is alike.
- **How it works:** Each shop draws whether its weekend factor applies (80% yes) and whether its hours have a shape (80% yes).
- **Numbers:** Weekly pattern on in 91 of the 128, off in 37. Hourly pattern on in 102, off in 26.
- **Variation:** Per shop.
- **Over time:** Fixed.
- **Basis:** Founder: estimate for the weekly share (see SHOP-007). The hourly 80% is engineering judgement.
- **Where:** `world/traffic.py` · `traffic_rules`.
- **Example:** A shop that takes the same on a Sunday as on a Wednesday, all year.
- **May be unrealistic:** A physical shop with no weekly rhythm is rare.
- **Cannot represent:** Not applicable.
- **If wrong, affects:** Day-of-week features in a forecast.
- **Validate:** Medium (covered by the question in SHOP-007).
- **Ask:** See SHOP-007.
- **Status:** Active.

### TRAF-005 · Each weekday has its own busiest hour, fixed for the whole run

- **Assumes:** Within a day visits form a bump around a peak time, and that peak time is drawn separately for each day of the week.
- **How it works:** For each shop and each weekday a peak position and a width are drawn. The same shape is used every week of the run. On 15% of shop-weekdays the hours are flat.
- **Numbers:** Peak anywhere from 10% to 90% of the way through the opening hours. Width 8% to 32% of the opening hours. Every hour gets at least a base level (0.12 against a peak of about 1.12).
- **Variation:** Per shop and per weekday, independently. Monday's peak says nothing about Tuesday's.
- **Over time:** Fixed. December Saturdays have the same hourly shape as June Saturdays.
- **Basis:** Engineering judgement. No source.
- **Where:** `world/environment.py` · `environment`.
- **Example:** A shop whose Monday rush is at 9 AM, Tuesday's at 7 PM and Wednesday's at 1 PM.
- **May be unrealistic:** Real shops have a consistent daily rhythm (lunch, after work, Saturday mid-day). Independent peaks per weekday produce patterns no retailer would recognise.
- **Cannot represent:** Lunch-hour and after-work peaks as such, late-night shopping.
- **If wrong, affects:** Only hour-level uses: staffing by hour. Daily and weekly forecasts are unaffected.
- **Validate:** Low for forecasting, Medium for the Schedule page.
- **Ask:** "Which hours are your busiest on a weekday and on a Saturday?"
- **Status:** Active.

### TRAF-006 · Footfall does not react to the shop's own stock, window, marketing or reputation, except through named add-ons

- **Assumes:** The expected number of visitors on a day is: base visits, times the weekday factor, times the yearly wave, times weather, holiday, shock and calendar factors, times a lasting loss if any, times a new shop's ramp.
- **How it works:** These factors are multiplied. Nothing the owner does is in the list. Separate rules then remove some visitors (people who stay home after bad experiences) or add some (when a struggling owner makes an effort to win people back).
- **Numbers:** See each factor's entry.
- **Variation:** By shop and day.
- **Over time:** Yes, through the factors.
- **Basis:** Structural.
- **Where:** `assembly.py` · `WorldDemand._traffic`; `world/traffic.py` · `traffic_day`.
- **Example:** An owner who doubles the range, repaints the shop and posts daily on social media gets the same footfall the next week.
- **May be unrealistic:** Marketing, events in the shop, a good window and word of mouth are how independents grow.
- **Cannot represent:** Advertising, social media, email lists, in-store events, word of mouth as a positive force.
- **If wrong, affects:** Nothing in Jambo's first features directly. It limits what "growth" can mean in the simulated world.
- **Validate:** Low.
- **Ask:** None needed now.
- **Status:** Active.

---

## ENV: the outside world

### ENV-001 · Weather is one number per region for each block of three days

- **Assumes:** "Weather" is a single good-or-bad score that all shops in a time zone share, redrawn every three days.
- **How it works:** For each time zone and each three-day block a number between -1 and 1 is drawn. A shop's visits are multiplied by 1 plus its own sensitivity times that number.
- **Numbers:** Block length 3 days. Score evenly spread from -1 to 1. Shop sensitivity drawn from -0.5 to 0.9 (a negative value means bad weather brings people in). At the extremes a three-day block can cut a shop's visits by 90% or raise them by 90%.
- **Variation:** The score is shared by region. The sensitivity is per shop.
- **Over time:** Each block is independent of the last. There is no winter and no summer in the weather.
- **Basis:** Engineering judgement. No source.
- **Where:** `world/scenarios.py` · `conditions`; `world/demand_habits.py` · `weather_reach`.
- **Example:** 14 to 16 March: score -0.8 in New York time. A shop with sensitivity 0.9 loses 72% of its visitors for three days. A shop in Miami and a shop in Maine get the same score.
- **May be unrealistic:** Weather has no temperature, rain or snow, no seasons, no forecast, and one value for a whole time zone. It changes how many people come and **never what they want**: a snowstorm does not sell boots and a heatwave does not sell sandals. For footwear that link is the main way weather matters.
- **Cannot represent:** A cold snap pulling winter-boot demand forward, a wet spring delaying sandals, a mild winter leaving boots unsold, a hurricane closing a region for a week.
- **If wrong, affects:** Seasonal buying advice and markdown timing, both of which hinge on weather-driven demand in real footwear retail.
- **Validate:** High.
- **Ask:** "Tell me about a season where the weather ruined or made your numbers. What sold and what did not?"
- **Status:** Partial.

### ENV-002 · Shops in the same time zone share their weather; nothing else outside is shared

- **Assumes:** Regional correlation between shops exists for weather (and for fashion trends, later part). Every other outside event is private to one shop.
- **How it works:** The weather stream is named by time zone. Shocks, closures and lasting losses are named by shop.
- **Numbers:** Not applicable.
- **Variation:** Not applicable.
- **Over time:** Not applicable.
- **Basis:** Structural.
- **Where:** `world/scenarios.py` · `conditions`.
- **Example:** Two shops in Toronto time have the same good and bad three-day blocks. A "road dug up" loss hits one of them and never both.
- **May be unrealistic:** Real shops in a town share far more: a recession, a factory closing, a festival, a mall anchor leaving.
- **Cannot represent:** A local or national downturn that hits all shops at once.
- **If wrong, affects:** Any pooled model would never see a common shock, so it cannot learn to recognise one.
- **Validate:** Medium.
- **Ask:** "When was the last time every shop on your street had a bad month at once, and why?"
- **Status:** Partial.

### ENV-003 · Seven public holidays exist, and each shop decides once which of them it closes for

- **Assumes:** The holidays that matter are New Year's Day, Easter Sunday, the late-May Monday (Memorial Day or Victoria Day), the national day (4 July or 1 July), Labour Day, Thanksgiving (US or Canadian date) and Christmas Day.
- **How it works:** 4% of shops never close for a holiday. Every other shop closes on Christmas Day and draws each other holiday separately.
- **Numbers:** Chance of closing: New Year 75%, Easter 50%, the May Monday 25%, national day 35%, Labour Day 30%, Thanksgiving 50% in Canada and 85% in the US, Christmas 100%. In the 128: 8 shops never close; most close on 3 to 5 of the seven.
- **Variation:** Per shop, fixed.
- **Over time:** The same every year.
- **Basis:** The dates are public facts. The chances are engineering judgement.
- **Where:** `world/calendar.py` · `holidays`, `_CLOSES`, `store_calendar`.
- **Example:** A US shop that is shut on Christmas, Thanksgiving and New Year and open on the other four.
- **May be unrealistic:** Missing days that matter to trade: Boxing Day as a holiday in Canada, Good Friday, Canadian provincial holidays, Christmas Eve and New Year's Eve short days, Family Day. The one owner asked said the shop is "open on festivals".
- **Cannot represent:** Half days, provincial differences, religious and cultural holidays of the shop's own community (Diwali, Eid, Lunar New Year, Hanukkah).
- **If wrong, affects:** Holiday-week forecasts.
- **Validate:** Low.
- **Ask:** "Which days of the year are you shut, and which are short days?"
- **Status:** Active.

### ENV-004 · A holiday the shop stays open on multiplies its visits by one fixed number

- **Assumes:** Each shop has one "holiday factor" that applies to every public holiday on which it is open.
- **How it works:** On any of the seven holidays, if open, visits are multiplied by the shop's factor.
- **Numbers:** 0.3 to 4.0 times, drawn so that half and double are equally likely.
- **Variation:** Per shop. One number for all seven holidays.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/scenarios.py` · `conditions`; `world/demand_habits.py` · `holiday_factor`.
- **Example:** A shop with factor 3.5 is 3.5 times as busy on Easter Sunday, on 4 July and on Labour Day alike.
- **May be unrealistic:** Holidays differ: Memorial Day and Labour Day are sale weekends, Easter Sunday is dead. One factor for all cannot be right for any shop.
- **Cannot represent:** A long-weekend effect (the Saturday before a Monday holiday), holiday sales events.
- **If wrong, affects:** Forecasts for about 7 days a year.
- **Validate:** Low.
- **Ask:** "Which holidays are good days for you and which are dead?"
- **Status:** Active.

### ENV-005 · One shop in five is shut on the same weekday every week

- **Assumes:** Some shops have a regular day off.
- **How it works:** 12% of shops close every Sunday and 8% every Monday. The week's visitors are spread over the other six days.
- **Numbers:** In the 128: 14 closed Sundays, 11 closed Mondays, 103 open seven days.
- **Variation:** Per shop.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/calendar.py` · `_SUNDAY_OFF`, `_MONDAY_OFF`, `_drawn_week`.
- **Example:** A shop that is shut every Monday and loses no weekly visitors because of it.
- **May be unrealistic:** 80% open seven days is high for owner-run independents. The claim that a day off costs no visitors at all (they all come on another day) is generous.
- **Cannot represent:** A shop that changes its day off, or closes Sundays only in winter.
- **If wrong, affects:** Small.
- **Validate:** Low.
- **Ask:** Covered by SHOP-004.
- **Status:** Active.

### ENV-006 · A shop is unexpectedly shut on up to 2% of days

- **Assumes:** Now and then a shop does not open, for no stated reason.
- **How it works:** Each day each shop tosses its own coin.
- **Numbers:** Chance per day drawn per shop from 0% to 2% (so 0 to 7 surprise closures a year).
- **Variation:** Per shop and day. Each day independent.
- **Over time:** No pattern.
- **Basis:** Engineering judgement.
- **Where:** `world/scenarios.py` · `conditions` (`closed_chance`).
- **Example:** A shop is shut on a random Thursday in May.
- **May be unrealistic:** Real closures cluster (a week of illness, three days of flood repair) and have consequences. Here it is one day and the owner still works that evening (RUN-007).
- **Cannot represent:** Multi-day closures, a closure with a cause, opening late or closing early.
- **If wrong, affects:** Small.
- **Validate:** Low.
- **Ask:** "How many unplanned closed days did you have last year, and were they single days or stretches?"
- **Status:** Active.

### ENV-007 · On up to 6% of days a shop has a one-day "shock" to its footfall

- **Assumes:** Unexplained one-day surges and collapses happen.
- **How it works:** Each day each shop tosses a coin. On a shock day visits are multiplied by a number between the shop's own "least" and "most".
- **Numbers:** Chance per day 0% to 6% per shop (up to about 22 days a year). Multiplier between a least of 0.05 to 0.6 and a most of 2 to 8.
- **Variation:** Per shop and day. Independent across days and across shops.
- **Over time:** No pattern.
- **Basis:** Engineering judgement. The file header calls these "opt-in synthetic stress scenarios".
- **Where:** `world/scenarios.py` · `conditions` (`shock_chance`).
- **Example:** On 9 October a shop has 6 times its usual visitors. On the 10th it is back to normal.
- **May be unrealistic:** The surge is in people, not in a product. A local event (a parade, a street fair, a concert) would explain it, but real ones are known in advance, recur yearly and hit neighbours too.
- **Cannot represent:** A recurring local event, an event the owner can plan for, a multi-day event.
- **If wrong, affects:** Forecast error measures (shocks are pure noise by construction).
- **Validate:** Low.
- **Ask:** "What local events move your sales, and do you know about them in advance?"
- **Status:** Active.

### ENV-008 · Five seasons of the trade move footfall: Christmas run-up, Black Friday, Boxing week, back-to-school and a quiet winter

- **Assumes:** These five and no others shape the retail year.
- **How it works:** Each season has a fixed shape over fixed dates and a strength drawn per shop. The strength is the multiple of visits at the season's height.
- **Numbers:** Strength at the height: Christmas 1.0 to 4.5 times; Black Friday up to 5.0 (US) or 3.0 (Canada); Boxing week up to 2.5 (US) or 5.0 (Canada); back-to-school up to 2.5 (footwear) or 1.8 (apparel); quiet winter 0.5 to 1.0. In the 128 the middle shop has Christmas 1.7, Black Friday 1.45, Boxing week 1.9, back-to-school 1.35, quiet winter 0.81.
- **Variation:** Per shop. Each season is drawn separately, so a shop can have a huge Black Friday and no Christmas.
- **Over time:** The same every year.
- **Basis:** The dates are public. The strengths are engineering judgement ("every strength is an assumption and comes from no real store"). The one owner asked said Christmas and Black Friday are "the busiest time, and full the whole day".
- **Where:** `world/calendar.py` · `season_ranges`, `season_factor`.
- **Example:** A Canadian footwear shop: 2.1 times normal on 20 December, 4 times normal on Boxing Day.
- **May be unrealistic:** Missing seasons that matter to footwear and apparel: Easter and spring (dress shoes, sandals), Mother's Day and Father's Day, prom, wedding and graduation season, summer, the first cold snap, tax-refund weeks, Canadian back-to-school timing versus US Southern timing, Cyber Monday, Singles' Day. There is no spring peak at all.
- **Cannot represent:** Any season not in the list. A season that moves with the weather.
- **If wrong, affects:** Seasonal purchasing and forecast baselines for February to June, where the simulated year is flat apart from the random wave of TRAF-002.
- **Validate:** High.
- **Ask:** "List your selling seasons in order of size, with rough dates. Which ones would surprise an outsider?"
- **Status:** Active.

### ENV-009 · One shop in five does not feel a given season at all

- **Assumes:** For each of the five seasons separately, 20% of shops are unaffected.
- **How it works:** A coin per shop per season.
- **Numbers:** 20% each. In the 128: no Christmas effect in 30 shops, no Black Friday in 27, no Boxing week in 17, no back-to-school in 23, no quiet winter in 30.
- **Variation:** Per shop.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/calendar.py` · `_NO_SEASON`.
- **Example:** A footwear shop whose December is like its October.
- **May be unrealistic:** 30 of 128 shoe and clothing shops with no Christmas lift at all is a lot.
- **Cannot represent:** Not applicable.
- **If wrong, affects:** How strongly models expect a December peak.
- **Validate:** Medium.
- **Ask:** "Do you know a shoe or clothing shop that has no December lift?"
- **Status:** Active.

### ENV-010 · Each season has a fixed shape on the calendar

- **Assumes:** The run-up to Christmas climbs smoothly, peaks five days before, holds until Christmas Eve and vanishes on the day. Black Friday is a bump of about four days either side of the Friday. Boxing week starts at full height on 26 December and fades over ten days. Back-to-school runs 25 July to 12 September, highest around 18 August. The quiet winter sets in over the first two weeks of January, lasts to mid-February and is gone by 12 March.
- **How it works:** Fixed formulas. Only the length of the Christmas run-up is drawn per shop.
- **Numbers:** Christmas run-up length 24 to 47 days. Black Friday width: half-strength about two days either side. Boxing week: down to a third after about three days.
- **Variation:** Only the Christmas length and the strengths differ by shop.
- **Over time:** The same every year. Black Friday follows the US calendar in both countries.
- **Basis:** Engineering judgement.
- **Where:** `world/calendar.py` · `_christmas`, `_black_friday`, `_boxing_week`, `_back_to_school`, `_quiet_winter`.
- **Example:** Every shop's back-to-school peak is on about 18 August, whether it is in Vancouver or Los Angeles time.
- **May be unrealistic:** School start dates differ by up to a month across North America. Black Friday has become a week or a month. The last Saturday before Christmas ("Super Saturday") is not marked.
- **Cannot represent:** Regional timing of seasons, a season shifting from year to year.
- **If wrong, affects:** Timing of seasonal buying advice.
- **Validate:** Medium.
- **Ask:** "When does back-to-school start and end for you?"
- **Status:** Active.

### ENV-011 · Each shop's weekdays differ from each other in a pattern of their own

- **Assumes:** On top of the weekend factor, Monday to Friday each have their own level, and Saturday can differ from Sunday.
- **How it works:** A tilt from Monday to Friday is drawn, plus a bump for each weekday, plus a Saturday-versus-Sunday ratio. The week's total stays what it was.
- **Numbers:** Friday against Monday: from about 18% lower to about 82% higher. Each weekday up to about 28% off that line. Saturday against Sunday: from about 26% lower to about 2.5 times. 15% of shops have five identical weekdays.
- **Variation:** Per shop.
- **Over time:** Fixed. The owner asked said "every week is different"; here every week has the same shape.
- **Basis:** Engineering judgement. The owner's answer ("two weekdays are usually cold, Friday to Sunday busier") is inside the range.
- **Where:** `world/calendar.py` · `_drawn_week`, `_TILT`, `_UNEVEN`, `_SATURDAY`.
- **Example:** Mon 0.9, Tue 0.85, Wed 1.0, Thu 1.05, Fri 1.2 of an average weekday.
- **May be unrealistic:** Reasonable.
- **Cannot represent:** A weekly shape that changes with the season.
- **If wrong, affects:** Little.
- **Validate:** Low.
- **Ask:** Covered by SHOP-007.
- **Status:** Active.

### ENV-012 · Shops grow and fade over years, and have good and bad runs of weeks, with no cause

- **Assumes:** A shop's footfall wanders around its long-run level: slowly over a year or more ("drift") and quickly over a few weeks ("swing").
- **How it works:** Random turning points are placed along the calendar. Between two turning points the level moves in a straight line. The long-run average is held at exactly 1, so "no store creeps up or down in the long run" (the code's words).
- **Numbers:** Drift: turning points every 250 to 500 days; size up to a factor of 2 either way, most shops far less (middle shop about 12%); 15% of shops have none. Swing: turning points every 14 to 42 days; size up to a factor of 2.2 either way (middle shop about 40%); 15% have none.
- **Variation:** Per shop.
- **Over time:** This is the main thing that changes over time in a shop's footfall.
- **Basis:** Engineering judgement. The one owner asked said the shop grows "about 10% a year"; the simulator has no steady growth, only wandering.
- **Where:** `world/calendar.py` · `momentum`, `_between_turns`, `DRIFT_DAYS`, `SWING_DAYS`.
- **Example:** Over six weeks a shop slides to 70% of normal, then climbs to 130% over the next four, with nothing in the records to say why.
- **May be unrealistic:** The swings are large and have no cause the owner could know. By design no shop has a lasting trend up or down from this rule, so success does not build on itself.
- **Cannot represent:** Growth earned by good decisions, decline caused by neglect, a neighbourhood improving or declining over a decade.
- **If wrong, affects:** Forecast difficulty. Also "is this shop in trouble?" signals, since slumps here are mostly luck.
- **Validate:** Medium.
- **Ask:** "How much do your sales wander month to month for reasons you cannot name?"
- **Status:** Active (in 85% of shops each).

### ENV-013 · Seasons partly add visitors and partly just move them

- **Assumes:** A shop with a big Christmas does not necessarily have a bigger year. Some of the seasonal crowd is extra and some is taken from ordinary days.
- **How it works:** A share between 0 and 1 is drawn per shop. The ordinary-day level is lowered so that the year's total is the no-season total raised by that share of the seasons' lift.
- **Numbers:** In the 128 the year's total is between 5% lower and 20% higher than a shop without seasons; the middle shop is 2% higher.
- **Variation:** Per shop.
- **Over time:** Fixed.
- **Basis:** Engineering judgement.
- **Where:** `world/calendar.py` · `store_calendar` (`year_factor`, `level`).
- **Example:** A shop with a strong Christmas has a slightly quieter March than its twin without.
- **May be unrealistic:** Harmless.
- **Cannot represent:** Not applicable.
- **If wrong, affects:** Little.
- **Validate:** Low.
- **Ask:** None needed.
- **Status:** Active.

### ENV-014 · Three shops in ten suffer one lasting loss of footfall, with no reason given

- **Assumes:** Something happens to the street: "a big neighbour leaves, a road is dug up, a brand sells direct". The records do not say what.
- **How it works:** 30% of shops draw one loss. It starts on a drawn day, takes away a share of visitors either overnight or gradually, and either never ends or ends after a while, with people returning as slowly as they left.
- **Numbers:** Starts 60 to 730 days after day one (so in a 480-day run about two thirds of drawn losses begin inside the run). Share of visitors lost 15% to 60%. Half are sudden; the others set in over 14 to 120 days. Half are permanent; the others last 60 to 365 days. In the 128, 38 shops drew one.
- **Variation:** Per shop. At most one per shop. Never shared with neighbours.
- **Over time:** One-way or temporary as drawn.
- **Basis:** Engineering judgement for every number. That such a loss should exist was asked for by both founders (28 Dec 2026, `ml/docs/world/LASTING-LOSS.md`).
- **Where:** `world/lasting_loss.py` · `lasting_loss`, `share_that_comes`.
- **Example:** From 14 September a shop gets 45% fewer visitors, for good. Its owner sees only that fewer people come.
- **May be unrealistic:** The owner is not told the cause, so cannot respond to it differently from a run of bad luck. A real owner knows the road is closed and knows when it will reopen. There is no lasting **gain** of the same kind (a competitor closing, a new anchor tenant).
- **Cannot represent:** A known, dated disruption; a lasting gain; a loss that hits product mix and not footfall (a brand selling direct should hit that brand's styles, not all visitors equally).
- **If wrong, affects:** Structural-break detection, cash-flow planning, buying after a break.
- **Validate:** Medium.
- **Ask:** "What has permanently changed your footfall in the last ten years, up or down, and how soon did you know why?"
- **Status:** Active in some shops (30%).

### ENV-015 · A new shop starts with 30% to 100% of its eventual footfall and reaches all of it within 3 to 18 months

- **Assumes:** People have to learn that a new shop exists.
- **How it works:** A straight-line ramp from the starting share to 100%.
- **Numbers:** Starting share 30% to 100%. Days to full: 90 to 540.
- **Variation:** Per new shop. Existing shops are at 100% from day one.
- **Over time:** Rises, then flat.
- **Basis:** Engineering judgement ("every number is OUR ASSUMPTION").
- **Where:** `world/new_openings.py` · `share_that_knows`.
- **Example:** A new shop opens at 55% of its eventual footfall and is fully known after 11 months.
- **May be unrealistic:** No grand-opening spike. A straight line. A shop that is still not found after 18 months does not exist.
- **Cannot represent:** A launch promotion, a shop that never catches on.
- **If wrong, affects:** Only forecasts for brand-new shops.
- **Validate:** Low.
- **Ask:** "How long did it take your shop to reach a steady level of trade?"
- **Status:** Active in new openings (31 of 128).

### ENV-016 · The economy does not exist

- **Assumes:** There is no general inflation, no change in consumer confidence, no recession, no customer payday cycle, no tax-refund season, no sales tax and no change in interest rates.
- **How it works:** A search of every file of the simulator for "inflation", "recession", "unemploy", "confidence", "payday", "sales tax" and "interest" finds no mechanism on the customer's side ("payday" is the staff's payday; "confidence" is a variable name in the catalog). Four cost-side things do exist: brands raise list prices by 3% to 7% once or twice a year, more styles get dearer in a "year of tariffs" (one year in five, the same for every shop of a batch), rent rises once a year, and a credit line charges monthly interest (built, switched off). Each is covered in its own part.
- **Numbers:** Not applicable.
- **Variation:** Not applicable.
- **Over time:** Supplier prices and rent go up. Customers' willingness to pay never changes.
- **Basis:** Structural.
- **Where:** Searched across `world/` and `assembly*.py`.
- **Example:** Costs rise 5% a year and tag prices follow, and exactly as many customers buy at the higher price.
- **May be unrealistic:** Footwear and clothing are discretionary. Real demand moves with paydays (1st and 15th), tax refunds, fuel prices and local employment.
- **Cannot represent:** A downturn, a payday pattern, customers trading down.
- **If wrong, affects:** Cash-flow forecasting within the month, price-rise decisions.
- **Validate:** Medium.
- **Ask:** "Do your sales follow paydays or tax-refund season? What did the last downturn do to you?"
- **Status:** Absent.

### ENV-017 · Local life does not exist

- **Assumes:** There are no school calendars beyond the one back-to-school season, no tourism, no sports seasons, no weddings, no festivals, no parades, no roadworks as dated events, no parking problems.
- **How it works:** A search of every file of the simulator for "tourist", "tourism", "wedding", "festival", "sport", "concert", "parking" and "construction" finds none of the words. "School" appears only for the back-to-school season (ENV-008). The effects such things would have are stood in for by anonymous one-day shocks (ENV-007), anonymous good and bad weeks (ENV-012) and the anonymous lasting loss (ENV-014).
- **Numbers:** Not applicable.
- **Variation:** Not applicable.
- **Over time:** Not applicable.
- **Basis:** Structural.
- **Where:** Searched across `world/`.
- **Example:** A shop near a university has no September surge and no summer lull unless the random yearly wave (TRAF-002) happens to give it one.
- **May be unrealistic:** For many independents one or two local facts (the school uniform list, the ski season, the cruise-ship schedule, prom) decide the year.
- **Cannot represent:** Any demand whose cause is a known local date.
- **If wrong, affects:** An owner's real edge is knowing these dates. Jambo's promise to "capture what the POS never sees" has nothing of this kind to capture in the simulator.
- **Validate:** High.
- **Ask:** "Which three dates in your town's calendar matter most to your sales?"
- **Status:** Absent.
