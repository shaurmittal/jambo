# 14. Adversarial realism tests

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on.

**How to read this.** The brief lists thirteen situations. For each one I answer the five questions it asks, and say how I tested it. Nothing in the simulator was changed to make a scenario work. Where a scenario cannot be produced by any setting, I say so and test the nearest thing that exists.

Two kinds of evidence are used:

- **Baseline**: one run made for this audit (seed 42, 32 shops, 480 days). Every number is read from that run's tables by `ml/data/_tools/audit3/a8_adversarial.py` and `a9_adversarial2.py`.
- **Paired runs**: the same 12 shops for the same 365 days, run again with exactly one setting changed, and compared with an unchanged control run. Script `compare_money.py`. US-dollar and Canadian-dollar shops are never added together.

"What would plausibly happen in a real business" is my reasoning from general knowledge of the trade. It is not research and no retailer was interviewed. Each is a claim for the founders to check with a retailer (document 17).

## Summary

| # | Scenario | Can the simulator produce it? | Does the gap matter to Jambo? |
| --- | --- | --- | --- |
| 1 | The best salesperson quits during peak season | **No.** There are no people | Yes |
| 2 | The owner is unavailable for two weeks | **No.** The owner acts every evening | Yes, a great deal |
| 3 | A supplier delivers three weeks late | Yes | Partly. The lateness is good, the owner's answer to it is thin |
| 4 | A popular shoe suddenly goes viral | In part. The shoe takes a bigger share. Nobody new comes | Yes |
| 5 | A competitor opens across the street | **No.** The nearest thing is an unexplained loss of visitors | Partly |
| 6 | A store sells out of its most popular sizes | Yes, constantly | Yes. This is the heart of the product |
| 7 | Plenty of inventory but insufficient cash | Yes | Yes |
| 8 | A supplier pressures the owner into a bad bulk purchase | **No.** No supplier ever makes an offer | Yes |
| 9 | A busy employee repeatedly fails to record sales correctly | **No.** Mistakes have no author | Yes |
| 10 | A customer returns a damaged product | Yes, in a simple form | A little |
| 11 | A prolonged period of bad weather | Only by luck | Partly |
| 12 | An owner refuses to discount ageing inventory | Not as a kind of owner. Tested by switching markdowns off | **Yes. In the simulator this owner wins** |
| 13 | Several of these at once | By chance, with no common cause | Yes |

Five of the thirteen cannot happen at all. In two more (4 and 11) the visible part happens and the part that matters does not.

---

## 1. The best salesperson quits during peak season

| Question | Answer |
| --- | --- |
| What would plausibly happen in a real business | Sales fall while the same number of people walk in. The shop converts fewer of them, because the person who knew the stock, fitted the difficult feet and sold the second pair is gone. Queues form on Saturdays and some people walk out. The owner goes onto the floor and stops doing the ordering and the books. A replacement takes weeks to hire and months to become good. Mistakes at the till and in receiving rise |
| What actually happens in our simulator | Nothing, because nobody can quit. A shop has a wage bill and no people. The share of visitors who buy is one number per shop for the whole run |
| What cannot happen | A fall in conversion with traffic unchanged. A shop that opens late. A queue. A walk-out. An owner pulled onto the floor. A new hire who is slow |
| Why the difference exists | Every shopper is served the instant they arrive (`core/store_run.py`). Staff appear only as the payee of a bill (`world/fixed_costs.py`) |
| Does it matter to our product | Yes. Jambo has a Schedule page and a labour-cost view. The simulator cannot say what a schedule is worth. A forecasting model trained here will never have seen sales fall for a reason inside the shop |

**How I tested it.** The nearest thing is the `cuts_hours` setting: an owner who is losing money cuts staff hours by 5% to 30% at a time, down to as little as 30% of normal. Its own description says the shop stays open as long and nobody is served differently. Paired run, setting on against setting off: 11 of 12 shops were identical to the last unit. In the twelfth (store-1) the owner cut hours and ended the year $1,135 better off, having sold exactly the same 1,113 items. **In this simulator sending staff home is free money.**

