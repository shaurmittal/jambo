# 12. Missing real-world behaviours (the unknown unknowns)

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on.

## How to read this document

**Nothing in the "what a real person might say" columns is research.** Nobody was interviewed. These are hypotheses I built from first principles about how an independent shoe or clothing shop works, written as things each kind of person might plausibly tell you. Each one needs a real retailer to confirm or reject it. They are here so that the founders can ask about them.

The "in the simulator" columns are different: each was checked against the code at `b289c9c`. "Absent" means I searched the simulator source for the concept and found no mechanism (the search terms are listed in document 18).

The last column answers the brief's question "does it genuinely need to be simulated?" with one of:

- **Yes (P0 or P1)**: leaving it out can make a model or a recommendation look good here and fail in a shop.
- **Worth it (P2)**: changes results in situations that matter.
- **Detail (P3)**: adds colour, little effect on Jambo's decisions.
- **No**: not needed for what Jambo does. Say so in the data card and move on.

## Part A. Fifteen perspectives

### 1. A shop owner with 25 years of experience (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "I buy from the rep. She tells me what's selling in the other shops in my area and I trust her more than my own numbers." | Absent. No rep, no information from outside the shop's own records. The owner's belief in a new style comes from a private "eye" (a noisy copy of the hidden truth) | Worth it (P2). It is where real cold-start information comes from, and Jambo's cold-start forecasts will compete with it |
| "I know my regulars by name. Forty families are a third of my business. When Mrs. K stops coming I notice." | Absent. Every visitor is a fresh draw. There are no persons, only a count | Yes (P1) for anything about reputation or lost customers; No for item forecasts |
| "I never mark down my bread-and-butter styles. They carry over to next year." | Partial. Core styles are refilled all year, but the markdown rule (no sale for 20 to 180 days) applies to any size of any shoe, core or not | Worth it (P2): markdown recommendations on carry-over styles are the classic bad advice |
| "At the end of the season I send the dogs back, or the brand gives me markdown money, or I swap them for next season's." | Absent. Stock, once bought, can only be sold to shoppers or cleared to an anonymous buyer for 5% to 50% of cost | Yes (P1) for deadstock and markdown decisions: the real alternatives to a markdown do not exist here |
| "Two of my brands won't let me advertise below their price until a certain date." | Absent | Worth it (P2) for markdown recommendations |
| "I've had the same landlord for 20 years. In a bad year I call him." | Active (`rescues` "ask for time", `lower_rent`) | Already there |
| "In December I don't look at anything. I just sell." | Absent. The owner's diligence is the same every evening of the year | Yes (P1): the stock record and the ordering are worst exactly when sales are highest |
| "I keep a few sizes back for my good customers." | Absent | No |
| "I pay the brands I need first, and let the others wait." | Partial. Rent, wages, bank and carrier are paid first; then suppliers strictly oldest bill first. No preference between brands | Yes (P1) for "supplier payment prioritisation": the simulated owner has no priorities to improve on or learn from |

