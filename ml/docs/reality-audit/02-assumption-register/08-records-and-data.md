# Register part 08: record keeping, and the data that comes out

Prefixes in this part: **REC** (how the shop's stock record goes wrong and how it is put right) and **OBS** (which tables a shop's systems are assumed to hold, what is hidden, and what a model is given).

How to read an entry is in `00-README.md`. File paths are under `ml/src/jambo_ml/simulate/`. The idea that stock is two numbers, the shelf and the record, is RUN-013. A record that goes below zero is RUN-014. What the owner can and cannot see is RUN-020 and OWN-002. Returns are CUST-023 to CUST-027. Checking a supplier's bill against what was typed in is SUP-028.

"In the 128 shops" means the 128 audited shops, built and read, not run (`checks/sum11.py`, `checks/dump_opening_record.py`). "In nine shops run" means the nine shops taken through all 480 days for this audit (`checks/run_few.py`, `checks/sum12.py`, `checks/sum13.py`); part 06 says which.

A "size" here means one style in one colour in one size: the thing a stock record is kept for. A "size-day" is one size at one closing time.

---

## The short version

For every size the simulator keeps two numbers: what is really on the shelf, and what the stock system says. Six things pull them apart, and three things pull them back together.

| Pulls the record away from the shelf | In how many of the 128 shops | Entry |
| --- | --- | --- |
| A unit is stolen or damaged and nobody notes it | 103 | REC-002 |
| A delivery is typed in with the wrong number | 104 | REC-004 |
| An afternoon's sales are keyed in the next morning | 75 | REC-006 |
| A sale is rung up as another size or colour | 90 | REC-007 |
| A pair goes back into the box of the next size | 110 | REC-008 |
| The till was already wrong before day one | 97 | REC-009 |

| Puts the record right | In how many of the 128 shops | Entry |
| --- | --- | --- |
| A count of the whole shop, one to four times a year | 115 | REC-010 |
| A look at a few "odd" items each evening | 90 | REC-011 |
| Staff notice an empty shelf where the till says there is stock | all, 21% to 100% of the times | REC-012 |

Four things matter most to a reader:

- **This is one of the simulator's stronger areas.** Wrong records are common, they differ a lot by shop, and they stay wrong for months. In nine shops run the record was wrong on between 0.7% and 47% of size-days.
- **The data assumes a far better-kept system than most small shops have.** Every order to a supplier, every delivery, every bill and a closing stock figure for every size on every day are in the shop's systems from day one (OBS-003, OBS-006, OBS-007). The product list is perfectly clean (OBS-005).
- **A wrong record misleads only the owner.** It never stops a sale and never sends a customer away (REC-015).
- **What customers asked for and could not buy is never written down by the shop.** It exists only in the hidden answer key (OBS-010). Jambo's own idea, capturing that demand, has no counterpart in the simulated shop's data.

---

## How the record goes wrong

### REC-001 · Each of four everyday troubles is switched off altogether in about one shop in five

