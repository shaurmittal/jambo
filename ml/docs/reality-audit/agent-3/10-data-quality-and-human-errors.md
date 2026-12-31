# 10. Data quality and human errors

Agent 3 (adversarial realism challenge). Simulator commit `b289c9c`, every audited setting on. "Baseline" means the run made for this audit: seed 42, 32 shops, 480 days, 18,076,225 size-days of stock records.

## The short answer

The simulator produces **wrong numbers inside a perfect file**. Stock counts drift from the truth in five well-chosen ways, and that part is good. But the file those numbers sit in is cleaner than any real point-of-sale export has ever been: every sale has a correct product code, every return points to its original sale, no row is missing or duplicated, product codes never change, and there is a stock history for every size on every day.

A model or agent that learns on this data learns to distrust a stock number a little. It does not learn to cope with the things that break real integrations in the first week: duplicate products, "MISC SHOE $59.99", a returns line with no receipt, a system switch in 2024, three months with no data.

## What can go wrong in the simulated records

All five are active in the audited set. All are drawn per shop, so some shops are tidy and some are a mess.

| Error | How it works | Baseline count | Evidence |
| --- | --- | --- | --- |
| Shrinkage (theft, damage) | Each unit on the shelf may vanish, with a daily chance of 0.0025% to 0.04% by shop. The record does not change | 7,604 units lost (5,124 theft, 2,480 damage) | `troubles.py`, `record_habits.py` |
| Delivery typed in wrong | 0.5% to 12% of deliveries by shop, off by 1 to 6 units, too many in 10% to 90% of mistakes | 2,648 of 92,158 receipt lines (2.9%) | `record_habits.py` |
| Sales keyed in late | On a "paper day" or a "connection down" day, sales from some moment until close are entered the next morning | 4,504 sales (0.7%), entered 12 to 46 hours late, 19 hours on average | `record_habits.py` |
| Wrong ring at the till | 0.1% to 4% of sales by shop (never in a quarter of shops): the neighbouring size or another colour is rung up | 5,096 sales (0.8%) | `world/wrong_rings.py` |
| Wrong box on the shelf | After a try-on a pair goes back in the neighbouring size's box, so the next shopper gets the wrong size or is told "none left" | 19,217 pairs | `world/wrong_boxes.py` |

And one thing that repairs them:

| Repair | How it works | Baseline |
| --- | --- | --- |
| Stock count | Whole-shop counts 0 to 4 times a year, most just after Christmas, plus up to 20 odd sizes checked a night by 70% of owners. A counted size is set exactly to what is on the shelf | 131,536 checks on 11,068 of 14,814 shop-days. 31,087 of them changed the record |

### How wrong the records end up

| Measure (all size-days, all shops) | Share |
| --- | --- |
| System number differs from the shelf | 12.2% |
| System too high | 7.7% |
| System too low | 4.5% |
| System says in stock, shelf is empty ("phantom stock") | 1.1% |
| System says none, shelf has some ("hidden stock") | 0.7% |
| System shows a negative number | 0.03% |
| Largest gap on one size | 20 units |

By shop the share of wrong size-days runs from 0.7% (store-22) to 47% (store-6). It does not build up over time: 13.9% in the first 120 days, 10.7% in the last.

I could not check these levels against a real shop, and did not open the real test dataset. One well-known published study of a large chain (DeHoratius and Raman, 2008) reported about 65% of item records wrong. I cite it from memory and did not re-read it for this audit, and a chain is not an independent. If anything like it holds for independents, 12% is far too clean, and the reason is in the next section.

## Where the simulated records are too clean

### 1. Somebody checks stock on three days out of four

A first version of this section said the record was "corrected by a count on 75% of all shop-days". That overstated it, and it is corrected here.

What the baseline shows:

| Measure | Value |
| --- | --- |
| Shop-days on which at least one size was checked against the shelf | 11,068 of 14,814 (75%) |
| Sizes checked on such a day | Middle value 3. One day in ten: 16 or more |
| Checks that found nothing wrong | 76% (100,449 of 131,536) |
| Shop-days on which at least one record was really corrected | 7,515 (51%). By shop: 5 to 458 of 480 days |
| Mornings on which 100 or more sizes were counted (a whole-shop count in progress) | 204, in 30 of 32 shops |

The whole-shop counts match what the founders said: once or twice a year, mostly after Christmas (`world/stock_counts.py`: none for 7% of owners, one for 50%, two for 36%, four for 7%). That part a retailer would recognise.

The generous part is between counts. Seven owners in ten look into "a few odd items an evening, the oddest first" (1 to 20 of them), every evening, and staff write down 20% to 100% of the times the till said one and the shelf had none. The result is a record that somebody repairs a little on every second day of the year. A real independent fixes a number when it trips over one, in bursts, and not as a nightly routine with a ranked list of oddities.

### 2. Counts are perfect

