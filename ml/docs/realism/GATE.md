# The variety gate, and what this lane changed in it

27 Dec 2026. Shaurya's session proposed the gate (handoff of 17:49). This lane judges it. The thresholds are the builders' own assumptions and come from no real store, so passing means "varied", not "realistic".

```bash
uv run python -m jambo_ml.simulate.realism.gate --runs <four run folders> --out <new folder>
```

It writes `gate.md` and ends with an error unless every row passes on every run, and the runs are seeds 42, 7, 11 and 23 made with the same committed code, options and dates. Every run needs 1,000 stores and a year. Fewer runs can be judged too, and then it still ends with an error. A row that the records cannot answer is "not judged", and that is not a pass.


**Beside row 6 since 30 December 2026:** `python -m jambo_ml.simulate.realism.misses_apart <run folder> ...` counts the misses apart, by evergreen shoes and by the part of a season. It judges nothing.

**Row 6 changed again on 29 December 2026.** Ishnoor decided that who stopped coming is not a missed shopper: missed is who came in, wanted to buy and left without it. Who stays at home (`lost_shoppers`) is left out above and below the line and is printed beside it as a lost regular, with the number of stores that would miss over half if they counted. Shaurya has not been asked yet, as far as we know. Every number of row 6 in the older entries counts them as missed where `lost_shoppers` was on.

**Row 6 changed on 28 December 2026, 23:27 IST.** Shaurya decided that up to 2 stores in 100 may miss over half of their first choices.
Ishnoor was told and had not answered yet. It was asked after 7 of 1,040 stores did so. Before, one such store was enough to fail. The second
half of the row is as strict as it was: no other store may miss over 30% while it is short of money on 90% of its ordering evenings. The
verdicts further down were given under the older row. Nothing in the simulator was changed for it.

## 28 December: 1,040 stores with everything on, and two rows fail

Thirteen runs judged as one, seeds 101 to 113, 80 stores each, 365 days, from the committed code `b54205b` with every setting that was wired then (`fixed_costs` and `lost_shoppers` were not). Every figure below was counted twice, by two readers with their own code.

| Row | Allowed | Found | |
|---|---|---|---|
| 1, most stores on one number of styles | 104 | 29 | passed |
| 2, stores moved by a limit | 52 | **77** (styles 75, traffic floor 11, some both) | **failed** |
| 3, lowest ratio in a third | at least 2 | 4.21 | passed |
| 3b, lowest ratio in a band | at least 2 | 2.59 | passed |
| 4, forms found | 35 | 35 | passed |
| 5, pairs within 2% | 0 | 0 | passed |
| 6, broken stores | 0 | **4** | **failed** |

**It could not have been a full pass.** For small runs judged together the gate asks for 50 seeds, and these are 13.

**Row 2 is the very quiet stores.** 73 of the 75 stores whose range is cut expect under 30 requests a week; the two others expect 30.6 and 41.3. Of the 195 stores that quiet, 37% are cut. The limit is `WEEKS_OF_SINGLES` in `world/catalog.py`. We do not move the 5%.

**Row 6 is four stores, all short of money.**

| Store | Requests a week | Misses | By quarter | Evenings short of money | Received, sold | Fails because |
|---|---:|---:|---|---:|---|---|
| seed 113, store-24 | 267 | 72.5% | 61, 65, 64, 82% | 98.1% | 8,376, 7,153 | both limits |
| seed 106, store-48 | 342 | 55.1% | 44, 35, 56, 64% | 89.9% | 23,942, 19,628 | over half |
| seed 107, store-2 | 45 | 38.0% | 36, 33, 46, 37% | 90.9% | 5,511, 2,369 | over 30% and short |
| seed 106, store-64 | 16 | 35.4% | 36, 35, 26, 42% | 99.5% | 2,136, 452 | over 30% and short |

(Received and sold are units, counted once.) The median store misses 14.8% over the year, and 20, 13, 11 and 11% by quarter. So ordinary stores recover after the start and these do not.

