# 05. Daily store operations

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on.

## The short answer

A simulated shop has a till, a shelf, a stock record, a bank account and an owner who acts twice a day. It has no people working in it, no clock for work, and no physical space. **Time, labour and operational capacity do not constrain anything a simulated shop does.** Every task that takes a real shop minutes or hours happens in zero time and never fails for lack of hands.

This matters most for two of Jambo's planned outputs: hourly traffic for staffing (there is nothing in the simulator a staffing decision could change) and any evaluation that assumes a recommendation, once approved, is carried out the same day.

## What one simulated day consists of

This is the complete list. Nothing else happens.

| Moment | What happens | In a real shop | Evidence |
| --- | --- | --- | --- |
| The instant the doors open | Every box due today is already unpacked, on the shelf and typed into the stock system. All of today's new prices are on every tag. Any stock count planned last night is finished. Leftovers the owner decided to clear have left the building and the money for them is booked that evening | Boxes arrive mid-morning to late afternoon by carrier. Someone signs, opens, checks against the packing slip, tags and shelves, often over one to three days in a busy week. Re-tagging a markdown on 60 pairs takes an hour or two | `core/store_run.py` `_mornings_events`, `_receive`; `core/ordering.py` |
| Opening hours | Shoppers arrive one at a time at random moments. Each is answered in the same instant: sold their first choice, sold a second choice, or leaves. Returns are refunded in the same instant. A unit may vanish (theft or damage) | Each try-on takes 5 to 20 minutes of one person's attention. Two or three shoppers at once is a full floor for a one-person shop | `StoreRun._serve`, `_sell`, `inventory/checkout.py` |
| The instant the doors close | The stock record of every item is written down (a perfect daily history of on-hand, per size) | Most small shops have a current on-hand number and no daily history | `StoreRun._close` |
| After closing | The owner books the day's sales and refunds, pays every bill that is due and that the bank covers, pays themselves, looks at every single size in the shop, decides markdowns, places every order, and plans tomorrow's counts | An owner does a cash-out and goes home. Orders are written when a rep visits, when a shelf looks thin, or on a quiet afternoon | `assembly_back_office.py` `evening`, `_review` |

## Category by category

Status words used below: **Active** (implemented and on in the audited set), **Partial**, **Absent**.

| Topic from the brief | Status | What the simulator does | What it cannot represent |
| --- | --- | --- | --- |
| Opening and closing hours | Active, simplified | One opening hour (8 to 11) and one closing hour (17 to 21) per shop, the same on all seven days and all year | Shorter Sunday hours, late Thursday, extended December hours, summer hours |
| Differences by day of week | Active | A weekend factor and seven weekday factors scale how many people come. 12% of shops shut every Sunday, 8% every Monday | Different staffing or different service by day |
| Early closing, late opening | Absent | A shop is open all its hours or shut the whole day | "Closed at 3 today, kid's recital", opening late because the one employee was late |
| Holidays and unexpected closures | Active | Public holidays close a shop by its own habit (Christmas always, Easter 50%, and so on). A random closed day happens on 0% to 2% of days | A closure has no cause, so nothing else moves with it: a snow day closes one shop and not its neighbour in the same city; the owner is not "away" on that day, the evening routine still runs |
| Morning preparation, cleaning, merchandising | Absent | Nothing | Display has no effect on what sells. There is no window, no front table, no "new arrivals wall" |
| Receiving and unpacking | Absent as work | Instant at opening. The only thing that can go wrong is the number typed in (0.5% to 12% of deliveries, off by 1 to 6 units) | A box sitting unopened for four days in December while the shelf is empty. A size that is in the building but not findable. This is one of the commonest real reasons for a lost sale |
| Locating products in the stockroom | Partial | A pair can be put back into the neighbouring size's box (`wrong_boxes`), which moves it from one size's shelf count to another's. That is the only form of "can't find it" | Stock that exists but nobody can find in time; a stockroom at all; top-shelf overflow |
| Moving products between shelf and storage | Absent | One number per size: on the shelf. No floor versus back room | "Only display pair left", sizes not put out, replenishing the floor |
| Serving customers | Absent as work | Instant, unlimited, identical for every shopper | Service quality, selling skill, anybody being busy |
| Queues and checkout delays | Absent | Two shoppers at the same microsecond are both served | Walk-outs on a busy Saturday because nobody was free. Capacity is the reason real conversion falls on the busiest days |
| Returns and exchanges | Active | A buyer who will return was decided at the moment of purchase. They come back 1 to 120 days later, are refunded what they paid, and 50% to 100% of returns go back on the shelf. With `exchanges` some ask for the next size on the spot | Return refused (worn, no receipt, past the window), store credit instead of refund, exchange for a different shoe, return of a discounted pair at full price |
| End-of-day reconciliation, cash counting | Absent | The books are exact by construction. There is no cash drawer | Over and short, a missing deposit, a refund keyed as a sale |
| Administrative work | Absent as work | Happens in zero time every evening | Bills not opened, statements not reconciled |
| Ordering and supplier communication | Active as decisions, absent as work | The owner evaluates every size of every style every evening against exact sales history. With `order_days` most owners batch orders to fixed evenings per brand | The order that was meant to go on Tuesday and went the following Monday. A rep visit. A phone call to ask what is available |
| Stock counting | Active | Whole-shop count 0, 1, 2 or 4 times a year, 150 to 1,500 sizes per morning before opening, plus up to 20 odd sizes a night for 70% of owners. A count is always exactly right | A count that is itself wrong. A count that takes the shop's attention for a week |
| Tasks delayed because the shop is busy | Absent | Nothing is ever delayed by workload. The owner "skips" a review with a fixed chance (0% to 40%) that does not depend on the day | The whole phenomenon. December is when real shops stop counting, stop reordering carefully and stop keying things in |
| Quiet days versus chaotic days | Partial | Days differ in how many people come (a day-level multiplier, shocks of x0.05 to x8). They do not differ in how the shop copes | A chaotic day is only a bigger number. Nothing breaks |

