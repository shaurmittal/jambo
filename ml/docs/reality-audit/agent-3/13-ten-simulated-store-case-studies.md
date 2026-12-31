# 13. Ten simulated store case studies

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on.

## How to read this

These are ten of the 32 shops of one generated run (seed 42, 480 days from Monday 5 January 2026). **Every number below was read or counted from that run's own tables by a script** (`ml/data/_tools/audit3/case_studies.py`). No event, quantity, date or reason was added by hand. Where the run holds nothing that fits a heading (for example, a shop that never had a cash crisis), the text says so and does not fill the gap.

The only hand-written part of each case is the paragraph "What a shoe retailer would say about this shop". It is my judgment, not research: no retailer was interviewed. The quotation marks show an imagined voice, and every figure quoted in it comes from the same run.

The shops were chosen to be different from one another, not to be typical: two that closed, one that thrives, the largest, one of the smallest, the cheapest shoes, the dearest, the narrowest range and one of the widest.

How each reconstruction was picked, so that nothing is cherry-picked by eye:

| Heading | Rule |
| --- | --- |
| An ordinary day | The open day whose number of visitors is closest to the shop's median |
| Its busiest day | The day with the most visitors |
| A bad day | The day with the largest share of requests that ended with nothing (among days with at least half the usual number of requests) |
| An inventory shortage | The style and colour with the most missed first choices, and its worst size |
| A supplier problem | The received order with the most "units x days late", and the largest order cancelled in full |
| A cash crisis | The day the bank balance was lowest, and every rescue step the run records |
| A seasonal transition | The largest arrival of new styles, and October to February month by month |
| A major purchasing decision | The evening on which the most money was committed |
| A month | June 2026 (March 2026 for a shop that closed before July) |
| A year | 5 January to 31 December 2026, by quarter |

Things to know when reading:

- "Asked for" counts the hidden true requests, which no shop sees. "Sold" and "returns" are what the till recorded.
- Deliveries, price changes and count corrections all take effect at the instant the shop opens (document 05).
- A return counts on the day it is brought back, so a day can show more returns than a slow day sells.
- "Cost of the items sold" uses the cost on the catalogue line of each item.
- Money is in the shop's own currency (the first row of each table says which).

## What the ten cases show together