- **What the four share:** they open with the least cash the rules allow (`opening_cash_floor_cents`) and are drawn with under 7 weeks of cover (`cover_weeks`, which sets the opening stock only). 255 of the 1,040 stores have both, and 251 of those pass. None of the other 785 fails. So it is needed here and not enough alone.
- **They are two kinds after all, counted twice on 28 Dec (18:47).** In all four the stock at cost grows 4 to 6 times in the year (without `fixed_costs` and `lost_shoppers`). The median of the 1,040 stores is 2.6.
  - **Stores 24 and 48, busy: too little money for their size.** Under 3% of the 1,040 stores open with less cash for each request they expect. Their stock is mostly in what people ask for, and there is too little of it.
  - **Stores 2 and 64, slow: a wide range for few shoppers.** 39% and 54% of their stock value at the end is in sizes nobody asked for all year. The world lane found that they buy too deep before they know what sells.
- **More opening cash helps all four and does not repair all, counted twice.** Same stores, `fixed_costs` and `lost_shoppers` on, those kept at home counted as missed:

  | Opening cash | 113/24 | 106/48 | 107/2 | 106/64 |
  |---|---:|---:|---:|---:|
  | As it is | 74.8% | 63.3% | 54.6% | 42.6% |
  | 26 weeks of expected sales, 3 of every size | 56.7% | 41.8% | 28.6% | 13.0% |
  | 39 weeks, 3 of every size | 46.7% | 30.9% | 28.6% | 13.0% |
  | 52 weeks, 3 of every size | 41.9% | 21.0% | 28.6% | 13.0% |

  The weeks help the busy two, and the three of every size the slow two. Store 24 stays over 40% even with 52 weeks. More money also fills the shelves faster: with 52 weeks the stock of the busy two grows 11 to 12 times. The world lane builds the fix, `level_shelves`.
- **42 stores miss over 30%,** and 23 of them are short on fewer than a tenth of their evenings. Those are below.

### Stores that have money and still miss much

| Opens with | Owner looks at orders | Stores | Of the 23 | Median missed |
|---|---|---:|---:|---:|
| 7 weeks of stock or more | more often than weekly | 446 | 3 | 12.6% |
| 7 weeks or more | weekly or less often | 244 | 2 | 14.7% |
| under 7 weeks | more often than weekly | 217 | 4 | 16.0% |
| **under 7 weeks** | **weekly or less often** | **133** | **14** | **19.3%** |

- **It holds for small and large stores alike,** though the third with the fewest requests has only 3 of the 23. It is not only the start: after the first 13 weeks 17 of the 23 still miss over 30%.
- **It is a pattern and not a proof.** These are different stores. Only the same stores run again with one habit changed would show the cause. Nine of the 23 are outside the last row, and 119 of the 133 in it are not among the 23.
- **We ask for no change.** Owners who start small and order seldom are a kind of store the training data should have.

## 27 December, before any of the fixes

The thousand stores of each seed, with the per-store rules off.

| Row | Must hold | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---|---|---|---|---|
| 1 | No number of styles is carried by more than 10% of the stores | **failed:** 355 carry 6 | **failed:** 359 carry 6 | **failed:** 357 carry 24 | **failed:** 356 carry 24 |
| 2 | At most 5% of the stores have their range or their traffic moved by a floor or a ceiling | **failed:** 658 (range 658, traffic 252) | **failed:** 668 (668, 237) | **failed:** 663 (663, 241) | **failed:** 657 (657, 239) |
| 3 | In each third by size, the widest tenth carries twice the styles of the narrowest | **failed:** 1 of 3 | **failed:** 1 of 3 | **failed:** 1 of 3 | **failed:** 1 of 3 |
| 3b, new | The same in each of twenty bands of 50 stores of nearly one size | **failed:** 0 of 20 | **failed:** 0 of 20 | **failed:** 0 of 20 | **failed:** 0 of 20 |
| 4 | Every optional form of a mechanism is in 5% to 95% of the stores | not judged, rules off | not judged | not judged | not judged |
| 5, changed | No two stores with one catalog, or within 2% of each other on all seven traits | passed | passed | passed | passed |
| 6, changed | No store misses over half its first choices, or over 30% while it is short of money on 90% of its ordering evenings | **failed:** store-838 (misses 33%, short on 298 of 329) | passed | passed | passed |

