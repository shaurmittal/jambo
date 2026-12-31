# 13 · Ten simulated shops, and ten things that happened in them

Reality audit, Agent 1. Written on 30 December 2026.

This document answers Part 5 of the audit brief: what is life like inside the simulated world? It has three parts.

- **Part A** profiles ten shops that were actually run.
- **Part B** reconstructs ten events from those runs: an ordinary day, a very busy day, a bad day, a stock shortage, a supplier problem, a cash crisis, a change of season, a big buying decision, a month and a year.
- **Part C** lists what the ten shops show about the world, good and bad.

## How to read this

**Everything here comes from saved runs.** Each shop was built and run with the audited version of the simulator (branch `shaurya/simulation`, commit `b289c9c`, the `EVERYTHING` configuration, 480 days from Monday 5 January 2026). Nothing in the simulator was changed. Every number was read from the tables a run produces, by the read-only scripts listed at the end.

**A run produces two sets of tables.** The *records* are what a shop's own systems would hold: sales, stock counts, orders, deliveries, prices, the books. The *answer key* is hidden from the owner and from any model: who really came in, what they wanted, what was really on the shelf, what the supplier really intended. This document uses both and says "hidden" when a fact comes from the answer key.

**Nothing is invented.** The simulator has no shop names, no street, no staff, no customer names and no reasons for most events. Where a detail is missing the text says "not represented". The letters A to J and the short descriptions are mine, for reading. "Toronto" means the Toronto time zone with prices in Canadian dollars. It is not a city in any other sense (register SHOP-002).

**Codes in brackets** such as (FIN-015) point to the entry in the assumption register (`02-assumption-register/`) that explains the rule at work.

**"Asks"** means a customer wanting one exact item: a style, a colour and a size (RUN-009). "Got it" means that exact item was on the shelf. "Took another" means they bought a different item they found acceptable. "Left with nothing" means no sale.

**Money** is in each shop's own currency. Canadian and US dollars are never converted (SHOP-003).

## The ten shops at a glance

| | Shop | Run | Sells | Time zone | New or existing | Visitors a day | Net sales, whole run | Ended |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | Small clothes shop | 42/0 | Clothes | Toronto | Existing | 37 | $164,406 | Open, $8,013 in the bank |
| B | Dear, thinly stocked clothes shop | 42/1 | Clothes | New York | New | 18 | $220,223 | Open, owes more than it holds |
| C | Small cheap-shoe shop | 42/6 | Shoes | Los Angeles | Existing | 25 | $171,643 | Open, $9,508 in the bank |
| D | New shoe shop with heavy fixed costs | 7/1 | Shoes | Toronto | New | 202 | $2,525,581 | Open, $239,836 |
| E | Busy cheap-shoe shop | 7/12 | Shoes | Toronto | Existing | 344 | $2,215,901 | Open, $343,696 |
| F | Shoe shop with six collections a year | 7/21 | Shoes | Vancouver | Existing | 113 | $1,003,489 | Open, $100,421 |
| G | Shoe shop with two suppliers | 11/3 | Shoes | Toronto | Existing | 101 | $2,692,171 | Open, $437,490 |
| H | Cheap clothes shop | 11/20 | Clothes | Los Angeles | Existing | 173 | $929,637 | Open, $321,224 |
| I | Large new clothes shop | 23/5 | Clothes | New York | New | 294 | $3,607,381 | Open, $169,468 |
| J | Tiny new shoe shop | 23/17 | Shoes | New York | New | 14 | $8,370 | **Closed on day 96** |

"Run" is the seed and the shop's number within it, the label used everywhere in this audit. Nine of these are the nine shops behind the "in nine shops run" figures in the register. Shop F (7/21) was run afterwards for this document and is in none of those figures.

**These ten are not a fair sample of the 128 shops.** They were chosen to differ from each other: both trades, both currencies, all four time zones, new and existing, tiny and large, and one that closes.

How the ten compare on the numbers a shopkeeper would look at:

| | Shop | Of 100 asks: got it / took another / left with nothing | Units sold | Average sale | Returned, of 100 sold | Sold at a cut, of 100 | Margin after cost of goods | Stock, first day → last | Bank, first day → last |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| A | 42/0 | 65 / 19 / 16 | 4,058 | $58 | 31 | 25 | 47% | 544 → 1,272 | $57,964 → $8,013 |
| B | 42/1 | 58 / 4 / 38 | 1,431 | $191 | 20 | 33 | 49% | 629 → 661 | $13,685 → $21,288 |
| C | 42/6 | 74 / 12 / 14 | 5,400 | $40 | 20 | 17 | 64% | 2,178 → 2,394 | $81,277 → $9,508 |
| D | 7/1 | 84 / 11 / 6 | 15,964 | $158 | none taken back | 8 | 62% | 12,117 → 10,956 | $30,423 → $239,836 |
| E | 7/12 | 88 / 2 / 10 | 73,072 | $53 | 42 | 5 | 59% | 4,184 → 16,334 | $396,412 → $343,696 |
| F | 7/21 | 75 / 4 / 21 | 5,891 | $170 | none taken back | 39 | 54% | 2,730 → 2,598 | $25,690 → $100,421 |
| G | 11/3 | 76 / 16 / 8 | 19,695 | $137 | none taken back | 9 | 53% | 8,177 → 9,884 | $307,340 → $437,490 |
| H | 11/20 | 69 / 22 / 9 | 18,466 | $50 | none taken back | 11 | 49% | 1,851 → 6,316 | $236,989 → $321,224 |
| I | 23/5 | 82 / 0 / 18 | 20,408 | $180 | 1.5 | 9 | 67% | 17,697 → 15,388 | $170,271 → $169,468 |
| J | 23/17 | 49 / 5 / 46 | 269 | $39 | 20 | 64 | 54% | 562 → 608 | $3,695 → $10 |

"Margin after cost of goods" is net sales less what the sold goods cost, as a share of net sales. It is before rent, wages, the bank, freight and the owner's pay. "Stock" is units really on the shelf (hidden). "Bank" is the balance at the close of the first and last day.

---

# Part A · Ten business profiles

Each profile has the same headings the brief asks for. Three of them have the same answer in every shop, so they are given once here.

- **Location.** A time zone and a currency. No city, street, neighbourhood, footfall source, parking, neighbours or competitors (SHOP-002, SHOP-013, ENV-017).
- **Employees.** Not represented. A shop has a wage bill and nothing else: no people, no rota, no skill, no absence (FIN-007). One shop in ten is "family-run" and has no wage bill at all (FIN-006).
- **Owner personality.** One person decides everything alone by fixed rules drawn on day one, and never learns, tires, falls ill or changes their mind (OWN-001, RUN-007). "Personality" is a set of numbers: how careful they are, how often they look at reorders, how fast they notice money trouble, and a short list of things they will try when in trouble. "Competence" is three more numbers: how well they guess footfall, how well they judge which sizes sell, and their "eye" for which styles will sell.

On "mistakes": the simulated owner cannot make a mistake in the human sense, because they only follow their rules. The profiles use the word for a decision whose result, in the run, was plainly bad for the shop.

## A · Small clothes shop (run 42/0)

| | |
| --- | --- |
| **Business** | Clothes. Toronto time zone, Canadian dollars. Open 10:00 to 18:00 every day. Existing shop. Closes for Easter, Labour Day and Christmas. |
| **Size** | About 37 visitors a day (17,748 in 475 open days). 26 in 100 visitors ask for something. |
| **Customers** | 58% ordinary, 28% "returners" (buy and bring back a lot, CUST-014), 14% bargain hunters. Boxing week multiplies footfall by up to 4.8 and Black Friday by 2.8; winter is quiet (×0.58). |
| **Products** | 47 styles in 381 sizes for the whole 16 months. No new collections ever arrive. Cost $22 to $41 an item, sold at 1.4 to 3.5 times cost. Average sale $58. |
| **Opening stock** | 544 units across 381 sizes: on average 1.4 of each. The owner wanted 9 weeks of cover but expected 21% fewer customers than came (CAT-006), and has almost no eye for what sells (0.03 on a scale of 0 to 1, CAT-008). |
| **Suppliers** | Eight: three established, five small. |
| **Owner** | The most careful of the ten (+1.15). Looks at reorders weekly and almost never skips. Orders one evening a week. Counts the whole shop twice a year. Marks an item down after 48 days without a sale, by 14% to 59%. Gives up on an order 33 days after its promised date. Notices money trouble early. Will try, in order: a bank loan, cutting own pay, winning customers back. |
| **Money** | Rent $1,130 a month, wages $1,321 a fortnight, an old loan at $820 a month, card fees 1.04%, freight 3.3% of goods received. Owner's pay $3,510 a month, which stops while the shop is losing money. Started with $57,964 in the bank. |

**What happened.** The shop sold 4,058 items for $237,067 and refunded $72,661 of it: 31 of every 100 items sold came back. Net sales were $164,406. Of 4,609 asks, 16 in 100 left with nothing.

**Major decisions.** On 17 January 2026, the thirteenth day of the run, the owner took home $18,724 as "surplus" (FIN-018), leaving about $40,000 in the bank. The owner then kept ordering: $155,820 of stock over the run against goods sold that had cost $87,508. Stock on the shelf went from 544 units to 1,272.

