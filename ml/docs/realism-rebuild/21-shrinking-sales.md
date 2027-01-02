# Why open shops lose 7% of their sales a year

## What Ishnoor sent on 2 January 2027, as given

Advice for a real shop. We use it on the made-up ones. No figure was opened at its source by us.

---

A 7% annual top-line bleed on existing stores that should be flat is a slow-motion liquidity trap: because store rent, core staff, and electricity don't drop by 7% a year, a 7% revenue slide typically compresses operating profit by 20%–35% per year until the store hits break-even and quietly runs out of cash.

Since the cause isn't known yet, the fastest way to isolate it is to decompose revenue into its exact mechanical drivers before blaming the market or weather. Every store's sales formula is:

$$\text{Revenue} = \text{Footfall} \times \text{Conversion Rate} \times \text{Units per Transaction (UPT)} \times \text{Average Selling Price (ASP)}$$
Check those four buckets against your POS/billing data from the last 24–36 months to see where the 7% is disappearing:

1. Is it a Traffic Problem (Footfall down ~7%)?

* What it looks like: Conversion rate and average bill size are steady, but fewer people are walking through the door.
* Likely causes:
   * Channel shift / Showrooming: Customers are trying on sizes in-store and ordering online (Myntra, Ajio, Amazon, brand DTC sites) for 15%–20% off, or a nearby mono-brand outlet / mall store opened and siphoned walk-ins.
   * Local corridor shift: Parking restrictions, road construction, or a shift in where tourists/shoppers congregate on the street.
* Quick check: Compare weekday vs. weekend bills, and compare tourist/peak-season months vs. off-peak local months. If off-peak local months are down 12% while peak months are flat, locals have shifted online.

2. Is it a Conversion & "Broken Size Curve" Problem (Footfall flat, Conversion down)?

* What it looks like: People still walk in and ask for styles, but walk out empty-handed more often.
* Likely causes:
   * Working-capital starvation (the classic 1.6x–1.9x death spiral): When cash gets tight, owners cut open-to-buy budgets and order fewer sizes per style—or fail to restock core sizes (UK 7, 8, 9 / EU 41, 42, 43). A customer walks in, likes a shoe, hears "sorry, not in your size," and never comes back.
   * Stale assortment: Reordering the same safe carryover styles year after year while customer taste shifts toward newer silhouettes (e.g., chunky sneakers, recovery slides, lightweight winter boots).
* Quick check: Ask floor staff to tally "missed sales due to missing size" for 14 days, and check your stock-to-sales ratio and age of inventory (what % of current stock is >180 days old).

3. Is it a Ticket-Size Problem (Conversion flat, ASP or UPT down)?

* What it looks like: The same number of bills are getting printed, but each receipt is smaller.
* Likely causes:
   * Mix shift downward: Customers are trading down from higher-ticket leather/winter boots to cheaper EVA/canvas/synthetic pairs, or skipping add-ons (socks, insoles, care kits).
   * Heavy discounting to chase volume: Raising markdown frequency to hit daily cash targets, which trains regulars to wait for sales and drags down Average Selling Price.
* Quick check: Compare total pairs sold year-over-year vs. rupee/dollar revenue year-over-year. If pairs sold are flat and revenue is down 7%, it's purely an ASP/mix/discounting problem.

A 48-Hour Diagnostic Checklist
If you want to pinpoint the exact leak across the shops this week, pull just four numbers comparing this year vs. last year (and 2 years ago):

1. Total bills (transactions) per month (proxy for footfall × conversion).
2. Total pairs sold per month (tells you if physical volume is shrinking or just ticket price).
3. Average Selling Price per pair ($\text{Total Revenue} \div \text{Total Pairs}$).
4. Closing inventory value & deadstock % (if inventory is rising while sales fall 7%, cash is trapped in broken sizes; if inventory is falling 7%+ alongside sales, the shops are simply under-buying and starving the shelves).

Which of those—fewer bills, missing sizes on the floor, or smaller average bill size—feels closest to what you're seeing on the ground right now?

---

## First finding: the street costs 5.5%, once

Measured on 1,500 streets by the rules of the street alone (`docs/rebuild/scripts/three_tests/street.py`). No shop was run.

| People who would come, against year 1 | Year 2 | Year 3 | Year 4 |
| --- | ---: | ---: | ---: |
| Lasting losses (`lasting_loss.py`) | 0.955 | 0.952 | 0.959 |
| Shops near by (`neighbours.py`) | 0.990 | 0.988 | 0.990 |
| Town news | 1.000 | 0.998 | 0.998 |
| The country | 0.999 | 1.000 | 1.001 |
| **All, mean** | **0.945** | **0.938** | **0.948** |
| All, middle street | 0.986 | 0.985 | 0.993 |

- **The cause is a clean past.** Whatever happens to a street happens 30 to 760 days after the first day. An older shop has never lost anybody before, and then it does. Losses are larger and more frequent than gains: by year four 27 of 100 streets have lost over a tenth and 13 have won one.
- **It does not explain years three and four.** After year two the street is flat, and the checker's shops go on falling by 10% a year.
- **The checker's three towns are a little unlucky.** Two of them slide into a slump in year four (0.95 and 0.98 for the country alone). That is 1 to 2% a year at most.
- So the larger part is inside the shops, and is being measured.