The counts of rows 1 and 2 are the same that Codex worked out on its own for all four seeds (`ml/docs/world/RESULTS.md`). These runs would be refused as one set even if every row passed: they come from different versions of the code, with uncommitted changes. The changes were files of this lane.

### With the per-store rules on

The same stores made again with `--store-traffic-rules --store-product-rules --store-operation-rules`, all four from the committed code `5ea2c76`, so they count as one set.

| Row | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---|---|---|---|
| 1, 2, 3 and 3b | **failed**, same numbers as above | **failed**, same | **failed**, same | **failed**, same |
| 4 | passed, all 35 forms | passed | passed | passed |
| 5 | passed | passed | passed | passed |
| 6 | passed, the most a store misses is 43% | passed, 32% | passed, 41% | passed, 49% |

- **What is left is the range.** The rules do not touch it, so rows 1 to 3b are as before. They wait for a range drawn for each store and a softer traffic floor.
- **Row 4:** the rarest form is in 17.4% of the stores and the most common in 82.6%, well inside 5% to 95%.
- **Row 6 is close on seed 23,** where one store misses 49% and the limit is 50%. The next one there misses 27%. A wider range could push such a store over.

## With a range for each store: the gate is passed

Four seeds, 1,000 stores, 365 days, from the committed code `6f57701`, with `--store-range --low-traffic-floor --cash-for-range` and the three per-store rules.

| Row | Allowed | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---|---:|---:|---:|---:|
| 1, most stores on one number of styles | 100 | 63 | 64 | 60 | 76 |
| 2, stores moved by a limit | 50 | 16 | 13 | 10 | 14 |
| 3, lowest ratio in a third | at least 2 | 5.31 | 5.07 | 5.22 | 4.80 |
| 3b, lowest ratio in a band of 50 | at least 2 | 2.88 | 3.18 | 3.10 | 3.10 |
| 4, forms found | 35 of 35 | 35 | 35 | 35 | 35 |
| 5, pairs within 2% | 0 | 0 | 0 | 0 | 0 |
| 6, broken stores | 0 | 0 | 0 | 0 | 0 |
| The most a store misses | 50% | 42% | 37% | 39% | 29% |

- **The verdict is for these options and this code only.** Any change to the owner's buying, the range or the traffic needs four new runs.
- **It was recomputed.** A separate agent rebuilt all 4,000 stores from the world's code and recomputed every row with its own code. All numbers agree.
- **It is about variety.** It does not say that the stores are like real ones. That is [`GAP.md`](GAP.md), where products still sell far more often than in the 40 real stores.
- **The first 13 weeks are a start-up period, and row 6 averages them away.** In them 46, 19, 10 and 0 stores (seeds 42, 7, 11, 23) miss over half their first choices. After week 13 the most any store misses is 36%. It was so before the range too: 38 stores of seed 42 had such a quarter with today's range. **For training data we suggest leaving out the first 13 weeks,** or saying plainly that they are a start-up period.
- **Closest to failing:** for the money test store-112 of seed 11, which misses 30.2% and is short of money on 82% of its ordering evenings, where 90% would make it broken. For the 50% test store-83 of seed 42, at 42.3%.
- **Store-157 of seed 11 passes, but its fault is not fixed.** Its owner still puts orders off on 96% of the ordering evenings with money in the bank. With the per-store rules on its shoppers miss 25%, not the 35.7% of the run without them.
- **The cash for the range is not counted in row 2,** because it follows the catalog and moves neither range nor traffic. It lifts 68, 57, 70 and 54 stores. If it counted, row 2 would fail on all four seeds, with 73, 61, 75 and 59 stores where 50 are allowed.
- **Other faults, looked for and not found:** no negative cash or stock, no store that stops ordering before October, and none that sells fewer than 175 units in the year. A few sizes have no stock all year: 5, 68, 5 and 13. We do not know why seed 7 has more.
- **The same data on two computers:** seed 42 has the same fingerprint here and on Shaurya's Mac (`ed1f941c…`).