**Major mistakes.** The January take-home. From August 2026 the shop began putting orders off for lack of money, 1,199 times in all. In October it borrowed $10,958. The owner drew pay in only three of sixteen months. On 14 March 2027 the bank held $5.

**Strengths.** A careful owner who counts stock and reorders on time; low card fees. **Weaknesses.** Opening stock far too thin for the number of sizes; a third of sales refunded; the same 47 styles for 16 months; money moved steadily from the bank into stock.

Shop A appears in Part B as the bad day (3) and the shortage (4).

## B · Dear, thinly stocked clothes shop (run 42/1)

| | |
| --- | --- |
| **Business** | Clothes. New York time zone, US dollars. Open 11:00 to 18:00. **New opening** on day one. Closes for five public holidays; shut 15 days in all. |
| **Size** | About 18 visitors a day (8,377 in 465 open days). As a new shop it starts with 75% of its eventual footfall and is "fully known" only after 469 days (ENV-015). |
| **Customers** | All of one kind: ordinary. No bargain hunters, no returners as a kind. |
| **Products** | 104 styles at opening in 717 sizes. Two collections in the run: 21 new styles on 27 June 2026 and 22 on 26 December 2026. Cost $61 to $135, sold at 1.3 to 3.0 times cost. Average sale $191, the dearest of the ten. |
| **Opening stock** | 629 units for about 717 sizes: fewer than one of each. The owner wanted only 4 weeks of cover and expected **half** the customers that came. |
| **Suppliers** | Six: three established, three small. |
| **Owner** | A little careless (−0.38). Looks at reorders every day. Marks down fast (after 24 days) but mildly (10% to 21%). Never cancels a late order. Notices trouble early. Will try: cutting own pay, narrowing the range, clearing old stock. |
| **Money** | Rent $820 a month, wages $1,673 a fortnight, loan $250 a month, card fees 3.3%, freight 7.0%. Owner's pay would be $2,590 a month but stops in a loss, and as a new owner none is due for 205 days. Started with $13,685. |

**What happened.** 1,431 items sold for $272,638; $52,415 refunded. Of 2,199 asks, **38 in 100 left with nothing**. On 34 open days the shop sold nothing at all.

**Major decisions.** The owner dropped 87 colours from the range at the two collections and sold 315 leftover units to a jobber.

**Major mistakes.** None the owner chose. The shop never had the money to stock itself: from June 2026 it put orders off for lack of money every evening, 30,649 times over the run and more than 5,000 times a month from December 2026. Another 661 orders were left because they were too small for the supplier's minimum (SUP-008, SUP-010).

**Strengths.** A wide, dear range; margin of 49%. **Weaknesses.** Never enough of anything on the shelf. The owner took no pay in 16 months. The shop ended owing $21,403 with $21,288 in the bank.

## C · Small cheap-shoe shop (run 42/6)

| | |
| --- | --- |
| **Business** | Shoes. Los Angeles time zone, US dollars. Open 10:00 to 19:00. Existing shop. Shut 12 days. |
| **Size** | About 25 visitors a day (11,631 in 468 open days). 52 in 100 ask for something, the highest of the ten. |
| **Customers** | 44% ordinary, 34% want one exact shoe and nothing else (CUST-012), 11% bargain hunters, 9% easy-going. Black Friday multiplies footfall by up to 5.0. |
| **Products** | 63 styles at opening and 31 more in one collection on 7 June 2026. Cost $8 to $20, sold at 2.3 to 3.9 times cost. Average sale $40. |
| **Opening stock** | 2,178 pairs, about 10 weeks of cover. |
| **Suppliers** | Two: one established, one small. |
| **Owner** | Careless (−0.67). Looks at reorders every 5 days and skips more than a third of those. Waits 176 days before marking anything down. Cancels any order 7 days late: 392 order lines in the run. Never counts stock. Notices money trouble late. |
| **Money** | Rent $1,030 a month, wages $683 a week, no loan, card fees 3.1%, freight 4.5%. **Owner's pay $4,770 a month.** Started with $81,277. |

**What happened.** 5,400 pairs sold; net sales $171,643. Margin after cost of goods was 64%.

**An event with no cause.** From 18 May 2026 the shop lost 44% of its footfall over three weeks, and got it back on 9 April 2027. Visitors fell from 814 in May to 300 in June. The simulator gives no reason (ENV-014): no road works, no rival, no review.

**Major decisions and mistakes.** The owner took out $106,336 over the run, 62% of net sales: pay most months plus two take-homes of "surplus", $22,294 on 12 January 2026 and $24,501 on 7 May 2026. The second came eleven days before the footfall began to fall. The bank went from $81,277 to a low of $3,881 on 23 September 2026. This owner notices trouble late, and no rescue step was ever taken.

**Strengths.** High margin, no loan, low rent. **Weaknesses.** The shop exists to pay its owner; two suppliers only; one pair in ten is sold in the wrong box (534 times, REC-008) and nobody ever counts.

## D · New shoe shop with heavy fixed costs (run 7/1)

| | |
| --- | --- |
| **Business** | Shoes. Toronto time zone, Canadian dollars. Open 11:00 to 19:00. **New opening.** |
| **Size** | About 202 visitors a day (94,203 in 467 open days). Starts with 75% of its eventual footfall; fully known after 260 days. |
| **Customers** | 40% easy-going (take a substitute readily, CUST-013), 27% returners, 23% ordinary. This shop takes nothing back (CUST-026), so the returners return nothing. |
| **Products** | 121 styles at opening, 57 more in one collection on 18 November 2026. Cost $17 to $115. Average sale $158. |
| **Opening stock** | 12,117 pairs: the owner wanted 30 weeks of cover and expected 48% more customers than came. |
| **Suppliers** | Six: three established, three small. |
| **Owner** | The least careful of the ten (−1.27). Weekly reorder look, skipped a third of the time. Counts the shop twice a year and 15 odd items a night. Will try, when in trouble: cutting own pay, freezing the buying. |
| **Money** | **Rent $15,260 a month, wages $11,567 a fortnight, a loan at $21,300 a month.** Card fees 2.2%, freight 4.2%. The owner takes no pay (lives on something else, FIN-017). Started with $30,423 and a cushion of about one week of costs. |

**What happened.** Net sales of $2,525,581; only 6 asks in 100 left with nothing. The bank went from $30,423 to $239,836.

**Major decisions.** A freeze on buying from 6 February to 11 April 2026, when the bank fell to $2,001. In October 2026, orders worth $255,338 for the November collection. Take-homes of $116,273 on 15 January 2027 and $211,754 on 17 April 2027.

**Major mistakes.** Opening with $30,000 against fixed costs of about $62,000 a month. It survived because the shelves were already full and takings rose every month.

**Strengths.** Deep stock from day one; easy-going customers; growing footfall. **Weaknesses.** Fixed costs the first months could not carry; 759 pairs lost to theft and damage; 162 delivery lines typed in wrong (REC-004).

Shop D is the full year in Part B (10).

## E · Busy cheap-shoe shop (run 7/12)

| | |
| --- | --- |
| **Business** | Shoes. Toronto time zone, Canadian dollars. Open 10:00 to 18:00. Existing shop. |
| **Size** | The busiest of the ten: about 344 visitors a day (162,366 in 472 open days), 47 in 100 asking for something. |
| **Customers** | A full mix: 30% ordinary, 25% bargain hunters, 17% returners, 14% exact, 14% easy-going. Back-to-school doubles footfall. |
| **Products** | 99 styles at opening. One collection a year, on 7 June, brings 79 new styles in 199 colours. Cost $9 to $31. Average sale $53. |
| **Opening stock** | 4,184 pairs: 4 weeks of cover, from an owner who expected 17% fewer customers than came. |
| **Suppliers** | Eleven listed, nine used: five established, four small. |
| **Owner** | Average care (−0.16). Weekly reorder look. Every markdown is 7%. Cancels any order 7 days late: 918 lines. Counts the shop once a year. |
| **Money** | Rent $9,140 a month. **No wages: family-run.** No loan. Card fees 2.5%, freight 6.9%. Owner's pay $5,820 a month. Started with $396,412. |

**What happened.** 73,072 pairs sold for $3,841,139, of which **$1,625,237 was refunded: 42 of every 100 pairs sold came back** (30,983 returns). Net sales $2,215,901.

**Major decisions.** The June collection (Part B, 8). Stock on the shelf went from 4,184 pairs to 16,334. The owner took home $165,279 on 18 February 2026 and $524,512 on 18 February 2027 on top of pay: $782,911 in all.

**Major mistakes.** Opening too thin: in January 2026, 1,733 of 4,213 asks (41 in 100) left with nothing.

**Strengths.** Volume; no wage bill; a collection that sold. **Weaknesses.** The records. One pair in ten leaves in the wrong box (7,571 times) and 3 sales in 100 are rung up as the wrong item (2,268 times). When this shop counted, 58 in 100 sizes with stock had a wrong record (REC-014). 1,501 pairs were lost.

## F · Shoe shop with six collections a year (run 7/21)

