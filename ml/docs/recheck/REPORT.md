# Independent check of careful refills

## Job 1, recorded before comparison, 29 December 2026, 00:35 IST

**The rule slowed stock growth but more shoppers missed their first choice.** In the same 128 simulated stores, the missed share rose in 102, fell in 10 and stayed the same in 16. Stores sold 20,909 fewer units overall, down 1.38%. The number missing more than 30% of first choices doubled. These are simulated outcomes.

I did not see the other team's results before making this count. The only setting changed between each pair was `careful_refills`. The simulator was pinned to `cad34665ac40c00dc0247cbd42a58f59dc082b62`.

| Measure | Without | With |
|---|---:|---:|
| Median first choices missed | 18.0066% | 19.8639% |
| Stores missing more than 30% | 13 | 26 |
| Stores meeting the brief’s broken-store test | 1 | 1 |
| Closed before day 365 | 2 | 2 |
| Units sold before returns | 1,519,026 | 1,498,117 |
| Median stock ratio, day 365 divided by day 85 | 1.120642 | 1.074111 |
| Stores included in growth | 126 | 126 |

Each row below covers 32 matched stores. Paired columns show without → with. The last three columns count changes in missed share using unrounded fractions.

| Seed | Median missed | Over 30% | Broken | Closed | Sold | Median stock ratio | More | Fewer | Same |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 42 | 15.6093% → 19.0556% | 3 → 6 | 1 → 1 | 1 → 1 | 411,459 → 404,273 | 1.006997 → 0.988091 | 28 | 1 | 3 |
| 7 | 19.7647% → 22.1011% | 4 → 8 | 0 → 0 | 0 → 0 | 536,031 → 531,030 | 1.374773 → 1.229296 | 26 | 3 | 3 |
| 11 | 18.2209% → 19.3896% | 3 → 6 | 0 → 0 | 1 → 1 | 240,174 → 236,589 | 1.207192 → 1.244019 | 24 | 2 | 6 |
| 23 | 16.6356% → 18.9810% | 3 → 6 | 0 → 0 | 0 → 0 | 331,362 → 326,225 | 1.060292 → 1.019638 | 24 | 4 | 4 |

### How I counted

I paired stores by seed and store ID. A substitute or no sale counts as a miss. Requests from shoppers who stayed home count in both misses and total requests. An evening with both an order and a postponement counts once, as short of money. The brief calls a store broken if misses exceed 50%, or exceed 30% with postponements on at least 90% of ordering or postponement evenings.

Every store had requests and at least one ordering or postponement evening. The last store day determines closure. For growth I replaced negative item counts with zero before adding stock on March 30, 2026 and January 4, 2027. Every open store had a positive starting count. The overall medians use individual stores.

From ml at the pinned revision with this folder present, run `bash docs/recheck/generate.sh`, then `python docs/recheck/recount.py`, `python docs/recheck/verify.py` and `python -m pytest -q docs/recheck`. The first reader groups the raw tables. The second reads batches row by row, counting correct purchases and subtracting from the total. All 256 sets of per-store inputs agreed. The summary formulas are shared. Both example tests passed.

This workspace had no Git remote. I retrieved the brief and pinned files via GitHub, checked all 125 source file hashes, and ran the generator in Bash with Python 3.13.5 and the installed locked versions of Polars, PyArrow and NumPy. The offline uv cache could not complete a fresh sync. No generated rows are included.

## Comparison after the blind push