## With the three buying fixes as well: passed, and some of the weakest stores do better

The same 4,000 stores made again from the committed code `28f34e7`, with `--flexible-launch --partial-refills --sold-is-established` added. **Every row passes on every seed.** Rows 1 to 4 have the same numbers as above, because the fixes touch only how the owner buys. No two stores are within 2% of each other. What changes is row 6:

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| The most a store misses, without and with the fixes | 42.3% and 34.8% | 37.3% and 37.3% | 39.2% and 33.3% | 28.5% and 28.5% |
| Stores missing over 30% | 9 and 4 | 4 and 4 | 3 and 3 | 0 and 0 |
| Stores short of money on 90% of ordering evenings | 0 and 0 | 1 and 0 | 2 and 0 | 0 and 0 |
| What the middle store misses | 13.2% and 13.2% | 13.1% and 13.1% | 10.7% and 10.6% | 8.5% and 8.4% |
| Stores that miss fewer, the same, more | 121, 813, 66 | 74, 900, 26 | 128, 808, 64 | 39, 926, 35 |
| Better or worse by more than one point | 49 and 19 | 23 and 3 | 62 and 17 | 12 and 3 |

- **The two stores we watched are better.** Store-157 of seed 11 misses 14.9% instead of 25.0%, and store-112 23.4% instead of 30.2%.
- **A few stores do worse.** The worst is store-466 of seed 11, by 6.9 points: with little money, refills of an old size came first, and three sizes of its new style arrived about eight weeks later. That is a trade-off of money and not a fault.
- **The start-up period stays.** In the first 13 weeks 72 of the 4,000 stores still miss over half (75 without the fixes).
- **Short of money means something else here.** With the fixes an evening with a trimmed order counts too, which makes the row stricter.
- **Seed 42 has the same fingerprint on both computers** (`e746f087…`).

## With cartons, supplier bills and price replay as well: passed

Asked at 22:51 and 22:53. The same four seeds made again from the committed code `61af02f` with `--cartons --supplier-bills --price-replay` on top of the settings above. **Every row passes on every seed.** Rows 1 to 4 have the same numbers again. No two stores are within 2% of each other.

| Row 6 | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| The most a store misses, before and now | 34.8% and 31.9% | 37.3% and 37.8% | 33.3% and 33.5% | 28.5% and 28.0% |
| Stores missing over 30% | 4 and 4 | 4 and 5 | 3 and 3 | 0 and 0 |
| Stores short of money on 90% of ordering evenings | 0 and 0 | 0 and 0 | 0 and 0 | 0 and 0 |
| What the middle store misses | 13.2% and 13.1% | 13.1% and 13.1% | 10.6% and 10.7% | 8.4% and 8.3% |
| Stores that miss fewer, the same, more | 502, 7, 491 | 498, 4, 498 | 496, 10, 494 | 509, 5, 486 |
| Credits from suppliers (none before) | 20,243 | 64,893 | 73,484 | 102,180 |

- **On average nothing changes** (at most 0.05 points in a seed), so we see no effect of the three options together. Nearly every store moves, as many up as down. Price replay draws every first choice again: about 89% come out different, while the visits stay the same. Single stores move by up to 12 points, mostly because their shoppers want other things.
- **The start-up period stays:** 68 of the 4,000 stores miss over half in the first 13 weeks (72 before).
- **Disputed bills stay open, by design.** The owner does not pay the wrong part of a bill, and some suppliers never give a credit. On the last day 866 to 992 stores of a run have a bill past due with something open, together 0.7% to 5.3% of all that is owed. It harms no store, but **"past due" must not be read as "short of money"** in this data.
- **The three options were judged together.** What cartons or bills do alone at this size is not measured here.
- **Cartons are hardly tested by this.** Shaurya's session found 15 carton orders in 32 stores in a year (18:57), and the tables do not say which orders came in cartons, so we cannot count them. The gate says that the option does no harm. It does not say that the data shows how stores buy in cartons.