| | |
| --- | --- |
| **Business** | Shoes. Vancouver time zone, Canadian dollars. Open 09:00 to 17:00. Existing shop. Never closes for a holiday, but was shut without warning on 11 days (ENV-006). |
| **Size** | About 113 visitors a day (53,091 in 469 open days). Only 14 in 100 ask for anything. |
| **Customers** | 47% want one exact shoe and accept no other; 24% ordinary; 14% returners (nothing is taken back here); 13% bargain hunters. |
| **Products** | 102 styles at opening. **A collection of 10 or 11 new styles every two months**: eight collections and 86 new styles during the run. Cost $16 to $133. Average sale $170. |
| **Opening stock** | 2,730 pairs; the owner wanted 34 weeks of cover and guessed footfall almost exactly. |
| **Suppliers** | Six: four established, two small. |
| **Owner** | Fairly careful (+0.35). Looks at reorders daily, orders on Wednesday evenings. Marks down after 28 days, by 8% to 64%. Counts the whole shop in one morning twice a year. Gives up on an order 13 days late. |
| **Money** | Rent $3,600 a month, wages $4,597 a fortnight, no loan, card fees 3.0%, freight 1.7%. Owner's pay $1,930 a month. Started with $25,690. |

**What happened.** 5,891 pairs sold; net sales $1,003,489. **39 in 100 pairs were sold at a cut price**, and 21 in 100 asks left with nothing.

**Major decisions.** At each collection the owner dropped as many colours as arrived (75 in all) and later sold the leftovers to a jobber (1,083 pairs). On 5 February 2027 the owner took home $154,936.

**Major mistakes.** None stands out. The largest risk taken was on 28 January 2026, when the owner wrote orders for $59,113 (532 pairs) with $75,738 in the bank. No rescue step was ever needed.

**Strengths.** A fresh range; a steady bank balance. **Weaknesses.** The highest wrong-box setting of the ten (944 pairs left in the wrong box, REC-008); one best-selling shoe was missing 174 of the 736 times it was asked for.

Shop F is the change of season in Part B (7).

## G · Shoe shop with two suppliers (run 11/3)

| | |
| --- | --- |
| **Business** | Shoes. Toronto time zone, Canadian dollars. Open 11:00 to 18:00. Existing shop. |
| **Size** | About 101 visitors a day (47,394 in 471 open days); 45 in 100 ask for something. |
| **Customers** | 47% ordinary, 20% returners (nothing is taken back), 14% easy-going, 12% exact, 7% bargain hunters. Boxing week multiplies footfall by up to 4.8, back-to-school by 2.3; winter is quiet (×0.59). No weekly or hourly pattern (TRAF-004). |
| **Products** | 101 styles in 1,865 sizes for the whole run. No collections. Cost $21 to $108. Average sale $137. |
| **Opening stock** | 8,177 pairs, 18 weeks of cover. The best "eye" of the ten (0.32). |
| **Suppliers** | **Two.** One established, one small. Seventy-two of the 101 styles come from one of them. |
| **Owner** | Average care (−0.06). Looks at reorders every other day, orders on Friday evenings. **Gives up on an order 9 days late.** Counts once a year. |
| **Money** | Rent $10,320 a month. No wages: family-run. **A loan at $22,580 a month.** Card fees 2.6%. Owner's pay $1,160 a month. Started with $307,340. |

**What happened.** The best-performing of the ten on most measures: 19,695 pairs, net sales $2,692,171, 8 asks in 100 left with nothing, 9 in 100 sold at a cut. The bank rose to $845,173 in September 2026.

**Major decisions.** Take-homes of $220,025 on 19 February 2026 and $330,413 on 19 February 2027. Orders of $91,217, $100,464 and $83,469 on three Fridays in August 2026 for back-to-school.

**Major mistakes.** Cancelling late orders that were about to arrive (Part B, 5).

**Strengths.** Deep stock, a good eye, strong seasons. **Weaknesses.** Two suppliers; $426,180 paid to the bank over the run.

Shop G is the ordinary day (1) and the supplier problem (5).

## H · Cheap clothes shop (run 11/20)

| | |
| --- | --- |
| **Business** | Clothes. Los Angeles time zone, US dollars. Open 09:00 to 18:00. Existing shop. |
| **Size** | About 173 visitors a day (81,550 in 472 open days). |
| **Customers** | 71% ordinary, 18% returners (nothing is taken back), few of the rest. Customers here take a substitute readily: 22 in 100 asks. The Christmas run-up multiplies footfall by up to 3.7. |
| **Products** | 78 styles at opening, 18 more in one collection on 16 June 2026. Cost $5 to $43. Average sale $50. |
| **Opening stock** | 1,851 units, under 5 weeks of cover. |
| **Suppliers** | 26 used over the run. Of the suppliers drawn for the shop, 20 are established and 9 small. |
| **Owner** | Careless (−1.08). Reorder look every 4 days. Waits 110 days to mark down, and then by 5% to 24%. Puts profit "into stock" rather than taking it home (FIN-016). |
| **Money** | **Owns the building: no rent.** Wages $2,692 a week. No loan. Card fees 1.3%, freight 4.8%. Owner's pay $1,800 a month, taken every month. Started with $236,989. |

**What happened.** 18,466 items; net sales $929,637. Stock went from 1,851 units to 6,316. The bank rose from $236,989 to $321,224.

**An event with no cause.** On 6 July 2026 the shop lost 37% of its footfall overnight, for good (ENV-014). Visitors went from 8,189 in June to 3,696 in October.

**Major decisions.** A 26%-off offer on the whole shop for the two weeks before Christmas (Part B, 9).

**Strengths.** No rent, no loan, a cushion that never came under strain. **Weaknesses.** Stock more than tripled while footfall fell by a third; 646 orders were left as too small for a supplier's minimum.

Shop H is the month in Part B (9).

## I · Large new clothes shop (run 23/5)

| | |
| --- | --- |
| **Business** | Clothes. New York time zone, US dollars. Open 11:00 to 17:00, six hours. **New opening.** |
| **Size** | About 294 visitors a day on average (139,765 in 475 open days), but the middle day has 139 and the busiest 4,271. |
| **Customers** | All ordinary. Almost nobody takes a substitute: 84 of 24,595 asks. |
| **Products** | 216 styles at opening in 1,847 sizes. Three collections of 16 styles each during the run (February and August 2026, February 2027). Cost $47 to $72, sold at 2.6 to 3.7 times cost. Average sale $180. |
| **Opening stock** | 17,697 units: 28 weeks of cover from an owner who expected 69% more customers than came. |
| **Suppliers** | 44 used: 25 established, 18 small, one "badly run" (SUP-002). |
| **Owner** | Careless (−0.53). Looks at reorders every 15 days. Never counts stock. Takes pay "as it comes" (FIN-016). |
| **Money** | Owns the building. Wages $7,346 a week. **A loan at $61,660 a month, the largest in all 128 shops** (FIN-011). Card fees 2.4%, freight 5.6%. Started with $170,271. |

**What happened.** The largest of the ten: net sales $3,607,381 at a 67% margin. 18 asks in 100 left with nothing.

**Major decisions.** These do not hang together. On 3 August 2026 the owner began a "rescue" by cutting own pay, with $421,026 in the bank. On 12 October 2026 the shop borrowed $87,308, with $304,581 in the bank. On 10 January 2027 the owner took home $947,533. The rescue rules look at whether recent months lost money and at weeks of fixed costs covered (FIN-019); a $61,660 loan instalment makes several months "losing" even with a large balance.

**Strengths.** Margin and volume. **Weaknesses.** $1,044,002 paid to the bank in 16 months; a record nobody checks (on 27 December 2026 the till believed in 641 more units than were on the shelf); 862 units lost.

Shop I is the busy day in Part B (2).

## J · Tiny new shoe shop (run 23/17)

| | |
| --- | --- |
| **Business** | Shoes. New York time zone, US dollars. Open 09:00 to 21:00, twelve hours a day. **New opening.** |
| **Size** | About 14 visitors a day. Starts with 40% of its eventual footfall. |
| **Customers** | 84% ordinary. |
| **Products** | 65 styles at opening, and one collection of 9 more on 25 March 2026. Cost $12 to $20, sold at about 3 times cost. Average sale $39. |
| **Opening stock** | 562 pairs for about 640 sizes: fewer than one of each. The owner expected about half the customers that came and has almost no eye (0.06). |
| **Suppliers** | Three: two established, one small. |
| **Owner** | Marks down after 20 days, by 27% to 63%, and almost nothing is spared. Changes nearly half of all orders by hand (OWN-012). Takes pay "as it comes". Will try: a sale, a loan, a freeze, a narrower range, winning customers back. |
| **Money** | Rent $760 a month, wages $348 a week, loan $510 a month, card fees 3.2%. **Started with $3,695.** Will close if rent or wages stay unpaid for 34 days (FIN-015). |

**What happened.** The shop closed for good on Friday 10 April 2026, its 96th day. It had sold 269 pairs for $10,454, refunded $2,084, and held $10 in the bank and 608 pairs on the shelf. 46 asks in 100 had left with nothing, and 64 in 100 pairs were sold at a cut price.