1. **Yearly totals are believable in most of the ten. Days are not.** Sales per year, rent share, wage share and stock turn each fall in a range a retailer would accept for some kind of shop. The daily record behind them (dozens of single-size orders an evening, thousands of tags changed at opening, crowds with no staff) would not be accepted for any.
2. **In every one of the ten, a heavily asked-for item was missing much of the time**: the most-missed style was not given as asked between 14% and 97% of the time, including in shops holding a year of stock. In store-19 the owner did not reorder the shop's most-wanted shoe for eleven months while 575 people asked for one size of it. **The simulated owner cannot hear a request.** Their only signal is a sale, and an empty shelf sells nothing.
3. **Four of the ten had no new style, or almost none, in 16 months** (store-0 and store-10 none, store-19 four, store-4 eight). Others received new styles evenly every two or three months all year. None has a spring and a fall.
4. **The owners who took the most money out are not the ones whose shops earned it** (store-17 took $131,101 from a shop that failed; store-10's owner left $790,000 lying in the bank).
5. **Every busiest day that is not in December or on Black Friday has no cause in the data.**


## 1. `store-0`: a small clothes shop that scrapes by

| | |
| --- | --- |
| Trade, place | apparel, America/Toronto, CAD |
| Open | 10:00 to 18:00 every open day (8 hours) |
| Range | 47 styles at the start, 381 sizes on the list over the run, 8 brands ordered from |
| Shoppers | 37 visitors on an open day; 28% of visitors asked for something |
| Sales | $125,017 a year net of refunds, 8.5 items a day, average ticket $58, 31% of items returned |
| Stock | 1,206 units on the shelf on an average day (20 weeks of sales) |
| Rent and wages | $1,130 a month rent, about $661 a week in wages (which buys about 37 staff-hours a week at $18; the shop is open 56 hours a week) |
| Owner | means to take $3,510 a month (steady); marks down after 48 days without a sale; looks back 22 days; reviews every 7 days |
| Hidden traits | shoppers who stay away after a miss: strength 0.00; reaction to a discount: none; weather reach +0.03; feels trends: True; lasting loss of traffic drawn: no; new opening: no |
| Fate | open on the last day |

**What a shoe retailer would say about this shop.** "A clothes shop that sells the same 47 styles for sixteen months, with not one new arrival? My customers would stop coming in by the second season." Nearly a third of what it sells comes back (31%), which is a web-shop figure. It is open 56 hours a week on wages that buy 37 staff-hours, so on paper nobody is in the shop a third of the time. Its best seller in size S was missing on 267 of 480 days. The owner borrowed in October and stopped their own pay in February. The numbers for a year (about $125,000 of sales) are those of a real, struggling small-town boutique. The way it gets there is not.

### An ordinary day

- **Sun 1 Feb 2026.** 31 people came in. 10 items were asked for: 3 got the first choice, 3 took something else, 4 left without.
- Till: 6 items sold for $332, 3 of them at a discount. 0 returns, $0 refunded. Busiest hour: 3 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 2 price tags were different from yesterday. 0 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: landlord $1,130, carrier $126, bank $111. Owner took $0. Bank at the end of the day: $41,769, still owed: $3,357.

### Its busiest day

- **Sat 26 Dec 2026.** 272 people came in. 101 items were asked for: 74 got the first choice, 13 took something else, 14 left without.
- Till: 87 items sold for $5,464, 8 of them at a discount. 8 returns, $669 refunded. Busiest hour: 13 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 0 price tags were different from yesterday. 0 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: staff $1,302. Owner took $0. Bank at the end of the day: $15,149, still owed: $4,298.

### A bad day (the day with the largest share of shoppers who asked and left with nothing)

- **Fri 24 Apr 2026.** 48 people came in. 8 items were asked for: 0 got the first choice, 2 took something else, 6 left without.
- Till: 4 items sold for $215, 0 of them at a discount. 2 returns, $92 refunded. Busiest hour: 3 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 5 price tags were different from yesterday. 0 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: nothing. Owner took $0. Bank at the end of the day: $24,659, still owed: $5,189.

### An inventory shortage

- The most-missed item was **style-6 red**: asked for 417 times as a first choice in the run, not given as asked 219 times (53%).
- Its worst size was `S`: asked for 148 times, missed 94. The shelf was empty of it on 267 of 480 days, the longest stretch 120 days from Sun 31 May 2026.
- The owner ordered that size 8 times (168 units in all). 7 deliveries of it arrived (113 units), 53 units were cancelled. The supplier answered "none until a later date" 1 time. The order was put off for lack of money on 7 evenings.
- During that longest empty stretch 52 shoppers asked for it: 28 left with nothing, 23 took something else.

### A supplier problem

- Brands bought from: 8. The biggest, `supplier-26`, got 238 orders; 124 of the 185 that arrived were on time or early, 41 had units cancelled.
- The most painful late order: 52 units of `style-25/olive/S` from `supplier-231`, ordered Wed 3 Jun 2026, promised Fri 23 Oct 2026, arrived Thu 19 Nov 2026: **27 days late**. Between the promised day and the arrival 1 shopper asked for that size and 1 did not get it.
- The largest order that never came: 53 units of `style-6/red/S` from `supplier-144`, ordered Tue 10 Mar 2026, promised Tue 21 Apr 2026, cancelled in full. In all, 125 order lines of this shop were cancelled without a single unit arriving.
- What the owner did about a late or cancelled order: waited, or cancelled it after a fixed number of days (33 for this owner), and re-ordered at the next review. There is no phone call, no substitute brand and no complaint in the run's tables.

### A cash crisis

- Bank balance on the first day: $57,964. Lowest point: $5 on Sun 14 Mar 2027, with $1,537 of bills still owed that evening. Thirty days earlier it was $1,448. Thirty days later: $2,480.
- Days with nothing in the bank: 0. Order lines put off for lack of money over the run: 1,199 (on 122 evenings).
- What the owner tried, in order: Sun 4 Oct 2026 loan begins; Wed 17 Feb 2027 own pay begins.
- Bills paid late or never: suppliers: 14 (3 never paid, worst 35 days late); bank: 1 (0 never paid, worst 1 days late); staff: 1 (0 never paid, worst 1 days late).
- Over the whole run the owner took $29,254 out of the shop in 4 payments. The shop was still open on the last day.

### A seasonal transition

- No new style was launched in this shop during the run: it sold its opening range for the whole 480 days.
- Autumn into winter, month by month (visitors / items sold / share sold at a discount): Oct 2026 1,182 / 283 / 59%; Nov 2026 1,320 / 309 / 38%; Dec 2026 1,782 / 439 / 10%; Jan 2027 884 / 169 / 9%; Feb 2027 607 / 142 / 17%.

### A major purchasing decision

- The largest buying evening was Tue 16 Jun 2026: **19 order lines, 191 units, $5,542**, to 6 brands, promised between Sat 20 Jun 2026 and Tue 28 Jul 2026. The bank held $16,491 that evening.
- What came of it: 189 units arrived (the first on Fri 19 Jun 2026), 1 were cancelled. From the first arrival to the end of the run 248 items of those sizes were sold (this counts any unit of those sizes, not only the ones from this order). 115 units of those sizes were on the shelf on the shop's last day.
- How it is recorded: one order number per size, with nothing tying the lines to a brand together. The 19 lines covered 10 style-colours. 5 lines were for a single unit; the largest was for 43.

### A month

- **June 2026.** 1,136 visitors, 281 items asked for, 192 given as asked, 46 asked for and left without. 233 items sold for $14,729 (22% at a discount), 88 returns ($5,571). What the sold items had cost: $7,145.
- Buying: 72 order lines on 8 evenings (652 units, $20,215). 73 deliveries on 16 mornings (436 units). 50 price tags changed, 9 stock records checked, 8 of them corrected, 8 units stolen or damaged.
- Money out: suppliers $5,529, rent $1,130, wages $2,865, bank $972, freight $362, owner $0. Bank balance $18,096 at the start, $18,125 at the end.

### A year

- 5 January to 31 March 2026: 2,475 visitors, 519 items sold for $30,061, 186 asked and left without, 208 order lines, 157 deliveries, owner took $22,234, bank $57,964 to $28,443.
- April to June 2026: 3,519 visitors, 725 items sold for $41,121, 184 asked and left without, 220 order lines, 218 deliveries, owner took $0, bank $26,925 to $18,125.
- July to September 2026: 3,756 visitors, 929 items sold for $56,772, 140 asked and left without, 108 order lines, 153 deliveries, owner took $0, bank $15,702 to $7,123.
- October to December 2026: 4,284 visitors, 1,031 items sold for $57,251, 209 asked and left without, 138 order lines, 129 deliveries, owner took $3,510, bank $5,754 to $16,530.
- **The year to Thu 31 Dec 2026 in all:** 14,034 visitors; 3,929 items asked for, 65% given as asked; 3,204 items sold; sales net of refunds $130,745; cost of the items sold $94,460; paid to suppliers $94,402, rent $12,430, wages $34,435, bank and card fees $12,494, freight $3,118; owner took $25,744; 674 order lines on 91 evenings; 657 deliveries on 182 mornings; 3,239 price tags changed; 853 stock records checked, 197 of them corrected; bank $57,964 at the start, $16,530 at the end.

## 2. `store-1`: a tiny, dear clothes shop selling three items a day

| | |
| --- | --- |
| Trade, place | apparel, America/New_York, USD |
| Open | 11:00 to 18:00 every open day (7 hours) |
| Range | 104 styles at the start, 1,293 sizes on the list over the run, 6 brands ordered from |
| Shoppers | 18 visitors on an open day; 27% of visitors asked for something |
| Sales | $167,461 a year net of refunds, 3.0 items a day, average ticket $191, 19% of items returned |
| Stock | 679 units on the shelf on an average day (33 weeks of sales) |
| Rent and wages | $820 a month rent, about $837 a week in wages (which buys about 46 staff-hours a week at $18; the shop is open 49 hours a week) |
| Owner | means to take $2,590 a month (steady); marks down after 24 days without a sale; looks back 23 days; reviews every 1 days |
| Hidden traits | shoppers who stay away after a miss: strength 0.23; reaction to a discount: threshold; weather reach -0.01; feels trends: False; lasting loss of traffic drawn: no; new opening: yes |
| Fate | open on the last day |

**What a shoe retailer would say about this shop.** "Three sales a day at $191 each, 18 people through the door: that is a real kind of shop, a small high-end boutique. That part I believe." What they would not believe: the owner reviews the stock every single evening (the owner's own drawn habit), which no owner does. (Its first evening's order is ordinary: one order to one brand, 85 pairs across 77 sizes, promised for June.) On its busiest day 29 items were asked for and 17 shoppers left with nothing: a boutique owner would have shown each of them something else.

### An ordinary day

- **Mon 19 Jan 2026.** 17 people came in. 3 items were asked for: 0 got the first choice, 0 took something else, 3 left without.
- Till: 0 items sold for $0, 0 of them at a discount. 0 returns, $0 refunded. Busiest hour: 1 shoppers who asked for something.
- Before opening: 2 deliveries with 2 units already on the shelf and in the system. 1 price tags were different from yesterday. 2 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: nothing. Owner took $0. Bank at the end of the day: $17,503, still owed: $1,190.

### Its busiest day

- **Sat 26 Dec 2026.** 116 people came in. 29 items were asked for: 12 got the first choice, 0 took something else, 17 left without.
- Till: 12 items sold for $2,539, 3 of them at a discount. 1 return, $169 refunded. Busiest hour: 6 shoppers who asked for something.
- Before opening: 1 delivery with 0 units already on the shelf and in the system. 0 price tags were different from yesterday. 2 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 15 orders placed (20 units, $2,099) to 3 brands. Bills paid: nothing. Owner took $0. Bank at the end of the day: $10,516, still owed: $8,808.

### A bad day (the day with the largest share of shoppers who asked and left with nothing)

- **Tue 5 Jan 2027.** 22 people came in. 8 items were asked for: 1 got the first choice, 0 took something else, 7 left without.
- Till: 1 items sold for $73, 1 of them at a discount. 1 return, $163 refunded. Busiest hour: 3 shoppers who asked for something.
- Before opening: 1 delivery with 0 units already on the shelf and in the system. 0 price tags were different from yesterday. 2 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 8 orders placed (22 units, $2,247) to 2 brands. Bills paid: nothing. Owner took $0. Bank at the end of the day: $7,346, still owed: $5,488.

### An inventory shortage

- The most-missed item was **style-120 green**: asked for 247 times as a first choice in the run, not given as asked 109 times (44%).
- Its worst size was `XL`: asked for 89 times, missed 55. The shelf was empty of it on 342 of 480 days, the longest stretch 218 days from Mon 27 Apr 2026.
- The owner ordered that size 11 times (34 units in all). 10 deliveries of it arrived (31 units), 3 units were cancelled. The supplier answered "none until a later date" 1 time. The order was put off for lack of money on 4 evenings.
- During that longest empty stretch 29 shoppers asked for it: 27 left with nothing, 1 took something else.

### A supplier problem

- Brands bought from: 6. The biggest, `supplier-377`, got 660 orders; 368 of the 552 that arrived were on time or early, 77 had units cancelled.
- The most painful late order: 15 units of `style-35/cream/M` from `supplier-302`, ordered Sun 31 Jan 2027, promised Tue 16 Feb 2027, arrived Fri 26 Feb 2027: **10 days late**. Between the promised day and the arrival 0 shoppers asked for that size and 0 did not get it.
- The largest order that never came: 8 units of `style-29/navy/L` from `supplier-384`, ordered Thu 20 Aug 2026, promised Wed 26 Aug 2026, cancelled in full. In all, 132 order lines of this shop were cancelled without a single unit arriving.
- What the owner did about a late or cancelled order: waited, or cancelled it after a fixed number of days (None for this owner), and re-ordered at the next review. There is no phone call, no substitute brand and no complaint in the run's tables.

### A cash crisis

- Bank balance on the first day: $13,685. Lowest point: $4,950 on Fri 15 Jan 2027, with $5,848 of bills still owed that evening. Thirty days earlier it was $7,362. Thirty days later: $13,547.
- Days with nothing in the bank: 0. Order lines put off for lack of money over the run: 30,649 (on 296 evenings).
- What the owner tried, in order: Thu 14 Jan 2027 own pay begins; Fri 5 Feb 2027 own pay ends.
- Bills paid late or never: suppliers: 108 (108 never paid, worst - days late).
- Over the whole run the owner took $0 out of the shop in 0 payments. The shop was still open on the last day.

### A seasonal transition

- New styles came into the range in 2 different months of the run: Jun 2026 21, Dec 2026 22.
- The biggest arrival was around Sat 26 Dec 2026: 22 styles (213 sizes) launched within a week either side. 100 units of them were delivered over the run; 0 had sold within five weeks of the launch and 19 by the end. In the four weeks around that date the owner dropped 49 style-colours from the range.
- Autumn into winter, month by month (visitors / items sold / share sold at a discount): Oct 2026 556 / 98 / 48%; Nov 2026 488 / 82 / 44%; Dec 2026 670 / 89 / 39%; Jan 2027 678 / 74 / 26%; Feb 2027 486 / 78 / 26%.

### A major purchasing decision

- The largest buying evening was Mon 5 Jan 2026: **77 order lines, 85 units, $7,485**, to 1 brand, promised between Sat 13 Jun 2026 and Sat 13 Jun 2026. The bank held $13,685 that evening.
- What came of it: 83 units arrived (the first on Fri 12 Jun 2026), 2 were cancelled. From the first arrival to the end of the run 64 items of those sizes were sold (this counts any unit of those sizes, not only the ones from this order). 29 units of those sizes were on the shelf on the shop's last day.
- How it is recorded: one order number per size, with nothing tying the lines to a brand together. The 77 lines covered 18 style-colours. 69 lines were for a single unit; the largest was for 2.

### A month

- **June 2026.** 462 visitors, 131 items asked for, 80 given as asked, 46 asked for and left without. 82 items sold for $13,483 (33% at a discount), 16 returns ($2,877). What the sold items had cost: $7,397.
- Buying: 79 order lines on 15 evenings (137 units, $12,757). 182 deliveries on 13 mornings (217 units). 141 price tags changed, 63 stock records checked, 3 of them corrected, 4 units stolen or damaged.
- Money out: suppliers $5,090, rent $820, wages $3,372, bank $884, freight $424, owner $0. Bank balance $23,477 at the start, $23,945 at the end.

### A year

- 5 January to 31 March 2026: 1,240 visitors, 263 items sold for $54,064, 94 asked and left without, 300 order lines, 199 deliveries, owner took $0, bank $13,685 to $30,405.
- April to June 2026: 1,432 visitors, 271 items sold for $51,396, 128 asked and left without, 219 order lines, 272 deliveries, owner took $0, bank $29,273 to $23,945.
- July to September 2026: 1,681 visitors, 295 items sold for $52,963, 201 asked and left without, 190 order lines, 206 deliveries, owner took $0, bank $23,004 to $15,849.
- October to December 2026: 1,714 visitors, 269 items sold for $43,751, 212 asked and left without, 182 order lines, 155 deliveries, owner took $0, bank $15,665 to $7,323.
- **The year to Thu 31 Dec 2026 in all:** 6,067 visitors; 1,736 items asked for, 59% given as asked; 1,098 items sold; sales net of refunds $163,535; cost of the items sold $102,246; paid to suppliers $103,513, rent $9,885, wages $41,934, bank and card fees $9,163, freight $7,310; owner took $0; 891 order lines on 162 evenings; 832 deliveries on 189 mornings; 2,508 price tags changed; 1,583 stock records checked, 199 of them corrected; bank $13,685 at the start, $7,323 at the end.

## 3. `store-4`: a very large shoe shop with a mountain of stock

| | |
| --- | --- |
| Trade, place | footwear, America/Vancouver, CAD |
| Open | 8:00 to 19:00 every open day (11 hours) |
| Range | 65 styles at the start, 1,312 sizes on the list over the run, 2 brands ordered from |
| Shoppers | 253 visitors on an open day; 50% of visitors asked for something |
| Sales | $4,244,088 a year net of refunds, 110.7 items a day, average ticket $123, 15% of items returned |
| Stock | 31,158 units on the shelf on an average day (40 weeks of sales) |
| Rent and wages | $68,180 a month rent, about $11,983 a week in wages (which buys about 666 staff-hours a week at $18; the shop is open 77 hours a week) |
| Owner | means to take $5,600 a month (steady); marks down after 84 days without a sale; looks back 19 days; reviews every 1 days |
| Hidden traits | shoppers who stay away after a miss: strength 0.11; reaction to a discount: none; weather reach +0.25; feels trends: True; lasting loss of traffic drawn: no; new opening: yes |
| Fate | open on the last day |

**What a shoe retailer would say about this shop.** "$4.2 million a year, $68,000 a month in rent, 31,000 pairs in the building. That is not an independent, that is a big-box store, and a big-box store does not have 65 styles with eight new ones a year." At its deepest, this shop held 428 pairs of one size of one colour. Its best seller, style-10 black, was asked for 3,696 times and missed 45% of the time, in a shop sitting on 40 weeks of stock. On 19 August 1,962 people came in for no reason the run records. The owner took $1.25 million out in sixteen months.

### An ordinary day

- **Fri 26 Feb 2027.** 196 people came in. 94 items were asked for: 73 got the first choice, 12 took something else, 9 left without.
- Till: 85 items sold for $10,214, 11 of them at a discount. 9 returns, $1,146 refunded. Busiest hour: 11 shoppers who asked for something.
- Before opening: 1 delivery with 2 units already on the shelf and in the system. 1 price tags were different from yesterday. 8 stock records were checked against the shelf, and 1 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: staff $11,371. Owner took $0. Bank at the end of the day: $268,793, still owed: $34,479.

### Its busiest day

- **Wed 19 Aug 2026.** 1,962 people came in. 925 items were asked for: 535 got the first choice, 260 took something else, 130 left without.
- Till: 783 items sold for $102,054, 59 of them at a discount. 28 returns, $3,642 refunded. Busiest hour: 106 shoppers who asked for something.
- Before opening: 1 delivery with 11 units already on the shelf and in the system. 4 price tags were different from yesterday. 8 stock records were checked against the shelf, and 2 of them were wrong and put right.
- After closing: 68 orders placed (1356 units, $56,336) to 2 brands. Bills paid: suppliers $32,230. Owner took $0. Bank at the end of the day: $1,261,372, still owed: $187,121.

### A bad day (the day with the largest share of shoppers who asked and left with nothing)

- **Sun 17 May 2026.** 707 people came in. 366 items were asked for: 168 got the first choice, 110 took something else, 88 left without.
- Till: 273 items sold for $34,123, 19 of them at a discount. 26 returns, $2,869 refunded. Busiest hour: 78 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 1 price tags were different from yesterday. 7 stock records were checked against the shelf, and 1 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: bank $57,270. Owner took $0. Bank at the end of the day: $833,675, still owed: $136,873.

### An inventory shortage

- The most-missed item was **style-10 black**: asked for 3696 times as a first choice in the run, not given as asked 1653 times (45%).
- Its worst size was `7`: asked for 1446 times, missed 1045. The shelf was empty of it on 368 of 480 days, the longest stretch 196 days from Thu 26 Feb 2026.
- The owner ordered that size 22 times (794 units in all). 15 deliveries of it arrived (401 units), 213 units were cancelled. The supplier answered "none until a later date" 0 times. The order was put off for lack of money on 0 evenings.
- During that longest empty stretch 761 shoppers asked for it: 315 left with nothing, 436 took something else.

### A supplier problem

- Brands bought from: 2. The biggest, `supplier-359`, got 2429 orders; 1495 of the 1749 that arrived were on time or early, 486 had units cancelled.
- The most painful late order: 200 units of `style-10/black/8` from `supplier-359`, ordered Wed 15 Apr 2026, promised Thu 14 May 2026, arrived Fri 22 May 2026: **8 days late**. Between the promised day and the arrival 10 shoppers asked for that size and 10 did not get it.
- The largest order that never came: 186 units of `style-7/navy/10` from `supplier-295`, ordered Wed 5 Aug 2026, promised Tue 11 Aug 2026, cancelled in full. In all, 754 order lines of this shop were cancelled without a single unit arriving.
- What the owner did about a late or cancelled order: waited, or cancelled it after a fixed number of days (11 for this owner), and re-ordered at the next review. There is no phone call, no substitute brand and no complaint in the run's tables.

### A cash crisis

- Bank balance on the first day: $393,464. Lowest point: $246,995 on Mon 1 Mar 2027, with $35,333 of bills still owed that evening. Thirty days earlier it was $1,233,347. Thirty days later: $533,084.
- **No cash crisis happened in this shop in this run.** The owner began no rescue effort and the bank never reached zero. Nothing is made up here to fill the gap.

### A seasonal transition

- New styles came into the range in 2 different months of the run: Apr 2026 8, Apr 2027 8.
- The biggest arrival was around Tue 6 Apr 2027: 8 styles (133 sizes) launched within a week either side. 766 units of them were delivered over the run; 257 had sold within five weeks of the launch and 257 by the end. In the four weeks around that date the owner dropped 22 style-colours from the range.
- Autumn into winter, month by month (visitors / items sold / share sold at a discount): Oct 2026 3,669 / 1,786 / 40%; Nov 2026 2,630 / 1,234 / 11%; Dec 2026 5,165 / 2,459 / 23%; Jan 2027 4,181 / 2,081 / 19%; Feb 2027 4,506 / 2,146 / 13%.

### A major purchasing decision

- The largest buying evening was Wed 6 May 2026: **122 order lines, 2,202 units, $91,566**, to 2 brands, promised between Tue 12 May 2026 and Thu 4 Jun 2026. The bank held $723,737 that evening.
- What came of it: 1,925 units arrived (the first on Tue 12 May 2026), 275 were cancelled. From the first arrival to the end of the run 18,168 items of those sizes were sold (this counts any unit of those sizes, not only the ones from this order). 1,754 units of those sizes were on the shelf on the shop's last day.
- How it is recorded: one order number per size, with nothing tying the lines to a brand together. The 122 lines covered 60 style-colours. 0 lines were for a single unit; the largest was for 150.

### A month

- **June 2026.** 13,132 visitors, 6,580 items asked for, 4,280 given as asked, 834 asked for and left without. 5,749 items sold for $650,496 (39% at a discount), 924 returns ($109,617). What the sold items had cost: $241,907.
- Buying: 349 order lines on 9 evenings (5,596 units, $235,402). 481 deliveries on 23 mornings (4,806 units). 2,930 price tags changed, 331 stock records checked, 151 of them corrected, 92 units stolen or damaged.
- Money out: suppliers $209,855, rent $68,180, wages $48,605, bank $68,316, freight $14,277, owner $5,600. Bank balance $1,017,980 at the start, $1,219,352 at the end.

### A year

- 5 January to 31 March 2026: 10,586 visitors, 4,789 items sold for $623,951, 364 asked and left without, 515 order lines, 331 deliveries, owner took $0, bank $393,464 to $436,270.
- April to June 2026: 38,617 visitors, 16,510 items sold for $1,982,146, 2,709 asked and left without, 1,244 order lines, 1,342 deliveries, owner took $11,200, bank $359,066 to $1,219,352.
- July to September 2026: 29,676 visitors, 13,524 items sold for $1,711,546, 1,429 asked and left without, 791 order lines, 934 deliveries, owner took $16,800, bank $1,116,045 to $1,355,015.
- October to December 2026: 11,464 visitors, 5,479 items sold for $667,013, 286 asked and left without, 355 order lines, 350 deliveries, owner took $11,200, bank $1,268,273 to $1,192,446.
- **The year to Thu 31 Dec 2026 in all:** 90,343 visitors; 45,150 items asked for, 71% given as asked; 40,302 items sold; sales net of refunds $4,244,356; cost of the items sold $1,728,632; paid to suppliers $1,261,169, rent $749,980, wages $617,174, bank and card fees $695,193, freight $86,537; owner took $39,200; 2,905 order lines on 98 evenings; 2,957 deliveries on 236 mornings; 13,197 price tags changed; 4,847 stock records checked, 1,116 of them corrected; bank $393,464 at the start, $1,192,446 at the end.

## 4. `store-10`: a healthy clothes shop that piles up cash

| | |
| --- | --- |
| Trade, place | apparel, America/Toronto, CAD |
| Open | 8:00 to 21:00 every open day (13 hours), shut every Sun |
| Range | 75 styles at the start, 447 sizes on the list over the run, 2 brands ordered from |
| Shoppers | 157 visitors on an open day; 48% of visitors asked for something |
| Sales | $1,731,514 a year net of refunds, 60.2 items a day, average ticket $85, 7% of items returned |
| Stock | 6,648 units on the shelf on an average day (16 weeks of sales) |
| Rent and wages | $10,090 a month rent, about $4,768 a week in wages (which buys about 265 staff-hours a week at $18; the shop is open 91 hours a week) |
| Owner | means to take $5,860 a month (into stock); marks down after 20 days without a sale; looks back 15 days; reviews every 3 days |
| Hidden traits | shoppers who stay away after a miss: strength 0.00; reaction to a discount: linear; weather reach +0.07; feels trends: True; lasting loss of traffic drawn: no; new opening: no |
| Fate | open on the last day |

**What a shoe retailer would say about this shop.** "This is the shop everyone wants: 86% of people get what they asked for, 7% returns, cash goes from $170,000 to $960,000." And then: "But where does the money go? Nobody leaves a million dollars in a shop's current account. And a clothes shop doing $1.7 million with not a single new style in sixteen months does not exist." The owner's drawn pay ($5,860 a month) is far below what the shop earns, and the rule that would take the rest home took little, so cash simply piles up. It is the clearest case of a business that looks excellent on every yearly number while being unlike any real shop.

### An ordinary day

- **Wed 11 Mar 2026.** 154 people came in. 61 items were asked for: 43 got the first choice, 13 took something else, 5 left without.
- Till: 56 items sold for $5,213, 5 of them at a discount. 3 returns, $183 refunded. Busiest hour: 8 shoppers who asked for something.
- Before opening: 6 deliveries with 26 units already on the shelf and in the system. 447 price tags were different from yesterday. 1 stock records were checked against the shelf, and 1 of them were wrong and put right.
- After closing: 6 orders placed (124 units, $4,076) to 2 brands. Bills paid: nothing. Owner took $0. Bank at the end of the day: $292,762, still owed: $29,404.

### Its busiest day

- **Mon 18 May 2026.** 512 people came in. 212 items were asked for: 169 got the first choice, 23 took something else, 20 left without.
- Till: 190 items sold for $18,018, 19 of them at a discount. 8 returns, $707 refunded. Busiest hour: 16 shoppers who asked for something.
- Before opening: 9 deliveries with 113 units already on the shelf and in the system. 0 price tags were different from yesterday. 1 stock records were checked against the shelf, and 1 of them were wrong and put right.
- After closing: 6 orders placed (142 units, $5,332) to 2 brands. Bills paid: staff $9,663, suppliers $493. Owner took $0. Bank at the end of the day: $435,898, still owed: $56,833.

### A bad day (the day with the largest share of shoppers who asked and left with nothing)

- **Wed 7 Oct 2026.** 199 people came in. 76 items were asked for: 51 got the first choice, 11 took something else, 14 left without.
- Till: 62 items sold for $6,354, 5 of them at a discount. 6 returns, $521 refunded. Busiest hour: 11 shoppers who asked for something.
- Before opening: 4 deliveries with 36 units already on the shelf and in the system. 0 price tags were different from yesterday. 1 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 4 orders placed (66 units, $2,176) to 1 brand. Bills paid: suppliers $1,602. Owner took $0. Bank at the end of the day: $728,729, still owed: $119,434.

### An inventory shortage

- The most-missed item was **style-72 blue**: asked for 4523 times as a first choice in the run, not given as asked 624 times (14%).
- Its worst size was `L`: asked for 993 times, missed 250. The shelf was empty of it on 114 of 480 days, the longest stretch 57 days from Wed 22 Jul 2026.
- The owner ordered that size 31 times (1098 units in all). 24 deliveries of it arrived (654 units), 342 units were cancelled. The supplier answered "none until a later date" 2 times. The order was put off for lack of money on 0 evenings.
- During that longest empty stretch 142 shoppers asked for it: 32 left with nothing, 107 took something else.

### A supplier problem

- Brands bought from: 2. The biggest, `supplier-257`, got 1443 orders; 879 of the 1194 that arrived were on time or early, 136 had units cancelled.
- The most painful late order: 143 units of `style-45/black/XL` from `supplier-372`, ordered Mon 17 Aug 2026, promised Tue 29 Sep 2026, arrived Tue 27 Oct 2026: **28 days late**. Between the promised day and the arrival 70 shoppers asked for that size and 31 did not get it.
- The largest order that never came: 234 units of `style-72/blue/L` from `supplier-257`, ordered Sat 26 Sep 2026, promised Tue 3 Nov 2026, cancelled in full. In all, 171 order lines of this shop were cancelled without a single unit arriving.
- What the owner did about a late or cancelled order: waited, or cancelled it after a fixed number of days (43 for this owner), and re-ordered at the next review. There is no phone call, no substitute brand and no complaint in the run's tables.

### A cash crisis

- Bank balance on the first day: $169,752. Lowest point: $169,752 on Mon 5 Jan 2026, with $0 of bills still owed that evening. Thirty days later: $236,294.
- **No cash crisis happened in this shop in this run.** The owner began no rescue effort and the bank never reached zero. Nothing is made up here to fill the gap.

### A seasonal transition

- No new style was launched in this shop during the run: it sold its opening range for the whole 480 days.
- Autumn into winter, month by month (visitors / items sold / share sold at a discount): Oct 2026 4,557 / 1,747 / 14%; Nov 2026 4,289 / 1,656 / 12%; Dec 2026 5,929 / 4,029 / 77%; Jan 2027 2,569 / 1,011 / 12%; Feb 2027 3,027 / 1,289 / 21%.

### A major purchasing decision

- The largest buying evening was Thu 21 May 2026: **11 order lines, 457 units, $19,726**, to 2 brands, promised between Sun 28 Jun 2026 and Sun 22 Nov 2026. The bank held $440,060 that evening.
- What came of it: 357 units arrived (the first on Mon 29 Jun 2026), 100 were cancelled. From the first arrival to the end of the run 1,274 items of those sizes were sold (this counts any unit of those sizes, not only the ones from this order). 100 units of those sizes were on the shelf on the shop's last day.
- How it is recorded: one order number per size, with nothing tying the lines to a brand together. The 11 lines covered 5 style-colours. 0 lines were for a single unit; the largest was for 143.

### A month

- **June 2026.** 4,794 visitors, 1,912 items asked for, 1,595 given as asked, 98 asked for and left without. 1,817 items sold for $173,732 (12% at a discount), 141 returns ($13,529). What the sold items had cost: $67,473.
- Buying: 120 order lines on 27 evenings (2,196 units, $81,642). 138 deliveries on 23 mornings (1,664 units). 74 price tags changed, 50 stock records checked, 37 of them corrected, 0 units stolen or damaged.
- Money out: suppliers $39,481, rent $11,098, wages $28,365, bank $2,779, freight $0, owner $5,860. Bank balance $446,206 at the start, $538,152 at the end.

### A year

- 5 January to 31 March 2026: 8,487 visitors, 3,795 items sold for $331,017, 211 asked and left without, 419 order lines, 254 deliveries, owner took $17,580, bank $169,752 to $336,069.
- April to June 2026: 13,970 visitors, 5,610 items sold for $523,428, 268 asked and left without, 400 order lines, 382 deliveries, owner took $17,580, bank $328,881 to $538,152.
- July to September 2026: 13,634 visitors, 6,768 items sold for $534,072, 439 asked and left without, 431 order lines, 495 deliveries, owner took $17,580, bank $524,559 to $722,584.
- October to December 2026: 14,775 visitors, 7,432 items sold for $564,200, 380 asked and left without, 364 order lines, 341 deliveries, owner took $17,580, bank $715,906 to $844,840.
- **The year to Thu 31 Dec 2026 in all:** 50,866 visitors; 24,912 items asked for, 84% given as asked; 23,605 items sold; sales net of refunds $1,815,286; cost of the items sold $878,628; paid to suppliers $671,777, rent $122,078, wages $246,787, bank and card fees $25,655, freight $0; owner took $70,320; 1,614 order lines on 343 evenings; 1,472 deliveries on 262 mornings; 4,256 price tags changed; 978 stock records checked, 514 of them corrected; bank $169,752 at the start, $844,840 at the end.

## 5. `store-17`: a shoe shop that borrows on day ten and closes after fifteen months

| | |
| --- | --- |
| Trade, place | footwear, America/New_York, USD |
| Open | 11:00 to 20:00 every open day (9 hours) |
| Range | 189 styles at the start, 1,639 sizes on the list over the run, 20 brands ordered from |
| Shoppers | 47 visitors on an open day; 39% of visitors asked for something |
| Sales | $322,273 a year net of refunds, 15.4 items a day, average ticket $65, 12% of items returned |
| Stock | 4,252 units on the shelf on an average day (39 weeks of sales) |
| Rent and wages | $3,230 a month rent, about $1,280 a week in wages (which buys about 71 staff-hours a week at $18; the shop is open 63 hours a week) |
| Owner | means to take $11,960 a month (as it comes); marks down after 35 days without a sale; looks back 25 days; reviews every 5 days |
| Hidden traits | shoppers who stay away after a miss: strength 0.00; reaction to a discount: linear; weather reach +0.15; feels trends: True; lasting loss of traffic drawn: no; new opening: no |
| Fate | closed for good on Tue 30 Mar 2027 |

**What a shoe retailer would say about this shop.** "It was in trouble on day ten. That is not a shop getting into difficulty, that is a shop that was drawn broke." It began with $28,649 in the bank and 39 weeks of stock, borrowed $31,201 on 15 January, ran six separate sales, narrowed its range twice, and still closed in March 2027. Meanwhile the owner took $131,101 out. A retailer would recognise the spiral (sale after sale, thinner range, suppliers on cash). They would not recognise an owner drawing $131,000 from a shop that is going under, or a bank lending $31,000 to it in ten days.

### An ordinary day

- **Sun 3 May 2026.** 42 people came in. 18 items were asked for: 16 got the first choice, 2 took something else, 0 left without.
- Till: 18 items sold for $1,207, 5 of them at a discount. 2 returns, $146 refunded. Busiest hour: 5 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 1 price tags were different from yesterday. 0 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: staff $1,306. Owner took $0. Bank at the end of the day: $617, still owed: $3,706.

### Its busiest day

- **Sat 4 Jul 2026.** 255 people came in. 84 items were asked for: 62 got the first choice, 14 took something else, 8 left without.
- Till: 70 items sold for $4,034, 39 of them at a discount. 1 return, $49 refunded. Busiest hour: 10 shoppers who asked for something.
- Before opening: 1 delivery with 0 units already on the shelf and in the system. 2 price tags were different from yesterday. 2 stock records were checked against the shelf, and 2 of them were wrong and put right.
- After closing: 35 orders placed (121 units, $4,283) to 9 brands. Bills paid: suppliers $1,299. Owner took $0. Bank at the end of the day: $7,632, still owed: $4,097.

### A bad day (the day with the largest share of shoppers who asked and left with nothing)

- **Sat 9 May 2026.** 55 people came in. 16 items were asked for: 6 got the first choice, 2 took something else, 8 left without.
- Till: 8 items sold for $522, 4 of them at a discount. 0 returns, $0 refunded. Busiest hour: 2 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 12 price tags were different from yesterday. 0 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: suppliers $524. Owner took $0. Bank at the end of the day: $49, still owed: $3,564.

### An inventory shortage

- The most-missed item was **style-181 blue**: asked for 359 times as a first choice in the run, not given as asked 207 times (58%).
- Its worst size was `10`: asked for 72 times, missed 49. The shelf was empty of it on 342 of 450 days, the longest stretch 146 days from Mon 5 Jan 2026.
- The owner ordered that size 12 times (34 units in all). 9 deliveries of it arrived (24 units), 10 units were cancelled. The supplier answered "none until a later date" 0 times. The order was put off for lack of money on 27 evenings.
- During that longest empty stretch 12 shoppers asked for it: 2 left with nothing, 10 took something else.

### A supplier problem

- Brands bought from: 20. The biggest, `supplier-60`, got 388 orders; 215 of the 315 that arrived were on time or early, 55 had units cancelled.
- The most painful late order: 21 units of `style-83/white/9` from `supplier-394`, ordered Fri 24 Jul 2026, promised Fri 28 Aug 2026, arrived Mon 7 Sep 2026: **10 days late**. Between the promised day and the arrival 0 shoppers asked for that size and 0 did not get it.
- The largest order that never came: 24 units of `style-114/green/8` from `supplier-394`, ordered Wed 21 Oct 2026, promised Wed 25 Nov 2026, cancelled in full. In all, 277 order lines of this shop were cancelled without a single unit arriving.
- What the owner did about a late or cancelled order: waited, or cancelled it after a fixed number of days (13 for this owner), and re-ordered at the next review. There is no phone call, no substitute brand and no complaint in the run's tables.

### A cash crisis

- Bank balance on the first day: $28,649. Lowest point: $-235 on Thu 7 Jan 2027, with $23,973 of bills still owed that evening. Thirty days earlier it was $25,302. Thirty days later: $24.
- Days with nothing in the bank: 18. Order lines put off for lack of money over the run: 9,464 (on 327 evenings).
- What the owner tried, in order: Thu 15 Jan 2026 sale begins; Thu 15 Jan 2026 loan begins; Wed 4 Feb 2026 sale begins; Tue 24 Feb 2026 sale begins; Mon 16 Mar 2026 narrow begins; Tue 22 Sep 2026 narrow begins; Wed 20 Jan 2027 sale begins; Tue 9 Feb 2027 sale begins; Mon 1 Mar 2027 sale begins.
- Bills paid late or never: suppliers: 317 (58 never paid, worst 75 days late); staff: 17 (9 never paid, worst 28 days late); bank: 13 (7 never paid, worst 24 days late); landlord: 6 (5 never paid, worst 19 days late).
- Over the whole run the owner took $131,101 out of the shop in 11 payments. **The shop closed for good on Tue 30 Mar 2027.**

### A seasonal transition

- New styles came into the range in 5 different months of the run: Mar 2026 12, Jun 2026 12, Sep 2026 12, Dec 2026 12, Mar 2027 12.
- The biggest arrival was around Thu 4 Jun 2026: 12 styles (81 sizes) launched within a week either side. 303 units of them were delivered over the run; 12 had sold within five weeks of the launch and 162 by the end. In the four weeks around that date the owner dropped 12 style-colours from the range.
- Autumn into winter, month by month (visitors / items sold / share sold at a discount): Oct 2026 2,195 / 765 / 27%; Nov 2026 1,949 / 684 / 14%; Dec 2026 2,104 / 691 / 11%; Jan 2027 1,020 / 335 / 30%; Feb 2027 605 / 219 / 39%.

### A major purchasing decision

- The largest buying evening was Mon 5 Jan 2026: **50 order lines, 185 units, $6,789**, to 6 brands, promised between Thu 8 Jan 2026 and Thu 21 May 2026. The bank held $28,649 that evening.
- What came of it: 175 units arrived (the first on Thu 8 Jan 2026), 10 were cancelled. From the first arrival to the end of the run 99 items of those sizes were sold (this counts any unit of those sizes, not only the ones from this order). 130 units of those sizes were on the shelf on the shop's last day.
- How it is recorded: one order number per size, with nothing tying the lines to a brand together. The 50 lines covered 12 style-colours. 1 lines were for a single unit; the largest was for 12.

### A month

- **June 2026.** 1,210 visitors, 490 items asked for, 310 given as asked, 82 asked for and left without. 408 items sold for $25,405 (45% at a discount), 49 returns ($2,955). What the sold items had cost: $15,336.
- Buying: 102 order lines on 20 evenings (300 units, $11,446). 76 deliveries on 16 mornings (168 units). 111 price tags changed, 14 stock records checked, 14 of them corrected, 14 units stolen or damaged.
- Money out: suppliers $4,637, rent $3,346, wages $4,583, bank $2,569, freight $0, owner $5,426. Bank balance $552 at the start, $2,426 at the end.

### A year

- 5 January to 31 March 2026: 1,835 visitors, 693 items sold for $44,970, 48 asked and left without, 298 order lines, 233 deliveries, owner took $59,058, bank $28,649 to $6,420.
- April to June 2026: 2,935 visitors, 1,023 items sold for $64,182, 160 asked and left without, 181 order lines, 162 deliveries, owner took $8,142, bank $5,993 to $2,426.
- July to September 2026: 7,364 visitors, 2,270 items sold for $144,627, 538 asked and left without, 813 order lines, 835 deliveries, owner took $21,914, bank $3,066 to $9,594.
- October to December 2026: 6,248 visitors, 2,140 items sold for $147,127, 353 asked and left without, 588 order lines, 566 deliveries, owner took $41,988, bank $9,690 to $27.
- **The year to Thu 31 Dec 2026 in all:** 18,382 visitors; 7,233 items asked for, 65% given as asked; 6,126 items sold; sales net of refunds $352,829; cost of the items sold $226,926; paid to suppliers $169,643, rent $33,114, wages $51,750, bank and card fees $26,429, freight $0; owner took $131,101; 1,880 order lines on 194 evenings; 1,796 deliveries on 251 mornings; 15,423 price tags changed; 1,377 stock records checked, 528 of them corrected; bank $28,649 at the start, $27 at the end.

## 6. `store-19`: sixteen styles, no rent, no staff

| | |
| --- | --- |
| Trade, place | footwear, America/New_York, USD |
| Open | 9:00 to 21:00 every open day (12 hours) |
| Range | 16 styles at the start, 419 sizes on the list over the run, 2 brands ordered from |
| Shoppers | 112 visitors on an open day; 50% of visitors asked for something |
| Sales | $1,273,821 a year net of refunds, 41.5 items a day, average ticket $99, 15% of items returned |
| Stock | 2,765 units on the shelf on an average day (10 weeks of sales) |
| Rent and wages | $0 a month rent, about $0 a week in wages (which buys about 0 staff-hours a week at $18; the shop is open 84 hours a week) |
| Owner | means to take $2,270 a month (steady); marks down after 99 days without a sale; looks back 15 days; reviews every 1 days |
| Hidden traits | shoppers who stay away after a miss: strength 0.00; reaction to a discount: threshold; weather reach +0.27; feels trends: True; lasting loss of traffic drawn: yes; new opening: no |
| Fate | open on the last day |

**What a shoe retailer would say about this shop.** "Sixteen styles, a million and a quarter in sales, no rent, no staff, 112 people a day and 42 pairs sold a day. Who is selling them?" The draw gave this shop an owner who owns the building (no rent) and a family shop (no wages), which each exist, on a shop five times too big for either. Its most-wanted shoe, style-13 red, was asked for 1,151 times and supplied 80 times. The run's order table shows why: the owner ordered it on four evenings in January 2026 and then not once until 27 December. Size 9 was empty for 267 days in a row while 575 people asked for it. The owner's records showed no sales (there was no stock), and nothing in the simulator lets an owner hear a request. A real owner would have heard "do you have the red one in a 9?" twice a day and picked up the phone. The owner also committed $169,414 in one evening (12 orders, 1,398 pairs) for delivery seven months later.

### An ordinary day

- **Wed 24 Feb 2027.** 89 people came in. 47 items were asked for: 32 got the first choice, 7 took something else, 8 left without.
- Till: 39 items sold for $4,267, 0 of them at a discount. 3 returns, $139 refunded. Busiest hour: 8 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 0 price tags were different from yesterday. 4 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: suppliers $58. Owner took $0. Bank at the end of the day: $536,604, still owed: $22,667.

### Its busiest day

- **Sat 28 Feb 2026.** 552 people came in. 262 items were asked for: 51 got the first choice, 68 took something else, 143 left without.
- Till: 114 items sold for $16,052, 0 of them at a discount. 5 returns, $363 refunded. Busiest hour: 40 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 0 price tags were different from yesterday. 4 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: suppliers $4,741. Owner took $0. Bank at the end of the day: $623,649, still owed: $8,988.

### A bad day (the day with the largest share of shoppers who asked and left with nothing)

- **Sun 1 Mar 2026.** 345 people came in. 175 items were asked for: 24 got the first choice, 38 took something else, 113 left without.
- Till: 56 items sold for $8,253, 56 of them at a discount. 7 returns, $777 refunded. Busiest hour: 21 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 230 price tags were different from yesterday. 6 stock records were checked against the shelf, and 3 of them were wrong and put right.
- After closing: 16 orders placed (408 units, $27,564) to 1 brand. Bills paid: bank $3,395. Owner took $0. Bank at the end of the day: $627,730, still owed: $8,988.

### An inventory shortage

- The most-missed item was **style-13 red**: asked for 1151 times as a first choice in the run, not given as asked 1071 times (93%).
- Its worst size was `9`: asked for 1015 times, missed 949. The shelf was empty of it on 421 of 480 days, the longest stretch 267 days from Mon 20 Apr 2026.
- The owner ordered that size 3 times (150 units in all). 2 deliveries of it arrived (84 units), 66 units were cancelled. The supplier answered "none until a later date" 1 time. The order was put off for lack of money on 0 evenings.
- During that longest empty stretch 575 shoppers asked for it: 281 left with nothing, 294 took something else.

### A supplier problem

- Brands bought from: 2. The biggest, `supplier-205`, got 976 orders; 436 of the 785 that arrived were on time or early, 95 had units cancelled.
- The most painful late order: 258 units of `style-9/black/10` from `supplier-205`, ordered Sun 22 Feb 2026, promised Tue 10 Mar 2026, arrived Tue 7 Apr 2026: **28 days late**. Between the promised day and the arrival 190 shoppers asked for that size and 166 did not get it.
- The largest order that never came: 216 units of `style-13/pink/9` from `supplier-205`, ordered Sun 24 May 2026, promised Tue 9 Jun 2026, cancelled in full. In all, 97 order lines of this shop were cancelled without a single unit arriving.
- What the owner did about a late or cancelled order: waited, or cancelled it after a fixed number of days (None for this owner), and re-ordered at the next review. There is no phone call, no substitute brand and no complaint in the run's tables.

### A cash crisis

- Bank balance on the first day: $500,535. Lowest point: $170,924 on Sun 25 Apr 2027, with $16,605 of bills still owed that evening. Thirty days earlier it was $594,018.
- **No cash crisis happened in this shop in this run.** The owner began no rescue effort and the bank never reached zero. Nothing is made up here to fill the gap.

### A seasonal transition

- New styles came into the range in 1 different months of the run: Oct 2026 4.
- The biggest arrival was around Thu 8 Oct 2026: 4 styles (86 sizes) launched within a week either side. 3401 units of them were delivered over the run; 287 had sold within five weeks of the launch and 2326 by the end. In the four weeks around that date the owner dropped 7 style-colours from the range.
- Autumn into winter, month by month (visitors / items sold / share sold at a discount): Oct 2026 1,146 / 540 / 0%; Nov 2026 1,217 / 580 / 48%; Dec 2026 1,767 / 806 / 1%; Jan 2027 2,227 / 1,058 / 1%; Feb 2027 2,253 / 1,003 / 0%.

### A major purchasing decision

- The largest buying evening was Wed 25 Feb 2026: **12 order lines, 1,398 units, $169,414**, to 1 brand, promised between Thu 24 Sep 2026 and Thu 24 Sep 2026. The bank held $652,885 that evening.
- What came of it: 1,398 units arrived (the first on Thu 24 Sep 2026), 0 were cancelled. From the first arrival to the end of the run 889 items of those sizes were sold (this counts any unit of those sizes, not only the ones from this order). 522 units of those sizes were on the shelf on the shop's last day.
- How it is recorded: one order number per size, with nothing tying the lines to a brand together. The 12 lines covered 7 style-colours. 0 lines were for a single unit; the largest was for 186.

### A month

- **June 2026.** 3,798 visitors, 1,874 items asked for, 1,199 given as asked, 294 asked for and left without. 1,597 items sold for $118,918 (0% at a discount), 329 returns ($25,265). What the sold items had cost: $57,123.
- Buying: 30 order lines on 4 evenings (582 units, $25,893). 86 deliveries on 17 mornings (2,371 units). 6 price tags changed, 88 stock records checked, 22 of them corrected, 24 units stolen or damaged.
- Money out: suppliers $94,989, rent $0, wages $0, bank $19,057, freight $0, owner $2,270. Bank balance $577,241 at the start, $556,853 at the end.

### A year

- 5 January to 31 March 2026: 15,614 visitors, 4,313 items sold for $462,179, 3,168 asked and left without, 254 order lines, 176 deliveries, owner took $6,810, bank $500,535 to $727,217.
- April to June 2026: 15,206 visitors, 6,001 items sold for $437,486, 1,556 asked and left without, 182 order lines, 230 deliveries, owner took $212,299, bank $723,988 to $556,853.
- July to September 2026: 7,566 visitors, 3,285 items sold for $249,216, 493 asked and left without, 205 order lines, 178 deliveries, owner took $6,810, bank $541,938 to $534,133.
- October to December 2026: 4,130 visitors, 1,926 items sold for $265,029, 212 asked and left without, 77 order lines, 154 deliveries, owner took $6,810, bank $516,422 to $360,469.
- **The year to Thu 31 Dec 2026 in all:** 42,516 visitors; 20,974 items asked for, 54% given as asked; 15,525 items sold; sales net of refunds $1,206,827; cost of the items sold $685,157; paid to suppliers $910,945, rent $0, wages $0, bank and card fees $198,577, freight $0; owner took $232,729; 718 order lines on 62 evenings; 738 deliveries on 169 mornings; 3,076 price tags changed; 1,318 stock records checked, 289 of them corrected; bank $500,535 at the start, $360,469 at the end.

## 7. `store-22`: a shop that was never a business

| | |
| --- | --- |
| Trade, place | apparel, America/Toronto, CAD |
| Open | 10:00 to 21:00 every open day (11 hours) |
| Range | 91 styles at the start, 1,502 sizes on the list over the run, 26 brands ordered from |
| Shoppers | 166 visitors on an open day; 8% of visitors asked for something |
| Sales | $64,020 a year net of refunds, 4.6 items a day, average ticket $42, 8% of items returned |
| Stock | 724 units on the shelf on an average day (23 weeks of sales) |
| Rent and wages | $1,540 a month rent, about $1,058 a week in wages (which buys about 59 staff-hours a week at $18; the shop is open 77 hours a week) |
| Owner | means to take $8,180 a month (as it comes); marks down after 31 days without a sale; looks back 33 days; reviews every 1 days |
| Hidden traits | shoppers who stay away after a miss: strength 0.00; reaction to a discount: linear; weather reach -0.41; feels trends: True; lasting loss of traffic drawn: yes; new opening: no |
| Fate | closed for good on Wed 1 Jul 2026 |

**What a shoe retailer would say about this shop.** "166 people a day come in and 8 in 100 ask for anything. Then it is not a clothes shop, it is a corridor." 97% of requests for its most-wanted item were missed. Rent and wages were set as if it sold many times more, and the owner was drawn to take $8,180 a month from a shop selling under five items a day. It closed in under six months. On 1 May, 1,862 people walked in. Nothing in a real town does that to a shop like this without the owner knowing why.

### An ordinary day

- **Sun 1 Feb 2026.** 121 people came in. 13 items were asked for: 7 got the first choice, 2 took something else, 4 left without.
- Till: 10 items sold for $481, 1 of them at a discount. 2 returns, $127 refunded. Busiest hour: 4 shoppers who asked for something.
- Before opening: 5 deliveries with 14 units already on the shelf and in the system. 12 price tags were different from yesterday. 1 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: landlord $1,628, carrier $450, bank $114. Owner took $0. Bank at the end of the day: $12,418, still owed: $6,054.

### Its busiest day

- **Fri 1 May 2026.** 1,862 people came in. 158 items were asked for: 39 got the first choice, 6 took something else, 113 left without.
- Till: 46 items sold for $1,738, 25 of them at a discount. 1 return, $20 refunded. Busiest hour: 20 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 5 price tags were different from yesterday. 1 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: landlord $1,628, bank $79, suppliers $28, carrier $2. Owner took $0. Bank at the end of the day: $220, still owed: $5,547.

### A bad day (the day with the largest share of shoppers who asked and left with nothing)

- **Tue 30 Jun 2026.** 128 people came in. 12 items were asked for: 0 got the first choice, 0 took something else, 12 left without.
- Till: 0 items sold for $0, 0 of them at a discount. 0 returns, $0 refunded. Busiest hour: 3 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 3 price tags were different from yesterday. 1 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: suppliers $493. Owner took $0. Bank at the end of the day: $23, still owed: $8,712.

### An inventory shortage

- The most-missed item was **style-25 brown**: asked for 114 times as a first choice in the run, not given as asked 111 times (97%).
- Its worst size was `XS`: asked for 54 times, missed 53. The shelf was empty of it on 175 of 178 days, the longest stretch 161 days from Thu 22 Jan 2026.
- The owner ordered that size 1 times (1 units in all). 1 deliveries of it arrived (1 units), 0 units were cancelled. The supplier answered "none until a later date" 0 times. The order was put off for lack of money on 12 evenings.
- During that longest empty stretch 48 shoppers asked for it: 44 left with nothing, 3 took something else.

### A supplier problem

- Brands bought from: 26. The biggest, `supplier-389`, got 38 orders; 24 of the 26 that arrived were on time or early, 3 had units cancelled.
- The most painful late order: 4 units of `style-69/olive/M` from `supplier-354`, ordered Wed 7 Jan 2026, promised Thu 29 Jan 2026, arrived Sun 15 Feb 2026: **17 days late**. Between the promised day and the arrival 7 shoppers asked for that size and 7 did not get it.
- The largest order that never came: 21 units of `style-28/red/M` from `supplier-151`, ordered Wed 14 Jan 2026, promised Tue 20 Jan 2026, cancelled in full. In all, 52 order lines of this shop were cancelled without a single unit arriving.
- What the owner did about a late or cancelled order: waited, or cancelled it after a fixed number of days (18 for this owner), and re-ordered at the next review. There is no phone call, no substitute brand and no complaint in the run's tables.

### A cash crisis

- Bank balance on the first day: $25,266. Lowest point: $-62 on Fri 29 May 2026, with $4,484 of bills still owed that evening. Thirty days earlier it was $330. Thirty days later: $478.
- Days with nothing in the bank: 7. Order lines put off for lack of money over the run: 24,083 (on 148 evenings).
- What the owner tried, in order: Wed 8 Apr 2026 own pay begins.
- Bills paid late or never: suppliers: 97 (26 never paid, worst 25 days late); staff: 7 (5 never paid, worst 20 days late); landlord: 4 (3 never paid, worst 30 days late); bank: 2 (0 never paid, worst 1 days late); carrier: 1 (0 never paid, worst 1 days late).
- Over the whole run the owner took $23,840 out of the shop in 3 payments. **The shop closed for good on Wed 1 Jul 2026.**

### A seasonal transition

- New styles came into the range in 1 different months of the run: Apr 2026 20.
- The biggest arrival was around Thu 2 Apr 2026: 20 styles (235 sizes) launched within a week either side. 164 units of them were delivered over the run; 78 had sold within five weeks of the launch and 97 by the end. In the four weeks around that date the owner dropped 53 style-colours from the range.
- Autumn into winter, month by month (visitors / items sold / share sold at a discount): .

### A major purchasing decision

- The largest buying evening was Mon 5 Jan 2026: **130 order lines, 275 units, $7,138**, to 10 brands, promised between Thu 19 Mar 2026 and Thu 18 Jun 2026. The bank held $25,266 that evening.
- What came of it: 217 units arrived (the first on Thu 19 Mar 2026), 58 were cancelled. From the first arrival to the end of the run 97 items of those sizes were sold (this counts any unit of those sizes, not only the ones from this order). 72 units of those sizes were on the shelf on the shop's last day.
- How it is recorded: one order number per size, with nothing tying the lines to a brand together. The 130 lines covered 29 style-colours. 67 lines were for a single unit; the largest was for 7.

### A month

- **June 2026.** 5,308 visitors, 364 items asked for, 45 given as asked, 314 asked for and left without. 51 items sold for $1,754 (75% at a discount), 4 returns ($187). What the sold items had cost: $1,434.
- Buying: 0 order lines on 0 evenings (0 units, $0). 47 deliveries on 3 mornings (83 units). 86 price tags changed, 30 stock records checked, 0 of them corrected, 1 units stolen or damaged.
- Money out: suppliers $1,461, rent $0, wages $0, bank $22, freight $0, owner $0. Bank balance $8 at the start, $23 at the end.

### A year

- 5 January to 31 March 2026: 12,610 visitors, 534 items sold for $23,610, 586 asked and left without, 307 order lines, 219 deliveries, owner took $23,840, bank $25,266 to $12.
- April to June 2026: 15,865 visitors, 277 items sold for $10,473, 922 asked and left without, 9 order lines, 68 deliveries, owner took $0, bank $12 to $23.
- July to September 2026: 314 visitors, 4 items sold for $174, 13 asked and left without, 0 order lines, 0 deliveries, owner took $0, bank $12 to $12.
- October to December 2026: closed.
- **The year to Wed 1 Jul 2026 in all:** 28,789 visitors; 2,336 items asked for, 29% given as asked; 815 items sold; sales net of refunds $31,221; cost of the items sold $21,850; paid to suppliers $16,148, rent $4,883, wages $12,668, bank and card fees $394, freight $1,025; owner took $23,840; 316 order lines on 17 evenings; 287 deliveries on 44 mornings; 3,179 price tags changed; 1,197 stock records checked, 229 of them corrected; bank $25,266 at the start, $12 at the end.

## 8. `store-27`: cheap shoes, crowds, and almost no staff

| | |
| --- | --- |
| Trade, place | footwear, America/Los_Angeles, USD |
| Open | 10:00 to 19:00 every open day (9 hours) |
| Range | 29 styles at the start, 961 sizes on the list over the run, 5 brands ordered from |
| Shoppers | 169 visitors on an open day; 40% of visitors asked for something |
| Sales | $336,820 a year net of refunds, 54.4 items a day, average ticket $23, 27% of items returned |
| Stock | 6,719 units on the shelf on an average day (18 weeks of sales) |
| Rent and wages | $1,530 a month rent, about $762 a week in wages (which buys about 42 staff-hours a week at $18; the shop is open 63 hours a week) |
| Owner | means to take $2,250 a month (into stock); marks down after 33 days without a sale; looks back 30 days; reviews every 11 days |
| Hidden traits | shoppers who stay away after a miss: strength 0.51; reaction to a discount: threshold; weather reach +0.73; feels trends: False; lasting loss of traffic drawn: no; new opening: no |
| Fate | open on the last day |

**What a shoe retailer would say about this shop.** "Fifty-four pairs a day at $23 a pair, with 42 staff-hours a week in a shop open 63. On 17 December, 690 people. Who was on the till?" The yearly figures (about $337,000 of sales, wages at 10.5% of sales, rent at 5.6%) would pass any sanity check for a discount shoe shop. But 27% of pairs come back, which in a shop where people try shoes on is very high, and the shop took one or two new styles every two months. This is the audit's example of a plausible year made of impossible days.

### An ordinary day

- **Mon 12 Jan 2026.** 162 people came in. 57 items were asked for: 40 got the first choice, 3 took something else, 14 left without.
- Till: 39 items sold for $919, 0 of them at a discount. 0 returns, $0 refunded. Busiest hour: 15 shoppers who asked for something.
- Before opening: 9 deliveries with 11 units already on the shelf and in the system. 0 price tags were different from yesterday. 1 stock records were checked against the shelf, and 1 of them were wrong and put right.
- After closing: 9 orders placed (38 units, $618) to 1 brand. Bills paid: nothing. Owner took $0. Bank at the end of the day: $155,317, still owed: $223.

### Its busiest day

- **Thu 17 Dec 2026.** 690 people came in. 268 items were asked for: 186 got the first choice, 31 took something else, 51 left without.
- Till: 216 items sold for $5,113, 12 of them at a discount. 24 returns, $534 refunded. Busiest hour: 41 shoppers who asked for something.
- Before opening: 2 deliveries with 55 units already on the shelf and in the system. 2 price tags were different from yesterday. 2 stock records were checked against the shelf, and 2 of them were wrong and put right.
- After closing: 70 orders placed (738 units, $11,295) to 1 brand. Bills paid: suppliers $4,458. Owner took $0. Bank at the end of the day: $165,746, still owed: $11,812.

### A bad day (the day with the largest share of shoppers who asked and left with nothing)

- **Thu 9 Jul 2026.** 97 people came in. 46 items were asked for: 28 got the first choice, 1 took something else, 17 left without.
- Till: 28 items sold for $638, 0 of them at a discount. 5 returns, $165 refunded. Busiest hour: 9 shoppers who asked for something.
- Before opening: 1 delivery with 10 units already on the shelf and in the system. 1 price tags were different from yesterday. 0 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 6 orders placed (38 units, $713) to 1 brand. Bills paid: suppliers $4,040. Owner took $0. Bank at the end of the day: $155,983, still owed: $4,827.

### An inventory shortage

- The most-missed item was **style-36 grey**: asked for 2472 times as a first choice in the run, not given as asked 1002 times (41%).
- Its worst size was `9`: asked for 668 times, missed 289. The shelf was empty of it on 139 of 222 days, the longest stretch 67 days from Mon 22 Feb 2027.
- The owner ordered that size 10 times (492 units in all). 9 deliveries of it arrived (382 units), 110 units were cancelled. The supplier answered "none until a later date" 1 time. The order was put off for lack of money on 0 evenings.
- During that longest empty stretch 47 shoppers asked for it: 28 left with nothing, 18 took something else.

### A supplier problem

- Brands bought from: 5. The biggest, `supplier-151`, got 1890 orders; 1367 of the 1602 that arrived were on time or early, 253 had units cancelled.
- The most painful late order: 66 units of `style-39/blue/8` from `supplier-26`, ordered Sun 3 Jan 2027, promised Sat 9 Jan 2027, arrived Thu 4 Feb 2027: **26 days late**. Between the promised day and the arrival 0 shoppers asked for that size and 0 did not get it.
- The largest order that never came: 242 units of `style-23/green/9` from `supplier-26`, ordered Sun 20 Dec 2026, promised Sat 26 Dec 2026, cancelled in full. In all, 363 order lines of this shop were cancelled without a single unit arriving.
- What the owner did about a late or cancelled order: waited, or cancelled it after a fixed number of days (None for this owner), and re-ordered at the next review. There is no phone call, no substitute brand and no complaint in the run's tables.

### A cash crisis

- Bank balance on the first day: $151,917. Lowest point: $109,901 on Sat 13 Mar 2027, with $2,511 of bills still owed that evening. Thirty days earlier it was $121,656. Thirty days later: $118,602.
- **No cash crisis happened in this shop in this run.** The owner began no rescue effort and the bank never reached zero. Nothing is made up here to fill the gap.

### A seasonal transition

- New styles came into the range in 8 different months of the run: Jan 2026 2, Mar 2026 1, May 2026 2, Jul 2026 2, Sep 2026 2, Nov 2026 1, Jan 2027 2, Mar 2027 1.
- The biggest arrival was around Sun 20 Sep 2026: 2 styles (46 sizes) launched within a week either side. 2409 units of them were delivered over the run; 365 had sold within five weeks of the launch and 2290 by the end. In the four weeks around that date the owner dropped 7 style-colours from the range.
- Autumn into winter, month by month (visitors / items sold / share sold at a discount): Oct 2026 4,907 / 1,547 / 4%; Nov 2026 5,177 / 1,988 / 4%; Dec 2026 9,894 / 3,283 / 6%; Jan 2027 4,314 / 1,511 / 6%; Feb 2027 3,240 / 1,126 / 7%.

### A major purchasing decision

- The largest buying evening was Sat 26 Sep 2026: **7 order lines, 786 units, $16,875**, to 1 brand, promised between Mon 1 Feb 2027 and Mon 1 Feb 2027. The bank held $148,980 that evening.
- What came of it: 786 units arrived (the first on Mon 1 Feb 2027), 0 were cancelled. From the first arrival to the end of the run 23 items of those sizes were sold (this counts any unit of those sizes, not only the ones from this order). 755 units of those sizes were on the shelf on the shop's last day.
- How it is recorded: one order number per size, with nothing tying the lines to a brand together. The 7 lines covered 1 style-colours. 0 lines were for a single unit; the largest was for 222.

### A month

- **June 2026.** 3,401 visitors, 1,288 items asked for, 908 given as asked, 272 asked for and left without. 1,018 items sold for $24,248 (3% at a discount), 370 returns ($8,699). What the sold items had cost: $15,038.
- Buying: 94 order lines on 10 evenings (700 units, $9,360). 118 deliveries on 18 mornings (932 units). 29 price tags changed, 13 stock records checked, 13 of them corrected, 36 units stolen or damaged.
- Money out: suppliers $14,094, rent $1,658, wages $2,594, bank $1,191, freight $492, owner $2,250. Bank balance $165,040 at the start, $161,185 at the end.

### A year

- 5 January to 31 March 2026: 15,034 visitors, 4,901 items sold for $112,772, 1,047 asked and left without, 647 order lines, 454 deliveries, owner took $6,750, bank $151,917 to $175,407.
- April to June 2026: 14,265 visitors, 4,342 items sold for $97,058, 1,068 asked and left without, 462 order lines, 589 deliveries, owner took $6,750, bank $173,390 to $161,185.
- July to September 2026: 15,441 visitors, 4,894 items sold for $115,710, 1,144 asked and left without, 630 order lines, 706 deliveries, owner took $2,250, bank $158,960 to $152,840.
- October to December 2026: 19,978 visitors, 6,818 items sold for $163,888, 1,294 asked and left without, 668 order lines, 588 deliveries, owner took $6,750, bank $146,405 to $157,114.
- **The year to Thu 31 Dec 2026 in all:** 64,718 visitors; 25,546 items asked for, 73% given as asked; 20,955 items sold; sales net of refunds $361,790; cost of the items sold $303,866; paid to suppliers $263,593, rent $18,106, wages $34,492, bank and card fees $13,541, freight $5,194; owner took $22,500; 2,407 order lines on 169 evenings; 2,337 deliveries on 253 mornings; 1,928 price tags changed; 1,691 stock records checked, 907 of them corrected; bank $151,917 at the start, $157,114 at the end.

## 9. `store-30`: 242 styles and a permanent sale

| | |
| --- | --- |
| Trade, place | footwear, America/Los_Angeles, USD |
| Open | 10:00 to 18:00 every open day (8 hours), shut every Sun |
| Range | 242 styles at the start, 6,941 sizes on the list over the run, 8 brands ordered from |
| Shoppers | 128 visitors on an open day; 53% of visitors asked for something |
| Sales | $620,256 a year net of refunds, 51.5 items a day, average ticket $36, 8% of items returned |
| Stock | 20,326 units on the shelf on an average day (56 weeks of sales) |
| Rent and wages | $4,670 a month rent, about $4,107 a week in wages (which buys about 228 staff-hours a week at $18; the shop is open 56 hours a week) |
| Owner | means to take $10,790 a month (into stock); marks down after 24 days without a sale; looks back 17 days; reviews every 1 days |
| Hidden traits | shoppers who stay away after a miss: strength 0.67; reaction to a discount: threshold; weather reach +0.80; feels trends: True; lasting loss of traffic drawn: no; new opening: no |
| Fate | open on the last day |

**What a shoe retailer would say about this shop.** "242 styles, 56 weeks of stock, 63% of everything sold at a discount, and 78,000 price changes in sixteen months. That is a clearance outlet, and somebody is doing nothing all day but re-tagging." On two mornings three days apart, more than 4,200 tags were changed each time, at the instant of opening. Forty-two new styles arrived every quarter. The bank went from $197,310 to $1 by December. A retailer would say the owner is buying far too wide, and a real owner would have stopped. This one cannot: the range arrives by rule.

### An ordinary day

- **Sat 18 Jul 2026.** 111 people came in. 53 items were asked for: 47 got the first choice, 5 took something else, 1 left without.
- Till: 52 items sold for $1,981, 26 of them at a discount. 2 returns, $45 refunded. Busiest hour: 11 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 87 price tags were different from yesterday. 2 stock records were checked against the shelf, and 2 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: suppliers $5,810. Owner took $0. Bank at the end of the day: $67,323, still owed: $55,259.

### Its busiest day

- **Wed 12 Aug 2026.** 772 people came in. 448 items were asked for: 362 got the first choice, 45 took something else, 41 left without.
- Till: 405 items sold for $13,127, 405 of them at a discount. 7 returns, $290 refunded. Busiest hour: 60 shoppers who asked for something.
- Before opening: 4 deliveries with 16 units already on the shelf and in the system. 28 price tags were different from yesterday. 10 stock records were checked against the shelf, and 10 of them were wrong and put right.
- After closing: 19 orders placed (206 units, $4,905) to 2 brands. Bills paid: nothing. Owner took $0. Bank at the end of the day: $85,280, still owed: $44,790.

### A bad day (the day with the largest share of shoppers who asked and left with nothing)

- **Mon 5 Apr 2027.** 152 people came in. 74 items were asked for: 44 got the first choice, 9 took something else, 21 left without.
- Till: 53 items sold for $1,936, 32 of them at a discount. 0 returns, $0 refunded. Busiest hour: 15 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 9 price tags were different from yesterday. 1 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 0 orders placed (0 units, $0) to 0 brands. Bills paid: suppliers $548. Owner took $0. Bank at the end of the day: $2,718, still owed: $30,320.

### An inventory shortage

- The most-missed item was **style-155 pink**: asked for 400 times as a first choice in the run, not given as asked 120 times (30%).
- Its worst size was `6`: asked for 98 times, missed 45. The shelf was empty of it on 205 of 480 days, the longest stretch 161 days from Fri 20 Nov 2026.
- The owner ordered that size 4 times (51 units in all). 4 deliveries of it arrived (51 units), 0 units were cancelled. The supplier answered "none until a later date" 0 times. The order was put off for lack of money on 3 evenings.
- During that longest empty stretch 31 shoppers asked for it: 18 left with nothing, 12 took something else.

### A supplier problem

- Brands bought from: 8. The biggest, `supplier-32`, got 1215 orders; 755 of the 1070 that arrived were on time or early, 149 had units cancelled.
- The most painful late order: 36 units of `style-134/navy/9` from `supplier-22`, ordered Tue 5 May 2026, promised Fri 12 Jun 2026, arrived Wed 8 Jul 2026: **26 days late**. Between the promised day and the arrival 2 shoppers asked for that size and 0 did not get it.
- The largest order that never came: 44 units of `style-226/brown/12` from `supplier-383`, ordered Wed 22 Apr 2026, promised Wed 3 Jun 2026, cancelled in full. In all, 573 order lines of this shop were cancelled without a single unit arriving.
- What the owner did about a late or cancelled order: waited, or cancelled it after a fixed number of days (28 for this owner), and re-ordered at the next review. There is no phone call, no substitute brand and no complaint in the run's tables.

### A cash crisis

- Bank balance on the first day: $197,310. Lowest point: $1 on Fri 4 Dec 2026, with $28,503 of bills still owed that evening. Thirty days earlier it was $12,511. Thirty days later: $2,279.
- Days with nothing in the bank: 0. Order lines put off for lack of money over the run: 1,105 (on 80 evenings).
- What the owner tried, in order: Wed 20 May 2026 sale begins; Mon 13 Jul 2026 light season begins; Sat 5 Sep 2026 light season ends; Thu 29 Oct 2026 freeze begins; Tue 22 Dec 2026 win back begins; Sun 14 Feb 2027 sale begins; Fri 9 Apr 2027 light season begins.
- Bills paid late or never: suppliers: 323 (50 never paid, worst 33 days late); staff: 6 (2 never paid, worst 25 days late); landlord: 3 (0 never paid, worst 27 days late); events: 2 (0 never paid, worst 2 days late); bank: 1 (0 never paid, worst 1 days late).
- Over the whole run the owner took $32,370 out of the shop in 3 payments. The shop was still open on the last day.

### A seasonal transition

- New styles came into the range in 5 different months of the run: Mar 2026 42, Jun 2026 42, Sep 2026 41, Dec 2026 42, Mar 2027 42.
- The biggest arrival was around Fri 20 Mar 2026: 42 styles (666 sizes) launched within a week either side. 5026 units of them were delivered over the run; 414 had sold within five weeks of the launch and 2739 by the end. In the four weeks around that date the owner dropped 110 style-colours from the range.
- Autumn into winter, month by month (visitors / items sold / share sold at a discount): Oct 2026 2,592 / 1,309 / 47%; Nov 2026 2,399 / 1,238 / 62%; Dec 2026 2,636 / 1,300 / 59%; Jan 2027 3,567 / 1,741 / 83%; Feb 2027 1,784 / 869 / 81%.

### A major purchasing decision

- The largest buying evening was Fri 4 Sep 2026: **271 order lines, 1,656 units, $36,173**, to 3 brands, promised between Mon 7 Sep 2026 and Sat 17 Oct 2026. The bank held $111,250 that evening.
- What came of it: 1,602 units arrived (the first on Sun 6 Sep 2026), 54 were cancelled. From the first arrival to the end of the run 1,250 items of those sizes were sold (this counts any unit of those sizes, not only the ones from this order). 1,167 units of those sizes were on the shelf on the shop's last day.
- How it is recorded: one order number per size, with nothing tying the lines to a brand together. The 271 lines covered 88 style-colours. 6 lines were for a single unit; the largest was for 20.

### A month

- **June 2026.** 2,316 visitors, 1,150 items asked for, 927 given as asked, 104 asked for and left without. 1,057 items sold for $39,850 (42% at a discount), 126 returns ($4,516). What the sold items had cost: $22,711.
- Buying: 645 order lines on 20 evenings (3,653 units, $77,361). 887 deliveries on 29 mornings (4,243 units). 878 price tags changed, 71 stock records checked, 59 of them corrected, 0 units stolen or damaged.
- Money out: suppliers $84,755, rent $4,670, wages $14,604, bank $997, freight $1,187, owner $0. Bank balance $140,313 at the start, $75,250 at the end.

### A year

- 5 January to 31 March 2026: 8,989 visitors, 3,967 items sold for $161,211, 322 asked and left without, 1,837 order lines, 1,591 deliveries, owner took $32,370, bank $197,310 to $163,365.
- April to June 2026: 11,002 visitors, 5,089 items sold for $182,440, 393 asked and left without, 1,638 order lines, 1,516 deliveries, owner took $0, bank $157,961 to $75,250.
- July to September 2026: 14,553 visitors, 7,332 items sold for $257,165, 551 asked and left without, 1,754 order lines, 1,899 deliveries, owner took $0, bank $66,988 to $59,489.
- October to December 2026: 7,627 visitors, 3,847 items sold for $136,902, 334 asked and left without, 161 order lines, 409 deliveries, owner took $0, bank $49,210 to $476.
- **The year to Thu 31 Dec 2026 in all:** 42,171 visitors; 21,845 items asked for, 83% given as asked; 20,235 items sold; sales net of refunds $680,936; cost of the items sold $439,852; paid to suppliers $588,492, rent $51,370, wages $180,702, bank and card fees $10,659, freight $25,718; owner took $32,370; 5,390 order lines on 204 evenings; 5,415 deliveries on 289 mornings; 59,528 price tags changed; 6,499 stock records checked, 4,264 of them corrected; bank $197,310 at the start, $476 at the end.

## 10. `store-3000023`: expensive shoes and $1.8M of stock

| | |
| --- | --- |
| Trade, place | footwear, America/Toronto, CAD |
| Open | 10:00 to 19:00 every open day (9 hours) |
| Range | 84 styles at the start, 2,337 sizes on the list over the run, 1 brands ordered from |
| Shoppers | 146 visitors on an open day; 51% of visitors asked for something |
| Sales | $3,245,599 a year net of refunds, 62.7 items a day, average ticket $220, 35% of items returned |
| Stock | 22,169 units on the shelf on an average day (51 weeks of sales) |
| Rent and wages | $33,060 a month rent, about $9,679 a week in wages (which buys about 538 staff-hours a week at $18; the shop is open 63 hours a week) |
| Owner | means to take $1,080 a month (as it comes); marks down after 46 days without a sale; looks back 52 days; reviews every 14 days |
| Hidden traits | shoppers who stay away after a miss: strength 0.00; reaction to a discount: threshold; weather reach +0.38; feels trends: True; lasting loss of traffic drawn: no; new opening: yes |
| Fate | open on the last day |

**What a shoe retailer would say about this shop.** "Shoes at $220, 35% of them coming back, $1.8 million of stock at cost and three quarters of it dead. I would be bankrupt." In the simulator this shop is fine: nothing is charged for holding stock, so 51 weeks of it costs nothing, and it ends the run with more cash than it started. On the first evening the owner placed one order with its one brand: 3,432 pairs across 190 sizes, $237,460. Nine or ten new styles arrived every two months, evenly round the year, with no spring or fall. This is the shop that best shows why the simulator cannot be used to judge deadstock advice.

### An ordinary day

- **Fri 27 Feb 2026.** 135 people came in. 61 items were asked for: 45 got the first choice, 7 took something else, 9 left without.
- Till: 51 items sold for $9,485, 51 of them at a discount. 16 returns, $3,152 refunded. Busiest hour: 9 shoppers who asked for something.
- Before opening: 0 deliveries with 0 units already on the shelf and in the system. 996 price tags were different from yesterday. 1 stock records were checked against the shelf, and 1 of them were wrong and put right.
- After closing: 5 orders placed (20 units, $1,066) to 1 brand. Bills paid: suppliers $1,736. Owner took $0. Bank at the end of the day: $350,341, still owed: $12,988.

### Its busiest day

- **Mon 7 Sep 2026.** 668 people came in. 347 items were asked for: 239 got the first choice, 30 took something else, 78 left without.
- Till: 261 items sold for $59,342, 8 of them at a discount. 29 returns, $6,854 refunded. Busiest hour: 46 shoppers who asked for something.
- Before opening: 16 deliveries with 272 units already on the shelf and in the system. 7 price tags were different from yesterday. 3 stock records were checked against the shelf, and 2 of them were wrong and put right.
- After closing: 13 orders placed (164 units, $11,548) to 1 brand. Bills paid: nothing. Owner took $0. Bank at the end of the day: $777,541, still owed: $91,773.

### A bad day (the day with the largest share of shoppers who asked and left with nothing)

- **Wed 29 Apr 2026.** 137 people came in. 65 items were asked for: 30 got the first choice, 4 took something else, 31 left without.
- Till: 33 items sold for $6,054, 4 of them at a discount. 19 returns, $3,857 refunded. Busiest hour: 13 shoppers who asked for something.
- Before opening: 1 delivery with 0 units already on the shelf and in the system. 0 price tags were different from yesterday. 2 stock records were checked against the shelf, and 0 of them were wrong and put right.
- After closing: 10 orders placed (128 units, $10,421) to 1 brand. Bills paid: staff $19,237, suppliers $1,035. Owner took $0. Bank at the end of the day: $333,804, still owed: $28,036.

### An inventory shortage

- The most-missed item was **style-101 olive**: asked for 7622 times as a first choice in the run, not given as asked 1177 times (15%).
- Its worst size was `7`: asked for 2117 times, missed 364. The shelf was empty of it on 65 of 375 days, the longest stretch 21 days from Sat 9 May 2026.
- The owner ordered that size 38 times (1720 units in all). 34 deliveries of it arrived (1600 units), 88 units were cancelled. The supplier answered "none until a later date" 2 times. The order was put off for lack of money on 0 evenings.
- During that longest empty stretch 151 shoppers asked for it: 97 left with nothing, 47 took something else.

### A supplier problem

- Brands bought from: 1. The biggest, `supplier-237`, got 3417 orders; 2110 of the 2718 that arrived were on time or early, 370 had units cancelled.
- The most painful late order: 88 units of `style-49/cream/9` from `supplier-237`, ordered Mon 14 Dec 2026, promised Sun 20 Dec 2026, arrived Wed 30 Dec 2026: **10 days late**. Between the promised day and the arrival 38 shoppers asked for that size and 35 did not get it.
- The largest order that never came: 80 units of `style-101/olive/9` from `supplier-237`, ordered Thu 27 Aug 2026, promised Wed 2 Sep 2026, cancelled in full. In all, 362 order lines of this shop were cancelled without a single unit arriving.
- What the owner did about a late or cancelled order: waited, or cancelled it after a fixed number of days (15 for this owner), and re-ordered at the next review. There is no phone call, no substitute brand and no complaint in the run's tables.

### A cash crisis

- Bank balance on the first day: $386,455. Lowest point: $298,858 on Fri 1 May 2026, with $32,335 of bills still owed that evening. Thirty days earlier it was $367,271. Thirty days later: $441,847.
- **No cash crisis happened in this shop in this run.** The owner began no rescue effort and the bank never reached zero. Nothing is made up here to fill the gap.

### A seasonal transition

- New styles came into the range in 8 different months of the run: Feb 2026 9, Apr 2026 9, Jun 2026 9, Aug 2026 10, Oct 2026 9, Dec 2026 9, Feb 2027 9, Apr 2027 9.
- The biggest arrival was around Wed 19 Aug 2026: 10 styles (165 sizes) launched within a week either side. 2290 units of them were delivered over the run; 708 had sold within five weeks of the launch and 1811 by the end. In the four weeks around that date the owner dropped 0 style-colours from the range.
- Autumn into winter, month by month (visitors / items sold / share sold at a discount): Oct 2026 3,799 / 1,900 / 3%; Nov 2026 4,619 / 2,187 / 4%; Dec 2026 5,834 / 2,547 / 47%; Jan 2027 3,945 / 1,917 / 5%; Feb 2027 2,455 / 1,296 / 6%.

### A major purchasing decision

- The largest buying evening was Mon 5 Jan 2026: **190 order lines, 3,432 units, $237,460**, to 1 brand, promised between Sun 11 Jan 2026 and Sat 6 Jun 2026. The bank held $386,455 that evening.
- What came of it: 3,361 units arrived (the first on Sun 11 Jan 2026), 72 were cancelled. From the first arrival to the end of the run 4,003 items of those sizes were sold (this counts any unit of those sizes, not only the ones from this order). 3,475 units of those sizes were on the shelf on the shop's last day.
- How it is recorded: one order number per size, with nothing tying the lines to a brand together. The 190 lines covered 35 style-colours. 0 lines were for a single unit; the largest was for 24.

### A month

- **June 2026.** 3,874 visitors, 1,856 items asked for, 1,550 given as asked, 201 asked for and left without. 1,667 items sold for $371,420 (3% at a discount), 601 returns ($133,184). What the sold items had cost: $117,592.
- Buying: 184 order lines on 29 evenings (2,332 units, $163,566). 236 deliveries on 27 mornings (2,576 units). 83 price tags changed, 73 stock records checked, 29 of them corrected, 0 units stolen or damaged.
- Money out: suppliers $177,944, rent $33,060, wages $40,403, bank $11,109, freight $0, owner $0. Bank balance $405,661 at the start, $417,566 at the end.

### A year

- 5 January to 31 March 2026: 7,600 visitors, 2,728 items sold for $574,096, 608 asked and left without, 698 order lines, 368 deliveries, owner took $1,453, bank $386,455 to $423,243.
- April to June 2026: 13,121 visitors, 4,930 items sold for $1,031,138, 1,172 asked and left without, 490 order lines, 583 deliveries, owner took $5,350, bank $367,271 to $417,566.
- July to September 2026: 20,475 visitors, 8,939 items sold for $2,044,730, 1,409 asked and left without, 838 order lines, 772 deliveries, owner took $5,581, bank $413,879 to $801,581.
- October to December 2026: 14,252 visitors, 6,634 items sold for $1,428,497, 1,010 asked and left without, 596 order lines, 642 deliveries, owner took $7,206, bank $741,472 to $904,989.
- **The year to Thu 31 Dec 2026 in all:** 55,448 visitors; 27,462 items asked for, 78% given as asked; 23,231 items sold; sales net of refunds $3,284,417; cost of the items sold $1,611,128; paid to suppliers $1,746,952, rent $363,660, wages $503,876, bank and card fees $125,058, freight $0; owner took $19,589; 2,622 order lines on 346 evenings; 2,365 deliveries on 296 mornings; 13,408 price tags changed; 1,976 stock records checked, 404 of them corrected; bank $386,455 at the start, $904,989 at the end.