## 2. The owner is unavailable for two weeks

| Question | Answer |
| --- | --- |
| What would plausibly happen in a real business | The shop stays open under whoever is left. Nobody places fill-in orders, so the best-selling sizes that sell out stay out, and with a two or three week lead time the gap lasts a month. Deliveries arrive and sit. Bills go unpaid and a supplier calls. No markdowns are taken. When the owner comes back there is a pile of decisions and some are too late |
| What actually happens in our simulator | It cannot happen. The owner's evening runs on every day of the run |
| What cannot happen | A holiday, an illness, a trade show, a family emergency, a week in which the owner simply did not get to it |
| Why the difference exists | The day loop calls the owner's evening unconditionally. The only gaps are per item: each size is reviewed every 1 to 21 days and a review is skipped with a chance of 0% to 40% |
| Does it matter to our product | Yes, more than almost anything else in this document. Jambo's promise is a short list of decisions for a busy owner. The simulated owner is never busy, so the simulator cannot show what happens when decisions are late, which is the situation the product is for |

**How I tested it.** In the baseline I looked for the longest stretch in which an owner did nothing at all: no order, no price change, no stock correction, no payment. **In all 32 shops the longest such stretch was between 1 and 5 days.** Ten shops did something on every one of the 480 days, and twenty on at least 469. The longest stretch without placing an order was 3 to 62 days by shop (middle shop: 7).

The only related switch is turning buying off for the whole run. Paired run: sales fell 64% in the Canadian shops and 72% in the US shops over the year, and the share of first choices missed rose from about a quarter to about 70%. That shows buying matters, and does not answer the two-week question. Answering it would need a new setting, which this audit does not add.

## 3. A supplier delivers three weeks late

| Question | Answer |
| --- | --- |
| What would plausibly happen in a real business | The owner phones the rep, is told a date, and decides: wait, cancel, take a part shipment, or buy something similar from another brand. Customers are told "it's coming on the 20th" and some leave a name. If it is seasonal stock, three weeks late may mean it arrives after the selling peak, and the owner asks for a discount or a later due date. The owner remembers and orders that brand earlier next time |
| What actually happens in our simulator | It happens, and often. The owner waits. Some owners cancel after a fixed number of days (7 to 90, a third never do). Many simply order the same size again at their next review. The owner does slowly learn the lead time that brand really keeps |
| What cannot happen | A phone call. A reason. A revised date. A substitute from another supplier (each style has one supplier for ever). A discount or extended terms for lateness. The brand caring |
| Why the difference exists | A supplier is a delivery rule with a payment rule (`world/supplier_habits.py`, `world/late_orders.py`). It has no voice |
| Does it matter to our product | Partly. The chain "late delivery, empty shelf, lost sales, double order, later overstock" is there and looks right. The owner's possible answers, which are what Jambo would recommend ("chase it", "cancel and switch", "ask for terms"), are not |

**How I tested it.** Baseline, every order line whose promised day plus three weeks fell inside the run:

| Measure | Value |
| --- | --- |
| Such order lines | 84,808 |
| Cancelled by the owner before they were three weeks late | 2,345. Half of all owner cancellations came within 12 days of the promised day (a quarter within 8, three quarters within 24) |
| Reached three weeks late with no box and no word from the supplier | 3,403 (4.0%) |
| ...of those, arrived in the end | 69% |
| ...cancelled by the owner later | 22% |
| ...called off by the supplier later | 8% |
| ...still nothing at the end of the run | 2% |

And for the 2,361 lines that did arrive 21 or more days late (in 22 of 32 shops):

| Measure | Value |
| --- | --- |
| Times shoppers asked for one of those sizes during the wait | 18,649 |
| Of those, served anyway from stock still on the shelf | 9,935 (53%) |
| Lines where nobody asked for the size during the wait | 33% |
| Lines where the owner ordered the same size again while waiting | 38% |

