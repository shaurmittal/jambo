# Fifteen points of view, and what I expect a simulator to miss

**Agent 2, simulator reality audit. Written Dec 30, 2026, before opening any simulator code, design document or other agent's findings.** This is part 2 of the independent picture. Part 1 is `01-independent-reality.md`.

## Read this first

**Nobody was interviewed.** The brief asked me to imagine talking to fifteen kinds of people around a shop. Everything below is what I *expect* each of them would say, worked out from how the job is done and from the sources in part 1. Each line is a hypothesis to put to a real person. Where a line rests on a source from part 1, the line number (R-…) is given. Where it does not, it is my reasoning alone.

The point of this file is to surface the everyday things an engineer building a simulator would not think to include.

Each item has an ID (V-…) so the gap analysis can refer to it.

---

## 1. The owner with 25 years behind them

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-001 | "I know what sells in my shop. I do not need a report. I need to know what I have forgotten." Their knowledge of regulars, sizes and brands is real and unrecorded. | R-036 |
| V-002 | "I buy the same core styles from the same four reps every season and change the colours." Most of the order is last year's order. | R-024, R-033 |
| V-003 | "The rep and I have done business for twenty years. If I am stuck with something he takes it back or gives me a deal on the next order." Favours are traded across years and are never on an invoice. | R-170 |
| V-004 | "I never mark down the brand that polices its prices. I put it in the back and bring it out next year." Carry-over (the trade calls it pack and hold) is an alternative to marking down. | R-171, R-284 |
| V-005 | "I pay the brands I cannot live without first." Payment order follows dependence. | R-216 |
| V-006 | "I own the building" or "my lease is from 2009." Old shops often have costs a new shop could never get. | Reasoning |
| V-007 | "I stopped carrying kids' shoes when the chain opened." Whole categories are added and dropped over the years. | R-280 |
| V-008 | "My best customer is the one who was fitted here as a child." | R-081 |
| V-009 | "I am tired, and nobody wants to take over." | R-034, R-286 |

## 2. The owner who opened last year

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-010 | "The brands I wanted would not open an account for me." New shops start with second-choice brands. | R-166, R-125 |
| V-011 | "I had to pay up front. Nobody gave me terms until I had a year of history." Credit is earned. | R-169 |
| V-012 | "I bought far too much of what I liked." The opening order is the biggest and worst-informed buy the shop ever makes. | R-025, R-030 |
| V-013 | "I had no idea which sizes sell here." The first year is spent learning the local size mix. | R-102 |
| V-014 | "Some weeks nobody came in." Footfall builds over years, not weeks. | R-091 |
| V-015 | "My savings are in the stockroom." The opening stock is the owner's capital, and the first loan is personally guaranteed. | R-223 |
| V-016 | "I do everything myself: buy, sell, sweep, books, social media." | R-020 |

## 3. The owner in financial trouble

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-020 | "I have plenty of stock and no money." The stock is the wrong stock: end sizes and last year's colours. | R-141, R-142 |
| V-021 | "Two brands have me on hold until I pay." New goods stop from exactly the brands that sell. | R-169 |
| V-022 | "I am buying closeouts and whatever anyone will ship me." The mix on the shelves drifts toward what is available, not what customers want. | R-150 |
| V-023 | "I ran a big sale to make payroll." Markdowns are driven by the date rent is due, not by the age of the stock. | Reasoning |
| V-024 | "I took an advance against my card sales. They take a cut every day." | R-215 |
| V-025 | "I am behind on the sales tax." | R-218 |
| V-026 | "I have not taken a wage since March." | R-023 |
| V-027 | "I cut Tuesday hours and let the part-timer go." Costs are cut in ways that cut sales. | R-265 |
| V-028 | "I cannot close. I signed for the lease myself." | R-223 |
| V-029 | "I stopped opening the statements." Avoidance, not ignorance. | Reasoning |

## 4. The owner doing very well

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-030 | "I count my best sellers every Monday and fill in every Tuesday." Routine, not brilliance. | R-068 |
| V-031 | "I take every early-payment discount." | R-217 |
| V-032 | "I mark down on a schedule and I do not argue with it." | R-026 |
| V-033 | "The brands call me first when they have something special, or a cancellation from someone else to place." Good accounts are offered deals nobody else sees. | R-266 |
| V-034 | "My manager has been with me twelve years." Low staff turnover is a cause of success as well as a result. | R-041 |
| V-035 | "I am opening a second shop" or "I bought a competitor when he retired." | R-285 |
| V-036 | "I walked away from a brand that was a fifth of my sales because they undercut me online." | R-028, R-125 |