Shop J is the cash crisis in Part B (6), where its 96 days are told in full.

---

# Part B · Ten reconstructions

Each one is told in the order things happened, from the saved tables of one run. Times are the shop's own clock.

## 1 · An ordinary working day

**Shop G (run 11/3), Wednesday 29 April 2026.** Chosen because its footfall that day, 85 visitors, is exactly the shop's middle day.

| When | What happened | Source |
| --- | --- | --- |
| Night before | The bank holds $316,446.32. The shop owes $61,444.47. | Records |
| 11:00, doors open | No delivery today. One item's price ticket goes back to full price. One size is counted and the record is found one pair too high, and corrected. | Records |
| 11:00 to 18:00 | 85 people come through the door. One more would have come but stayed away after being let down on an earlier visit (CUST-020). | Hidden |
| | 60 of the 85 ask for nothing. They are a number only: the simulator does not say what they looked at or why they left (CUST-002). 28 try-ons are logged. | Hidden |
| | 24 people ask for a specific shoe. Five of them want a second pair as well (CUST-016). One more person, let down on 12 April, comes back for the size that was missing then (CUST-022). That makes 30 asks. | Hidden |
| | Of the 30 asks: 20 get exactly the shoe; 5 take another shoe; 5 leave with nothing. | Hidden |
| | First sale at 11:53: a green shoe, size 7, $183.99. Last sale at 17:40. Busiest hour 13:00 to 14:00, with eight asks. | Records, hidden |
| | All five who left with nothing were the "one exact shoe" kind of customer (CUST-012). At 14:37 two of them, in the same minute, each found their size missing. | Hidden |
| | Five customers wanted something the shop stocks but that was not on show (hidden table "not on the wall"). One pair left the shop in a box marked with the wrong size (REC-008). | Hidden |
| 18:00, close | The till shows 25 sales, $3,706.55. Dearest $226.99, cheapest $72.99. One sale was at 37% off; the rest at full price. | Records |
| | 7,204 pairs are really in the shop. The system believes 7,196. The two disagree on 56 of the 1,865 sizes. | Hidden, records |
| Evening | One supplier bill is paid: $2,156.98. The bank closes at $317,995.89, up $1,549.57. | Records |
| | No order is written; this owner orders on Fridays (OWN-009). The owner drops four colours from the range, which happens once a quarter in this shop. | Records, hidden |

**Why it went this way.** Nothing special happened, which is the point. The shop was well stocked (18 weeks of cover at opening) so 25 of 30 asks ended in a sale. The five lost sales were all customers who would accept nothing else.

**What the day does not contain.** Who served. How long anyone stayed. Any conversation, fitting or advice. How people paid: every sale is money in the bank that evening (FIN-001). Sales tax. A lunch break. A phone call. Card fees are not taken per sale; they appear as a bank bill. The weather exists as one number per region for three days at a time and only moves footfall (ENV-001).

## 2 · An unusually busy day

**Shop I (run 23/5), Sunday 27 December 2026.** The busiest day in any of the ten runs.

**The two weeks around it.** Footfall in this shop swings wildly from day to day:

| Day | Visitors | Sales | Takings |
| --- | --- | --- | --- |
| Sat 12 Dec | 17 | 3 | $422 |
| Sun 13 Dec | 35 | 5 | $921 |
| Mon 14 Dec | 877 | 118 | $21,082 |
| Thu 24 Dec | 1,417 | 230 | $40,638 |
| Fri 25 Dec | shut | | |
| Sat 26 Dec | 1,669 | 234 | $41,908 |
| **Sun 27 Dec** | **4,271** | **597** | **$107,529** |
| Mon 28 Dec | 1,149 | 141 | $24,728 |
| Wed 30 Dec | 198 | 22 | $3,714 |
| Sun 3 Jan | 87 | 11 | $1,998 |
| Mon 4 Jan | 1,291 | 192 | $34,852 |

The shop's middle day has 139 visitors. This day had thirty times that.

**The day in order.**

- **Night before.** $922,815.58 in the bank; $73,277.11 owed.
- **11:00.** A small delivery is keyed in: 24 units arrive from one supplier, six days after the promised date. Another supplier's line of 5 units is marked as not coming, and that supplier answers that there will be no more of that item (OWN-034).
- **11:00 to 17:00.** 4,271 people come in, about twelve a minute for six hours. Another 275 stayed away because of earlier let-downs (hidden).
- 796 asks are made, spread evenly: between 116 and 143 in every hour. This shop has no pattern across the hours of the day (TRAF-004).
- 591 get exactly what they asked for. 6 take something else. **199 leave with nothing.**
- **17:00.** 597 sales, $107,529.24. That is one sale every 36 seconds for six hours. 49 were at a cut price.
- 16,581 units are really in the shop. The system believes 17,222. This owner never counts.
- **Evening.** The bank closes at $1,024,647.44. The owner writes orders for 154 units ($10,025.82), 94 of them for a style promised for 16 August 2027, nearly eight months ahead (OWN-023).

**Why it happened.** The tables do not record what made a day busy. The settings that can produce it are: Boxing week, which multiplies this shop's footfall by up to 2.05 (ENV-008); a yearly wave of plus or minus 57% (TRAF-002); a weekly pattern; and large random swings from one day to the next (TRAF-003, ENV-007). The same shop had 2,467 visitors on Wednesday 18 February 2026, a day with no holiday at all, between a Tuesday of 757 and a Thursday of 200.

**What the day does not contain.** A queue. Every customer is served at once however many arrive (RUN-010), so nobody gave up waiting and nobody was served badly. Staff: the wage bill is $7,346 a week whether 17 people come or 4,271. Extra hands, overtime, a stockroom run, a card machine going down, a fitting room. Shoplifting does not rise with the crowd (REC-002).

**Is it believable?** One day brought in 3% of sixteen months' sales. A shop taking $107,529 in six hours on a wage bill of about $1,050 a day is not something an owner would recognise. The size of the swing is the issue, not the existence of busy days.

## 3 · A particularly bad day

**Shop A (run 42/0), Sunday 15 February 2026.**

**Background.** The shop opened the run six weeks earlier with 544 units across 381 sizes. The owner ordered 217 units in January and 510 in February, but only 116 and 159 arrived in those months. At the close of this day 549 units were in the shop.

| When | What happened |
| --- | --- |
| Night before | $35,192.85 in the bank. |
| 10:00 | Doors open. No delivery. |
| 10:53 | A customer wants a cream top in L. It is not there. They accept no other. They leave. |
| 13:05 | One customer wants a white item in L, finds none, and takes the XL instead: $52.07 (CUST-017). In the same minute another wants a blue item in L and leaves with nothing. |
| 14:18 and 15:01 | Two customers, 43 minutes apart, both want the same pink item in S. Neither finds it. |
| 15:54 | A customer wants the sand item in XS (the item followed in reconstruction 4). Not there. |
| 17:03 | Two customers in the same minute want the same blue item in S. The first gets the last one, $88.36. The second leaves. |
| 17:34 to 17:39 | Three asks from "returner" customers. One sale: a cream item in S taken instead of XS, $45.75. |
| During the day | Four earlier purchases are brought back and refunded in full: $274.30. Two go back on the shelf. Two cannot be sold again (CUST-025). |
| 18:00 | 39 visitors. 11 asks. **One got exactly what they asked for.** Two took another size. Eight left. Three sales, $186.18. |
| Evening | A supplier credit of $26.52 arrives for an earlier overcharge (SUP-027). The bank closes at $35,104.73: **$88.12 lower than it opened.** |
| | The owner would have ordered one item but the order was too small for that supplier's minimum, so it waits (SUP-008, SUP-010). |

**Why it was bad.** Footfall was normal: the shop's middle day has 31 visitors and this had 39. The shelves were the problem. With 1.4 units per size, the sizes people want sell out first and stay out until a delivery. Every one of the eleven asks had at most one acceptable alternative.

**What the day does not contain.** Anyone offering to order the item in or take a deposit. (Some let-down customers in this world look in again later of their own accord, CUST-022.) No lost customer is written down anywhere the owner can see: the records for the day show three sales and four refunds and nothing else (OBS-010).

## 4 · A major inventory shortage

**Shop A (run 42/0), one item: "style 17" in sand, 15 months without stock.**

The item is a piece of clothing in five sizes, XS to XL. It costs the shop $34.06 and is ticketed at $113.78. It comes from one supplier (supplier 231); in this world every style has exactly one supplier (PRC-004). The simulator gives it no name and no type: it is not a coat or a shirt, only "style 17" (DEM-001).