Fingerprints: 42 `d1f8a0c2…`, 7 `70e26349…`, 11 `65181a14…`, 23 `321f7b51…`.

## With 27% flat weekends as well: passed

28 Dec 2026. Seeds 42, 7, 11 and 23, 1,000 stores, 365 days from 5 January 2026, code `4a1cfc9`, the twelve settings of the verdict above and `flat_weekends_27`. **Every row passes on all four seeds, with exit 0.**

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| Fingerprint | `d61f51d8` | `2aa77ec7` | `a4fefb96` | `9ebd1343` |
| 1. Most stores with one number of styles | 63 | 64 | 60 | 76 |
| 2. Stores moved by a floor or a ceiling | 16 | 13 | 10 | 14 |
| 3. Lowest ratio in three thirds | 5.31 | 5.07 | 5.22 | 4.80 |
| 3b. Lowest ratio in twenty bands | 2.88 | 3.18 | 3.10 | 3.10 |
| 4. Optional forms found | all 35 | all 35 | all 35 | all 35 |
| 5. Pairs within 2%, and within 10% | 0, 49 | 0, 39 | 0, 32 | 0, 32 |
| 6. The most any store misses | 32% | 38% | 34% | 28% |
| Stores that miss over 30% | 4 | 5 | 3 | 0 |
| **Stores with flat weekends** | **280** | **290** | **266** | **285** |

- **The 27% that Ishnoor chose is there.** It was 471 to 489 of 1,000 before.
- **Nothing else moved much.** Beside the same stores without the setting, 777 to 814 of 1,000 miss exactly as much as before, 86 to 108 miss less and 100 to 122 miss more. The 777 to 814 are exactly the stores whose weekend did not change, and their records are the same in both runs. The median store misses at most 0.1 points more.
- **A few stores moved a lot.** The largest rise in a seed is 5 to 7 points. In the one large store among them, store-853 of seed 7, the busier weekends run into empty shelves. Two of the other three have fewer than 500 requests a year, where chance alone moves the figure by a few points. On average, stores with busier weekends miss 0.2 points more.

A separate agent recomputed the table and the bullets from the files with its own code. It read the fingerprints from the run reports.

**What a passed gate does not say.** It says that the stores differ and none is broken. It does not say that the data is ready for training. The founders hold training until the data is realistic enough and varied in its rules too ([`RANDOMISATION.md`](RANDOMISATION.md), [`GAP.md`](GAP.md)).

## The design of 20:02 for a range per store, as tried before it was built

`1.2 * sqrt(weekly requests)` times a factor drawn for the store, limited to 2 to 120 styles, with a traffic floor of 4 to 6 requests. We drew ranges by that rule for the 1,000 stores of all four seeds, 200 times each. **It is a preview and not a verdict:** the gate judges real runs.

| Row | Worst of 800 draws | Allowed |
|---|---|---|
| 1, most stores on one number of styles | 94 (typical 65) | 100 |
| 2, stores moved by a limit | 22 | 50 |
| 3, lowest ratio in a third | 3.97 | at least 2 |
| 3b, lowest ratio in a band of 50 | 2.18 (typical 2.9 to 3.0) | at least 2 |

- **Row 1 has the thinnest margin.** The crowded numbers are the low ones, because of rounding.
- **Row 6 looked likely to fail,** and the cash for the range was added because of it. Nine small runs of 365 days, with the design patched in memory and the per-store rules on, each had the 120 stores with the fewest requests. Six had at least one broken store, and one is enough:

| Run | Store | Requests a week | Styles | Misses | Short of money |
|---|---|---:|---:|---:|---:|
| seed 42, two draws | store-655 | 4.9 | 5 | 33% | 97% |
| seed 42, another draw | store-415 | 9.8 | 3 | 52% | 47% |
| seed 7 | store-288 | 20.2 | 2 | 74% | 99% |
| seed 7, same run | store-952 | 11.5 | 2 | 59% | 97% |
| seed 11 | store-476 | 5.6 | 7 | 47% | 98% |
| seed 23 | store-385 | 16.4 | 18 | 49.5% | 100% |

- **The low traffic floor is enough to cause it.** With the new floor and today's range, store-798 of seed 42 misses 61%.
- **The likely reason is the starting cash.** It is a share of the opening stock, and these stores open with very little: store-288 has 26 units and about 198 in cash. We did not trace single orders.
- **Larger stores look fine.** Among 72 unusually narrow and 20 unusually wide ones, none missed more than 30%.
- **Rows 4 and 5:** row 4 is not touched by the design, and nothing points to a failure of row 5.

## What we changed, and why

**Row 3 can be passed by size alone, so we added 3b.** The stores of one third differ a lot in size: the upper third of seed 42 runs from 202 to 1,451 requests a week. If today's rule only had wider limits (3 and 80 styles), its middle third would reach 3.5 and its upper third 3.1 (4.0 and 2.8 in seed 7), with no store having a range of its own. In a band of 50 stores size alone reaches about 1.5 at most, even without limits. Row 3 stays as it was proposed.

- **For Codex, a rough guide:** if today's range is multiplied by a random factor drawn for each store, a spread of 0.25 in the logarithm passes 3b on all four seeds only about 8 times in 100. At 0.30 it is about 95. Aim for 0.35 or more. These are 300 made-up draws on the sizes of seed 42, with a normal random factor and no limits. Limits make it harder.

**Row 5: we suggest no threshold for close pairs, only for copies.** Our first report said that chance gives 4 or 5 pairs within 10%. That took the seven traits as unrelated, and they are not: a store that sells more units also sells more products. With that taken into account chance gives roughly 20 to 35, depending on how it is worked out. Seed 42 has 47 and seed 7 has 28.

- **We do not know why seed 42 has more.** Both stores carry 24 styles in 26 of its 47 pairs, so we first thought the style limits were the reason. But seed 7 has the same limits and no more pairs than chance gives.
- **A rule on close pairs would fail good generators.** In a test with made-up stores drawn independently, such a rule failed every run in which small stores were noisier than large ones, and real small stores may well be.
- So the row now fails on a repeated catalog, or on a single pair within 2% on every trait. Both seeds have none. The count within 10% is shown and decides nothing.

**Row 6 now counts ordering evenings.** These are the evenings on which an owner ordered something or put an order off for lack of money. About a quarter of the owners look at an item only once in two weeks, so a small shop that never has money could stay under 90% of all evenings. Counted over all evenings, store-838 is short on 82%. It is just over the line (90.6%), and the next store is at 82% of its ordering evenings. Short does not mean penniless: it could not afford everything it wanted, but it did order something on 201 of the 329 evenings. A refill that costs more than all the money in the bank still leaves no record, so a store with next to nothing can look better than it is.