## 5. The shop manager

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-040 | "The owner buys. I get to deal with what arrives." The person who knows what customers ask for is often not the person who orders. | Reasoning |
| V-041 | "I keep a notebook of what people asked for that we did not have. Nobody reads it." | R-108 |
| V-042 | "When the owner is away I am not allowed to mark down or re-order." Decisions stop when the owner leaves. | R-022 |
| V-043 | "I do the rota around exams, second jobs and who is not speaking to whom." | R-051 |
| V-044 | "Saturday I had two people and forty customers at once." | R-045 |
| V-045 | "I have asked for the size labels on the stockroom shelves for a year." Small fixes that would help never get done. | Reasoning |

## 6. The experienced salesperson

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-050 | "I never bring out one pair. I bring three: what they asked for, the half size up, and something they did not ask for." This is how missing sizes get converted and how second pairs get sold. | R-052, R-082 |
| V-051 | "If we are out of the 9, I say this other one fits the same." Substitution is driven by the seller, toward what is in stock. | R-082 |
| V-052 | "I sell what I am paid a bonus on this month." | R-043, R-044 |
| V-053 | "I have customers who only buy from me. They ask when I am working." Sales follow the person, and leave with them. | R-081 |
| V-054 | "I know which boxes are wrong in the back. I just know." Knowledge of record errors lives in heads. | R-143 |
| V-055 | "I will hold a pair behind the counter for a regular until payday." | R-070 |

## 7. The new hire

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-060 | "I could not find it, so I told them we were out." Stock that exists is reported as missing. | R-111 |
| V-061 | "I scanned the box. The box was the wrong one." | R-241 |
| V-062 | "Nobody showed me how to do an exchange on the till, so I did a refund and a new sale" or did nothing. | R-243 |
| V-063 | "I put the shoes back where there was space." | R-065, R-066 |
| V-064 | "I did not know I could offer to order it in." | R-084 |
| V-065 | "I was on my own on my third shift." | R-051 |

## 8. The person on the till

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-070 | "The tag would not scan so I used the miscellaneous button and typed the price." | R-241 |
| V-071 | "The drawer was eleven dollars short. We wrote it down." | R-067 |
| V-072 | "A customer talked me into the sale price a day early." | R-050 |
| V-073 | "The card machine went down for an hour. We wrote sales on paper and keyed them in later, most of them." Sales entered late, with the wrong time, or not at all. | Reasoning |
| V-074 | "I rang the gift card as a sale." | R-220 |
| V-075 | "Someone returned shoes they had clearly worn. The owner said take them." | R-090 |
| V-076 | "We took back a pair without a receipt for store credit." | R-243 |

## 9. The person in the stockroom

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-080 | "Six cartons came on Friday afternoon. I got to them Tuesday." | R-062 |
| V-081 | "The packing slip said 24 pairs. I counted 22. I did not tell anyone." | R-063 |
| V-082 | "When the shelves are full I stack on the floor and on top. Then nobody can find anything." Over-buying causes lost stock. | R-005, R-144 |
| V-083 | "We keep last season's boots on the top shelf at the back." Stock in places nobody looks. | R-284 |
| V-084 | "I found a box of sandals in March that came in the July before." | R-143 |
| V-085 | "The supplier sent the wrong colour. It is still here waiting for a return label." Goods in limbo: not ours to sell, not gone. | R-175 |

## 10. The supplier's sales rep

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-090 | "I have a number to hit each season. Near the deadline I will give extra discount, extra dating or a swap to get the order." Deals are best when the rep is short of target. | R-170 |
| V-091 | "I write the order for most of my small accounts. They sign it." | R-170 |
| V-092 | "I put my best accounts at the front when stock is short." | R-162 |
| V-093 | "I can get you this hot style, but you need to take the rest of the line too." Tying: the wanted goods come with unwanted goods. | Reasoning |
| V-094 | "If you pass on this season, I cannot promise your territory stays yours." Some brands limit how many shops in a town may carry them. | Reasoning |
| V-095 | "I told credit to release your order. They would not." The rep and the supplier's credit office are different people with different aims. | R-169 |
| V-096 | "I cover four states. I see you twice a year." | R-033 |
| V-097 | "I get paid on what ships, not what you sell." The rep's interest ends at the stockroom door. | Reasoning |

## 11. The wholesale distributor

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-100 | "We make what was pre-booked plus a little. If you did not book, we probably do not have it." | R-162, R-163 |
| V-101 | "Core styles we keep in stock all year. Fashion we do not." | R-151 |
| V-102 | "Small accounts cost us more to serve than they make." Hence minimums and cut-offs. | R-166 |
| V-103 | "Late payers go on hold automatically at 30 days over." A rule in a system, not a judgement. | R-169 |
| V-104 | "At season end we offer the leftovers cheap to accounts in good standing." | R-150, R-266 |
| V-105 | "When the factory is late, the big accounts get shipped first." | R-124 |
| V-106 | "Our prices went up on the first of the month. Orders already confirmed kept the old price" or did not. | R-177 |