| Date | What happened | Source |
| --- | --- | --- |
| 5 Jan 2026 | Day one. Six units on the shelf: L 1, M 3, XL 1, XS 1, and no S. The till's record says seven (XL 2). | Hidden, records |
| 11 Jan | The owner orders 6 (S ×4, M ×2), promised for 16 January. | Records |
| 16 and 19 Jan | All six arrive. | Records |
| Jan to Feb | It sells at full price: 10 sold by 22 February. | Records |
| Week of 23 Feb | One unit is left. Four of five sizes are empty. | Hidden |
| 8 to 22 Mar | The owner runs a two-week offer that includes this item: 36% off (OWN-030). 20 people ask for it in those two weeks. None gets it. 7 take something else; 13 leave. | Records, hidden |
| Mar to May | No order is written. The tables do not say why. The item is a seasonal one whose season, by the hidden log, begins in November; a seasonal item is bought once, before its season (OWN-019). | |
| 29 Apr to 13 May | On offer again at 37% off. Still one unit in the shop. | Records |
| 5 Jun | The owner writes the order for next season: **47 units** (S ×25, M ×18, L ×4), promised for **25 October**, four and a half months ahead, with no money down (OWN-023). | Records |
| Jun to Oct | One unit on the shelf. 35 asks; none gets it. | Hidden |
| 2 to 16 Oct, 28 Oct to 11 Nov | On offer twice more, at 26% and 40% off. | Records |
| 25 Oct | The promised day passes. Nothing arrives, and the shop is told nothing (SUP-020). | Records |
| 20 Oct to 21 Nov | The owner's rule wants to order the XS, and on 21 evenings the order is put off for lack of money (OWN-014). | Hidden |
| 22 and 23 Nov | The XS is ordered at last: 8 units. | Records |
| **27 Nov** | The owner's patience with the June order runs out, 33 days after the promise (OWN-033). **All 47 units are cancelled.** Hidden: the supplier would have sent the 25 S three days later, on 30 November, and the 4 L on 3 December. It had none of the 18 M to send. | Records, hidden |
| 27 Nov, same day | The 8 XS arrive. That evening the owner re-orders the cancelled sizes from the same supplier: 34 units, promised 2 December. | Records |
| 28 Nov to 1 Dec | The supplier answers on each of the three lines: none to send, and no date for more (SUP-022, OWN-034). | Records |
| 27 Nov to 26 Dec | Everything in the shop sells at full price: ten units, counting one that came back as a return. | Records |
| 28 Dec 2026 to 29 Apr 2027 | Nothing on the shelf in any size. No further order. 45 more asks. On 2 and 28 April 2027 the item is put on offer at 39% off. | Hidden, records |

**The whole run in numbers.** People asked for this item first 178 times. 16 got it. 75 took something else. **87 left with nothing.** The shop sold 21 units of it in sixteen months and received 14 of the 95 it ordered.

**Why it happened, in order of weight.**

1. The shop began with six units of an item people wanted.
2. A seasonal item is not refilled out of season, although customers kept asking for it all year.
3. The supplier ran late on the season's order, and the owner's fixed patience cancelled it three days before most of it would have come.
4. When re-ordered the same day, the supplier had none.
5. For a month the shop could not afford to order even the one size it could get.

**What the shortage does not contain.** The owner asking another supplier, buying the item elsewhere, or finding a similar item to put in its place. A phone call to chase the order. A customer asking "when will you have it?" and being told. Any record of the 87 lost sales (OBS-010). The owner knowing that the item was put on offer five times while it was unavailable: the offer rule does not look at stock.

## 5 · A supplier problem

**Shop G (run 11/3) and its main supplier, "supplier 303", August 2026.**

**Background.** Shop G buys everything from two suppliers. Supplier 303 provides 72 of its 101 styles and promises delivery in 6 days. The owner gives up on any order 9 days after its promised date (OWN-033). August is this shop's back-to-school peak: footfall goes from 3,826 visitors in July to 7,975 in August.

**The supplier over the whole run.**

| | Order lines | Units |
| --- | --- | --- |
| Ordered from supplier 303 | 2,375 | 18,824 |
| Sent in full | 1,612 | |
| Sent in part | 49 | |
| Never arrived | 714 | |
| Units that arrived | | 11,791 |
| Units the owner cancelled as too late | 433 | 3,447 |
| … of which the supplier was going to send | | 3,285 |
| Units the supplier itself was never going to send | | about 2,700 |

Of the orders that did arrive, 625 lines came on the promised day, 536 came one to four days early, and 500 came late. None was more than 9 days late, because at 9 days the owner cancels.

**One shoe, one size.** "Style 95" in black is a $166.99 shoe that costs $73.92.

| Date | What happened | Source |
| --- | --- | --- |
| 27 Jul to 16 Aug | All seven sizes are empty. Nobody asks for it: when a shoe is gone in every size most customers stop asking (CUST-019). | Hidden |
| Fri 7 Aug | The owner orders 40 pairs of size 7, promised for 13 August, as part of 252 pairs of this shoe ordered that week. | Records |
| 8 to 11 Aug | The shoe is put on a three-day offer at 42% off, with none in the shop (OWN-030). | Records |
| 13 Aug | The promised day. Nothing arrives. The shop is told nothing (SUP-020). | Records |
| Sat 22 Aug | Nine days late. The owner cancels the 40 pairs of size 7. Hidden: the supplier would have delivered them on 1 September. | Records, hidden |
| 22 Aug, evening | The owner orders **60** pairs of size 7 from the same supplier, promised 28 August. The hidden log marks the shoe as "selling fast". | Records, hidden |
| Fri 28 Aug | 29 of the 60 arrive. | Records |
| Week of 24 Aug | 95 people ask for the shoe. 38 get it, 28 take another shoe, 29 leave with nothing. | Hidden |
| Sun 6 Sep | The other 31 pairs are now nine days late and are cancelled. Hidden: they would have come on 23 October. The owner orders 64 more. | Records, hidden |
| Fri 11 Sep | All 64 arrive, a day early. The August peak has passed: September has half of August's visitors. | Records |

Between 27 July and 11 October, 372 people asked for this shoe: 200 got it, 98 took another, 74 left with nothing. The shop ordered 668 pairs to receive 381.

**August as a whole.** The owner ordered 3,972 pairs from supplier 303. 1,518 of them never came. Of the August orders the owner cancelled 101 lines (1,038 pairs), and 1,021 of those pairs were on their way. In August 529 asks in the shop left with nothing, against 93 in July.

**Why it happened.** Two rules meet. The supplier has bad fortnights and is out of some sizes between production runs (SUP-017, SUP-022). The owner has a fixed limit of nine days. When the supplier is ten days late, the owner cancels goods that are about to arrive and places a fresh order at the back of the queue with the same supplier.

**What the problem does not contain.** A conversation. A revised delivery date. A partial shipment offered. A second source for the same shoe. A complaint, a discount for the delay, or a change in how much the owner trusts this supplier for the next big order: the owner learns how long a supplier really takes (OWN-007) but never stops using one. The supplier is equally late for every shop it serves at the same time (SUP-017), but shops never hear about each other (RUN-001).

## 6 · A cash-flow crisis

**Shop J (run 23/17), 5 January to 10 April 2026: a shop that lived 96 days.**

**How it started.** A new shoe shop in the New York time zone, open twelve hours a day, selling shoes that cost it $12 to $20 at about three times cost. On day one it has 562 pairs for about 640 sizes, and $3,695 in the bank after the first day's trading. Its fixed costs are rent of $760 a month, wages of $348 a week and a loan instalment of $510 a month: about $2,780 a month before buying a single shoe.

**Week by week.** Weeks start on Monday.

| Week of | Visitors | Asks | Left with nothing | Sales | Takings | Refunds | Stock ordered | Orders put off for lack of money | Bank at week's end | Owed at week's end |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 5 Jan | 42 | 17 | 5 | 12 | $569 | $0 | $2,058 | 0 | $3,119 | $0 |
| 12 Jan | 68 | 30 | 13 | 17 | $687 | $91 | $2,071 | 0 | $3,373 | $0 |
| 19 Jan | 55 | 23 | 11 | 12 | $464 | $44 | $1,101 | 0 | $2,969 | $0 |
| 26 Jan | 56 | 21 | 10 | 11 | $433 | $127 | $583 | 0 | $2,857 | $1,025 |
| 2 Feb | 81 | 23 | 8 | 15 | $601 | $159 | $0 | 6 | $2,222 | $1,019 |
| 9 Feb | 60 | 17 | 3 | 15 | $660 | $22 | $0 | 45 | $1,507 | $1,747 |
| 16 Feb | 81 | 29 | 7 | 22 | $973 | $325 | $992 | 93 | $393 | $1,501 |
| 23 Feb | 94 | 41 | 14 | 27 | $1,076 | $157 | $0 | 248 | $487 | $1,762 |
| 2 Mar | 160 | 53 | 23 | 32 | $1,148 | $355 | $233 | 233 | $371 | $2,311 |
| 9 Mar | 126 | 44 | 21 | 23 | $867 | $184 | $0 | 396 | $47 | $2,223 |
| 16 Mar | 143 | 54 | 35 | 19 | $670 | $84 | $326 | 433 | $3 | $2,658 |
| 23 Mar | 167 | 52 | 35 | 19 | $743 | $168 | $300 | 484 | $6 | $2,449 |
| 30 Mar | 147 | 51 | 23 | 28 | $992 | $255 | $235 | 474 | $10 | $2,879 |
| 6 Apr (5 days) | 80 | 32 | 16 | 17 | $571 | $113 | $305 | 261 | $10 | $3,504 |

"Orders put off" counts one for each size on each evening the owner's rule wanted to order it and there was no money (OWN-014).