- **Money alone does not make a store broken** (decided by Shaurya's session at 18:45, on our suggestion). In seed 11, store-780 put an order off on every evening of the year and store-457 on 348 of 365, because the same few expensive sizes are put off night after night. But they miss only 15% and 7% of first choices. So being short of money now counts only for a store that also misses more than 30%. That number is an assumption, about twice what a typical store misses, and store-838 fails by a small margin.

**Row 4 counts what was drawn, not what can be seen.** It asks the generator itself which forms a rule can take, so a form that no store drew is noticed. A rule may be drawn and still change little.

## The limit on the opening packs does not count in row 2

`opening_pack_limit` cuts a supplier's pack in 656 stores of seed 42, and with it 949 of the 1,000 would be moved by some limit. Shaurya's session decided at 18:45 to leave it out: it is a rule of the trade, and it does not move anything that was drawn for the store. Codex may say otherwise.

## What we need in the manifest, under `resolved` of each store

| Name | What it holds | Needed for |
|---|---|---|
| `limits` | a yes or no for these two: `{"styles": true, "traffic_floor": false}`. Yes when the store's value would have been another without it. May be left out | row 2 |
| `weekly_requests` | the expected weekly requests that the range was set from. May be left out | rows 3 and 3b |
| `traffic_rules`, `product_rules`, `operation_rules` | the whole draw, as `traffic_rules` is written today | row 4 |

**The gate takes nothing in the manifest on trust.** It works out the range, the requests and the limits of every store again from the world's code, and counts the styles in the catalog. Rows 2, 3 and 3b say "not judged" when a record differs, or when an option is on that the gate does not know. A manifest whose styles differ from the catalog ends with an error. It also counts the rows, names and days of the tables, so that a manifest cannot be used with the tables of another run, and draws the rules of row 4 again for every store. So a new rule for the range or the traffic has to be added to `gate.py` before its runs can be judged.

## How it was checked

A separate agent recomputed the numbers of seeds 42 and 7 with its own code, and they match. It also tried to break the gate, twice.

- **First reading:** about ten faults, among them that copied catalogs were never noticed, that one of two runs with the same folder name was dropped, and that our reason for the close pairs was wrong. The faults are corrected, and the opening pack limit was put to the builders.
- **Second reading:** five more ways a bad run could pass, the worst being a wrong `weekly_requests` that made rows 3 and 3b pass. They are closed, each with a test. The same reader tried those inputs again and they are closed, and recomputed the verdicts with the rules on for all four seeds.

- **Third reading, after the gate was passed:** it still believed the manifest about styles, requests and limits, and did not notice an unknown option when limits were recorded. It now rebuilds them all. The verdict on the four runs is the same with the repaired gate, number for number.
- **Fourth reading:** a manifest of another run with the same stores still passed, and so did rules exchanged between stores. Both are closed, each with a test, and the verdict is again the same. The same reader tried again: both are closed. One hole was left, a manifest that lists no tables, and it is closed too, with a test.

**Three limits that remain.** The gate cannot see a manifest whose other options were changed by hand, such as the buying rule. A store that wanted to order on only a few evenings can count as short of money by bad luck (the fewest today is 101 evenings). And a rule that is either "none" or a number from a range would not count as a form in row 4. No rule is like that today.

## Many small runs judged together

```
uv run python -m jambo_ml.simulate.realism.gate --together --runs <folder> <folder> ... --out <new folder>
```

Built on 28 Dec 2026 for a set such as 50 seeds of 80 stores ([`SUPPLIERS.md`](SUPPLIERS.md)). All stores count as one set, and the rows and thresholds are the same. It is no full gate with fewer than 50 different seeds, with one seed twice, or with other code or settings in one of the runs. The 50 is our own assumption: about 200 suppliers.

**Tried on 13 runs of 80 stores** (seeds 101 to 113, code `4a1cfc9`, thirteen settings, 1,040 stores). Every row passes, and it ends as no full gate because of the 13 seeds, as it should. At most 67 stores carry one number of styles, 12 are moved by a limit, all 35 forms are there, and the most any store misses is 40%. Rows 1 and 6 were counted again from the files without the gate's code, and agree.

- **52 suppliers in place of 4** for about the same number of stores.
- **It costs about the same.** The 13 runs took 20 minutes on 8 cores and 2.6 GB of disk. One run of 1,000 stores took 16 to 19 minutes and about 2 GB. So 50 runs would take a good hour and about 10 GB.
- Seeds 101 to 113 are development seeds from now on, and never a test.

The normal way, one verdict for each of the four development seeds, has not changed.
