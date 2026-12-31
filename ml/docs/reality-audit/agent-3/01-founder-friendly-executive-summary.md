# 01. Founder-friendly executive summary

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c` on branch `shaurya/simulation`, every audited setting on. Written 30 December 2026.

## What this is

Three agents were asked to audit how real the shop simulator is. My part was to attack it: to assume that parts which each look reasonable can add up to a business no retailer would recognise, and to look for problems that ordinary tests and yearly totals would not show.

I read the code, ran the simulator as it stands, and changed nothing in it. I made one large run (32 shops, 480 days, 41 million rows) and 17 smaller runs of the same 12 shops for a year, each with one mechanism switched off or changed, to measure what each mechanism really does. I trained no model and did not open the real datasets that are reserved for testing.

I recorded my own findings before reading the other agents' work. This document is the summary. The other 17 documents hold the detail and are listed at the end.

## The short answer

**The simulator is a careful model of stock and cash. It is not yet a model of a shop.**

It has about eighty mechanisms, each described and tested with care. Nearly all of them are joined to each other through two numbers only: how many pairs are on the shelf and how much money is in the bank. Whatever a real shop joins together through people, through the owner's attention, through reputation, through price or through the season is not joined here.

That matters for one reason above all. **An AI can score very well in this simulator by giving advice that would hurt a real shop.** I found eight such policies and ran four of them. The clearest: never marking anything down raised gross margin in 12 of 12 shops.

So the simulator is useful today for checking that software copes with realistic-looking, messy tables. It is not yet a fair judge of which advice is good.

I give no single realism score, as the brief asked. A single number would hide that some parts are strong and others point the wrong way.

## The retailer test

The brief's final question: if an experienced independent shoe retailer saw every part of this simulated world, what would they recognise, what would they dispute, and what would they say we forgot?

No retailer has been asked. This is my reading of the code and the runs. Document 17 holds the questions that would turn it into evidence.

### What they would recognise

| In the simulator | Why it rings true |
| --- | --- |
| The stock file and the shelf disagree | Every size has a recorded count and a true count. They differ on 12% of size-days, through theft, damage, receiving mistakes, wrong boxes and late entries |
| Suppliers deliver late and short, and the owner gives up on an order | When the owner gives up on a late order, it is typically 12 days after the promised date. The one owner the founders asked said about 15 |
| Money runs out while the stockroom is full | 13 shops put off orders for lack of money. 16 began some kind of rescue: a sale, a loan, the owner cutting their own pay |
| A whole-shop count once or twice a year | This is what the founders said, and it is what the count does |
| Orders of a believable size | A typical order to one brand is 4 lines, 24 pairs and $752, about once a week |
| Sizes that are out for weeks | The middle empty spell lasts 11 days. One in seven lasts two months or more |
| Some shops lose money | 12 of 32 paid out more than they took in before the owner took anything. The owner's estimate was 1 or 2 small shops in 5 |
| Customers who walk out, take something else, or leave a name | All three exist. About a third of shops take names for a missing size |

### What they would dispute

| In the simulator | What a retailer would say |
| --- | --- |
| Tripling every price changes nothing about how many people ask to buy | "Then I'd do it tomorrow" |
| Cutting staff hours saves wages and loses no sales, to the unit | "Who is selling the shoes?" One shop sells 54 pairs a day on 42 staff-hours a week |
| The shop is out of its best sizes exactly as often as its worst (29% of days) | "The 9s and 10s are the first thing I check" |
| The owner never learns that anyone asked for something that was not there | "My staff tell me the same afternoon." In one shop 211 people asked for one size while its delivery ran seven weeks late, and nothing in the records shows the owner doing anything about it |
| The owner looks at every size of every style every evening, and never goes more than 5 days without acting | "In December I don't look at anything" |
| Never marking down makes more money, in every shop | "Old stock is poison" |
| Stock costs nothing to keep. One shop holds 428 pairs of a single size. 41% of all stock at the end is dead | "Where would I put it, and who paid for it?" |
| A style's season starts on a random date, different for every shop | "Spring is spring" |
| 2,015 people through the door on an ordinary Thursday, eight times normal, for no reason | "Something happened that day. What?" |
| Returns of up to 36% of sales. A worn pair refunded in full after four months | "That's an online number. And no." |
| An owner taking $8,180 a month from a shop that sells five items a day | "That shop was never open" |
| Serving customers well brings in nobody new | "That's the whole business" |

### What they would say we forgot

1. **The people.** There are no employees, only a wage bill. Nobody is good or bad at selling, nobody is new, nobody quits, nobody is off sick.
2. **The owner as a person.** No day off, no trade show, no bad month, no limit to what one person can look at in an evening.
3. **The room.** No back room, no shelf limit, no display pair, no "we have it somewhere".
4. **What the shoes are.** No boots, sandals or runners. No product type at all, so weather and season can change how many people come but never what they buy.
5. **The rep.** No supplier ever offers anything: no closeout, no pre-season discount, no "take the collection or lose the hot shoe", no return to the vendor.
6. **The town.** No competitor, no economy, no shared good and bad weeks. Apart from sharing the weather, two shops in the same region move together no more than strangers (correlation of daily visits 0.02).
7. **Everything outside the door.** No online shop and no customer who checked a price online first.
8. **A tenth of the bills.** No sales tax, utilities, insurance, marketing, software or accountant.
9. **The mess in a real till.** No "misc" key, no duplicate product codes, no change of system halfway through. The records are wrong, inside a perfectly tidy file.

## Ten findings, with the evidence

Each of these was measured, not only read. "Paired run" means the same 12 shops for the same year, with one thing changed.

| # | Finding | Evidence | Why it matters to Jambo |
| --- | --- | --- | --- |
| 1 | **Marking down loses money.** | Paired run with markdowns and promotions off: gross margin up 18% (Canadian shops) and 13% (US shops), higher in 12 of 12 shops | An AI judged here learns "never discount". Markdown and dead-stock advice cannot be evaluated |
| 2 | **Stock is free.** | Paired run with three times the opening stock: fewer missed sales, more units, more margin, and nothing pushes back. Holding cost is added on paper afterwards; the scoring tool's own notes say no shop ever paid it | "Buy more of everything" wins every buying comparison |
| 3 | **Staff do not sell.** | Paired run with hour-cutting off: sales identical on 100% of days | The Schedule page has nothing to be measured against |
| 4 | **The owner is deaf.** | The owner's information holds no count of requests. The best-selling tenth of sizes is empty on 29% of days, the same as the slowest half | Jambo's main claim (capturing demand the till never sees) is measured against an owner who hears nothing. Any system given that information wins easily |
| 5 | **The owner is tireless.** | Longest gap with no owner action: 1 to 5 days in all 32 shops. 97% of supplier bills paid on the exact due day | The gap Jambo is meant to fill, things a busy owner did not get to, does not exist here |
| 6 | **Wrong records barely matter.** | Paired run with theft, receiving mistakes and late entries off: units up 0.3% to 0.4% | Reconciliation advice would look worthless here. In a real shop that counts once a year it is not |
| 7 | **Good service grows nothing.** | How well a shop served its customers in 2026 has no relation to how its visits changed a year later (rank correlation 0.12, and 0.01 once shops hit by a one-off loss of customers are set aside). The code has a way to lose customers and none to gain them | "Fewer missed sales today, more customers next year" cannot be shown |
| 8 | **Price is ignored.** | Demand code called directly: list price times three, no change. 30% off: no change to +7% in 6 of 8 shops, +35% and +89% in the other two | Nothing about pricing can be tested |
| 9 | **Seasons and weather are noise.** | A seasonal style starts on a random day. Weather is redrawn every three days with no memory | A forecasting method gets no credit for knowing the calendar and no penalty for ignoring it |
| 10 | **Many shops were never businesses.** | 23 of 32 owners took out more than the shop made. Four shops began a rescue within two weeks of opening | Averages across shops describe businesses that are dying from day one |

Five of the thirteen stress scenarios in the brief cannot happen at all: a salesperson quitting, the owner being away, a competitor opening, a supplier pushing a bad deal, and a busy employee who keeps ringing sales up wrongly. In two more (a shoe going viral, a long spell of bad weather) the visible part happens and the part that matters does not. Document 14 walks through each one.

## What the simulator can and cannot be used for today

| Use | My view |
| --- | --- |
| Checking that software runs correctly on realistic-looking tables | Suitable |
| Developing forecasting methods that must cope with stockouts, returns, late entries and wrong records | Useful as a first test bed. Not evidence of accuracy in a real shop |
| Comparing buying rules | Only once stock has a cost and a limit inside the run |
| Judging markdown advice | Not usable. It rewards the wrong answer |
| Judging dead-stock, cash-flow or reconciliation advice | Not usable for the value of the advice. Usable for checking a prediction against the hidden truth |
| Judging supplier-offer or payment-priority advice | Not possible. Those situations do not exist |
| Telling anyone outside that a result here predicts a real shop | Not supported by anything I found |

Your decision of 27 December (a store's own data makes that store's predictions and does not train a model) already limits the damage on the training side. The risk that remains is in evaluation: choosing between methods, or deciding which features are worth building, by how they score in this world.

## Where the numbers come from

The brief asks that five things be kept apart. For the simulator as a whole:

| Level | What I can say |
| --- | --- |
| Implemented | About eighty mechanisms exist and are switched on |
| Correctly implemented | Not assessed by me. I did not run the 248 test files or look for bugs |
| Plausible | Mixed. Stock and cash are plausible in kind. The findings above are not |
| Supported by evidence | Almost nothing. Of the 175 assumptions in my register, 17 are credited in the code to a founder or to the one shop owner who was asked. None rests on a measurement. The rest are engineering judgement |
| Independently validated | Nothing by this audit |

Most numbers are drawn fresh for each shop from a wide range, which is honest about not knowing. It also means a wide range is not evidence, and wide ranges combined at random produce shops like the $8,180-a-month owner above.

## How far to trust this audit

1. **I read about a third of the code line by line** (11,004 of 33,708 lines), and pulled numbers from much of the rest by search. I did not read or run the tests.
2. **One seed.** Every run used development seed 42. The paired-run results could shift with another seed. The direction of the big ones (markdowns, stock, staff) is large and the same in nearly every shop, so I expect those to hold.
3. **I was wrong five times, each time against the simulator.** I first wrote that stock was recounted on three days in four (a real correction happens on half of days, and whole counts are once or twice a year as you said), that owners almost never cancel late orders (they do, in about 12 days), that the owner writes hundreds of tiny orders (that was how the record is laid out, not behaviour), that one mechanism was about waiting for stock (it is about waiting for a markdown), and that founders were credited for 4 numbers (it is 17). All five are corrected in every document. An audit told to attack will lean this way, so weigh my other criticisms with that in mind. The findings I rest most on are the paired runs, which compare the simulator with itself.
4. **No retailer was consulted.** Document 12 imagines fifteen points of view to find gaps. Those are thought experiments, not interviews.

Document 18 lists every file read and not read, and everything still unknown.

## What I would do first

These are the six top items from the roadmap (document 16). Four are rules for how the simulator is used and can start today.

| # | Item | Cost |
| --- | --- | --- |
| P0-1 | Do not use the simulator to judge markdown, dead-stock, cash-flow, reconciliation, supplier-offer or payment-priority advice until the matching fixes are in | Nothing |
| P0-2 | Always report healthy shops and distressed shops separately, and always compare with the plain "weeks of stock" rule as well as with the simulated owner | Small |
| P0-3 | Give stock a cost and a limit inside the run | One to two weeks |
| P0-4 | Make marking down able to be the right decision: old stock must lose value with age and season | One to two weeks, after P0-3 |
| P0-5 | Decide what the simulated owner hears about missed requests, or say on every result that the owner hears nothing | Small, once a retailer has given a number |
| P0-6 | Stop generating shops that were never businesses, or mark them | Small |

The principle behind the order: the simulator has many mechanisms and few links between them. Joining two things that already exist, or giving an existing thing a cost, is worth more than adding another mechanism.

## Five questions to put to a real retailer first

Document 17 has the full list and what each answer would change.

1. Out of ten people who ask for something you do not have, how many do you hear about, and what do you do?
2. If you raised every price 10% tomorrow, what would happen?
3. How much do your sales depend on who is working that day?
4. How many pairs can you physically hold, and what happens when you are over?
5. Out of 100 pairs sold, how many come back, and when do you say no?

## Three decisions for the founders

1. **Is it acceptable that a year's score here depends almost only on how deep the shop buys and on not discounting?** If not, P0-3 and P0-4 come before any comparison of methods.
2. **Which missing link matters most to Jambo's story:** good service growing the business, staff affecting sales, or the owner's limited time? Each is weeks of work. I would not attempt all three.
3. **What is the simulator for now?** After the decision of 27 December it no longer trains a shared model. If its job is to test software and to rehearse methods before real pilot data arrives, much of the roadmap below P0 can wait for real retailers to say what matters.

## Where to find the rest

| Document | What it holds |
| --- | --- |
| 00 Progress | State of the work, scripts, how to rerun everything |
| 02 Complete assumption register | 175 assumptions, each with its value, range, source and what would test it |
| 03 Store owner and employee behaviour | The owner's routine, habits and what staff are and are not |
| 04 Customers and demand | How a visit becomes a request and a sale. The price and range experiments |
| 05 Daily store operations | A simulated day, step by step, against a real one |
| 06 Inventory and purchasing | Stock, size runs, ordering, dead stock |
| 07 Suppliers and supply chains | Lateness, short shipments, credit, what suppliers never do |
| 08 Finance and cash flow | Costs present and absent, owner pay, the rescue steps, store-22 |
| 09 External environment | Weather, calendar, what is outside the shop |
| 10 Data quality and human errors | Which mistakes exist, how often, and what they change |
| 11 Interactions and feedback loops | The full paired-run table. Loops that exist and loops that are missing |
| 12 Missing real-world behaviours | Fifteen imagined points of view, and what each would say is absent |
| 13 Ten simulated store case studies | Ten shops from the baseline run, reconstructed from their records |
| 14 Adversarial realism tests | The thirteen scenarios, each with the five answers the brief asks for |
| 15 AI training and evaluation risks | The nine AI tasks, and how each could be gamed |
| 16 Prioritised realism improvement roadmap | P0 to P3, and what is unnecessary |
| 17 Questions for real retailers | A one-hour list of fifteen, then by topic |
| 18 Source coverage and outstanding unknowns | What was read, run and not, and the comparison with the other agents |