**What happened, in order.**

- **5 January.** On the first evening the owner orders 77 pairs for $1,272, a third of the money in the bank. By the end of January the orders come to $5,813: more than the shop ever had.
- **January.** Nothing ordered arrives for three weeks. The first boxes come in the week of 26 January, 62 pairs, with their bills.
- **Week of 2 February.** The first orders are put off for lack of money.
- **Week of 9 February.** The owner takes $992 out of the shop. This owner is paid "as it comes" (FIN-016): about once a month, limited only by the bank balance less overdue bills. The bank falls from $2,222 to $1,507.
- **Week of 16 February.** The last sizeable order, $992. Suppliers are paid $914 and the bank $510. The bank holds $393.
- **Late February and March.** Footfall grows as the new shop becomes known (ENV-015): 94 visitors, then 160. More people now ask for shoes that are not there. In the week of 2 March, 23 of 53 leave with nothing.
- **6 March.** After the week's wages of $368, the bank holds $1.
- **7 March.** The month's rent of $760 is billed. It is never paid.
- **14 March.** The owner's first rescue step: a sale on everything (FIN-023). The next morning 245 price tickets are cut. It runs one week. Takings that week are $670, the lowest since January.
- **Week of 16 March.** 35 of 54 asks leave with nothing.
- **23 March.** No sales. Three earlier purchases are returned and $84 refunded. **The bank goes to minus $81.** Nothing happens as a result: the simulator has no overdraft, fee or bounced payment (FIN-003).
- **25 March.** The shop's first collection goes on sale: nine new styles. The owner drops 14 colours from the range and orders 18 pairs for $300.
- **Sunday 29 March.** The busiest day the shop ever has: 90 visitors and 34 asks. 24 leave with nothing. Eleven sales, $443. The week's wages of $379 are paid, the last wages the shop pays. The bank closes at $6.
- **7 April.** A second month's rent is billed.
- **Friday 10 April.** The March rent is now 34 days old, which is this owner's limit (FIN-015). **The shop closes for good that night.**

**What was left.** $10 in the bank. $3,504 owed. 608 pairs on the shelves, more than on day one. The run simply stops: no closing-down sale, no selling the stock, no settling with the landlord (RUN-016).

**Where the money went.** In 96 days the shop took $10,454 and refunded $2,084: $8,370 net. It paid $4,106 in wages, $3,927 to suppliers, $1,520 in rent, $1,312 to the bank, $156 to the carrier and $992 to the owner: $12,013.

**Why it happened.** The shop was never able to work. Net takings ran at about $2,650 a month against fixed costs of about $2,780 a month, before paying for any stock. The opening bank balance covered about two and a half weeks of costs (FIN-002). After that a loop set in, and every link of it is visible in the tables:

1. no money, so orders are put off (2,673 times);
2. empty sizes, so customers leave with nothing (46 in 100 over the run);
3. let-down customers keep others away (99 visits lost, CUST-020);
4. items that do not sell for 20 days are marked down (OWN-025), so 64 in 100 pairs sold went at a cut price;
5. less money.

**What the crisis does not contain.** A landlord's letter or phone call. A conversation with the bank: this owner had "a bank loan" second on their list of things to try (FIN-020) but the shop closed before they reached it. The owner putting in their own money, which half of owners can do and this one cannot (FIN-014). Cutting opening hours from twelve a day. Laying anyone off: there is nobody to lay off (FIN-007). Returning unsold stock to a supplier. Selling the business.

## 7 · A seasonal transition

**Shop F (run 7/21), the collection of 17 October 2026.**

**What a "season" is in this world.** Three separate things, which are not connected to each other:

- *Collections*: batches of new styles that go on sale on fixed dates (CAT-009). Shop F has six a year.
- *Trading seasons*: five stretches of the calendar that raise or lower footfall, such as the Christmas run-up (ENV-008).
- *Seasonal items*: styles whose appeal rises and falls once a year, each peaking on its own random day (DEM-009).

None of them is tied to the weather or to what kind of product is involved. Shop F is a shoe shop in the Vancouver time zone, and its October collection is not boots: products have no type at all (DEM-001), and what a shop stocks is unrelated to where it is (CAT-010).

**The timeline.**

| Date | What happened | Source |
| --- | --- | --- |
| 3 May to 3 Jul | The 11 styles of the October collection appear in the shop's product list, three to five months before they go on sale. The owner does not choose them: the collection is given (CAT-009). | Records |
| 30 May to 7 Jun | First orders for six of the 11, promised for 3 October: the season's order, four months ahead, no money down (OWN-023). | Records |
| 26 Aug, 23 Sep | Orders for the other five, three to seven weeks ahead (OWN-016). | Records |
| 2 to 9 Oct | The boxes arrive: 219 pairs. They are received and billed, but **they do not appear in the daily stock table** until the on-sale day. | Records |
| Fri 9 Oct | 294 pairs left over from the colours dropped at the June collection are sold to a jobber (OWN-032). | Hidden, records |
| **Sat 17 Oct** | The 11 new styles go on sale. That evening the owner drops 11 colours from the range, one for each arrival (OWN-031). | Records, hidden |
| Mon 19 and Tue 20 Oct | The shop is shut for two days. No reason is given (ENV-006). | Records |
| 17 Oct to 13 Nov | First four weeks: 41 pairs of the new styles sell, out of 300 pairs sold in the shop. | Records |
| 16 Dec | A shop-wide offer of 26% off includes them (OWN-030). | Records |
| 17 Dec | The next collection arrives. Two of the October styles are among those dropped. They sold 8 and 3 pairs in the whole run. | Hidden |
| 8 Feb 2027 | The leftovers of the 11 colours dropped in October, 140 pairs, are sold to a jobber, 114 days after being dropped. | Hidden, records |
| 10 Apr 2027 | The leftovers of the two dropped October styles, 17 pairs, go the same way. | Hidden |

**How the new collection did, to the end of the run (29 April 2027).**

| | Pairs |
| --- | --- |
| Ordered | 365 |
| Arrived | 316 |
| Sold | 203, of which 76 at a cut price |
| Sold to a jobber | 17 |
| Still on the shelf | 96 |

Takings from the eleven styles were $24,348 in six and a half months. They were asked for 327 times and were missing 136 of those times.

**Two of the eleven.** A $196 shoe in sand ("style 182"): the owner bought 19 pairs, once. It was asked for 69 times and was missing 51 times. No more were ordered: a seasonal item is bought once (OWN-019). A $229 shoe in white ("style 174"): 13 pairs bought, 3 sold, 10 sold to a jobber. The owner's "eye" for what will sell is 0.16 on a scale of 0 to 1 (CAT-008).

**What went out.** The 11 dropped colours had opened the run with 191 pairs, taken in 131 more, and sold 178 pairs in nine months, 76 of them at a cut price.

**Why it happened this way.** A fixed calendar. The collection date, the size of the collection, the number dropped and the delay before clearing are all drawn once for the shop and repeat every two months: drops on the 16th to 18th of April, June, August, October, December, February and April; a clearing exactly 114 days after each.

**What the transition does not contain.** A buying trip, a trade show, a sales rep, samples, or a choice between styles. A window change, a rearranged shop floor or a launch. End-of-season stock being marked down *because* the season is ending: markdowns follow days without a sale (OWN-025), not the calendar. Weather: a warm October changes footfall slightly (ENV-001) and nothing about what is wanted (DEM-019).

## 8 · A major purchasing decision

**Shop E (run 7/12), Tuesday 28 April 2026: one order for $144,920.**

**Background.** Shop E gets one collection a year, on sale from Sunday 7 June: 79 new styles in 199 colours and 1,156 sizes. The existing range is 99 styles. The shop has $503,617 in the bank and takes about $100,000 a week.

**The day itself** was an ordinary Tuesday: 591 visitors, 259 sales for $13,206.67, and 114 returns refunded for $5,815.71. In the morning 23 sizes were counted and 18 of the records were wrong.

**The decision.** That evening the owner writes a single order to one supplier ("supplier 86"):

| | |
| --- | --- |
| Order lines | 406 |
| Pairs | 6,855 |
| Cost | $144,920.41 |
| Promised | 29 May, 31 days ahead |
| For styles not yet on sale | 365 of the 406 sizes |
| Most pairs of one item | 234 of a sand shoe already in the range; 219 of a cream one |

On 13 May a second order goes to two more suppliers: 2,767 pairs, $54,073. Together that is 9,622 pairs, about five weeks of the shop's sales at the time.

**How the quantities were set.** By rule (OWN-016, OWN-017). For each size of each new style the owner takes what the shop usually sells of that size, scales it by a personal belief about the style, and orders enough for the first part of its selling season. The owner has not seen the shoes. Nothing is paid until the boxes arrive; the bill comes with the box and the supplier allows a set number of days to pay (SUP-025).

**What followed.**