## 12. The accountant

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-110 | "I see the books once a month at best, and once a year for many clients." | R-224 |
| V-111 | "The stock figure on the tax return is whatever the owner tells me." The official stock value is an estimate, and it sets the reported profit. | R-068 |
| V-112 | "Nobody writes old stock down. It sits on the books at cost for years." Profit is overstated until the day it is cleared. | R-147 |
| V-113 | "The owner's car, phone and health insurance are in the business." Costs are mixed. | R-221 |
| V-114 | "They are profitable on paper and overdrawn at the bank." Profit and cash tell opposite stories. | R-213 |
| V-115 | "The sales tax and payroll tax are the ones that close a business. The state does not wait." | R-218 |

## 13. The regular customer

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-120 | "I buy the same shoe every time. I just ask for it." | R-081 |
| V-121 | "They changed the model and the new one does not fit me." A loyal buyer is lost by the brand, not the shop. | R-106 |
| V-122 | "They did not have my size so they ordered it. I came back the next week." A sale that looks like next week's demand. | R-084 |
| V-123 | "I bring the children every August." | R-103 |
| V-124 | "I would rather pay a bit more there. But not forty dollars more." | R-085 |
| V-125 | "I go when I get the postcard about the sale." | R-088 |

## 14. The unhappy customer

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-130 | "I waited fifteen minutes and nobody served me, so I left." | R-045 |
| V-131 | "They never have my size." Said after two visits. They do not come a third time. | R-092 |
| V-132 | "The website said they had it." Where a shop shows stock online, record errors become broken promises. | R-143 |
| V-133 | "They would not take them back." Or: "They took them back but only for store credit." | R-089 |
| V-134 | "It was cheaper on the brand's own site." | R-085 |
| V-135 | "I told my running club." | R-091 |

## 15. The loss-prevention specialist

| ID | What I expect they would say | Rests on |
| --- | --- | --- |
| V-140 | "Most of what small shops call theft is paperwork: goods never received, sales rung wrong." | R-145 |
| V-141 | "Staff theft is usually one person over months, found by accident." | R-049 |
| V-142 | "Watch refunds, voids and no-sale drawer openings by person." Patterns show up per member of staff. | R-049 |
| V-143 | "Shoplifters wear the new pair out and leave the old pair in the box." The box is still on the shelf and still counted. | R-146 |
| V-144 | "Loss goes up at Christmas with the temporary staff and the crowds." | R-144 |
| V-145 | "The owner's nephew is the hardest case." Family and long-trusted staff are not checked. | R-035 |
| V-146 | "Returns fraud: bought on sale elsewhere, returned here at full price; or stolen and returned for credit." | R-089 |

---

## 16. Things I think nobody has asked about

These came out of working through the fifteen viewpoints. I have not seen them on the founders' list of areas (A to P in the brief). They are hypotheses.