- **Assumes:** Whether a shop ever loses a unit unnoticed, ever mistypes a delivery, ever keys sales in late, or ever takes a return, is decided once per shop by four separate coin tosses.
- **How it works:** Each of the four is "on" in 80% of shops, drawn independently. A shop where one is off never has that trouble, not once in 480 days. The numbers in REC-002 to REC-006 apply only where the trouble is on.
- **Numbers:** In the 128 shops: unnoticed losses on in 103, typing mistakes on in 104, late entries on in 98 (and 23 of those drew "never late" as well, REC-006), returns on in 91 (CUST-026). 65 shops have losses, typing mistakes and late entries all on. No shop has all three off.
- **Variation:** By shop, fixed for the run.
- **Over time:** Never changes.
- **Basis:** Engineering judgement. The 80% is one constant with no stated reason. (For returns the share follows a founder's "three in ten take nothing back".)
- **Where:** `world/operations.py` · `HAPPENS_IN`, `operation_rules`; `troubles.py` · `DrawnTroubles`.
- **Example:** Shop 11/3 has losses off. In 480 days and 19,695 sales not one unit went missing. Shop 11/20 has typing mistakes off: 2,597 delivery lines, none typed wrong.
- **May be unrealistic:** A shop that loses nothing to theft or damage in 16 months, or never once mistypes a delivery in thousands, is hard to believe. The real difference between shops is "how much", which the next entries already provide. The on/off switch makes one shop in five perfect on each count.
- **Cannot represent:** A trouble that starts or stops (a new member of staff, a new till).
- **If wrong, affects:** A model sees a group of shops with spotless records in one respect, and may learn that such shops exist.
- **Validate:** Medium.
- **Ask:** "Has there been a year when your stock count found nothing missing at all?"
- **Status:** Active.

### REC-002 · Every unit on the shelf has the same small daily chance of vanishing

- **Assumes:** Stock goes missing at a steady rate that depends only on how many units are on the shelf. Every unit is as likely to go as any other, whatever it costs, wherever it sits, whatever the day.
- **How it works:** Each open day, for each size, the chance that one unit goes is worked out from the shop's daily chance and the number on the shelf before opening. At most one unit of a size can go in a day. The shelf loses the unit. The record does not move, and nothing in the shop's data shows it. Nothing goes missing on a day the shop is shut.
- **Numbers:** Daily chance per unit, by shop: 0.0025% to 0.04% (middle of the 103 shops: 0.0104%). For a shop holding 3,000 units that is from about 23 units a year to about 360, with about 95 in the middle shop. In nine shops run: no losses in the two shops where it is off, and in the other seven the units lost were 0.4%, 2.1%, 2.2%, 2.2%, 4.2%, 4.8% and 5.0% of the units sold. 3,439 units in all.
- **Variation:** By shop only. Not by product, price, size, season, day of the week or how busy the shop is.
- **Over time:** The rate never changes. The number lost follows the stock held.
- **Basis:** Engineering judgement. The code says every range "is OUR ASSUMPTION" and "the founders have not judged the ends yet". An older comment says the first values were tuned so the middle shop lost "about 1% as many units as it sells"; the ranges in force now give more than that in these runs.
- **Where:** `record_habits.py` · `RANGES["daily_loss_chance"]`; `troubles.py` · `DrawnTroubles.losses_on`; `inventory/ledger.py` · `lose`.
- **Example:** A shop with 4,000 units and a daily chance of 0.01% loses about two units every five open days: one pair of a $160 boot is exactly as likely to go as one $12 pair of socks.
- **May be unrealistic:** Real loss is lumpy and selective. Small, dear and fashionable things go first. A thief takes several at once. Loss rises in busy weeks and with few staff on the floor. A slow shop with a lot of stock loses more here than a busy one with little, because loss follows stock, not footfall. The size of the loss, up to 5% of units sold, looks high against the 1% the builders first aimed at and should be checked.
- **Cannot represent:** Theft by staff, a break-in, a run of thefts, loss that follows footfall or staffing (cutting staff hours, FIN-008, changes nothing here), security measures, one shoe of a pair going missing.
- **If wrong, affects:** How often the till shows stock that is not there, and so how often an owner fails to reorder. Margin, a little.
- **Validate:** High.
- **Ask:** "At your last full count, how many units were missing against the system? Out of how many sold that year? Which things go missing?"
- **Status:** Active in some shops (103 of 128).

### REC-003 · "Theft" or "damage" is only a label on a loss

- **Assumes:** Each lost unit is marked as stolen or as damaged, and the two behave identically.
- **How it works:** A share drawn per shop decides the label. Either way the unit leaves the shelf unrecorded. The label is in the hidden tables only.
- **Numbers:** Theft share 31% to 95% of losses by shop (middle 62%). In nine shops run: 2,195 marked theft, 1,244 marked damage.
- **Variation:** By shop.
- **Over time:** No.
- **Basis:** Engineering judgement.
- **Where:** `record_habits.py` · `RANGES["theft_share"]`; `troubles.py` · `_loss_causes`.
- **Example:** A pair stained by a leak and thrown away, and a pair that walked out of the door, leave exactly the same trace: none.
- **May be unrealistic:** A shop usually does know about damage. It writes the pair off, sells it as a second, or sends it back. Here damaged stock is never recorded, never marked down and never returned to the supplier.
- **Cannot represent:** A write-off with a reason, seconds and "as is" sales, faulty goods sent back (SUP-031).
- **If wrong, affects:** Little, because nothing reads the label.
- **Validate:** Low.
- **Ask:** "What do you do with a damaged pair, and does the system know?"
- **Status:** Active in some shops.

### REC-004 · A delivery is sometimes typed in a few units over or under

- **Assumes:** When a box is booked in, the person typing sometimes enters the wrong number of units for a size. Nothing else about the booking can be wrong.
- **How it works:** For each line of a delivery (one size of one order) a die is thrown. On a mistake, the number typed is off by 1 up to the shop's "most units wrong", each as likely. A second die decides whether it is too many or too few. The shelf gets what came. The record gets what was typed, never below zero. The supplier's bill is for what really came, so a mistake can start a dispute over the bill (SUP-028), which ends in a count of that item.
- **Numbers:** Chance per line 0.5% to 12% by shop (middle 2%). Most units wrong 1 to 6 (middle 3). Share of mistakes that are "too many" 12% to 89% (middle 47%). In nine shops run: 371 of 23,884 lines that brought goods were typed wrong (1.6%), from none to 7.4% by shop.
- **Variation:** By shop. Not by supplier, size of the box, or how busy the day is.
- **Over time:** No.
- **Basis:** Engineering judgement ("careful: someone counts the box against the packing slip… careless: typed in from memory between two customers").
- **Where:** `record_habits.py` · `RANGES`; `troubles.py` · `typed_units`; `core/store_run.py` · `_receive`.
- **Example:** Six pairs of a size arrive. The shop types 4. The shelf has six, the system four, and the bill for six looks too high.
- **May be unrealistic:** The commoner real mistakes are of a different kind: the right number booked to the wrong size or colour, a whole line skipped, a box booked twice. Those are not possible here. A mistake of "too few" on a one-unit line is typed as zero, which the data shows as a line that brought nothing.
- **Cannot represent:** Booking to the wrong item, a supplier who sent the wrong item (SUP-031), a packing slip that differs from the box.
- **If wrong, affects:** The stock record after deliveries, and disputes over bills.
- **Validate:** Medium.
- **Ask:** "When a delivery is booked in wrong, what kind of mistake is it usually?"
- **Status:** Active in some shops (104 of 128).

### REC-005 · A box is on the shelf and in the system the moment the doors open

- **Assumes:** Receiving takes no time. Every box that arrives is opened, checked against its order, shelved and booked in at the opening time of the day it arrives.
- **How it works:** Deliveries are handled at the opening instant, before the first customer (RUN-005). Each line is booked against its own order line. There is no queue of unopened boxes.
- **Numbers:** Delay between arrival and being on sale: none, in every shop, for every box.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural (how the day is built).
- **Where:** `core/store_run.py` · `_receive`; `assembly_back_office.py` · `morning`.
- **Example:** Forty cartons of the autumn range arrive on a Saturday in October. All are priced, shelved and in the system by 10:00.
- **May be unrealistic:** In a small shop boxes wait in the back for days in a busy week, and goods are often sold before they are booked in (which drives the record below zero) or booked in before they are shelved. The date in the system is the day someone got round to it.
- **Cannot represent:** A backlog of receiving, goods on sale but not yet in the system, a delivery booked on the wrong date, time spent receiving.
- **If wrong, affects:** Supplier lead times learned from receipt dates (OWN-007), and "in stock" dates for new styles. Real data will show longer and noisier gaps than this world.
- **Validate:** High.
- **Ask:** "How long between a box arriving and the pairs being on the shelf and in the system? In a busy week?"
- **Status:** Absent (the delay).

### REC-006 · On a bad day, the rest of the day's sales reach the system the next morning

- **Assumes:** Some shops have days when the till is offline or sales are written on paper. Those sales are keyed in on the next open day, correctly, with their true time.
- **How it works:** On a late day a moment within opening hours is drawn. Every sale from then until closing waits. On the next open day they are all keyed in at once, at opening or up to some minutes after. Until then the shelf is short of those units and the record is not, and the takings are not in the bank. If the owner counts that item before the slips are keyed in, the unit comes off the record twice, and a later count mends it. If a buyer comes back for a refund first, their slip is keyed in on the spot. The sale's row keeps the time it was made; only "when the system first showed it" is later.
- **Numbers:** Of the 98 shops with late entries on, 23 drew "never" (one in three). Of the 75 that are ever late: the chance per open day is 0.3% to 5.8%, about 1 to 17 days a year (middle 4). Keyed in 15 to 268 minutes after opening at most (middle 63). Reason "connection down" for 11% to 89% of late days by shop, the rest "written on paper". In nine shops run: four had late days (2 to 11 days each), 315 sales in all, 0.3% to 1.0% of those shops' sales, keyed in 18 to 20 hours after the sale in the middle case and never more than a day.
- **Variation:** By shop.
- **Over time:** No.
- **Basis:** Engineering judgement.
- **Where:** `record_habits.py` · `RANGES`, `NEVER_LATE_SHARE`; `troubles.py` · `late_spell`; `core/store_run.py` · `_put_off`, `_key_in`.
- **Example:** The card line drops at 14:10 on a Friday. The 22 sales after that are written on a pad and typed in at 10:25 on Saturday. A stock report pulled on Friday night shows 22 pairs that are gone.
- **May be unrealistic:** The slips are always keyed in the very next open day, all of them, to the right item, with the exact original time. Real catch-up entries are often days late, stamped with the time of typing, lumped under one item, or forgotten. The only two reasons are a dead connection and paper.
- **Cannot represent:** Sales that never reach the system, sales entered on the wrong day, a till whose clock is wrong, a week of backlog.
- **If wrong, affects:** How much a model can trust "yesterday's sales" first thing in the morning. Here the gap is rare and always closed within a day.
- **Validate:** Medium.
- **Ask:** "When the till is down, how do you take sales, and when and how do they get into the system?"
- **Status:** Active in some shops (75 of 128).

### REC-007 · A sale is sometimes rung up as another size or colour of the same shoe

- **Assumes:** Now and then the wrong box is scanned or the wrong line touched. The mistake is always another size or colour of the same style.
- **How it works:** Each sale throws a die against the shop's share. On a mistake: 70% are a wrong size, 30% a wrong colour. Of wrong sizes, 80% are the size next to the right one. The shelf loses what was really sold. The record loses what was rung up. So one mistake makes two wrong records. The customer pays the price of the item rung up. If the item comes back, the refund and the record follow the receipt and the shelf gets the real item, which undoes both errors. If the record of the wrong item goes below zero it is counted next morning.
- **Numbers:** 25% of shops never do this (38 of the 128). The others ring up 0.1% to 3.8% of sales wrong (middle 0.56%; 16 shops over 2%). In nine shops run: 2,630 of 158,763 sales (1.7%), from none to 3.2% by shop.
- **Variation:** By shop. Not by product, by how alike two items look, or by how busy the day is.
- **Over time:** No.
- **Basis:** Engineering judgement ("from a careful shop to one that types by hand").
- **Where:** `world/wrong_rings.py` · `NEVER`, `OF_SALES`, `SIZE`, `NEXT_TO_IT`, `rung_up_as`; `core/store_run.py` · `_sell`, `_write_sale`.
- **Example:** A customer buys the brown loafer in 9. The till is told 9½. The books now show a 9½ sold that nobody bought, the system thinks a 9 is still there, and the owner may reorder the 9½.
- **May be unrealistic:** The size of the effect is a guess. The real mistakes that do most harm are missing: ringing up another style, using a "miscellaneous" key when the barcode will not scan, not ringing a sale at all, ringing one twice, typing a price by hand. Staff here never notice the mistake while the customer is still there.
- **Cannot represent:** Any till mistake outside the same style; voids and corrections; mistakes that cluster on one member of staff or one look-alike product.
- **If wrong, affects:** Size-level sales history, which is what a size-curve model learns from. A wrong ring moves a sale to the neighbouring size.
- **Validate:** Medium.
- **Ask:** "How does a sale get onto the till: scan, look-up or typed? How often is it the wrong size?"
- **Status:** Active in some shops (90 of 128).

### REC-008 · A tried-on pair sometimes goes back into the box of the next size, and from then on it is that size

- **Assumes:** After a customer has asked for a shoe, a pair of that size or of a neighbouring size sometimes ends up in another of those sizes' boxes. Nobody ever discovers it.
- **How it works:** After each request a die is thrown against the shop's share. On a mix-up, one pair that is on the shelf (the size asked for, or the size above or below) moves to the box of another of those sizes. The simulator then counts stock "by the boxes": one fewer of the first size, one more of the second. The record of neither moves. The next customer who asks for the second size is sold that pair, pays, and goes home content. A count also goes by the boxes, so counting makes the record agree with the boxes and the pair stays where it is for good.
- **Numbers:** 10% of shops never do this (18 of the 128). Shoe shops: after 1.0% to 14.7% of requests (middle of 70 shops: 3.7%). Clothes shops, where the size is on the garment: 0.3 times as often, 0.3% to 4.1% (middle of 40: 1.0%). In nine shops run: 9,396 mix-ups after 181,790 requests, from none to 9.2% by shop.
- **Variation:** By shop, and shoes against clothes.
- **Over time:** No.
- **Basis:** Engineering judgement for the mechanism. The range was set so that a shop not counted for a year would have 35 to 65 of 100 records wrong, the figure the builders' paper attributes to a founder (Ishnoor, 29 Dec 2026). See REC-009 for whether it does.
- **Where:** `world/wrong_boxes.py` · `NEVER`, `OF_ASKS`, `CLOTHES`, `put_back_as`; `core/store_run.py` · `_put_back`; `inventory/ledger.py` · `mix_up`. The builders' paper (`ml/docs/world/WRONG-BOXES.md`) still says "not wired yet"; it is wired and on.
- **Example:** A customer tries the 8 and the 8½. The 8 goes back in the 8½ box. The shop now has, by its boxes, one 8 fewer and one 8½ more. Next week someone asks for an 8½, is handed the box, and buys the size 8 inside without anyone noticing.
- **May be unrealistic:** In life a pair in the wrong box is a lost pair: staff cannot find the 8, and whoever opens the 8½ box sees the wrong size, or a customer brings it back. Here it is a free swap of one size for another that costs no sale. The builders say so: "it hardly costs sales". The mix-up happens after every request, even when nothing was tried on because the shelf was empty of the size asked for (the neighbours still count). A mix-up can put a pair into the box of a size the shop has none of.
- **Cannot represent:** A pair nobody can find, two odd shoes in one box, a customer sold the wrong size who returns it, staff re-boxing at closing time.
- **If wrong, affects:** How common wrong records are (it is the largest single source of them here) while having almost no effect on sales. A model could learn that wrong records are harmless.
- **Validate:** High.
- **Ask:** "How often do you find a pair in the wrong box? What happens to the sale when you cannot find the pair the system says you have?"
- **Status:** Active in some shops (110 of 128).

### REC-009 · A shop that already exists opens the run with a till that is already wrong

- **Assumes:** A shop that traded before day one has been mixing up boxes and losing units since its last full count, at its usual rates, so its stock record is wrong on the first morning. A newly opened shop starts with a perfect record.
- **How it works:** The time since the last full count comes from the owner's own counting habit (REC-010), or three years for an owner who never counts. Box mix-ups for that time (weeks × buying customers a week × the shop's share) are replayed on the opening stock. Then each unit on the shelf gets a chance of having a lost "twin" that the record still believes in. What is really on the shelf stays exactly as it was drawn. Only the record is changed. Sizes not yet on sale start right.
- **Numbers:** In the 128 shops: 97 existing shops start with a record of their own; the 31 new openings start right. Weeks since the last full count: 0.1 to 156 (middle 26; eight shops at 156). Share of sizes on the shelf whose record is wrong on day one: 0% to 80% (middle 23%). 62 shops are under 35%, 28 are between 35% and 65%, and 7 are over 65%. Across the 97 shops, of 91,308 sizes with stock by shelf or record, 24,405 are wrong (27%): 15,317 with the record too high and 9,088 too low. In 1,732 the record says there is stock and the shelf is empty. In 3,312 the record says none and the shelf has some. The records hold 504,177 units against 490,549 really there (2.8% too many). In the worst shop the record shows 37% more stock than exists.
- **Variation:** By shop: its counting habit, its mix-up share, its loss rate, its footfall.
- **Over time:** A starting condition only.
- **Basis:** Founder: estimate for the target ("at a count of everything 35 to 65 of 100 records are wrong by a unit or more", attributed to Ishnoor, 29 Dec 2026, in the builders' paper; not in `OWNER-ANSWERS.md`). Engineering judgement for the method.
- **Where:** `world/wrong_boxes.py` · `wrong_at_first`, `weeks_since_a_count`, `LONGEST_WEEKS`; `assembly.py` · `_record_at_first`.
- **Example:** A shoe shop that last counted in early February 2025 opens the run on 5 January 2026 with 48 weeks of mix-ups and losses in its system: about a third of its sizes show the wrong number.
- **May be unrealistic:** Checked against the founders' own figure, the simulator falls short of it. Of the 30 shops that last counted 44 to 52 weeks before day one, the middle shop has 33% of records wrong: 11 are inside 35 to 65, 16 are below and 3 above. The builders' paper reports a middle of 56 for eight such shops at an earlier version. This audit could not reproduce that figure on the 128 shops. Other mistakes made before day one (typing, wrong rings, late slips) are not in the first record. And see REC-010: most of these shops count again within eight weeks of day one.
- **Cannot represent:** A shop whose system was set up from a count last month; a shop that has never had a correct record of anything.
- **If wrong, affects:** The first weeks of every existing shop, which is exactly the state Jambo would meet on the day it connects to a real shop.
- **Validate:** High.
- **Ask:** "At your last full count, how many lines out of a hundred were wrong? By how much, and which way?"
- **Status:** Active in some shops (97 of 128).

---

## How the record is put right

### REC-010 · The whole shop is counted once or twice a year, mostly just after Christmas

- **Assumes:** Most owners count everything once or twice a year. A few do it quarterly and a few never do. Most begin in the quiet weeks of January and February.
- **How it works:** Each owner draws how many times a year, the day the first count begins, and how many sizes get counted in a morning. From the begin day the shop is counted in a fixed order (item by item, in the order of the system's item codes), so many sizes each morning before opening, until everything has been counted. Later counts in the year are evenly spaced after the first. Each size counted has its record set to what is on the shelf.
- **Numbers:** In the 128 shops: never 13, once a year 60, twice 46, four times 9 (the design shares are 7%, 50%, 36%, 7%). 60% of owners begin between 2 January and 28 February; the rest on any day of the year. Sizes counted in a morning: 152 to 1,495 (middle 564). A full count therefore takes from 1 to 49 mornings (middle 3; 20 shops finish in one).
- **Variation:** By owner.
- **Over time:** The same days every year.
- **Basis:** Founder: estimate for how often ("the founders said once or twice", 29 Dec 2026, with 7 in 100 on each side added by the builders). Engineering judgement for when, and for how much is counted in a morning.
- **Where:** `world/stock_counts.py` · `TIMES_A_YEAR`, `AFTER_CHRISTMAS`, `QUIET_DAYS`, `SIZES_A_MORNING`, `of_the_whole_shop`.
- **Example:** An owner counts once a year from 20 January, 300 sizes a morning. With 2,400 sizes the count runs for eight mornings, and each morning's 300 records become right.
- **May be unrealistic:** The run begins on 5 January, and 79 of the 115 shops that count begin a full count between 2 January and 28 February, inside the first eight weeks. That wipes out the wrong first-day record (REC-009) during the 90 days that are not scored (RUN-018), and the record then has to go wrong again from a clean start. The count is spread over ordinary mornings while the shop trades; a real stock-take is usually one day or one weekend, by section or by brand, often with the shop shut or with outside help, and it is tied to the financial year end.
- **Cannot represent:** A count by brand or by wall; closing the shop to count; a count before a sale or on a change of system; an accountant asking for one.
- **If wrong, affects:** When and how sharply records jump back to the truth. In the data a full count is a burst of hundreds of adjustment rows on a few mornings.
- **Validate:** High.
- **Ask:** "When do you do a full stock-take? How long does it take, who does it, and do you close for it?"
- **Status:** Active (115 of 128 shops ever count everything).

### REC-011 · Between full counts, seven owners in ten look into a few "odd" items each evening

- **Assumes:** An owner notices items whose record looks suspicious and has a few of them counted before the next opening. Some owners never do.
- **How it works:** An item is "odd" when its record is below zero, or when it has not sold for an unusually long time for that item (the owner's own thresholds, part 05). Below zero is always counted, by everyone, the next morning. Of the rest the owner takes the oddest first, meaning what sold best until it stopped, up to their own limit a night. An item just counted is left alone for some weeks. An item whose bill was disputed is also counted (SUP-028).
- **Numbers:** 38 of the 128 owners never look (the design share is 30%). The other 90 look into at most 1 to 19 items a night (middle 4; half of them at most 3). Rest before the same item is looked at again: 14 to 56 days (middle 26). Four owners never count the whole shop and never look at odd items either: their record is corrected only when it goes below zero or when staff report an empty shelf (REC-012). In nine shops run: 33,603 counts of a size in all, from 128 to 9,827 per shop; 7,787 of them (23%) found the record wrong.
- **Variation:** By owner.
- **Over time:** No.
- **Basis:** Engineering judgement.
- **Where:** `world/stock_counts.py` · `NEVER_LOOKS`, `ODD_A_NIGHT`, `counts_tonight`; `world/merchant.py` · `_needs_count`; `assembly_back_office.py` · `_in_their_own_way`, `_count_is_due`.
- **Example:** The black court shoe in 6 sold twice a week until three weeks ago and the system still says two pairs. The owner has it checked in the morning: none there. The record drops to zero and it is reordered.
- **May be unrealistic:** This assumes an owner who studies sales against stock every evening and spots the anomaly. Many owners would find the gap only when a customer asks. The rule for "odd" uses the owner's exact reorder arithmetic, which a real owner does not have.
- **Cannot represent:** A member of staff who tidies and recounts a wall on a quiet afternoon; a spot check prompted by a supplier's rep.
- **If wrong, affects:** How long phantom stock survives on good sellers, which is where it costs most.
- **Validate:** Medium.
- **Ask:** "Between stock-takes, what makes you go and check a number? How often does that happen in a week?"
- **Status:** Active (90 of 128 owners).

### REC-012 · When the till says there is a pair and the shelf is empty, staff often report it

- **Assumes:** When a customer asks for something the system shows in stock and it is not there, somebody of the shop notices, and often the record is corrected next morning.
- **How it works:** For each thing a customer asked for and did not get (their first choice, and any second choices up to the one they took), if the record shows one or more, it is noted as "found empty". That evening each noted item is put on tomorrow's count with the shop's own chance. This is one of only two things the owner knows that come from the shelf and not from the records (RUN-020).
- **Numbers:** Chance that a found-empty item is counted: 21% to 100% by shop (middle 59%).
- **Variation:** By shop.
- **Over time:** No.
- **Basis:** Engineering judgement.
- **Where:** `world/stock_counts.py` · `WRITES_DOWN`, `counts_tonight`; `core/store_run.py` · `_look_for_it`.
- **Example:** A customer asks for the tan boot in 7. The till says one. Staff look and there is none. In a shop that writes it down six times in ten, the record is probably set to zero the next morning.
- **May be unrealistic:** Reasonable as an idea. But it only happens when a customer asks: phantom stock on a slow item can sit for months. And the note is not in the shop's data (OBS-010), so a model cannot see that anybody looked.
- **Cannot represent:** Staff who say "the system says we have it, it must be somewhere" and never correct it; a customer told to come back tomorrow.
- **If wrong, affects:** How long phantom stock lasts on items that are asked for.
- **Validate:** Medium.
- **Ask:** "When the system says one and you cannot find it, what do you do with the number?"
- **Status:** Active.

### REC-013 · A count is always exactly right, takes no time and costs nothing

- **Assumes:** When a size is counted, the record becomes exactly what is on the shelf (as the boxes show it). Counting needs no staff hours, does not disturb trading, and is never wrong.
- **How it works:** A count happens at the opening instant. The record is set to the shelf figure. One adjustment row is written for every size counted, even when the count found the record right (a row with a change of zero).
- **Numbers:** Counting error: none. Cost: none. In nine shops run, 77% of count rows are zero rows.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural. The builders' paper lists it under what the rule does not do: "a count is never wrong itself, and it costs no hours".
- **Where:** `core/store_run.py` · `_process` (the `_Recount` case), `_adjust`.
- **Example:** An owner who counts 1,495 sizes before opening does so perfectly, alone or not, and opens on time.
- **May be unrealistic:** Counts are themselves a source of error: a box missed, a pair counted twice, a number keyed against the wrong line. They cost wages or the owner's weekend. And a system usually logs a change only when the number changes, so the zero rows give a model a signal ("this was checked today and was right") that real data may not have.
- **Cannot represent:** A bad count, a half-finished count, the cost of counting, a count abandoned because the shop got busy.
- **If wrong, affects:** Models that treat a recent count as ground truth, and any feature built on "days since last counted".
- **Validate:** Medium.
- **Ask:** "After a stock-take, how sure are you of the numbers? Does your system record that an item was counted when the number did not change?"
- **Status:** Active.

---

## What comes of it

### REC-014 · How wrong the record gets: often, by small amounts, and very differently by shop

- **Assumes:** Nothing new. This entry reports what the rules above produce together, because it is the result a founder will want to judge.
- **How it works:** At every closing the simulator notes both numbers for every size. Comparing them shows how often the record is wrong.
- **Numbers:** In nine shops run, over 4.8 million size-days: the record was wrong on 17.6% of them, and on 22.3% of those where there was any stock by shelf or record. By shop: 0.7%, 2.6%, 6.4%, 7.7%, 10.0%, 10.5%, 16.2%, 33.6% and 46.9%. The till said "some" over an empty shelf on 1.2% of size-days (0.3% to 5.6% by shop). The till said "none" while the shelf had some on 0.7% (0.01% to 3.6%). The record was below zero at closing on 1,994 size-days. At mornings when 100 or more sizes were counted (seven of the nine shops), 21.5% of the sizes that had any stock were found wrong: 2%, 5%, 11%, 15%, 18%, 23% and 58% by shop.
- **Variation:** The two worst shops (47% and 34% of size-days wrong) both mix up boxes after more than 8% of requests. One of them never counts at all. The best shop closed after 96 days.
- **Over time:** Errors build up between counts and drop at each count.
- **Basis:** Measured on this audit's runs. Not an input.
- **Where:** `checks/sum12.py`, `checks/sum13.py`; the two closing tables are written in `core/store_run.py` · `_close`.
- **Example:** Shop 42/6 (shoes, never counts everything, never looks at odd items, mixes up boxes after 8.3% of requests): on an average evening more than half of the sizes it has in stock show the wrong number.
- **May be unrealistic:** Against the founders' "35 to 65 of 100 wrong at a full count", only one of the seven shops that did a full count was in that band (58%); the other six were between 2% and 23%. So within the run, most shops' records are cleaner than the founders expect. The errors are also scattered evenly: no brand, wall or member of staff is worse than another, and nearly every error is of one or two units.
- **Cannot represent:** A systematic error (one supplier's labels, one mis-set pack size) that makes a whole brand wrong at once.
- **If wrong, affects:** Everything Jambo would build on "the system says": reorder advice, "you are out of this size", days in stock.
- **Validate:** High.
- **Ask:** "On an ordinary day, if I picked 20 sizes at random, how many would the system have wrong?"
- **Status:** Active.

### REC-015 · A wrong record misleads the owner and nobody else

- **Assumes:** Staff always look on the shelf. What the till says never decides whether a customer is served.
- **How it works:** A sale happens whenever the pair is physically there, whatever the record says (RUN-009, RUN-015). If the record says none and a pair is there, it is found and sold, and the record goes below zero. The record matters only through the owner: reorders (OWN-006, OWN-011), the allowance for days out of stock (OWN-004), ending a markdown (OWN-028), checking bills (SUP-028). And it matters to a model, because "in stock" in the weekly tables means in stock by the record (OBS-013).
- **Numbers:** In nine shops run there were 33,148 size-days where the till said none and the shelf had some. A customer who asked on such a day was served.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural.
- **Where:** `inventory/checkout.py` · `checkout` ("what the record says plays no part").
- **Example:** The system shows zero of the navy trainer in 10. A pair is in the stockroom. The customer asks, and is handed it at once.
- **May be unrealistic:** In a real shop "the system says we're out" ends many conversations, on the shop floor and on the phone. Stock that the system does not know about is, in practice, often unsellable until someone stumbles on it. The simulator has the opposite error (phantom stock that blocks a reorder) but not this one.
- **Cannot represent:** A sale lost because the screen said zero; a shop that answers stock questions from the till; any web or phone enquiry.
- **If wrong, affects:** The cost of bad records is understated. A model trained here would value clean records only for what they do to reordering.
- **Validate:** High.
- **Ask:** "When a customer asks for a size, do your staff check the screen or the shelf first? What if the screen says none?"
- **Status:** Active.

### REC-016 · How well a shop keeps its records has nothing to do with anything else about it

- **Assumes:** Each record-keeping trait is drawn separately for each shop and stays fixed. None depends on another, on the owner's character, on the staff, on how busy the shop is, or on whether it is in trouble.
- **How it works:** Loss rate, typing mistakes, late days, wrong rings, wrong boxes and counting habits each come from their own dice. A shop can mistype one delivery in eight and never ring up a wrong size. The owner's "carefulness" in buying (OWN-005) plays no part.
- **Numbers:** About twelve separate draws per shop.
- **Variation:** By shop.
- **Over time:** Never changes: not on a busy Saturday, not in the December rush, not when hours are cut (FIN-008), not as the shop grows.
- **Basis:** Engineering judgement (each rule was built on its own).
- **Where:** `record_habits.py` · `record_habits`; `world/wrong_rings.py` · `wrong_share`; `world/wrong_boxes.py` · `wrong_box_share`; `world/stock_counts.py` · `stock_counts`.
- **Example:** A shop that has cut its staff hours to the floor, in its busiest week, makes exactly as many till and box mistakes per sale as in a quiet week fully staffed.
- **May be unrealistic:** Sloppiness tends to come as a package and gets worse under pressure. A new starter, a busy day or an owner fighting to pay the rent all make records worse. Here they do not.
- **Cannot represent:** Mistakes that rise with footfall or fall with staffing; a shop that tidies up its habits; one careless employee.
- **If wrong, affects:** Any attempt to predict where records are bad from other signs. In this world there are no such signs.
- **Validate:** Medium.
- **Ask:** "When do mistakes in the system happen most? Busy days, new staff, a particular person?"
- **Status:** Active.

### REC-017 · Record-keeping troubles that do not exist in the simulator

- **Assumes:** The six troubles above are the whole list.
- **How it works:** Checked by reading the stock ledger, which has exactly these movements, and by searching the code for the words below. None of these is present: a sale rung up as a different style or under a "miscellaneous" key; a sale not rung at all, or rung twice; a void or a corrected sale; a price typed by hand; staff discount; a delivery booked to the wrong item, on the wrong date or twice (REC-004, REC-005); a wrong count (REC-013); a display pair, a single shoe, or a pair held for a customer; stock in a second place; a transfer; goods returned to a supplier; a write-off with a reason; a return put back under the wrong item (it always follows the receipt); a return with no receipt; a system that was down and lost sales for good; a change of till system; duplicate or re-used product codes.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural (never built).
- **Where:** `inventory/ledger.py` (the complete list of stock movements). Word searches with no relevant result: barcode, department, void, transfer, duplicate, migrat, layaway, special order.
- **Example:** A shop changes its POS in month nine and re-imports its products with new codes. The simulator has no way to show this.
- **May be unrealistic:** Several of these are, by most accounts, commoner than the six that exist. Which ones matter is a question for shop owners, not for this audit.
- **Cannot represent:** Everything in the list.
- **If wrong, affects:** Jambo's file-reading and audit steps would meet kinds of mess in real shops that no simulated shop contains.
- **Validate:** High.
- **Ask:** "What are the three commonest reasons your system's stock number is wrong?"
- **Status:** Absent.

---

## The data a shop is assumed to have

### OBS-001 · Everything is written to two separate sets of tables: what the shop's systems show, and the truth

- **Assumes:** A clean line can be drawn between what a shop's own systems would hold ("observed") and what nobody in the shop could know ("hidden"). A model is only ever given the first.
- **How it works:** Each run writes 15 observed tables and up to 28 hidden ones, in separate folders, plus a private note of the starting number and every setting drawn. The table below lists them, with the number of rows one clothes shop (42/0, about 270 visitors a week) produced in 480 days.
- **Numbers:**

| Observed (the shop's systems) | Rows | What a row is |
| --- | ---: | --- |
| `sales` | 4,058 | One unit sold: item, time, price paid, discount |
| `returns` | 1,240 | One unit brought back: which sale, refund, restocked or not |
| `snapshots` | 182,880 | What the stock system said for one size at one closing |
| `adjustments` | 1,256 | A change someone made to a stock record |
| `catalog` | 381 | One size the shop lists: style, colour, size, supplier, launch day, cost, list price |
| `opening_stock` | 381 | What the system said on the first morning |
| `purchase_orders` | 785 | One line ordered from a supplier, with the promised day |
| `receipts` | 762 | One line of a delivery as booked in |
| `price_changes` | 4,299 | A new till price for one size from one day |
| `price_list_changes` | 28 | A brand's new cost and list price |
| `postings` | 6,770 | One line in the books: sale, refund, bill, payment, credit, owner's drawing, loan |
| `cash` | 480 | Bank balance and unpaid bills at the end of one day |
| `stores` | 1 | Time zone, currency, opening and closing hour |
| `store_days` | 480 | One calendar day: open or shut |
| `supplier_answers` | 66 | What a supplier said when it had none left (kept out of every export, OBS-011) |

| Hidden (the truth) | Rows | What a row is |
| --- | ---: | --- |
| `outcomes` | 4,962 | What one customer asked for and what happened |
| `traffic`, `tried_on`, `shopper_kinds`, `stayed_home`, `won_back`, `waiting_shoppers`, `lasting_losses` | 480 / 8,662 / 4,734 / 480 / 0 / 0 / 0 | Who came, who only tried on, who stayed away and why |
| `unspoken_wishes`, `not_on_the_wall` | 300 / 273 | Wants that were never voiced |
| `balances`, `opening_balances` | 182,880 / 381 | What was really on the shelf |
| `losses`, `receipt_errors`, `late_entries`, `wrong_rings`, `wrong_boxes`, `adjustment_causes`, `return_reasons` | 204 / 27 / 0 / 131 / 13 / 1,256 / 1,240 | Every record-keeping mistake and the reason behind every change |
| `delivery_plans` | 835 | What each supplier will really do about each order |
| `deferred_orders`, `orders_too_small`, `owner_cancellations`, `range_drops`, `hits_again`, `clearances`, `rescue_steps`, `closings` | 1,199 / 613 / 38 / 15 / 28 / 0 / 2 / 0 | The owner's own decisions and what held them back |

- **Variation:** Tables that came with an optional rule exist only in runs that produce a row for them.
- **Over time:** Rows are only ever added. Nothing is edited or deleted (OBS-002).
- **Basis:** Structural. It is the design that makes it possible to score a forecast against demand the shop never saw.
- **Where:** `observations/observed.py`; `observations/hidden.py`; `storage/parquet.py`; `ml/docs/data-card-synthetic-v1.md`.
- **Example:** A customer asks for a size that is gone and leaves. `outcomes` (hidden) has a row. No observed table has anything.
- **May be unrealistic:** The line is drawn generously on the observed side. OBS-003 to OBS-007 list tables that many real small shops would not have, or not in this form. It is also drawn strictly in places: several things the owner plainly knows are on the hidden side (OBS-012).
- **Cannot represent:** A shop whose data is partly missing, or spread over a till, a spreadsheet, an accounts package and email.
- **If wrong, affects:** Which inputs a model is built to expect. A model that leans on a table real shops lack is of no use to them.
- **Validate:** High.
- **Ask:** "Which of these can your system export today: sales by item, stock on hand, purchase orders, deliveries, price changes, your bills?"
- **Status:** Active.

### OBS-002 · Every record is written the instant the thing happens, with the right time, and is never changed

- **Assumes:** The shop's systems log each event as it occurs, to the microsecond, in the right time zone, and a correction is always a new row.
- **How it works:** Every observed row carries the time it happened and the time the system first showed it. The two are equal for everything except a sale keyed in late (REC-006). An order is in the system the evening it is placed, a delivery the moment it arrives, a price change at the opening it takes effect, a bill the evening it is received. Row numbers run 1, 2, 3 with no gaps, counted only over observed rows, so a gap cannot betray a hidden event.
- **Numbers:** Rows whose time is wrong, back-dated, edited or deleted: none, in any table.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural.
- **Where:** `observations/observed.py` (module note; `ObservedLog`: "rows are only ever added"); `core/store_run.py` · `_observed`.
- **Example:** An owner who places an order by phone on Tuesday night has it in the system on Tuesday night, with the supplier's promised date and the agreed unit cost.
- **May be unrealistic:** Real systems are full of entries made later than the event and stamped with the time of typing, records edited in place with no history, deleted lines, and clocks or time zones set wrong. Late sales are the only delay modelled here.
- **Cannot represent:** Back-dating, overwriting, deleting, clock errors, data that arrives in a nightly batch.
- **If wrong, affects:** "What did the shop know on day X" is exact here. In real data it is uncertain, and features built at a cutoff will leak or lag.
- **Validate:** High.
- **Ask:** "If you fix a mistake in the system a week later, does it keep the old value and the date you changed it?"
- **Status:** Active.

### OBS-003 · The stock system keeps a closing figure for every size for every day

- **Assumes:** The shop's system can say what it showed in stock for each size at each closing time, for the whole 480 days, including days the shop was shut.
- **How it works:** At every closing a row is written for every size that is on sale that day. A forecast may read the rows up to its cutoff. A size has no row before its on-sale day, even when its stock is already in the shop: boxes for a new collection are received and billed up to three weeks before the styles go on sale, and appear in the deliveries table only.
- **Numbers:** One row per size per day: 182,880 rows for a shop with 381 sizes. In nine shops run, 4.8 million rows. Stock held but not in the table, measured in three runs: in shop 7/12, 9,579 pairs (of 62,560 received in the run) for up to 16 days before its June collection; in shop 23/5, up to 1,175 units on 57 days; in shop 7/21, up to 255 pairs on 113 days.
- **Variation:** None.
- **Over time:** Every day.
- **Basis:** Structural.
- **Where:** `core/store_run.py` · `_close` (the `offered_on` test); `observations/observed.py` · `StockSnapshot`.
- **Example:** Jambo can ask of any size "what did the till say on the evening of 14 March?" and get an answer.
- **May be unrealistic:** A real stock system shows goods from the moment they are received, whether or not they are on the shop floor yet; here the table's total jumps on launch day by goods that arrived weeks earlier. Most POS systems hold stock on hand now, not a history of every evening. A daily history exists only if something saves it each night, which means from the day Jambo connects onward and not before. The roadmap's next phase works from files a shop sends, which would normally hold one stock figure: today's.
- **Cannot represent:** A shop with no stock history; a history rebuilt from sales and deliveries, with its gaps.
- **If wrong, affects:** "Days in stock" (OBS-013), the owner's allowance for days out of stock, and any feature that reads past stock levels. For a newly connected real shop none of these would exist for the past.
- **Validate:** High.
- **Ask:** "Can your system tell you what stock it showed for an item three months ago?"
- **Status:** Active.

### OBS-004 · A sale line says what, when and for how much, and nothing about who or how

- **Assumes:** The till records one row per unit sold: the item, the time, the price paid, and the published discount in force. Two rows with the same time are one receipt.
- **How it works:** As described. A return row names the sale it undoes. There is no receipt number of its own, no customer, no member of staff, no till number, no means of payment, no tax, and no discount other than the one on the shelf ticket.
- **Numbers:** Units per row: always 1.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural.
- **Where:** `observations/observed.py` · `ObservedSale`, `ObservedReturn`; `core/store_run.py` · `_write_sale`.
- **Example:** A customer buys two pairs at 15:02:11. The data has two rows with that time, each with its item and price.
- **May be unrealistic:** A real export normally has more (receipt number, staff, tender, tax, customer if known, line discounts) and is messier (a negative quantity for a return, a manual discount, a gift card, a deposit).
- **Cannot represent:** Who sold it, who bought it, how it was paid for, a discount given at the till.
- **If wrong, affects:** Jambo's file reader, mostly. Also anything about staff or repeat customers, which this data cannot support at all.
- **Validate:** Medium.
- **Ask:** "Can I see one day's sales export exactly as your system produces it?"
- **Status:** Active.

### OBS-005 · The product list is complete, clean and consistent

- **Assumes:** Every size the shop sells has one row with a style, a colour, a size, the size's place in the run of sizes, the supplier, the first day on sale, the cost and the list price. All are correct and present from the moment the shop first knows of the item.
- **How it works:** The row is written once. Codes never change and are never re-used. Every sale, order and delivery refers to one of these codes. Later cost and list-price changes are separate dated rows.
- **Numbers:** Missing costs, duplicate items, free-text names, items sold but not in the list: none.
- **Variation:** None.
- **Over time:** New styles get rows when the shop hears of them.
- **Basis:** Structural.
- **Where:** `observations/observed.py` · `CatalogRow`, `PriceListChange`; `export.py` · `EXPORTED["catalog"]`.
- **Example:** Every one of a shop's 3,000 sizes is tied to its style and colour, so sizes can be added up to a style with no guesswork.
- **May be unrealistic:** Product data is usually the messiest part of a small shop's system: the same shoe entered twice, sizes as free text ("9.5", "9 1/2", "43"), colour in the name, missing cost, last season's code re-used, no link from a size to its style. The simulator gives a model the style-colour-size tree for nothing. There is also no brand name, product type, gender or description: only codes.
- **Cannot represent:** Any catalogue mess; any product attribute beyond style, colour, size, supplier, cost and price.
- **If wrong, affects:** Every model that groups sizes into styles, and Jambo's file reader. A real shop's data would need that grouping to be built first.
- **Validate:** High.
- **Ask:** "In your system, how would I find all the sizes of one shoe in one colour? Does every item have its cost?"
- **Status:** Active.

### OBS-006 · Every order to a supplier and every delivery is in the system

- **Assumes:** The owner enters every order as a purchase order on the evening it is placed, with item, units, unit cost and the supplier's promised day. Every delivery is booked against its order line, including a supplier's notice that part is cancelled.
- **How it works:** Two tables, complete from day one. The owner's own view of what is on order, and how long each supplier really takes, is built from them.
- **Numbers:** In nine shops run: 30,163 order lines and 23,884 delivery lines that brought goods. Orders placed outside the system: none.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural.
- **Where:** `observations/observed.py` · `ObservedOrder`, `ObservedReceipt`; `core/store_run.py` · `_receive`.
- **Example:** A model can see that 12 pairs were ordered on 3 March for 17 March and that 10 arrived on 21 March.
- **May be unrealistic:** Many small shops order by email, a brand's own website, a rep's tablet or the phone, and enter nothing until the goods arrive (if then). "What is on order and when is it due" often lives in the owner's head and inbox. If so, real shops have neither table.
- **Cannot represent:** Orders the system does not know about; stock that turns up with no order; a promised date nobody wrote down.
- **If wrong, affects:** Any forecast or advice that uses stock on order, lead times or supplier reliability. These would have to work without that data, or Jambo would have to collect it.
- **Validate:** High.
- **Ask:** "Where do your orders to brands live? Does your POS know what is on order and when it is due?"
- **Status:** Active.

### OBS-007 · The shop's full books and its bank balance are part of the data, every day

- **Assumes:** The same systems hold every bill (suppliers, rent, wages, card fees, freight, loan), every payment and credit, what the owner takes out, and each evening's bank balance and total of unpaid bills.
- **How it works:** A `postings` table with one row per sale, refund, bill, payment, credit, owner's drawing, loan or clearance sale, and a `cash` table with one row per day.
- **Numbers:** Kinds of row seen in the runs: sale, refund, invoice, payment, credit, owner, loan, clearing. Bills are named by who sent them: a supplier, "landlord", "staff", "bank", "carrier".
- **Variation:** None.
- **Over time:** Daily.
- **Basis:** Structural.
- **Where:** `observations/observed.py` · `ObservedPosting`, `CashBalance`; `world/finance.py`.
- **Example:** A model can read that on 1 June the shop had $12,400 in the bank and $31,000 of unpaid bills.
- **May be unrealistic:** This is accounting and banking data. It sits in an accounts package, with a bookkeeper, or in the bank, usually weeks behind and never in a POS. A POS connection (the roadmap's route) would deliver none of it.
- **Cannot represent:** Books that are a month behind; a bank balance that mixes in the owner's other money; no access at all.
- **If wrong, affects:** Any model or advice that uses cash, payables or what is affordable. That includes any attempt to learn why an owner did not reorder.
- **Validate:** High.
- **Ask:** "Would you give a tool like this access to your accounts or bank feed, or only the POS?"
- **Status:** Active.

### OBS-008 · A stock adjustment carries no reason, and every count leaves a row

- **Assumes:** When a record is changed by hand the system logs the item, the time and the change, with no reason or note.
- **How it works:** Recounts and clearances of leftovers both appear as adjustment rows. Why is in a hidden table. A count that found the record right still writes a row with a change of zero (REC-013).
- **Numbers:** In nine shops run: 33,603 count rows, 77% of them zero, and 1,017 clearance rows.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural.
- **Where:** `core/store_run.py` · `_write_adjustment`; `observations/hidden.py` · `AdjustmentCause`.
- **Example:** A model sees "−2 units of this size on 14 January" and cannot tell a recount from a clearance, except that a clearance takes the record to zero.
- **May be unrealistic:** Most systems ask for a reason code on an adjustment (count, damage, theft, transfer), though shops often pick the first one on the list. And many would log nothing for a count that changed nothing.
- **Cannot represent:** Reason codes, right or wrong.
- **If wrong, affects:** Features built from adjustments. The simulator is poorer than real data in one way (no reason) and richer in another (zero rows).
- **Validate:** Medium.
- **Ask:** "When you change a stock number by hand, does the system ask why? What do you put?"
- **Status:** Active.

### OBS-009 · The shop tells the data almost nothing about itself

- **Assumes:** All that is known about a shop as a shop is its time zone, its currency, one opening and closing hour, and which days it was open.
- **How it works:** One row in `stores` and one row per day in `store_days`. Whether it sells shoes or clothes, how big it is, where it is, what it pays in rent and how many people work there are not stated anywhere a model may read.
- **Numbers:** Four facts per shop.
- **Variation:** By shop.
- **Over time:** Fixed, except the open days.
- **Basis:** Structural.
- **Where:** `observations/observed.py` · `StoreProfile`, `StoreDay`; `export.py` · `EXPORTED["stores"]`.
- **Example:** A model must work out for itself, from the sizes on the product list, that a shop sells clothes.
- **May be unrealistic:** Jambo would know far more about a pilot shop from one conversation: what it sells, its neighbourhood, its floor area, its staff. So a model trained here learns to do without facts it would in practice be given.
- **Cannot represent:** Any description of a shop.
- **If wrong, affects:** Little harm. It makes the simulated task harder than the real one in this respect.
- **Validate:** Low.
- **Ask:** None needed.
- **Status:** Active.

### OBS-010 · Nobody in the shop writes down who came in or what they asked for

- **Assumes:** A shop's systems hold no count of visitors and no note of a request that did not end in a sale.
- **How it works:** Visits, try-ons, requests and their outcomes are all hidden tables. The one exception is not in the data either: the owner's rule learns when staff found a shelf empty that the till showed as stocked (REC-012), but no observed table has it.
- **Numbers:** In nine shops run: 181,790 requests, 158,763 sales. The 23,000 or so requests that ended with nothing, and every customer who took a second choice, are invisible to the shop's data.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural. The builders' own note on try-ons says the same: "a till records nothing about such a visit" (`ml/docs/realism/OWNER-ANSWERS.md`; their wording, not an owner's).
- **Where:** `observations/hidden.py` · `RequestOutcome`, `TrafficDay`, `TriedOn`; `core/owner_view.py`.
- **Example:** Twelve people ask for the white trainer in 8 in a week when it is out. The data shows zero sales of it and nothing else.
- **May be unrealistic:** True of a POS today, and that is the point of the product. But Jambo's plan is to capture exactly this ("the demand a POS never sees"). The simulated shop has no such notebook, tablet or log, however partial. So the simulator can score a forecast against missed demand, but it cannot show what a model gains from a shop that records some of it, how incomplete such a log would be, or which staff would bother. Some real shops also have a door counter or keep a "wants" book.
- **Cannot represent:** A partial log of requests; a door counter; a special-order or "call me when it's in" list.
- **If wrong, affects:** The value of Jambo's capture feature cannot be tested in this world as built.
- **Validate:** High.
- **Ask:** "When someone asks for something you don't have, is it written down anywhere? How often, and by whom?"
- **Status:** Absent (any capture of unmet requests in the shop's data).

### OBS-011 · A model is given a cut of the observed tables "as of" a moment, and nothing else

- **Assumes:** Whatever is to learn from or forecast for these shops receives an export: the observed tables, only rows the system had shown strictly before a chosen moment, and only approved columns.
- **How it works:** The export copies 13 tables (14 where there are brand price-list changes). It leaves out the run's name, every hidden table, the private note of settings, and the whole table of supplier answers, "usually an email and in no till system"; the founders have not decided whether Jambo would be told. Each export carries a code for its starting number, so two exports made from the same number can be spotted and kept apart, because the same customers walk in at the same microsecond in both. Three columns look ahead on purpose: a product's launch day, a supplier's promised day and a bill's due day.
- **Numbers:** A final dataset is meant to use starting numbers of 128 random bits. The audited shops use 42, 7, 11 and 23, which are trial numbers. No final dataset exists: `ml/data/synthetic_v1/` holds only trial runs.
- **Variation:** None.
- **Over time:** A cutoff can be any moment.
- **Basis:** Structural. `ml/docs/leak-audit-2026-12-27.md` has the reasons.
- **Where:** `export.py` · `EXPORTED`, `EXPORTED_WITH_ROWS`, `LEFT_OUT`, `export_run`; `make_dataset.py`.
- **Example:** An export "as of 1 June, midnight" contains a sale made on 31 May at 16:00 but keyed in on 1 June at 10:20 only if the cut is later than 10:20.
- **May be unrealistic:** As a safeguard this is careful work and a strength. The assumption inside it is that a real shop's export is equally well defined "as of" a moment (OBS-002).
- **Cannot represent:** Nothing relevant.
- **If wrong, affects:** If the rule were broken, scores would be inflated by leaked answers. This audit did not test the leak rules; it read them.
- **Validate:** Low.
- **Ask:** None needed.
- **Status:** Active.

### OBS-012 · The data holds what the owner did, never why, and leaves out some things the owner knows

- **Assumes:** A shop's systems record actions only. The owner's reasons and intentions are hidden, as if nobody could ask.
- **How it works:** These are all on the hidden side: an order the owner wanted to place and put off for lack of money; an order too small for the brand to accept; the decision to drop a style; the decision to cancel a late order; each step of a rescue (a sale, a freeze on buying, asking for time); the evening a shop closes for good; why a return could not be resold; staff finding a shelf empty. The observed side shows only their traces: an order that was not placed shows as nothing.
- **Numbers:** In one shop (42/0): 1,199 put-off order lines and 613 too-small ones, against 785 lines actually ordered.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural.
- **Where:** `observations/hidden.py` · `DeferredOrder`, `OrderTooSmall`, `RangeDrop`, `OwnerCancellation`, `RescueStep`, `StoreClosing`.
- **Example:** The owner wants 12 pairs of a good seller, cannot afford them this week, and orders nothing. The data shows a size selling out and no order. A model cannot tell "could not afford it" from "did not want it".
- **May be unrealistic:** For a POS file this is right. For Jambo it is too strict: the product's daily list of decisions, with Approve, Edit and Skip and a reason, is a record of exactly these intentions. The simulated owner never tells anyone anything.
- **Cannot represent:** An owner who says why; a decision log.
- **If wrong, affects:** Models of owner behaviour are trained here on actions alone, although Jambo would have reasons from its own log.
- **Validate:** Low (it is a design choice to revisit, not a fact to check).
- **Ask:** "When you decide not to reorder something that sold out, would you tell an app why?"
- **Status:** Active.

### OBS-013 · A forecast is tested on units sold per day or per week, and "in stock" means in stock by the record

- **Assumes:** The series to forecast is units sold, per size or per style-and-colour, per day or per whole Monday-to-Sunday week. Whether an item was in stock is read from the stock record, not the shelf.
- **How it works:** The weekly table has, per style-colour and week: units sold, money taken, days on offer, and days on which the record showed one unit or more in any size. A day counts once its closing stock row exists, even if some of its sales are still waiting to be keyed in. A week the run only partly covers is left out. A separate list names the only four columns a model may learn from per size and day: units sold, money taken, net adjustment, recorded stock.
- **Numbers:** Four allowed feature columns. That list is defined and tested, but no model code uses it yet.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Engineering judgement.
- **Where:** `weekly.py` · `weekly_sales_table`, `daily_sales_table`; `observations/features.py` · `FEATURE_ALLOWLIST`.
- **Example:** A style shows "7 days in stock" in a week when the till said one pair of one size and the shelf was empty. Its zero sales that week look like no demand.
- **May be unrealistic:** This is honest: a real shop also knows only its record. But it means every wrong record (REC-014) becomes a wrong "in stock" flag, and the size of that effect depends on REC-002 to REC-013 being about right. "In stock in any size" also hides a broken size run: one odd size left counts as in stock.
- **Cannot represent:** Nothing; it is a choice of how to summarise.
- **If wrong, affects:** How any "sales while in stock" correction behaves on real data.
- **Validate:** Medium.
- **Ask:** None needed.
- **Status:** Active.

### OBS-014 · The answer key counts what each person first wanted, on the day they first asked

- **Assumes:** "True demand" for scoring is one unit for each person's first wish, placed on the day they first came for it, whatever the shelf held.
- **How it works:** Built from the hidden `outcomes` table. Per style-colour and week it gives: how many wanted it first, how many got it, how many took something else, how many left with nothing, and separately how many asked for it as an exchange. Someone who comes back later for the same thing is not counted again. Someone who saw their shoe was not on display and asked for another, or left silently, counts for the shoe they wanted. It goes by what people took home, not by what the till rang up (REC-007). A second item a customer would have asked for had they got the first is left out.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Engineering judgement. The file says it is "for scoring only", that nothing in it may be a model's input, and that whether it may be a training target is a decision the founders had not made when it was written.
- **Where:** `truth.py` · `weekly_true_demand`, `daily_true_demand`; `observations/hidden.py` · `demand_totals`.
- **Example:** A customer wants the grey runner in 9 on Monday, finds it gone, and returns on Friday when it is back and buys it. Demand: one, on Monday. Sale: one, on Friday.
- **May be unrealistic:** "Demand" is a firm number here only because every customer arrives with one exact first choice (RUN-009, part 02). People who would have bought something had the shop stocked a style it never carried do not exist. Customers who only try on are, rightly, not demand.
- **Cannot represent:** Vague or browsing demand; demand for things outside the range.
- **If wrong, affects:** Every score against "true demand", and so every claim about how well a method recovers missed sales.
- **Validate:** Medium.
- **Ask:** "Of people who leave without buying, how many came for one specific thing?"
- **Status:** Active.

### OBS-015 · The numbers always add up

- **Assumes:** No unit and no dollar appears or vanishes without a row that says so.
- **How it works:** The run refuses impossible events as it goes (a loss while shut, a sale of a pair that is not there, a late sale keyed in outside opening hours, a wrong ring to a different style). A separate check then rebuilds every size's shelf and record day by day from the written rows alone and compares them with the closing tables.
- **Numbers:** Run for this audit on all nine shops: every shelf and every record added up, with no mismatch.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural. It is a strength of the code.
- **Where:** `reconcile.py` · `reconcile`; `core/checks.py`; `checks/sum13.py`.
- **Example:** For any size: yesterday's record, plus what was typed in, plus restocked returns, minus sales entered, plus adjustments, equals today's record. Always.
- **May be unrealistic:** A real export rarely reconciles. Sales, deliveries and adjustments do not sum to the stock figure, because of all the things in REC-017 and OBS-002. A reader of real files must cope with books that do not balance; a model trained here never sees one.
- **Cannot represent:** Data that contradicts itself.
- **If wrong, affects:** Jambo's audit phase. The simulator cannot rehearse it.
- **Validate:** High.
- **Ask:** "If I add up your sales and deliveries for an item since the last count, does it match what the system says you have?"
- **Status:** Active.

### OBS-016 · Data a real shop has, or might have, that does not exist here

- **Assumes:** The 15 observed tables are everything.
- **How it works:** Checked against the table and column lists and by word search. None of these exists as data: customers (name, loyalty number, email, purchase history); staff or till user on a sale; means of payment; tax; gift cards, deposits, lay-bys and special orders; a door counter; web or phone orders; a second shop or a transfer; product names, brands as names, product types, gender, materials, pictures, barcodes; a supplier's style number; season codes; stock by location (floor, stockroom); markdown reason; any note or free text; staff rotas and hours worked; weather, local events or anything from outside the shop.
- **Numbers:** None.
- **Variation:** None.
- **Over time:** No.
- **Basis:** Structural (never built).
- **Where:** `observations/observed.py` (all columns). Word searches with no result: barcode, department, gender, tender, loyalty, customer_id, staff_id, cashier, layaway, special order, ecommerce, online.
- **Example:** A shop's POS knows that 40% of its sales are to 300 named regulars. Nothing like that can be shown here.
- **May be unrealistic:** Some of these (staff hours, a customer list, product type) are things Jambo's own pages are built around.
- **Cannot represent:** Everything in the list.
- **If wrong, affects:** Features that would be the most useful in practice cannot be developed or tested on this data.
- **Validate:** Medium.
- **Ask:** "Besides sales and stock, what does your system know that you actually use?"
- **Status:** Absent.