### 2. A newly established owner (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "Brands wouldn't open an account with me, or wanted prepayment for the first year." | Partial. `supplier_credit` gives credit by a limit in weeks of expected buying. A new shop has no special status with suppliers apart from having no planned-sales history | Worth it (P2) |
| "I over-bought my opening order because the minimums added up." | Partial. Minimum orders exist (`smallest_order`). Opening stock is drawn as 6 to 10 weeks of expected sales, not built from minimums | Detail (P3) |
| "Nobody knew I was here for six months." | Active (`new_openings`: 30% to 100% of shoppers at first, all after 90 to 540 days) | Already there |
| "I had no idea what sizes to buy." | Active (the buyer's own partly-wrong size curve; a new owner has half the "eye") | Already there |
| "I was the only one working, so when I was sick the shop was shut." | Absent. A closed day has no cause | Detail (P3) |

### 3. A financially struggling owner (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "I pay a bit to everyone so nobody cuts me off." | Absent. A bill is paid in full or not at all (`_pay_bills`, marked INTERIM) | Yes (P1) for cash-flow and payment advice |
| "I put the rent on my credit card. Then the card was the problem." | Partial. `credit_line` exists and is **off** in the audited set | Worth it (P2). The founders are already asked about it |
| "I stopped paying sales tax to make payroll." | Absent. No sales tax is collected or remitted, so there is no quarterly cash cliff | Worth it (P2) for cash-flow forecasting: tax and seasonal bills are what real cash crises are timed by |
| "I bought cheap closeouts to have something on the wall." | Absent. No off-price buying | Detail (P3) |
| "I couldn't buy the shoes that sell because the brand had me on hold, so I sold what I had, which was the wrong stuff, so I had even less money." | Active. This loop exists (`supplier_credit` standing, budget-limited orders, `lost_shoppers`). See document 11 | Already there, and it is strong |
| "I ran a big sale to make rent." | Active (`rescues` "sale": 15% to 35% off for 3 to 14 days, at most 3 a year) | Already there, but in most shops the shoppers do not react to it (document 04) |
| "I took less home." | Active (`rescues` "own pay", `owner_pay` stops in a loss for 75%) | Already there |

### 4. A highly successful owner (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "We grew 10% a year for five years because people tell their friends." | Absent. A shop's customer base is drawn once. Good service can only avoid losing shoppers; it can never win new ones. Growth is an outside drift, unrelated to anything the shop does | Yes (P1): the upside of good decisions is capped, which biases every dollar comparison towards "avoid misses" and away from "build the business" |
| "I opened a second location and move stock between them." | Absent. One shop, one owner. No transfers | No for now (Jambo's first customers are single shops). Say so |
| "I get first pick and better terms because I pay on time." | Absent. Paying early or reliably earns nothing. Paying late costs credit | Worth it (P2) for payment advice |
| "My staff sell. My best one does twice what the others do." | Absent | See document 03 |

### 5. A store manager (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "The owner approves orders. I write them up and wait three days for a yes." | Absent. Decision and execution are the same instant | Yes (P1) for evaluating recommendations: there is no delay or refusal between "recommended" and "done" |
| "Half my day is receiving in season." | Absent | See document 05 |
| "The count is always off after a sale weekend." | Absent. Errors do not depend on how busy the shop was | Yes (P1), document 10 |

### 6. An experienced salesperson (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "If we don't have the 9, I bring out the 9 in two other shoes and a 9.5. Most people buy something." | Partial, and in the wrong place. Whether a shopper accepts something else is a property of the shop's shoppers (0 in half the shops, else 10% to 95%). It has nothing to do with who is serving | Yes (P1): in real shops substitution is largely made by the salesperson. Half the simulated shops have none at all |
| "I always bring socks or a care kit to the register." | Absent. No add-on products exist | Detail (P3) for forecasting, but real margin lives there |
| "I'll knock 10% off to close a sale." | Absent. The till price is the only price | Worth it (P2): real "paid" prices are noisier than tags, which matters for learning price response |
| "I tell them it's coming Thursday and take a deposit." | Partial. `comes_again`: about a third of shops take names and call when a box brings the size. The list is hidden from the owner, who never orders because of it. No deposit, no special order placed for that person | Already close enough |

### 7. A newly hired employee (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "I couldn't find it in the back, so I said we were out." | Partial. Only the wrong-box mix-up, which moves a pair to the next size's count | Yes (P1): "in the building but not sold" is a major real cause of the gap between record and sales |
| "I rang it up under the wrong colour because the tag was missing." | Active (`wrong_rings`: 0.1% to 4% of sales in 75% of shops) | Already there. But the chance is the same for a new hire in December as for the owner in February |
| "Nobody showed me how to do a return, so I did a no-sale and gave cash." | Absent. Every return is recorded correctly against its sale | Worth it (P2) for reconciliation |

### 8. A cashier (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "When the line is long I scan one pair twice instead of both pairs." | Absent. One line on the till is always one unit of what the till was told | Detail (P3) |
| "The system went down so we wrote them on paper and I typed them in the next day. I may have missed a few." | Partial. Late entry exists and is complete: every late sale is keyed in next morning, none is lost | Worth it (P2): a sale that never reaches the records is the one error the simulator cannot make |
| "People pay cash, card, gift card, or split it." | Absent. No tender type. Card fees are charged on all sales | No |

### 9. A stockroom employee (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "The box said 12 pairs. There were 11, and one was two left shoes." | Partial. Short shipments exist (supplier side) and typing errors exist (shop side). A defective or mismatched pair on arrival does not | Detail (P3) |
| "They sent the wrong colour." | Absent. A delivery is always the item ordered | Worth it (P2) for invoice matching |
| "We're out of room. The new boots are in the hallway." | Absent. No capacity of any kind | Yes (P1): see document 06. Nothing in this world stops a shop from holding ten times its stock except money |

### 10. A supplier's sales representative (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "If you take the new line in three colours I'll give you 60 days and free freight." | Partial. Carton quantity discounts (5% or 10%) and fixed terms per brand. No negotiated deal, no bundle, no pressure | Yes (P1) for "supplier offer evaluation": the offers Jambo is meant to evaluate are much simpler here than in life |
| "You need to do $15k a year with us to keep the account." | Absent. Only a per-order minimum | Worth it (P2) |
| "The hot shoe is allocated. You get 12 pairs, not 36." | Partial. A brand can be out of a size (`supplier_stock`), and of a seasonal hit (`seasonal_sells_out`, **off** in the audited set). No allocation by account size | Worth it (P2) |
| "I can see what you sold through and I'll tell you what to reorder." | Absent | Detail (P3) |
| "Book now for fall and get 5% off." | Absent. Ordering ahead (`season_orders`) has no price advantage | Worth it (P2) |

### 11. A wholesale distributor (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "At-once stock is on our website. Shops check before they order." | Absent. The owner learns that a size is unavailable only after ordering it, 1 to 5 days later | Worth it (P2): makes reordering harder than it is, and hides information a real system could use |
| "Small accounts ship when the truck is full." | Partial. Lead times and lateness are per brand, not per account | Detail (P3) |
| "We cut off anyone 60 days past due, but a good account gets a phone call first." | Partial. Cut-off is by a fixed number of days per brand, the same for every shop | Detail (P3) |

### 12. An accountant (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "His problem isn't sales, it's that he takes too much out." | Active (`owner_pay`), and it is hidden from the shop's records | Already there |
| "Sales tax, payroll tax, income tax estimates: four times a year the account empties." | Absent | Worth it (P2) |
| "Inventory on the books is at cost. Half of it isn't worth that." | Absent. No valuation, no write-down, no shrink write-off at year end | Detail (P3) |
| "Insurance, utilities, software, accountant, card terminal: another 6% to 10% of sales nobody plans for." | Absent. Costs are goods, rent, wages, card fees, freight, a loan. Nothing else | Worth it (P2): profitability is overstated for every shop by the same missing slice |

### 13. A regular customer (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "I come in every August for the kids' school shoes." | Partial. Back-to-school raises visits. No one person returns each year, and nobody buys for two different-sized children: a second item is always in the buyer's own size (`assembly.py` `_shoppers`) | Worth it (P2): family baskets across sizes are the core of children's shoe retail |
| "I wait for their January sale." | Active (`patient_shoppers`), in two thirds of shops | Already there |
| "I looked online first to see if it was cheaper." | Absent | Yes (P1) as a missing reason: price here has no outside reference at all |
| "She knows my size and calls me when my brand comes in." | Absent | Detail (P3) |

### 14. A dissatisfied customer (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "Nobody helped me for ten minutes so I left." | Absent | Yes (P1), with staffing |
| "They never have my size. I stopped going." | Active (`lost_shoppers`), as a store-wide share, forgotten with a half-life of 14 to 90 days | Already there. Note that size-specific loyalty (the size 13 customer) is not: the memory is one number for the whole shop |
| "They wouldn't take it back." | Absent | Detail (P3) |
| "I told everyone." | Absent. One shopper's experience affects only the same pool's chance of returning | Worth it (P2) |

### 15. A retail loss-prevention specialist (hypotheses)

| What they might say | In the simulator | Needed? |
| --- | --- | --- |
| "Most loss is internal or at the register, not shoplifting." | Absent. All loss is a unit vanishing from the shelf with a fixed daily chance per unit. No till-side loss, no employee | Worth it (P2) for reconciliation: real shortages show up as cash or margin gaps as well as unit gaps |
| "Theft goes up with traffic, with certain products, and when the floor is thin." | Absent. Loss depends only on how many units sit on the shelf. A $20 flip-flop and a $250 boot are equally likely to go | Worth it (P2) |
| "Return fraud: bringing back last year's pair in this year's box." | Absent | Detail (P3) |
| "Loss shows up at the count, and the count happens once a year, so nobody knows when it happened." | Active. This is how the simulator works | Already there |

## Part B. The twelve tests from the brief

### Things that happen in reality but cannot happen here

1. A shopper leaves because nobody was free to serve them.
2. Stock is in the building and cannot be sold (unopened box, lost in the back, held for someone, on display only).
3. A shop grows because it is good.
4. Unsold stock goes back to the brand, or is swapped, or earns markdown money.
5. A shop runs out of room.
6. A recommendation is approved late, half-carried-out or ignored.
7. A sale never reaches the records at all.
8. A competitor does something (opens, closes, discounts). `lasting_loss` is the only stand-in and it has no cause the shop can see or answer.
9. The shop's price is compared with anyone else's. List price has no effect on demand (document 04).
10. A customer buys for two different sizes in one visit.
11. A tax bill.
12. The owner is ill, away, tired or overwhelmed.
13. A brand ships the wrong thing.
14. Two shops sell the same shoe (style ids are private to each shop).

### Things that happen here but would rarely happen in reality

1. An owner re-evaluates every size of every style every night with exact history.
2. A shop with 300 styles receives every box, re-tags every markdown and completes a count before the doors open.
3. Shops where almost nobody accepts an alternative. Measured in the baseline: substitutes were 1% of requests in store-1000028 and store-1000029, 2% in store-4000014, 3% in three more. With every audited setting on, the "never" case of the base rule is softened by shopper kinds, so it is "almost never" in about a fifth of shops, not "never" in half.
4. Shops where 30% to 36% of everything sold comes back. Measured in the baseline: seven of 32 shops above 30%, three at 0%.
5. A shop whose shoppers do not react to any discount of any depth (document 04).
6. A seasonal shoe whose season starts on an arbitrary date unrelated to the calendar, so a shop's "seasons" are spread evenly round the year (document 04).
7. A unit of stock that stays at exactly the same wantedness whatever its price tag says, for ever.

### Things that happen for the wrong reasons

1. **Shops fail mostly by draw, not by decision.** Measured in the baseline (document 08): 12 of 32 shops paid out more than they took in before the owner took anything, four began a rescue effort within the first two weeks of the run, and store-22 was drawn with an owner's pay of $8,180 a month on a shop that sold five items a day.
2. **Substitution is a property of the crowd, not of the service.**
3. **Closed days are dice.** They are not weather, illness or staffing.
4. **Record errors are dice.** They are not workload.
5. **An owner's mistakes are fixed habits or dice.** An order changed "by hand" is one pack more or less at random. It is never optimism about a shoe the owner loves, or fear after a stockout.

### Things at unrealistic frequencies, unrealistically consistent, random or independent

See documents 04 (demand), 10 (errors) and 11 (interactions), each with measurements.

### Things with no consequences when they should have them

1. A long queue. 2. A price far above the market. 3. Paying suppliers early. 4. Running a superb shop. 5. Holding any amount of stock (beyond the money in it). 6. Cutting staff hours: the wage bill falls and nothing else changes (`cuts_hours`, by its own description). 7. Returning 40% of purchases: the shop never tightens its policy.

### Things that are unrealistically easy for the owner

1. Knowing exact on-hand per size every evening (subject only to the modelled errors).
2. Knowing days-in-stock per size for the look-back window, to correct sales pace for stockouts (`stock_aware_buying`). Almost no real owner has this number. It is close to the heart of what Jambo sells.
3. Ordering any size of any shoe on any evening in units of one (softened by `smallest_order`, packs and cartons).
4. Never forgetting an order, a bill or a count.

### Things that require information the owner would not possess

1. `informed_opening` and the owner's "eye": opening stock leans towards the styles that are *truly* more wanted, through a noisy copy of the hidden appeal. This is a modelling device for buyer skill, and it is labelled as such in the code. Its side effect is that **how deep a shop stocked a style on day one is evidence of how much shoppers want it**, by construction. Measured in the baseline (`a4_economics.py`): the rank correlation between a style's opening units and the number of times it was later truly asked for was 0.375 in the median shop (from -0.18 to 0.70).
2. `stock_aware_buying`, as above.
3. `SELLS = 0.62` in `world/costs_of_sales.py`: rent is set from what "a usual shop of this world sells of all that is asked for". The landlord's rent is calibrated to the simulator's own outcome.

### Things that become impossible because of hardcoded rules

1. A second item in a different size from the first.
2. Selling a pair the record says is there but the shelf does not have (correct), and equally *not* selling a pair that is physically there in the right box (never happens: if it is on the shelf and asked for, it is sold, always).
3. More than one unit of a variant lost in a day.
4. A partial payment of a bill.
5. A return after 120 days, or for more or less than was paid.
6. Any change in an owner's habits during a run.

### Behaviours engineers might call irrational that real retailers show (hypotheses)

| Behaviour | In the simulator |
| --- | --- |
| Refusing to mark down because "I paid $60 for that" | Partial: 0% to 50% of slow items keep full price, by dice per item, not by what was paid or how the owner feels about the shoe |
| Reordering a shoe because the owner likes it | Absent |
| Buying more after a good week (recency) | Partial: the look-back window (14 to 56 days) makes every owner recency-driven to a fixed degree |
| Never buying a brand again after one bad delivery | Absent |
| Over-ordering after a painful stockout | Absent. `careful_refills` goes the other way (most owners under-order until a shoe proves itself) |
| Keeping the shop "full" because empty shelves look like failure | Partial: `owner_pay` kind "into stock", and `level_shelves` |
| Round numbers, dozens | Active (liked numbers 5, 6, 10, 12) |
| Paying the supplier who calls most | Absent |
| Ignoring the report | Absent, and this is the one that matters most for Jambo |