| ID | The thing | Why it could matter to Jambo |
| --- | --- | --- |
| U-01 | **Demand the shop hears and never records.** "Do you have this in a wide?" at the counter. Jambo's own pitch is capturing this, so a simulator that cannot produce it cannot test that part of the product. | Central to the product. |
| U-02 | **The sale saved by ordering in.** A missing size becomes a sale a week later, at a thin margin, through a side door. In the data it looks like low demand on the day and odd demand a week on. | Distorts lost-sales estimates. |
| U-03 | **Stock that is present and not for sale:** holds, layaways, special orders awaiting pickup, display singles, mis-mates, defectives awaiting return, cartons not yet received in. | Counting pairs overstates what can be sold. |
| U-04 | **The supplier decides what the shop gets:** rationing of hot styles, pre-set size packs, minimums, tying. The shop's order is a request. | A re-order recommendation that cannot be filled is useless. |
| U-05 | **Price floors set by brands.** The shop may not advertise a markdown on some brands at all. | A markdown recommendation may be forbidden. |
| U-06 | **Carry-over as an alternative to markdown.** Put it away and bring it out next year. | "Dead stock" for a core style is not dead. |
| U-07 | **The model change.** The 14 becomes the 15; the old one is discounted everywhere at once and its history stops. | Per-item history is short and broken by design. |
| U-08 | **The rep's quota and the trade-show discount** shape when and how much is bought. | Buying is not a response to stock levels alone. |
| U-09 | **Two prices for the same pair:** old cost and new cost after a price rise or tariff. | Margin by item moves with no change in the shop. |
| U-10 | **The owner's own money** moving in and out of the business. | Cash balance does not reflect trading alone. |
| U-11 | **Sales tax, gift cards and store credit** as cash that is not income. | Cash looks healthier than it is. |
| U-12 | **Even exchanges** (swap a 9 for a 9.5) that change two stock levels and are often not rung. | A steady source of record error tied to returns. |
| U-13 | **The count as an event.** A yearly count produces a one-day jump in every record. | A model must not read the jump as sales or theft. |
| U-14 | **Hours and closures** as the cause of zero-sales days: Sundays, holidays, a funeral, a burst pipe. | Zeros have different meanings. |
| U-15 | **Staff identity in the sales:** who was on shift changes basket size, conversion, error rate and what was recommended. | A hidden driver that changes when one person leaves. |
| U-16 | **The second shop.** Stock, staff and cash move between sister shops informally. | One shop's data is incomplete without the other. |
| U-17 | **Other selling channels** drawing on the same stock: a website, a marketplace, a pop-up at a race. | Stock leaves with no shop sale. |
| U-18 | **The wind-down.** A shop heading for closure or retirement behaves by different rules for its last year. | Should not be learned from as normal behaviour. |
| U-19 | **Correlated shops.** Shops in the same town share weather, school dates and paydays; shops carrying the same brand share its shortages and price rises. | Many shops are not many independent tests. |
| U-20 | **The owner's response to advice.** A real owner ignores, delays, half-follows or misapplies a recommendation, and trusts it less after one bad call. | Any test of Jambo that assumes advice is followed exactly overstates its value. |
| U-21 | **Seasonal goods ordered before the weather is known.** The boot order is placed in spring for an autumn nobody can forecast. | Limits how good any forecast can be; the honest answer is a range. |
| U-22 | **Size and width mix is local.** A shop near a hospital, a college or a retirement community sells a different curve. | A national curve mis-sizes every order. |
| U-23 | **The record is least reliable when it matters most:** peak weeks, new staff, full stockroom. | Errors are correlated with demand, not noise around it. |
| U-24 | **Returned goods are not the goods that were sold:** worn, re-boxed, wrong box, no tag. | Returns should not restore stock one for one. |
| U-25 | **What the owner can actually see.** No footfall counter, books a month late, stock by eye. | A system given true demand or true stock is being tested on information no shop has. |

---

## 17. What I expect to find wrong in a simulator, written down before looking

A simulator is built by engineers, in code, under time pressure. Knowing only that, and not having seen this one, these are my predictions. Writing them first keeps me honest: after reading the code I will mark each one right or wrong.

| ID | Prediction |
| --- | --- |
| P-01 | Demand will be drawn from a smooth formula (a base rate times a season factor times a day-of-week factor, plus random noise), and so will be more regular than a real shop's. |
| P-02 | Customers will not be people. There will be no regular who comes back, no family buying four pairs, no one who stops coming after being let down. |
| P-03 | Staff will not be people either, or will be a head-count with no differences between them. |
| P-04 | The owner will follow a rule and will follow it the same way every time. Any "personality" will be a few fixed numbers set at the start. |
| P-05 | Stock on the record and stock on the shelf will be the same number, or will differ only by a random trickle unrelated to how busy or disorganised the shop is. |
| P-06 | Suppliers will deliver what was ordered, in the sizes ordered, after a lead time that varies a little. Rationing, pre-set packs, minimums and tying will be missing or thin. |
| P-07 | Pre-season buying, six months ahead with no sales history, will be missing or simplified; ordering will look like steady re-ordering against stock levels. |
| P-08 | Brand price floors will be absent. Any item can be marked down at any time. |
| P-09 | A missing size will be a clean lost sale or a clean switch, with no "order it in", no seller steering, and no later loss of the customer. |
| P-10 | Returns will put a perfect pair back into stock, if returns exist at all. |
| P-11 | Money will be simpler than life: no sales tax held, no card delay, no gift cards, no owner's money in and out, no personal guarantee keeping a dead shop open. |
| P-12 | Shops in the same run will be independent of each other. No shared town, weather or brand shortage. |
| P-13 | Receiving will be instant: goods are for sale the moment they arrive. |
| P-14 | Time and labour will not limit anything. A shop can receive, count, re-price and serve without any of them crowding out the others. |
| P-15 | The model will hold a "true demand" number, and something downstream will be able to see it or be scored against it in a way a real shop never could be. |
| P-16 | Closures will happen by a threshold (cash below zero) and not by the slow, human way real shops end. |
| P-17 | Things will reset: a new year or a new season will start cleaner than a real one, without last year's leftovers, debts and grudges. |
| P-18 | The parameters for small shops (loss, record error, conversion, rent share) will be engineering judgement or scaled-down chain figures, because nobody publishes small-shop numbers. |
| P-19 | Recommendations, where the simulator can take them, will be carried out exactly and at once. |
| P-20 | The rare, large, shop-changing events (losing a brand, a street closure, the best seller quitting, a tariff) will be missing or will be small random bumps. |