| Date | What happened | Source |
| --- | --- | --- |
| 28 Apr, hidden | The supplier will send 6,669 of the 6,855 pairs and never send 186. Eight lines will run more than 7 days late and be cancelled by the owner on 5 June (OWN-033). | Hidden |
| 18 to 31 May | 12,755 pairs arrive in two weeks, most of them on 29 May as promised. Bills for $262,161 arrive with them. | Records |
| 31 May | The shop owes $295,105, against $49,045 six weeks earlier. | Records |
| 5 Jun | 9,579 pairs of the new collection are in the shop. **None of them is in the daily stock table**, which lists a size only from its on-sale day. | Records |
| Sun 7 Jun | The collection goes on sale. 94 colours of the old range are dropped the same day. Stock in the table jumps to 20,011 pairs, three times the level of late April. | Records, hidden |
| 8 to 14 Jun | Suppliers are paid $152,571 in one week. The bank falls from $554,124 to $428,911. | Records |
| 8 to 14 Jun | First full week: 445 pairs of the new styles sell, out of 1,267. | Records |
| 16 Jul | 2,072 pairs of the dropped styles are sold to a jobber for $8,989: about $4.34 a pair for shoes that cost $9 to $31. | Hidden, records |
| July | The new styles are half of everything sold. | Records |

**How the decision turned out.** Well. Over the rest of the run the shop ordered 29,454 pairs of the June styles including refills, received 24,425 and sold 22,225, only 859 of them at a cut price, for $1,251,804. From June on, the collection is about half the shop's sales.

**What the decision does not contain.** Any of what a buyer would call the decision. Which styles to take: all of them come. How many colours. A budget or an open-to-buy figure of the owner's own: the only limits are the evening's free money and the credit the suppliers allow (OWN-014, SUP-029), and a season's order needs no money down (OWN-023). A discount for volume or for early payment (SUP-006). A sales rep, a showroom, samples, last year's sell-through report. A second opinion. Negotiating the delivery date. Cancelling part of it when sales soften.

## 9 · A month of operations

**Shop H (run 11/20), December 2026.**

**Background.** A cheap clothes shop in the Los Angeles time zone; average sale about $36 this month. It owns its building. Five months earlier it lost 37% of its footfall for good, with no reason given. The Christmas run-up multiplies its footfall by up to 3.7 over 27 days (ENV-008, ENV-010).

**The month in four parts.**

| Days | Visitors a day | Sales a day | Takings a day | Of 100 asks, first choice missing | Stock at end |
| --- | --- | --- | --- | --- | --- |
| 1 to 9 Dec | 129 | 29 | $1,175 | 31 | 6,774 |
| 10 to 17 Dec | 318 | 86 | $2,929 | 37 | 6,293 |
| 18 to 24 Dec | 353 | 89 | $3,074 | 61 | 5,838 |
| 26 to 31 Dec | 138 | 25 | $1,036 | 63 | 6,786 |

**Day by day, the things that stand out.**

- **Sat 5 Dec.** Bills of $33,642 are paid in one day. The bank falls from $334,846 to $301,862.
- **Tue 8 Dec.** The owner's pay, $1,800, as on the 8th of every month.
- **Thu 10 Dec.** The run-up starts in earnest: 485 visitors against 227 the day before. 97 sales at full price bring in $3,932.50.
- **Fri 11 Dec.** The owner puts **the whole shop on offer at 26% off**: 556 price tickets change at opening (OWN-030). 97 sales again. They bring in $3,156.96.
- **11 to 24 Dec.** The offer runs for exactly the two busiest weeks of the year. All 1,214 sales in those fourteen days are at a cut price. Takings are $41,016. At full price the same items would have brought about $55,400.
- **18 to 24 Dec.** The shelves thin. The first choice is missing for 61 in 100 asks. Customers here take substitutes readily, so only 21 in 100 leave with nothing. Stock falls from 6,889 units on 1 December to 5,796 on 27 December.
- **Fri 25 Dec.** Shut. The owner still "works": 531 tickets go back to full price that morning and an order is written that evening (RUN-006).
- **Sat 26 and Sun 27 Dec.** Footfall drops to 130 and 166. The run-up has a fixed shape that ends on Christmas Eve (ENV-010).
- **28 to 30 Dec.** 1,076 units arrive in three days. 693 of them are one supplier's delivery of an order written on 26 May, 217 days earlier, arriving on its promised day with a bill for $27,629.91 (OWN-023).

**The month in totals.**

| | |
| --- | --- |
| Visitors | 7,002 (November: 3,467) |
| Stayed away after earlier let-downs | 333 |
| Asks | 1,981 |
| First choice missing | 943 |
| Left with nothing | 292 |
| Sales | 1,721 |
| Takings | $61,734 (November: $32,470) |
| Stock ordered | $47,933 |
| Units received | 1,597 |
| Owner's pay | $1,800 |
| Bank, 1 Dec → 31 Dec | $335,823 → $338,739 |

**Why it went this way.** Three rules that do not know about each other. Footfall follows the calendar. The offer rule fires every few weeks on a random item or the whole shop, without looking at the calendar. The refill rule looks back 37 days at what sold (OWN-003), so it did not see December coming in time, and the large delivery that did come had been fixed in May.

**What the month does not contain.** Gift buying: a customer shops for themselves, in their own size (CUST-003). Gift cards, gift receipts or a January wave of returns: this shop takes nothing back. Extra staff or longer hours for Christmas (SHOP-004). A Christmas window. A decision to run a sale *because* it is Christmas, or not to because trade is strong.

## 10 · A full year of operations

**Shop D (run 7/1), 5 January to 31 December 2026: the first year of a new shop.**

**Month by month.**

| Month | Visitors | Asks | Left with nothing | Pairs sold | Takings | Stock ordered | Paid to suppliers | Rent | Wages | Bank (loan and card fees) | Bank at month's end | Pairs in stock |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Jan | 3,044 | 469 | 15 | 457 | $61,763 | $58,909 | $21,676 | $0 | $21,783 | $21,300 | $44,816 | 12,027 |
| Feb | 3,198 | 599 | 19 | 581 | $90,339 | $15,261 | $14,827 | $15,260 | $24,324 | $22,692 | $57,111 | 11,827 |
| Mar | 4,514 | 748 | 39 | 715 | $107,014 | $30,074 | $18,164 | $15,260 | $31,321 | $23,272 | $75,141 | 11,340 |
| Apr | 6,718 | 1,091 | 87 | 1,010 | $157,943 | $70,162 | $30,281 | $15,260 | $20,902 | $23,722 | $142,202 | 10,949 |
| May | 7,326 | 1,192 | 89 | 1,124 | $171,665 | $113,426 | $63,747 | $15,260 | $20,468 | $24,959 | $187,600 | 11,038 |
| Jun | 7,858 | 1,264 | 84 | 1,195 | $170,350 | $74,585 | $57,950 | $15,260 | $23,718 | $24,897 | $232,813 | 10,464 |
| Jul | 7,567 | 1,256 | 65 | 1,221 | $185,124 | $79,247 | $62,615 | $15,260 | $22,630 | $24,960 | $290,612 | 10,910 |
| Aug | 9,180 | 1,493 | 72 | 1,430 | $214,726 | $79,754 | $77,712 | $15,260 | $23,861 | $25,553 | $358,931 | 10,496 |
| Sep | 9,496 | 1,612 | 91 | 1,539 | $243,859 | $93,006 | $64,657 | $15,260 | $35,370 | $25,850 | $459,349 | 9,920 |
| Oct | 5,032 | 872 | 27 | 857 | $134,262 | $255,338 | $69,873 | $15,260 | $21,662 | $26,910 | $457,016 | 10,702 |
| Nov | 4,066 | 724 | 16 | 710 | $119,970 | $38,232 | $124,372 | $15,260 | $23,915 | $24,002 | $385,717 | 12,646 |
| Dec | 3,906 | 856 | 36 | 828 | $140,057 | $50,509 | $211,836 | $15,612 | $23,073 | $24,064 | $242,769 | 13,203 |
| **Year** | **71,905** | **12,176** | **640** | **11,667** | **$1,797,072** | **$958,503** | **$817,710** | **$168,212** | **$293,027** | **$292,181** | | |

**The year in order.**

- **5 January.** The shop opens with 12,117 pairs, bought by an owner who expected half as many customers again as came, and about $30,000 in the bank. Its rent, wages and loan come to about $62,000 a month. January's takings are $61,763.
- **January.** The owner orders $58,909 of stock. On 182 occasions an order is put off for lack of money.
- **Sun 1 February.** The first rent is paid: $15,260.
- **Fri 6 February.** The loan instalment of $21,300 takes the bank from $19,638 to $4,338. That evening the owner takes a rescue step: a freeze on buying (FIN-024). Only items that sold in the last four weeks are refilled.
- **Sat 7 February.** **The bank holds $2,001.** This is the closest the shop comes to failing.
- **February to April.** Takings rise every month while buying stays low: $15,261 of orders in February, $30,074 in March. The freeze ends on 11 April with $82,761 in the bank.
- **Spring and summer.** Footfall triples between January and September. Part of that is a new shop becoming known: it starts at 75% of its eventual footfall and is fully known on about 22 September (ENV-015). The rest is the shop's own yearly wave, which swings footfall by up to 60% either way (TRAF-002). The tables do not record how much of each.
- **All year.** The owner takes nothing. This owner lives on something else (FIN-017), and no new owner takes a surplus in the first year (FIN-018).
- **September.** The best month: 1,539 pairs, $243,859. The bank reaches $459,349.
- **October.** Footfall almost halves, from 9,496 visitors to 5,032. The tables give no reason. The owner writes the year's largest orders, $255,338. Of that, $206,521 is for the collection due on 18 November.
- **November.** The collection arrives: 2,679 pairs received in the month, and 57 new styles on sale from 18 November.
- **November and December.** The bills for it are paid: $124,372 and then $211,836. The bank falls from $457,016 to $242,769.
- **December.** The rent goes up 2.3%, to $15,612 (FIN-005).