One traced case: store-19 ordered 72 pairs of style-13, red, size 9 on 12 January 2026, promised for 28 January. They arrived on 17 March, 48 days late. In those 48 days 211 people asked for that shoe in that size and none got it. The run's tables show no action by the owner about it.

A retailer would recognise the lateness and the cancelling. The one shop owner whose answers the founders have on record said they cancel an order that is more than 15 days late, and the simulated owners' typical 12 days sits close to that. What a retailer would dispute is the silence around it: nobody is phoned, no date is given, and in 38% of the long waits the owner simply orders the same size again, so the shop often ends up with both deliveries.

(A first version of this section said the owner cancelled 1% of such lines. That figure counted only lines that arrived in the end, which leaves out the cancelled ones by construction. It is corrected above.)

## 4. A popular shoe suddenly goes viral

| Question | Answer |
| --- | --- |
| What would plausibly happen in a real business | People who have never been in the shop come for that shoe. The common sizes are gone in days. The brand runs short and gives what it has to its bigger accounts. The owner chases pairs anywhere they can. Nobody discounts it. Some of the new people buy something else too, and some come back. The same shoe is hot in every shop in town at once |
| What actually happens in our simulator | The style's share of requests rises (a "fad" shape, or a trend that lifts its style group for 7 to 42 days). The total number of people asking for anything does not change. The hot shoe takes its askers from the shop's other shoes |
| What cannot happen | New visitors because of a product. A second purchase by them. The same shoe being hot in two shops (style numbers are private to each shop). A price rise. The brand rationing a hot shoe by account size. Any cause the owner could see coming (a celebrity, a video) |
| Why the difference exists | Visits are decided before products are looked at (`world/traffic.py`). The share of visitors who ask depends on each style's fixed lifelong appeal, and "how far a style has aged is not in it" (`world/lifecycle.py` `range_appeal`) |
| Does it matter to our product | Yes. A forecasting model trained here learns that a shop's total demand is set by the calendar and never by what it stocks. Advice to go deep on a rising shoe is under-rewarded, because here it only moves sales from one shelf to another |

**How I tested it.** Two ways.

1. Directly on the demand code (document 04, test D3): lifting one style group eight times over left the chance that a visitor asks for anything unchanged to four decimal places.
2. In the baseline I found every week in which a style was asked for at least 4 times its own average of the previous 8 weeks (at least 25 asks, outside the named retail seasons). There were 62 such style-weeks in 12 shops; the middle jump was 4.8 times. In those weeks **the share of the shop's visitors who asked for anything was 1.00 times what it had been in the 8 weeks before** (middle value). The surging style was 3% to 10% of the shop's requests.

(The number of visitors in those weeks did move, by a middle value of 1.4 times. Most of these weeks fall in early March when the quiet-winter season ends. In the code, visits never depend on a product.)

## 5. A competitor opens across the street

| Question | Answer |
| --- | --- |
| What would plausibly happen in a real business | The loss is uneven. Brands and price points the rival also carries are hit hard, the rest hardly. There is a sharp dip in the opening weeks, then some customers come back. The owner knows exactly what happened and answers: drops the brand they share, pushes what the rival does not have, matches a price, asks a brand for exclusivity, runs an event. The rival's sale weeks hurt again |
| What actually happens in our simulator | It cannot happen: no competitor exists. The nearest thing is `lasting_loss`: in 30% of shops, from some day, 15% to 60% of visitors stop coming, for good in half the cases. The code's own comment names the idea: "a big neighbour leaves, the road is dug up, a brand sells direct" |
| What cannot happen | A loss that falls on some products and not others. A cause the owner can see. An answer aimed at the cause. Customers drifting back. The opposite event: a rival closing and its customers arriving |
| Why the difference exists | The outside world has no shops, streets or brands in it (document 09). `lasting_loss` removes a share of all visitors alike (`world/lasting_loss.py`) |
| Does it matter to our product | Partly. A forecasting model does need to cope with a sudden lasting drop, and the simulator supplies one. What it cannot supply is a drop with a shape, which is what would tell an owner what to do about it |