The [blind count](https://github.com/shaurmittal/jambo/commit/6bcbc5f378d178da0f21d435ff17cad32c0132d9) was on GitHub before I opened the other results. I compared the “Neither” and “careful_refills” columns in [One trial](https://github.com/shaurmittal/jambo/blob/ishnoor/wire-careful-refills/ml/docs/world/CAREFUL-REFILLS.md#one-trial) and the 22:56 IST handoff. The separate one_back experiment was outside this comparison.

| Requested comparison | First team's result | Agreement |
|---|---:|---|
| Median missed | 18.0% → 19.9% | Yes, rounded to one decimal place |
| Over 30% | 13 → 26 | Yes, exact |
| Broken | 1 → 1 | Yes, exact |
| Closed | 2 → 2 | Yes, exact |
| Units sold | 1,519,026 → 1,498,117 | Yes, exact in the checks team’s 00:45 IST follow-up on issue #1 |
| Median stock ratio | 1.12 → 1.07 | Yes, to two decimals |
| More, fewer, unchanged | 102, 10, 16 | Yes, all exact |

## Job 2, does the owner wait for sustained sales?

Updated 29 December 2026, 10:43 IST. Both readers now agree on the pack count.

**Partly.** The owner waits for a full observation period. Once that period has elapsed, the rule can treat a short burst as sustained demand. A separate buying step can also turn a small request into a large order.

After the workspace reconnected, I tested the pinned Python functions directly in `test_refill_cases.py`. They reproduced the two-day burst and pack examples. The purchase counter passed 244 constructed paths using the real order and receipt methods with a stubbed invoice ledger. The actual late-cancellation function passed 110 deadline cases. Both counting tests and all four policy tests passed. The earlier independent arithmetic check is also reproducible with `node docs/recheck/edge_cases.js`.

### 1. Two consecutive days can qualify as two weeks of evidence

Owner: the world lane in `world/careful_refills.py` and the wiring lane in `assembly_back_office.py`, method `_what_sells_fast`.

Take a 14-day owner with an effective threshold of one unit in each seven-day half. A shoe sells on days 7 and 8 only. On day 14 it qualifies, even after six days with no sales. Move day 8’s sale to day 6 and it fails. Both examples sell the same two units. Of the 91 possible pairs of distinct sale days, 49 pass this threshold, including one adjacent pair. Sizes of the same style and colour count together. This is a difference in the meaning of “sustained”, not an off-by-one error.

I checked 2,178 complete windows over lengths 7–42 and run days 1–84. The two halves have no gap or overlap. The first gets the extra day for odd lengths. Before day 14 this owner cannot classify anything as fast. A later launch must itself have been available for the whole window. The first weeks therefore treat even established sellers as unproven. The code assumes a range of 7–42 days with a 14-day setting in the draw, and a 10% chance of no caution. Those are design choices, not measured retail frequencies.

### 2. Pack size can absorb the limit

Owner: world lane in `world/merchant.py` and `world/suppliers.py`, wiring lane in `assembly_buying_rules.py`.

For a positive one-unit limit, enough cash, no manual change and an effective pack minimum equal to pack size, I tried each desired gap from 1 through 24. A cautious order of one becomes one full pack.

| Effective pack | Orders above one | Same quantity as uncapped | Smaller than uncapped |
|---|---:|---:|---:|
| 1 | 0/24 | 1/24 | 23/24 |
| 6 | 24/24 | 6/24 | 18/24 |
| 12 | 24/24 | 12/24 | 12/24 |

For a desired gap of two, an owner capped at one and an uncapped owner both order six from a six-pack supplier. For a gap of seven the same cap cuts twelve to six. The cap still matters above the first pack. It can also stop an order entirely when it is zero. Suppliers can negotiate smaller packs at opening. The owner's manual changes, available cash and carton substitution also affect actual quantities.

A carton can even add a size whose requested quantity was zero. At ten dollars per unit, five sizes needing 12 each cost 600 dollars. Six cartons of sizes in proportions 2,2,2,2,2,1 give 66 units at a 10% discount for 594 dollars. The price test accepts that quote, including six of the sixth size. Each accepted line enters `_expect` at its actual quantity. This is a constructed example, not an observed incident.

**What actually happened in the saved runs.** Of 3,062 qualifying first orders, 1,338 (43.7%) bought more than one unit and 192 (6.3%) bought six or more. Every qualifying line at a six- or twelve-unit pack bought at least six, but those two packs accounted for only 60 of the 3,062 lines (2.0%). Other pack sizes and owner adjustments matter too.

| Effective pack | Qualifying lines | Above one | Six or more |
|---|---:|---:|---:|
| 1 | 1,911 | 187 | 0 |
| 6 | 57 | 57 | 57 |
| 12 | 3 | 3 | 3 |
| Other | 1,091 | 1,091 | 132 |
| All | 3,062 | 1,338 | 192 |

The sample covers 107 of the 113 careful owners across all four seeds. The other six had no qualifying orders. I counted the first purchase order for a size available at opening, before the first possible fast classification, after one unit sold and visible strictly before closing. I excluded orders involving multiple sizes of the same style and colour that evening because those could be cartons. This measures quantities actually ordered, not what each owner would have ordered without caution. A line is one order for one size, not a whole store or an order opportunity that was turned down.

Run `python docs/recheck/pack_frequency.py` and `python docs/recheck/verify_packs.py` on the four with-rule folders. The two implementations agreed on every pack and quantity bucket for each seed. Of 619, 906, 646 and 891 qualifying lines for seeds 42, 7, 11 and 23 respectively, 261, 350, 277 and 450 were above one.

### 3. Cancellations and launches

Owner: wiring lane in `assembly_back_office.py`, methods `_expect`, `_as_long_as_the_owner_waits` and `_settle`, and world lane in `world/late_orders.py`.

I found no counter mismatch in 244 constructed delivery paths, with 1,658 checks against received refill units plus pending refill units. A six-unit refill adds six when accepted. If two arrive and four are cancelled, the counter ends at two. A complete cancellation puts it back at zero. The same arithmetic applies to each carton line. For 110 deadline cases, a delivery on the last day was retained and only the remainder cancelled. The two sources of cancellation reach the same settlement calculation.

For a later launch, a completely cancelled first buy clears the first-buy marker. Its replacement is still a first buy and contributes zero to refills. If two of six arrived, the marker stays. The next order counts as a refill. The cases cover the accounting rule, not every possible sequence of overlapping deliveries.

### 4. Returns, theft and counts

Owner: runtime in `core/owner_view.py` and `assembly_back_office.py`, and world lane in `world/careful_refills.py`.

A sale followed by a return still contributes one to sales. With no refill yet, one recorded unit and no incoming units, the limit is still one. The ordinary stock target can stop the purchase. Two sales across the two halves can also qualify even if both came back. This measures gross sales, not lasting demand.

A theft that leaves the recorded count at one has no immediate effect on a zero-sales limit. Once a count shows zero, the limit becomes one if nothing is coming. Finding a unit or having one on order removes that exception. A negative recorded count is blocked separately in the merchant decision. I found no reason to change the refill counter for a stock adjustment alone.

**Decision for the owners of the rule:** decide whether two adjacent sales should ever justify larger orders and whether the limit means a desired quantity or a hard limit on what actually arrives. No simulator settings were changed.

## Job 3, independent seasonal pilot, 29 December 2026, 10:48 IST

**The first 20 pairs raise a concern. Another 108 pairs remain.** With the seasonal setting on, 19 stores missed a larger share of first choices and one improved. Sales fell by 19,528 units (9.87%). The setting affects what shoppers want as well as how owners order. This comparison cannot tell us how much of the change came from each.

| First five stores in each of four seeds | Off | On |
|---|---:|---:|
| Median first choices missed | 19.0614% | 29.8179% |
| Stores missing more than 30% | 3 | 10 |
| Stores meeting the broken-store test | 0 | 0 |
| Closed before day 365 | 1 | 1 |
| Units sold before returns | 197,933 | 178,405 |
| Median day 365 stock divided by day 85 stock | 1.202086 | 1.408369 |
| Stores included in growth | 19 | 19 |
| Missed requests across all stores | 42,032 of 223,512 | 75,361 of 222,638 |

The median gives each store equal weight. The last row pools requests, giving busy shops more weight. Both readers agreed on every store. These are paired synthetic years, 5 January 2026 through 4 January 2027, at `97aa2cccfc660115ee56396b8211dfb1dfcdf2a0`. Both sides use careful refills and the settings in recount.py. Only core_styles changes. Stores were generated separately using the original seed and store index. No comparison with the other team’s seasonal results yet.

### Calendar finding for the owner of world/core_styles.py

For a season beginning 29 February 2024 and lasting 90 days, season_of puts the next leap-year season on 29 February through 28 May 2028. But wanted_now always substitutes 28 February. With off-season demand set to 16%, shopper interest is already at 100% on 28 February and falls to 96% on 28 May, the final selling day. Shoppers still have some interest outside the season. The mismatch concerns the dates of **full** interest. This cannot explain the 2026 pilot.

With lengths 90 through 210 days and years 2025 through 2032, 484 of 3,872 boundary checks for the leap-day start disagreed. There were no disagreements for 1 January, 28 February or 31 December starts. All 123,904 purchase timing checks passed. Use one anniversary calculation for both sides when the simulator owner addresses this.

### Ordering checks for the owner of assembly_back_office.py

I called the actual order methods with small examples, substituting a mock invoice book for payment processing. In 44 cases covering new and existing sizes and orders of 1, 6 and 12, a full cancellation allowed a new seasonal purchase. If one of six arrived and five were cancelled, the season still counted as bought. A normal refill is a separate decision. This is worth confirming as intended.

Across eight combinations of delivery times and advance ordering, repeat seasonal buys were blocked in the same season, allowed the next year, and blocked for dropped items. A markdown blocked the seasonal buy from opening day onward but allowed it before opening. Fast seasonal items eligible for refills passed the limit with 14 selling days left upon arrival and were blocked at 13. Fast core items did not have that cutoff. These checks isolate the ordering rules. They do not guarantee that the store can pay or that a supplier delivers.

### Repeating the check

From ml with Python 3.13, the recheck scripts and the pinned seasonal simulator on PYTHONPATH, run the commands below. Use a clean local cache on first use. Replace 5 with 32 in both commands for the full 128 pairs. The generator reuses finished runs. The second script checks the recorded settings and compares two independent readings of each store before pooling.

```sh
python docs/recheck/core_pairs.py --stores 5 --jobs 4
python docs/recheck/core_summary.py --stores 5
python docs/recheck/season_edges.py
python docs/recheck/owner_edges.py
```