**After the year.** On 15 January 2027 the owner takes home $116,273, and on 17 April 2027 a further $211,754.

**The year in totals.** 71,905 visitors. 12,176 asks, of which 640 left with nothing (5 in 100). 11,667 pairs sold for $1,797,072. About 560 pairs lost to theft and damage. Stock ended the year 9% higher than it began.

**Why it went this way.** The shop was saved by its opening stock. It had 30 weeks of shoes on the shelf on day one, so the nine-week freeze on buying cost it almost no sales (39 asks left with nothing in March). Had it opened like shop J, with less than one pair per size, the same fixed costs would have closed it in the spring.

**What the year does not contain.** A grand opening, a launch offer, or any marketing: a new shop becomes known by the passage of days (ENV-015). A lease negotiation, a fit-out, a deposit. Hiring or training: the wage bill is in place on day one. A tax bill, an accountant, a year end, an insurance premium, a utility bill (FIN-033). An owner who learns: the owner in December orders by exactly the rules of January (OWN-001). A second shop (RUN-002).

---

# Part C · What the ten shops show

This part is the auditor's reading of Parts A and B. The facts are in those parts; the judgements here are mine and should be tested with shop owners. Ten shops chosen to differ cannot say how common anything is across the 128.

## Things that hang together

| What | Where it shows | Why it matters |
| --- | --- | --- |
| **Running out of money empties the shelves, and empty shelves cut the takings.** Every link is in the tables: orders put off, sizes missing, customers leaving, others staying away. | Shop J (6); shop B all run; shop A from August 2026 | This is the chain the brief asks about in Part 2, area M. It works. |
| **Thin opening stock hurts for months.** Shops that began with about one unit per size lost 16 to 46 asks in 100. Shops that began deep lost 6 to 8. | A, B, J against D, G | The owner's opening guess (CAT-005, CAT-006) is one of the strongest levers in the world. |
| **Suppliers are late, short and silent, and the shop only finds out at the door.** | Shop G (5); shop A (4) | Deliveries are not a formality. A third of what shop G ordered from its main supplier never arrived. |
| **A season's order is a real commitment.** It is written months ahead, arrives in bulk, and its bills land together. | Shop E (8): $152,571 paid in one week. Shop D (10): $336,208 paid in November and December. Shop H (9): a May order arriving on 29 December | Cash moves in lumps, as it does in the trade. |
| **The till and the shelf drift apart.** | Shop I: 641 units of difference on one day, never counted. Shop E: 601 of 1,395 sizes wrong on 28 April 2026 | The records a model would learn from are wrong in believable ways (REC-014). |
| **Shops differ a great deal, and legibly.** | The at-a-glance tables | A family shoe shop with no wages, a new shop with a $21,300 loan instalment and a shop that owns its building do not look alike in the data. |

## Things an owner would not recognise

| What | Where it shows | Register |
| --- | --- | --- |
| **Footfall that swings thirtyfold from day to day.** 17 visitors, then 877 two days later; 4,271 on one Sunday; 2,467 on an ordinary February Wednesday. One day is 3% of sixteen months' sales. | Shop I (2) | TRAF-003, ENV-007 |
| **No limit to what a shop can serve.** 597 sales in six hours on a wage bill of about $1,050 a day. | Shop I (2) | RUN-010, FIN-007 |
| **An owner who cancels a late order days before it lands, then re-orders the same goods from the same supplier that night.** Of 3,447 pairs shop G's owner cancelled, 3,285 were on their way. | Shop G (5); shop A (4) | OWN-033 |
| **Offers on things that are not there.** One item was put on offer five times in fifteen months while four of its five sizes were empty. | Shop A (4); shop G (5) | OWN-030 |
| **A 26%-off offer on the whole shop for the two busiest weeks of the year**, by chance. | Shop H (9) | OWN-030 |
| **An item people want for fifteen months that the shop cannot or will not get.** No second supplier, no substitute style, no special order. | Shop A (4) | PRC-004, OWN-019 |
| **A "rescue" in a shop with $300,000 to $400,000 in the bank**, including a bank loan, followed three months later by the owner taking home $947,533. | Shop I | FIN-018, FIN-019, FIN-022 |
| **A loan instalment of $61,660 a month** on a clothes shop. | Shop I | FIN-011 |
| **Owners who take the surplus home and are short of money within months.** | Shop A (January 2026, then a loan in October); shop C (May 2026, eleven days before its footfall fell) | FIN-018 |
| **42 in 100 pairs of shoes brought back** in a walk-in shop, and 31 in 100 items in a clothes shop. | Shops E and A | CUST-014, CUST-023 |
| **Footfall that drops by 37% to 44% overnight or over three weeks, for no reason**, and in one case returns eleven months later, also for no reason. | Shops C and H | ENV-014 |
| **A bank balance below zero with no consequence.** | Shop J, 23 March 2026 | FIN-003 |
| **A shop that closes with more stock than it opened with**, on a date fixed by one unpaid bill, with no closing sale. | Shop J (6) | FIN-015, RUN-016 |
| **A new shop that opens with two and a half weeks of money** and fixed costs above its takings. | Shop J (6) | FIN-002 |
| **Sale prices that are the normal state of the shop.** 64 in 100 pairs sold at a cut price in shop J; 39 in 100 in shop F. | Shops J and F | OWN-025, OWN-026 |

## One thing found while writing this document

**Goods for a new collection are missing from the daily stock table until their on-sale day.** The boxes are received and billed up to three weeks before the styles go on sale. In that time the daily stock table has no row for those sizes, in the records or in the answer key. In shop E, 9,579 pairs sat in the shop for up to 16 days without appearing. In shop F it happens before each of its collections, on 113 days of the run. The deliveries table does show them. A model that adds up the stock table would see the shop's stock jump on launch day by goods that had arrived weeks before. This has been added to register entry OBS-003 and to the list of disagreements in deliverable 18.

## What is missing from every story

These are the gaps that came up in all ten reconstructions. Each is an "Absent" entry in the register.

- **People.** No staff, no named customer, no supplier's rep, no landlord, no bank manager. Nobody speaks to anybody (FIN-007, CUST-001, SUP-020).
- **Reasons.** Busy days, dead days, lost footfall, a supplier's bad fortnight and a shut shop all happen without a cause that anyone in the world could know (ENV-006, ENV-007, ENV-014, SUP-017).
- **Choice.** The owner does not choose styles, suppliers, prices, hours or marketing. The owner applies drawn numbers (OWN-001, OWN-035).
- **Learning.** No owner is different in month sixteen from month one. No customer is the same person twice (CUST-001).
- **The lost sale as a fact the shop knows.** In every shop, the customers who left with nothing left no trace in the records (OBS-010). The product this simulator is built to support exists to capture exactly that.
- **The place.** No weather on the day, no street, no neighbour, no event (ENV-016, ENV-017).

---

# How this was made

**The runs.** Each shop was built with `world_store(seed, index, date(2026, 1, 5), 480, EVERYTHING)` and run with `StoreRun(...).run()`, by `checks/run_few.py`. The saved runs are in the session's scratchpad folder and are lost on a reboot; re-running `run_few.py` for the same seed and index gives the same shop (RUN-017). Nothing was written to the simulator's own folders.

**The scripts.** All are read-only and live in `ml/docs/reality-audit/checks/`. Run them from `ml/` as `uv run python docs/reality-audit/checks/<script> <runs folder> ...`.

| Script | What it gives | Used for |
| --- | --- | --- |
| `profile.py` | One shop's settings, run totals and month table | Part A |
| `scan.py` | Busiest and worst days, biggest orders, suppliers, missing styles, cash lows | Choosing what to reconstruct |
| `day.py` | Everything in the tables about one day, in order | 1, 2, 3, 8, 9 |
| `period.py` | A table by day, week or month | 6, 9, 10 and the profiles |
| `style.py` | One style and colour's whole life, week by week, with its events | 4, 5 |
| `supplier.py` | One supplier as one shop lived it | 5 |
| `season.py` | The styles that came in and went out at one collection | 7, 8 |

**Three cautions.**

1. `scan.py` and the month table in `profile.py` put an evening ask on the next calendar day in the western time zones, because they use the clock time in UTC. Totals are right; a day's count can be off by a few. Every day-level figure in this document comes from `day.py` or `period.py`, which use the shop's own calendar.
2. "Hidden" facts come from the answer key. A real shop, and any model trained fairly, would not have them. They are used here to explain why things happened.
3. Where the text says "the tables do not say why", that is literal. The simulator does not log which of its rules produced a day's footfall or a missing order. The rules named are the ones that can produce it.