**How I tested it.** The baseline had 7 such events in 32 shops in 480 days:

| Shop | Began | Visitors lost | Fully in force after | Visits a day, 8 weeks before | Visits a day, 8 weeks after | Units ordered a week, before | After | Owner's rescue step | Closed |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| store-1000005 | 9 Jul 2026 | 44% | at once | 84 | 59 | 233 | 385 | none | |
| store-19 | 13 Sep 2026 | 54% | at once | 97 | 37 | 271 | 183 | none | |
| store-6 | 18 May 2026 | 44% | 21 days | 34 | 13 | 156 | 43 | none | |
| store-31 | 18 Jul 2026 | 55% | 100 days | 22 | 10 | 76 | 0 | began 1 Nov 2026 | 9 Feb 2027 |
| store-21 | 17 Jan 2027 | 37% | 52 days | 372 | 58 | 538 | 28 | began 21 Mar 2027 | |
| store-1000024 | 2 Mar 2027 | 57% | 50 days | 169 | (run ends) | 797 | | none | |
| store-1000028 | 23 Nov 2026 | 59% | 64 days | 193 | (closed first) | 5 | | none | 15 Dec 2026 |

(The before-and-after figures also contain the season. store-21's "before" is its Christmas trade.)

Ordering falls because sales fall: the owner follows the till. In three of the five shops that lived long enough to be observed, the owner began no rescue step at all. A shop that loses half its street for no visible reason, and whose owner does nothing in particular, is not something a retailer would recognise.

## 6. A store sells out of its most popular sizes

| Question | Answer |
| --- | --- |
| What would plausibly happen in a real business | Staff tell the owner the same day ("we've had four people in for the 9"). The owner reorders if the brand has it, and if not asks for the next delivery date, takes names, offers the half size or another colour, and may bring a pair over from a friend's shop. The best sellers are the items a good owner watches most closely |
| What actually happens in our simulator | It happens all the time. The owner reorders when their review comes round, by a rule that uses recent sales, the days the size was in stock, and what is on order. Shoppers take a second choice, the next size, come again, or leave |
| What cannot happen | The owner hearing a request. Nothing about a missed request reaches the shop's records or the owner's rule. In about a third of shops the shop "takes the name" of a disappointed shopper and calls when a box arrives, and even that list is hidden from the owner (`world/comes_again.py`: "nobody tells the owner") |
| Why the difference exists | The owner's information each evening (`assembly_back_office.py` `_line`) holds stock, orders and sales. It holds no count of people who asked |
| Does it matter to our product | Yes. This is the centre of Jambo: capturing the demand a till never sees. The simulator shows the problem, and overstates it, because a real owner is not deaf. An AI given the hidden requests will look more valuable here than it would beside a real owner who already hears most of them |

**How I tested it.** In the baseline I ranked every size of every style in each shop by how often it was a shopper's first choice.

| Group of sizes | Number | Share of all first-choice asks | Share of days the shelf was empty | First choices missed |
| --- | --- | --- | --- | --- |
| Most wanted tenth | 4,605 | 53% | **29%** | 25% |
| Next two fifths | 18,472 | 40% | 30% | 22% |
| Least wanted half | 23,090 | 7% | **29%** | 15% |

**The sizes that carry half the business are out of stock exactly as often as the sizes nobody wants.** By shop, the most wanted tenth was empty on 9% to 74% of days (middle shop 26%). A most-wanted size that ran out stayed out for a middle value of 11 days; 45% of such spells lasted two weeks or more and 15% lasted two months or more.

The owner does use one clever piece of information: how many of the last 28 days the size was in stock (so that a week of zero sales on an empty shelf is not read as no demand). Paired run with that switched off: first choices missed rose from 28% to 34% in the Canadian shops and from 20% to 27% in the US shops, and gross margin fell 4% and 9%. That information comes from a perfect daily stock history, which most real shops' systems do not keep.

One traced case is in document 13: store-19's most-wanted shoe in size 9 was asked for 1,015 times and was on the shelf on 59 of 480 days.

## 7. A store has plenty of inventory but insufficient cash

| Question | Answer |
| --- | --- |
| What would plausibly happen in a real business | The classic squeeze. The owner runs a sale to turn stock into money, pays the suppliers they need next and stretches the others, part-pays, puts things on a card, asks a brand to take stock back or swap it, cancels or shrinks the next season's order, and stops their own pay. Fresh goods cannot be bought, so the shop looks staler and sells less |
| What actually happens in our simulator | It happens. Orders are trimmed and put off. A "rescue ladder" starts: stop the owner's pay, ask the bank, run a sale, freeze buying, clear old stock, narrow the range, buy a lighter season, ask for time, try to win shoppers back. Suppliers who are paid late go to cash on delivery and then stop shipping. After 30 to 90 days of unpaid rent or wages the shop closes |
| What cannot happen | A part payment. Choosing whom to pay (suppliers are paid oldest bill first, after rent, wages, bank and carrier). A return to the vendor. A swap. A credit card (the `credit_line` setting exists and is off in the audited set). A sale that actually raises cash in most shops (see below) |
| Why the difference exists | Bill-paying is one fixed rule, marked INTERIM in the code (`assembly_back_office.py` `_pay_bills`). Suppliers make no deals |
| Does it matter to our product | Yes. "Cash-flow management" and "supplier payment prioritisation" are planned AI tasks. The squeeze exists here, the levers a real owner pulls mostly do not |

**How I tested it.** Baseline: 13 of 32 shops put off at least one order for lack of money, 7 of them on more than 100 days (store-20 on 353 of 480 days). Rescue steps taken across the run: a sale was begun 25 times in 6 shops, the owner's pay was cut in 8 shops, a loan taken in 8, the range narrowed in 4, old stock cleared in 3, buying frozen in 3, more time asked for in 2. store-3000023 ended with $1.82M of stock at cost, 73% of it unsold for 90 days.

The classic lever, a sale to raise cash, barely works here. A shop-wide 30% discount lifts requests by nothing to 7% in six of eight shops tested (document 04, D2), and in the paired run with all markdowns switched off, 10 of 12 shops ended the year with **more** cash. A real owner in a squeeze who is told "don't bother with a sale" would be badly advised.

## 8. A supplier pressures the owner into a bad bulk purchase

| Question | Answer |
| --- | --- |
| What would plausibly happen in a real business | The rep offers a deal with a deadline: "36 pairs of these four colours at 40% off, net 60, by Friday." Or a condition: "take the full collection or you don't get the shoe everyone wants." The owner often says yes, for the price, the relationship or the allocation. Some of it becomes next year's dead stock. Retailers name this as one of the main ways they end up overstocked |
| What actually happens in our simulator | It cannot happen. No supplier ever makes an offer, sets a deadline or attaches a condition |
| What cannot happen | Any offer. Any pressure. A bundle. A closeout. A minimum yearly spend. An owner saying yes against their own judgment |
| Why the difference exists | All contact starts from the shop. Dead stock in the simulator has other causes: a style's hidden appeal turns out low, a season ends, a delivery comes late |
| Does it matter to our product | Yes. "Supplier offer evaluation" is a planned AI task and there is nothing to evaluate. And a model that learns what dead stock looks like here learns it without one of its main real causes |

**How I tested it.** By reading the three places where a supplier's terms reach the owner's order.

| Mechanism | What it does | Can it push the owner to over-buy? |
| --- | --- | --- |
| Carton prices (`world/cartons.py`, `assembly_buying_rules.py` `cartons_instead`) | When the owner is about to order two or more sizes of one style, a carton is taken "only when it costs no more than the ordinary orders it replaces" | Only mildly. The code notes that a carton "brings sizes nobody asked for" and that this "does not count". It is never a worse price, and nobody offered it |
| Smallest order (`world/smallest_order.py`) | An order below a brand's minimum value is held back until it is large enough. Baseline: 8,219 held back | No. It delays, it does not enlarge |
| Season orders (`world/season_orders.py`) | Booked 120 to 240 days ahead at 80% of brands | No. The owner's own estimate sets the size |

So the simulated owner buys only what their own rule says. In reality a large part of what an independent buys is what somebody sold them.

## 9. A busy employee repeatedly fails to record sales correctly

| Question | Answer |
| --- | --- |
| What would plausibly happen in a real business | One person makes most of the mistakes: scans the wrong colour, rings a 9 as a 9.5, uses the "misc" key when the tag will not scan, forgets to ring an exchange. The errors come on their shifts and on busy days, and go on for weeks until somebody notices. The stock record drifts on particular items, the system says "2 in stock" for shoes that are gone, and those sizes are never reordered. It is found at the annual count or when a customer asks for a shoe the screen says is there |
| What actually happens in our simulator | Mistakes are made by nobody. Each sale has a small fixed chance of being rung as a different item, the same on every day, in every hour, for the whole run. Separately, a sale may be keyed in 12 to 46 hours late ("connection down" or "written on paper") |
| What cannot happen | A mistake that belongs to a person or a shift. More mistakes when busy. A new hire's bad first month. A sale never rung at all. A wrong price charged. A "misc" sale with no item. A mistake that continues until someone finds the cause |
| Why the difference exists | Errors are independent dice per event (`troubles.py`, `record_habits.py`, `world/wrong_rings.py`) |
| Does it matter to our product | Yes. "Inventory reconciliation" is a planned AI task. Its real skill is finding the pattern behind the errors. Here there is no pattern to find. And the simulator says the errors hardly cost anything (below), which would make the whole task look worthless |

**How I tested it.** Baseline:

| Measure | Value |
| --- | --- |
| Wrong rings per 1,000 sales, by shop | 0 to 36, middle shop 3.7. Nine shops had none at all |
| Wrong rings per 1,000 sales on each shop's busiest fifth of days | 8.1 |
| On its quietest fifth | 9.6 |
| Are wrong rings bunched on particular days more than chance alone would bunch them? | No. The measure of bunching came out at 1.00, where 1.00 is pure chance |
| Sales keyed in late | 4,504 (0.7%) |

Paired run with theft, damage, receiving mistakes and late entries all switched off (perfect records apart from wrong rings and wrong boxes): units sold rose 0.3% to 0.4%, gross margin moved by 0.2% or less, and first choices missed fell by about a quarter of a percentage point. **In the simulator, wrong records are nearly harmless.** The likely reason is in document 10: on three evenings out of four somebody checks the few oddest-looking sizes, staff write down most "till says one, shelf has none" moments, a record is put right on every second day, and every check is exactly right. So an error rarely lives long enough to block a reorder. I did not test that explanation by switching the checks off.

## 10. A customer returns a damaged product

| Question | Answer |
| --- | --- |
| What would plausibly happen in a real business | Staff look at the shoe. A sole that came unglued after a week is a defect: the customer gets a replacement or a refund and the shop sends the pair back to the brand for credit. A shoe worn for three months and scuffed is refused, or the customer is offered a repair or a store credit as goodwill. The owner notes it if the same style keeps coming back |
| What actually happens in our simulator | The return is accepted and refunded in full, whatever the condition and whenever it comes (up to 120 days). A damaged or worn item is not put back on the shelf. The shop bears the whole loss |
| What cannot happen | A refusal. A part refund, a repair or a store credit. A claim on the supplier. A faulty batch, or a style that comes back more than others because it is badly made. A customer who is annoyed |
| Why the difference exists | The condition of a return is a random label on it (`world/demand_habits.py`). The books have eight kinds of entry (sale, refund, invoice, payment, credit, loan, owner, clearing) and none is a claim on a supplier or a write-off |
| Does it matter to our product | A little. It makes returns costlier than in reality and never traceable to a product or a brand. None of Jambo's planned tasks turns on it, though it adds to the return-rate problem in document 04 |

**How I tested it.** Baseline, all 110,923 returns:

| Condition | Returns | Share | Refunded | Put back on the shelf | Days after the sale (middle, longest) |
| --- | --- | --- | --- | --- | --- |
| Unworn | 79,573 | 72% | 100% of the price paid, every time | All | 8, 120 |
| Worn | 15,714 | 14% | 100%, every time | None | 8, 120 |
| Damaged | 15,636 | 14% | 100%, every time | None | 8, 116 |

So 28% of all returns are goods the shop refunds in full and then throws away. A retailer would dispute a full refund on a worn shoe four months later.

## 11. A prolonged period of bad weather reduces footfall

| Question | Answer |
| --- | --- |
| What would plausibly happen in a real business | Fewer people come, and what they buy changes: rain boots and winter boots move, sandals stop. If the weather is wrong for the season for a month (a warm November), the season's stock is stranded and has to be marked down in January, which squeezes cash for the spring buy. When the weather breaks there is a catch-up. The owner sees the forecast and adjusts staffing, the window and sometimes an order |
| What actually happens in our simulator | Each time zone gets one weather number for each block of three days, anywhere from -1 to 1 with equal chance, summer and winter alike. A shop's visits are multiplied by 1 plus its own "reach" times that number. Reach runs from -0.5 to 0.9 (some shops are busier in bad weather). Nothing else changes |
| What cannot happen | A bad spell as a pattern: each block is drawn afresh, so a long one is pure luck. A season of weather (a hard winter, a wet spring). Weather changing what is bought. A forecast. A catch-up afterwards. Stock stranded by the weather |
| Why the difference exists | Weather is one line: `1 + sensitivity * Random(region).uniform(-1, 1)` per three-day block (`world/scenarios.py`). Products have no category, so there is no boot for the cold to sell |
| Does it matter to our product | Partly. For forecasting, weather here is short random noise on traffic, so a model will learn to ignore it, when in footwear it is one of the strongest signals. For markdown and seasonal buying advice the stranded-season effect is missing altogether |

**How I tested it.** I recomputed the weather number for the baseline's four time zones over the 480 days with the simulator's own formula (161 three-day blocks each).

| Time zone | Longest unbroken run of "bad" blocks (the worst third of weather) | Link between one block and the next (0 = none) |
| --- | --- | --- |
| Los Angeles | 12 days | -0.08 |
| New York | 24 days | +0.05 |
| Toronto | 12 days | +0.08 |
| Vancouver | 12 days | +0.04 |

One zone had a 24-day bad run by luck. Weather a fortnight from now has nothing to do with weather today. For a shop with the strongest reach (0.9), a run in the worst third of weather means roughly 40% of normal visits, and the same shoes asked for in the same proportions.

## 12. An owner refuses to discount ageing inventory

| Question | Answer |
| --- | --- |
| What would plausibly happen in a real business | The stock sits and loses value each month: last year's colour, a broken size run, shop-worn boxes. It fills the stockroom and the floor, so the new season has nowhere to go and looks worse beside it. Cash is tied up, so the owner buys the new season light. Regulars see the same shoes for a year. In the end the stock goes for far less than an early markdown would have fetched |
| What actually happens in our simulator | No owner is of this kind: every baseline shop had its first discounted price tag within twelve days of the start (31 of 32 within the first week), and the share of sales made at a discount ran from 3% to 63% by shop (middle shop 21%). The owner "accepts every markdown the policy proposes" (marked INTERIM in the code). When I switched markdowns off for everybody, **the shops did better** |
| What cannot happen | Any of the costs of old stock. It takes no space, costs nothing to hold, is worth the same on day 400 as on day 1, and does not make the shop look tired. New styles arrive whether or not there is room |
| Why the difference exists | Four things together. (1) Stock has no holding cost and no body. (2) A discount brings more buyers in only a minority of shops (document 04, D2). (3) "Patient shoppers" punish a shop that discounts a lot: some full-price buyers go home to wait for a markdown (`world/patient_shoppers.py`). (4) A style that leaves the range is cleared to an anonymous buyer at 5% to 50% of cost anyway (`world/range_drops.py`) |
| Does it matter to our product | **Yes, and this is the most dangerous finding of the thirteen.** "Markdown recommendations" and "deadstock identification" are planned AI tasks. In this simulator the best markdown policy is never to mark down. An AI evaluated here would be rewarded for advice that ruins real shops slowly |

**How I tested it.** Paired run, 12 shops, 365 days, all markdowns and short campaigns switched off, against the unchanged control:

| | Canadian-dollar shops (5) | US-dollar shops (7) |
| --- | --- | --- |
| Share of sales at a discount, control | 24% | 22% |
| Gross margin, no markdowns vs control | **+18.0%** | **+12.6%** |
| Units sold | -2.6% | -3.3% |
| Units on the shelf at the end | +6.7% | -1.3% |
| Cash at the end | +14.3% | +13.1% |

Gross margin was higher in **12 of 12** shops, and cash in 10 of 12. Selling 3% fewer items at full price beat selling them at a discount, and the stock that was left over cost nothing. (This run switched off markdowns and campaigns together. I did not separate the two.)

## 13. A store experiences several of these problems simultaneously

| Question | Answer |
| --- | --- |
| What would plausibly happen in a real business | Troubles arrive together because they share causes, and they feed each other through people. A bad economy thins the street, so sales fall, so a supplier is paid late and goes to cash on delivery, so the shelves thin, so the good salesperson leaves for a busier shop, so the owner works the floor and stops counting and ordering properly, so the records rot and more sales are lost. The owner's attention is the thing that runs out |
| What actually happens in our simulator | Troubles do meet, by chance. Each is its own roll of the dice. They do feed each other through money, and that chain is well built: fewer sales, less cash, trimmed orders, a supplier on cash on delivery, emptier shelves, disappointed shoppers staying away, closing |
| What cannot happen | A common cause (no recession, no town). Any link through people: nobody leaves, nobody is overwhelmed, no task is dropped. An owner under the worst pressure still reviews every size every evening and still checks stock on three evenings in four |
| Why the difference exists | The mechanisms are separate modules with separate random draws, joined only by the stock and cash they share |
| Does it matter to our product | Yes. A shop in trouble is where good advice is worth most, and where a real owner has least time to take it. The simulator's troubled shops are troubled in their bank account only |

**How I tested it.** In the baseline I counted, for each shop, five troubles: lost part of its street for good or for months; began a rescue effort; had more than 20% of its stock records wrong; had 20 or more order lines arrive three weeks late; spent 30 or more days with no cash.

| Troubles at once | Shops |
| --- | --- |
| None | 6 |
| One | 7 |
| Two | 16 |
| Three | 2 |
| Four | 1 |

The shop with four, store-31, began its first rescue effort on 4 February 2026, lost 55% of its visitors from 18 July 2026, had 59 order lines arrive three weeks late, put off orders for lack of money on 244 days and closed on 9 February 2027. Across all of that its owner never missed an evening. Document 13 follows two more such shops in detail (store-17 and store-22).

---

## What the thirteen tests say together

1. **Everything that happens through people is missing.** Scenarios 1, 2, 9 and the people half of 13 cannot be produced. These are staff, the owner's time, and who makes mistakes: the areas Jambo's product touches most directly.
2. **Everything that happens through the other side's intentions is missing.** A supplier who pushes (8), a competitor who arrives (5), a brand that rations a hot shoe (4). The outside world never acts with a purpose.
3. **What happens through stock and money is present and mostly coherent** (3, 6, 7, the money half of 13). This is the simulator's real strength.
4. **Two results are backwards.** Refusing to mark down beats marking down (12), and cutting staff costs nothing (1). An AI trained or scored here would learn both.
5. **Two things that should matter barely do.** Wrong records (9) and supplier credit (document 11) each changed results by well under 1% when switched off.