A count sets the record to the truth, exactly (`core/store_run.py`, "The record is set to what is there"). Real counts are done in a hurry, by tired people, with boxes in the wrong place. A meaningful share of count "corrections" make the record worse.

### 3. Errors do not follow busy days or particular people

Measured: wrong rings per 1,000 sales were 8.1 on each shop's busiest fifth of days and 9.6 on its quietest fifth. Losses were flat across weekdays. Every error is an independent throw of the dice. In a shop, errors come in clumps: the Saturday the new part-timer worked alone, the December delivery nobody had time to check, the week the owner was away.

Clumped errors are harder for any reconciliation method than scattered ones, so a method tuned here is tuned on the easy case.

### 4. The catalogue is perfect and permanent

| Real export | Simulator |
| --- | --- |
| The same shoe exists under two or three product codes (re-entered each season, or by a different person) | One code per size, for ever |
| Codes are reused for a different shoe next year | Never |
| Sizes typed as "9", "9.0", "09", "9M", "EU42" | One clean size label |
| A "miscellaneous" or "open ring" key for anything not in the system | Every sale has a product code |
| Colour missing, or in the description field | Always present |
| Cost missing or zero on a third of items | Always present, always right |
| A product with no supplier | Always has one |
| Categories invented by the owner ("LADIES SALE", "NEW 2023") | No categories at all |

Evidence: `world/catalog.py`, `observations/observed.py`. A search of the export layer for duplicate, void, gift, tender and tax found nothing.

### 5. The transaction log has no mess

| Real export | Simulator |
| --- | --- |
| Voids, no-sales, test rings, training-mode sales | None |
| Returns with no receipt, entered as a negative sale of "something" | Every return carries the id of its original sale |
| Exchanges entered as a return and a new sale, or as one line, depending on who was on the till | One consistent form |
| Staff discounts, friends-and-family, a price typed in by hand | The price is always the tag |
| Gift cards, store credit, layaway deposits, special-order deposits | None |
| Tax lines mixed into totals | No tax |
| Duplicate rows after a sync fault | None |
| Hours or days missing | Late entry only, and every sale arrives in the end |
| Clock wrong on one till, daylight-saving jumps | One perfect clock |

### 6. History that real systems do not keep

The simulator writes a stock record for **every size on every day** (18 million rows in the baseline). The owner uses it ("in stock on 9 of the last 28 days"), and so can a model. Most small-shop systems keep the current on-hand figure and a transaction log, and the past stock level has to be rebuilt by walking the log backwards, which fails exactly where the log is wrong.

It also writes every purchase order with a promised date, every receipt matched to its order, and every supplier bill with a due date. Many independents order by phone, email, a rep's tablet or the brand's own portal, and the shop's system first hears of the goods when the boxes are scanned in, if they are.

### 7. One system, from the first day to the last

No shop changes its point-of-sale system during a run. No shop has data that starts late. No shop has a gap.

## What this means for Jambo, concretely

| Jambo job | What the clean data hides |
| --- | --- |
| Demand forecasting | Splitting one shoe's history across two codes halves its apparent sales. A forecaster that has never seen this will under-order every re-entered style |
| Inventory reconciliation | The method is tuned on scattered, independent, frequently corrected errors. Real errors are clumped, and corrected once a year |
| Replenishment | "In-stock days" comes free here. In a real shop it must be reconstructed and will be wrong where it matters |
| Deadstock identification | Depends on "no sale in 90 days", which a re-coded product fakes in both directions |
| The first week with a pilot shop | None of the integration work (matching codes, cleaning sizes, finding cost) is represented at all |

## Category check against the brief (section L)

| Item | Status |
| --- | --- |
| Missing data | Absent (late entry only) |
| Incorrect inventory counts | Active (drift), but counts themselves are perfect |
| Delayed data entry | Active |
| Duplicate transactions | Absent |
| Wrong SKUs | Partial (wrong ring to a neighbouring size or colour of the same style) |
| Wrong sizes | Active (wrong ring, wrong box) |
| Pricing errors | Absent |
| Returns processed incorrectly | Absent |
| Manual adjustments | Active (count corrections, clearances) |
| Timestamp inconsistencies | Absent apart from late entry |
| Incomplete purchase orders | Absent (every order is fully recorded) |
| Missing supplier information | Absent |
| Employee mistakes | Partial (no employee; a chance per event) |
| POS mistakes | Partial (wrong ring) |

## What a retailer would recognise, dispute and say is missing

| Recognise | Dispute | Missing |
| --- | --- | --- |
| "The computer's wrong about one in ten" | "We don't count every night" | The MISC key |
| "Pairs end up in the wrong box" | "When we count, we make new mistakes" | Duplicate and reused codes |
| "The girl rang it as an 8, it was an 8.5" | "The mess happens in December, not evenly" | Returns without a receipt |
| "The internet went down and we wrote it on paper" | "I don't have purchase orders in the till system" | A change of system |
