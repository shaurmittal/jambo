# 03. Store owner and employee behaviour

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on. "Baseline" means the run made for this audit: seed 42, 32 shops, 480 days.

## The short answer

**The owner** is the most developed part of the simulator. Each shop's owner has about forty habits of their own (how soon to mark down, how much cover to carry, how often to look, how much cash to keep back, how to react when money runs short). Those habits are drawn once and never change. The owner acts on the shop's own imperfect records, not on the truth, which is right.

But the simulated owner is a tireless clerk, not a person:

- They look at **every size of every style every evening**, 365 days a year, and never miss a day.
- They order from each brand about once a week like clockwork, and in two shops on nearly every evening.
- They check a few sizes of stock against the shelf on three evenings out of four, and put a record right on every second day.
- They pay 97% of supplier bills on the exact due date, never a day early, never in part.
- They never learn, never get tired, never go on holiday, never get sick, never have a hunch, never listen to a rep.

**Employees do not exist.** There is a wage bill. There are no people.

## The owner: category by category (brief section B)

| Topic | Status | What the simulator does | Evidence |
| --- | --- | --- | --- |
| Ordering decisions | Active | Each evening, for each size: recent sales (over the owner's own look-back of 14 to 56 days) x the promised wait x a cover factor, plus a safety margin, minus what is on hand and on order. Rounded to the supplier's pack. Limited by cash and by the supplier's credit | `world/buying.py`, `world/merchant.py`, `assembly_back_office.py` `_review`, `_decide` |
| Reorder timing | Active | Reviews an item every 1 to 21 days (owner's habit), skips a review with chance 0% to 40%. With `order_days` some owners order only on set evenings | `world/habits.py`, `world/order_days.py` |
| Budget constraints | Active | Orders are trimmed to the cash left after bills, promised orders and a kept-back share (0% to 40%) | `assembly_back_office.py` `_ask_the_world` |
| Supplier selection | Absent | Each style has one supplier for ever. The owner never chooses between suppliers, never switches, never splits | `world/catalog.py` |
| Product selection | Mostly absent | The range is drawn for the owner (which styles launch when). The owner chooses depth, not what to carry. With `range_drops` a style leaves when a new one arrives. In a rescue the owner can narrow the range | `world/collections.py`, `world/range_drops.py`, `world/rescues.py` |
| Markdown decisions | Active | After 20 to 180 days without a sale (owner's habit), by 5% to 70%, in steps. "INTERIM: the owner accepts every markdown the policy proposes" | `world/merchant.py`, `world/markdown_steps.py`, `assembly_back_office.py` line 2188 |
| Risk tolerance | Partial | One hidden "careful" number per owner leans several habits the same way | `world/owner_types.py` |
| Experience | Partial | `new_openings` marks some shops as newly opened, with fewer shoppers at first. The owner's skill does not differ with experience | `world/new_openings.py` |
| Learning over time | Mostly absent | Habits are fixed. The owner does remember how a style did last season (`_remember_last_season`), notices what sells all year, and adapts the lead time they expect from a supplier to what they observed | `assembly_back_office.py` `_look_back_on_seasons`, `_observed_lead_days` |
| Emotional or irrational decisions | Partial | 75% of owners change 0% to 50% of orders by a pack or to a "liked number" (5, 6, 10, 12). Half of those "doubt" slow items for 14 to 90 days | `world/habits.py` |
| Financial stress | Active | A rescue ladder: cut own pay, ask the bank, run a sale, freeze buying, clear old stock, narrow the range, buy a lighter season, ask for time, try to win shoppers back. Baseline: 16 of 32 shops began at least one effort | `world/rescues.py` |
| Inconsistent behaviour | Partial | The skipped reviews and changed orders above. Nothing bigger | `world/habits.py` |
| Missed tasks | Absent | No evening is ever missed. No bill is ever forgotten | `assembly_back_office.py` `evening` |
| Mistakes | Partial | Typing errors on deliveries. A partly wrong belief about the size curve at opening. No wrong order, no double order, no order to the wrong supplier | `troubles.py`, `world/shopper.py` |
| Relationships with suppliers | Partial | Only as a payment record: pay late and the supplier asks for cash, then stops. Trust returns after 30 to 180 clean days | `world/supplier_credit.py` |
| How decisions change when cash is limited | Active | Orders trimmed and deferred, owner's pay stopped, the rescue ladder | `assembly_back_office.py` |
| Could AI recommendations change this | Not represented | The only "policy switch" is `buying_rule` (the owner's own way, or two simple refill rules). There is no owner who accepts some advice and ignores other advice | `assembly_buying_rules.py` |

### What the owner knows each evening

Read in `assembly_back_office.py` `_line`. For every size the owner has: the recorded stock, units on order, units sold over the look-back, days since the last sale, the cash in the bank plus credit, **how many of the last 28 days the size was in stock** (from a perfect daily history of the stock record), the lead time this supplier has really kept, whether the item is marked down and for how long, and their own belief about the style.

Two of these are more than a real owner has:

- **A daily history of stock per size.** Most small-shop systems hold today's on-hand number only. "In stock 9 of the last 28 days" is something Jambo would have to build for a real shop, and only from the day it connects.
- **Exact attention to every size.** A shop with 6,000 sizes on the list (store-30 in the baseline) gets 6,000 judgments an evening.

### The owner's day, measured in the baseline

| Behaviour | Measured | A real owner |
| --- | --- | --- |
| Evenings with at least one order placed | Median shop: 155 of 480. Four shops ordered on more than 400 of 480 evenings (store-3000023: 464, store-10: 439, store-2: 426, store-3000007: 403) | Orders weekly at most for fill-ins, a few times a year for seasons |
| Order evenings per week, in weeks with any order | Median 3, across all the shop's brands | 1 or 2 |
| Orders to one brand (all the lines a shop sent to one brand on one evening) | 11,684 in the run. Middle order: 4 lines, 24 units, $752. 15% had a single line. 4% were for two units or fewer in all, 4% were worth under $100 | Believable for in-season fill-ins |
| Time between two orders to the same brand | Middle value 7 days. 39% exactly 7 days. 18% the very next day | Weekly is believable. Ordering from the same brand two days running is not |
| How often a brand hears from the shop | Middle shop: 0.8 orders per brand per week. store-3000023 has one brand and sent it an order on 464 of 480 evenings. store-10 has two brands and sent each five orders a week | A rep would ask what is going on |
| How the records hold an order | One order number per size. The 92,766 order lines carry 92,766 order numbers, and nothing in the records ties one evening's lines to a brand together | One purchase order per brand, with a header and lines. This matters for software that has to read real purchase orders |
| Lines for a single unit | 15% of lines (13,510). 29% of lines were for one or two units | Normal for fill-ins at brands that sell open stock. Not possible at brands that sell by the case |
| Largest buying evenings | store-3000023 on the first day of the run: 3,432 units, $237,460, one brand. store-12 on 22 June 2026: 958 lines, 5,002 units, $100,393, four brands, promised from the following week to the next January | A season order, written over days with a rep |
| Orders by weekday | Monday 22%, 13% to 15% on each other day, Sunday 10% | Few on a Sunday |
| Days on which at least one size was checked against the shelf | 11,068 of 14,814 shop-days (75%), a middle value of 3 sizes on such a day. 76% of checks found nothing wrong. A record was really corrected on 51% of shop-days (by shop: 5 to 458 of 480 days). Whole-shop counts: 204 mornings in 30 shops, which is the once or twice a year the founders named | A full count once or twice a year, plus fixing what one trips over. The nightly look at "the oddest few" is the generous part |
| Price tags changed | 462,448 over the run. store-30: 78,379, with 4,232 on one morning and 4,228 three days before | A few dozen on a markdown day |
| Supplier bills paid on the exact due day | 96.9%. Paid early: 0%. Paid late: 3.1% | Scattered: some early for a discount, many a week or two late as a habit |
| Payments per bill | 1.006 | Part payments are normal when cash is short |

(A first version of this table counted every size line as a separate order, which made the ordering look far stranger than it is: "958 orders in one evening", "more than half of orders for one unit". Grouped the way a retailer would see them, as one order per brand per evening, the sizes are ordinary. The table above is the corrected one.)

None of these would fail a test, and none shows in a yearly total. A shop's annual sales, stock turn and margin can all look reasonable while its owner behaves like software.

**Why this matters for Jambo.** The product's pitch is a short list of decisions each morning. In the simulator the owner already makes every decision every night with perfect attention. So the simulator cannot show the value of the one thing Jambo most plausibly adds in a real shop: noticing what a busy owner did not look at for six weeks.

### What is fixed that should move

| Fixed for the whole run | In reality |
| --- | --- |
| How soon the owner marks down | Tightens when cash is short, loosens after a good season |
| How much cover the owner likes | Changes after being burnt by a stockout or by dead stock |
| The owner's look-back window | A person remembers last Christmas, not "the last 22 days" |
| Opening hours | Change with the season and with staffing |
| Which brands the shop carries | A shop drops one or two brands and picks up one or two every year |
| The owner's presence | Two weeks off in January, a trade show in February and August, a bad flu |

## Employees (brief section C)

Search of the simulator source for employee, staff member, cashier, salesperson, commission, shift, schedule, absence, turnover, training: **no person appears anywhere.** The word "staff" occurs as the name of the payee of the wage bill, and as a share of "till said one, shelf had none" moments that get written down.

| Topic | Status | What exists | What is missing |
| --- | --- | --- | --- |
| Staffing levels | Absent | A wage amount per payday, set as 15% to 25% of expected sales | How many people are on the floor at any hour |
| Scheduling | Absent | Nothing | Everything. Jambo's Schedule page has no counterpart in the simulator |
| Productivity and experience | Absent | Nothing | A good seller converts two or three times what a new one does |
| Sales conversion effect | Absent | Conversion is one number per shop for ever | Conversion falls when the floor is short-staffed and on the days the best seller is off |
| Receiving accuracy | Partial | A chance per delivery of a typing error, the same every day | Errors cluster on the busy delivery days and with new staff |
| Inventory-count accuracy | Partial | A count corrects the record to the truth exactly | Counts are themselves wrong, especially in a hurry |
| Mistakes | Partial | Wrong ring at the till (0.1% to 4% of sales), wrong box on the shelf | Wrong price charged, discount given by a friend, a sale rung as a return |
| Absences and turnover | Absent | Nothing | The shop that opens late or closes early because someone did not come in |
| Training, communication | Absent | Nothing | - |
| Different staff on different days | Absent | Nothing | - |
| Understaffing | Absent | `cuts_hours` lowers the wage bill. Its own description says the shop is open as long as before and nobody is served differently | Lost sales when people wait and walk out |
| Theft | Partial | A chance per unit per day, the same whoever is there. About two thirds of losses are called theft (5,124 of 7,604 in the baseline) | Theft follows who is watching, what is by the door and how busy it is |

### Controlled check: do mistakes follow busy days?

In the baseline, wrong rings per 1,000 sales were 8.1 on each shop's busiest fifth of days and 9.6 on its quietest fifth. Units lost to theft and damage per 100 shop-days were 50.4 on the busiest fifth and 48.1 on the quietest. Losses by weekday were flat (1,046 to 1,124 units on each of the seven weekdays).

So error and loss are the same on a dead Tuesday as on the Saturday before Christmas. In a real shop the stock record goes wrong exactly when the shop is busiest, which is also when it matters most.

### Controlled check: the wage bill against the work

See document 05 for the table. In short: store-27 serves up to 75 asking shoppers in one hour and sells 54 pairs a day on a wage bill that buys about 42 staff-hours a week, in a shop open 63 hours a week. Its yearly wage share of sales (10.5%) looks normal. Its day is impossible.

## What a retailer would recognise, dispute and say is missing

| Recognise | Dispute | Missing |
| --- | --- | --- |
| "I reorder what sold, a bit more for the wait" | "I don't look at every size every night. I look when a rep calls or a wall looks thin" | The owner's own taste and hunches |
| "When cash is tight I stop paying myself first" | "I don't order from the same brand two days running" | The spouse, the bookkeeper, the manager who really does the ordering |
| "I leave markdowns too late" | "I pay some bills late on purpose and some early for 2%" | Holidays, illness, burnout |
| "Some suppliers cut me off when I paid late" | "My staff make or break a Saturday" | Reps, trade shows, buying groups |
| "I favour round numbers" | "We count once a year, in January, and it takes all day" | Advice the owner half-follows |