## Controlled illustration: the busiest hour

From the baseline run (seed 42, 32 shops, 480 days; script `ml/data/_tools/audit3/a2_daily.py`). "Asking shoppers" are visitors who asked for at least one item, so each needs somebody's attention. "Staff on the floor" is the weekly wage bill divided by $18 an hour and by the hours the shop is open in a week: a generous reading, since it leaves nothing for receiving, tagging or the owner's own pay.

| Shop | Usual visitors a day | Most visitors in one day | Most asking shoppers in one hour | Weekly wage bill | Staff on the floor that buys | Open hours a day |
| --- | --- | --- | --- | --- | --- | --- |
| store-2 | 239 | 2,398 | 133 | $4,888 | 6.5 | 6 |
| store-4 | 246 | 1,962 | 113 | $11,983 | 8.7 | 11 |
| store-1000029 | 322 | 1,301 | 109 | $2,603 | 2.3 | 9 |
| store-12 | 261 | 1,243 | 99 | $3,948 | 2.6 | 12 |
| store-27 | 167 | 690 | 75 | $762 | 0.7 | 9 |
| store-18 | 257 | 1,155 | 60 | $4,285 | 2.6 | 13 |
| store-21 | 129 | 2,080 | 48 | $563 | 0.3 | 13 |
| store-19 | 109 | 552 | 44 | $0 | 0 | 12 |
| store-4000014 | 302 | 1,466 | 58 | $2,026 | 1.5 | 11 |

Read one row aloud. **store-1000029**: 109 people who each wanted to be shown a shoe, inside one hour, with wages that pay for 2.3 people. Every one of them was served at the instant they arrived. **store-21**: 2,080 visitors on Black Friday in a shop whose wages cover a third of one person. **store-19**: 44 asking shoppers in an hour and no wage bill at all.

A fitting takes 5 to 20 minutes. One person serves perhaps four to eight shoppers an hour. On these numbers the busiest hours of the busiest shops needed 15 to 30 people on the floor.

The yearly figures hide this. store-27's wages are 10.5% of its sales, a normal share. store-1000029's are 9.8%.

The paired run with `cuts_hours` switched off is reported in document 11.

## Why this matters, and how much

1. **Hourly staffing forecasts cannot be evaluated here.** The simulator produces hourly arrivals, so a forecast of them can be scored. But no staffing decision changes any outcome, so a staffing *recommendation* has no measurable value in this world. The ML plan already puts staffing last. This audit agrees and adds: do not report a simulated dollar value for staffing at all.
2. **Peak days are too good.** In a real shop the share of visitors who buy falls on the busiest days because the floor is full. Here it is the same on a x8 shock day as on a dead Tuesday. A model trained here will over-forecast sales on real peak days and will read a real Saturday's lower conversion as lower interest.
3. **Lead times are understated by the receiving delay.** Every real delivery has "dock to shelf" time. The simulator's lead time ends when the box arrives. A reorder point learned here is too low by the shop's receiving delay times its daily sales, and worst in peak weeks.
4. **Errors do not cluster.** Because nothing is ever busy, typing mistakes, late entries, wrong rings and missing stock are spread evenly through the year (see document 10). In reality they bunch in the weeks that matter most.
5. **The owner is a perfect clerk.** The simulated owner never forgets, never falls behind and reads exact sales history for every size every night. Whatever Jambo adds for a real owner (attention, memory, arithmetic) the simulated owner already has. This shrinks the measurable gap between "the owner alone" and "the owner with Jambo" in the wrong direction: the simulator will under-state the benefit of simply reminding an owner, and over-state how sophisticated the baseline is.

## Questions for the founders

- On your busiest Saturday in December, how many people walk out because nobody could get to them? Is it noticeable in the numbers?
- From the carrier dropping a box to the last pair being on the wall: how long on a normal week, how long in the two weeks before school starts?
- How many hours a week does ordering really take, and when is it done?
- Does anybody look at every size every night? If not, what triggers a look at one shoe?
