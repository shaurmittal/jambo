# What the habits of owners and suppliers do

## Rent, wages and shoppers who stay away, with everything else on

Seeds 42, 7, 11 and 23, 32 stores each, 480 days, everything that is wired. The same 128 stores with and without `fixed_costs` and `lost_shoppers`, from `shaurya/wire-lost-shoppers` `57297fc` with this lane's gate. Counted by two readers.

| 128 stores | Without | With both |
| --- | ---: | ---: |
| Stores that close for good | 0 | **4** |
| Units sold | 2,190,260 | 2,109,348 (3.7% fewer) |
| Requests that stayed at home | | 82,174 |
| First choices missed, of those who came | 14.1% | 14.2% |
| By seed (42, 7, 11, 23) | 13.2, 14.6, 13.5, 15.0% | 13.4, 14.6, 13.8, 14.9% |
| **The same, those kept at home counted as missed** | 14.1% | **17.1%** |
| By seed | | 16.1, 18.4, 17.2, 16.2% |
| Stores over 30%, of those who came | 1 | 4 |
| Stores over 30%, with those kept at home | 1 | 9 |
| Worst store, of those who came | 33.2% | 36.0% |
| Worst store, with those kept at home | 33.2% | 49.1% |

- **The four that close:** seed 42 store-30 (22 January 2027), seed 7 store-24 (12 November 2026) and store-30 (21 April 2027), seed 11 store-4 (6 February 2027). One of them misses only 3.4%, so a store can serve its shoppers well and still close.
- **74 stores sell over 2% less, and none over 2% more.** In 39 stores shoppers never stay away; there units are down 0.05%. So nearly all of the loss comes from `lost_shoppers`.
- **Never judge a buying rule on this data by the share missed of those who came.** It hides the damage: 14.1% against 14.2%. Count those kept at home too, or compare sales. The wiring lane said this first.
- **The comparison is not of two switches alone.** With `fixed_costs` 123 of the 128 stores also open with more cash, 26% more in all. That is by design: a reserve for the bills (`opening_reserve_cents`). Stores, opening stock and visits are the same. In 26 of the 124 open stores the requests differ a little, perhaps because markdowns fall on other days. We did not test that.
- **Two versions of the code:** seeds 42 and 7 with both settings ran before a commit of ours that changed only the gate and its test. The generator is the same.

## Shelves that fill up, 28 Dec 2026, 15:46 IST

**Why the shelves fill up** (four runs of 80 stores, seeds 101 to 104, 365 days, `b54205b`, everything on; counted twice, by two readers).

| Units on the shelves, 320 stores | Day 1 | Day 365 |
| --- | ---: | ---: |
| Styles on sale on the first day | 1,110,125 | 1,082,238 |
| Styles that launch in the next 60 days | 0 | 505,637 |
| Styles that launch later | 0 | 345,810 |
| **All** | **1,110,125** | **1,933,685** |

The median store ends with 2.6 times its first day (lowest tenth 1.2, highest tenth 4.9). 287 stores end over 1.2 times, and 11 under 0.8.

1. **Part of it is the opening range still arriving.** Launches of the first 60 days are counted as new here, and on day 1 their stock is not there yet. From day 61, 6 March, the median store still grows to 1.5 times.
2. **Nothing leaves.** The median store has stock of 69 styles on the first day and 110 on the last. Of the first-day styles, 69 at the start and 69.5 at the end.
3. **In most stores the old styles get deeper too.** The median store holds 1.4 times as much of its first-day styles after a year, and the stock per style, over all styles, goes from 16 to 32 units. The table hides this, because the 80 stores with the most stock hold 75% of it, and they end with less of those styles (828,568 to 647,181). In the other 240 it grows (281,557 to 435,057).
4. **What had not sold for 91 days at the end:** 366,036 units of first-day styles and 325,827 of later ones. 42,292 of the later ones are of sizes that launched less than 91 days before.

### Judged from day 85: what a fix has to bring down

Asked for by Shaurya's session at 17:22, because the launches of the first 60 days are opening range that has not arrived yet on day 1. All 1,040 stores, seeds 101 to 113, `b54205b`, last day over day 85 (30 March). Counted twice.

| Per store | Lowest tenth | Middle | Highest tenth |
| --- | ---: | ---: | ---: |
| **Units on the shelves** | 0.92 | **1.36** | 2.01 |
| Only styles that launched by day 85, over all units on that day | 0.80 | 1.12 | 1.68 |
| Sizes with stock | 1.01 | 1.27 | 1.61 |
| Units per size with stock | 0.74 | 1.08 | 1.55 |
| Styles with stock | 1.00 | 1.25 | 1.59 |

- **673 of the 1,040 stores end over 1.2 times, and 48 under 0.8.** We set no pass mark. Some stores should grow and some shrink.
- **It agrees with the wiring lane,** which found 1.30 on other seeds: more styles matter more than deeper ones.

## Everything that is wired, together

28 Dec 2026, 15:39 IST, code `ishnoor/wire-breadth` `b54205b`. `range_drops`, `style_markdowns` and `record_habits` on top of the section below. The same 128 stores and 480 days. Rows marked * were counted twice. `fixed_costs` and `lost_shoppers` are not in.

| 128 stores | Wider shops | Everything |
|---|---:|---:|
| Units per item in 46 weeks, times the real figure * | 1.9 | 1.9 |
| Stores inside the real range of weeks without a sale * | 23 | 24 |
| First choices missed, all requests * | 13.8% | 14.1% |
| In the first 13 weeks | 23.3% | 23.3% |
| In December | 18.5% | 18.8% |
| Stores over 30%, all 480 days * | 2 | 1 |
| Worst store in its first year | 35% | 35% |
| Units on the shelves, last day (first day 569,000) | 905,000 | 886,000 |

- **Nothing breaks.** 22 stores miss at least one point more and 2 at least one point less. That fits: shoppers go on asking for what an owner dropped.
- **Shelves still fill up,** by 56% in 480 days, and by 59% without. `range_drops` changes little of it. New styles still bring in more than is sold. No shop was asked whether that is usual.
- **No recorded number of any weight is the same in every store any more** (`realism.fixed`). One is left, `range.factor`, which is always 1 with `shop_sizes` and says nothing.
- **Off means off** on four seeds, and the dice are clean on four seeds with everything on.

## Wider shops: most of the largest gap closes

28 Dec 2026, 14:37 IST, code `ishnoor/wire-breadth` `76fcc08`. `shop_sizes` and `many_suppliers` on top of everything in the section below. The same 128 stores and 480 days. Rows marked * were counted twice.

| 128 stores | Without | With |
|---|---:|---:|
| **Units per item in 46 weeks, times the real figure** * | 11.4 | **1.9** |
| Weeks without a sale, middle store * | 60% | 85% |
| Stores inside the real range of that (93% to 97%) * | 1 | **23** |
| First choices missed, all requests * | 13.5% | 13.8% |
| In the first 28 days of a launch | 38.6% | 40.2% |
| In the first 13 weeks | 21.9% | 23.3% |
| In December | 18.7% | 18.5% |
| Stores over 30%, all 480 days * | 3 | 2 |
| Worst store in its first year | 57% | 35% |
| Units on the shelves, first day and last | 565,000 and 493,000 | 569,000 and 905,000 |
| Rows with one size and one day | 12.8M | 65.6M |

**Beside the shop owner** (`realism.shops`, counted once; a style counts when it is on sale on the first day):

| | The owner | Middle store | A tenth below | A tenth above |
|---|---:|---:|---:|---:|
| Units of a normal size | 2 | **2** | 1 | 12 |
| Units of the best item, its 3 deepest sizes | 15 or more | **17** | 1.3 | 129 |
| Styles | 50 to 170 | 65 | 34 | 125 |
| Suppliers | 30 to 40 | 8 | 2 | 29 |
| Styles that sell nearly every week | 50% to 60% | **20%** | 0% | 84% |

- **Styles:** with the launches of the first weeks counted too, 103 of 128 stores have 50 to 170. Of the 107 stores that are no exception 26 are mid-sized, where 65 and 35 would give 37. The world lane counts 35.3% over 6,000 stores, so this is most likely chance.
- **Fewer styles sell nearly every week than the owner said.** That owner has a far larger and busier shop, so the two are hard to compare. A second owner, with a smaller shop, would help.
- **Shelves fill up,** by 59% in 480 days. `range_drops` should help, and is not in this run.
- **67 stores miss at least one point more and 40 at least one point less.**
- **Off means off:** four seeds with the thirteen settings, and seed 42 with every habit, are as before.
- **Report only.** No number was chosen from the real stores, and none should be moved to close the rest.

## First buys sized by sales

28 Dec 2026, 13:12 IST, code `7a52b60`. `first_buys_by_sales` on top of everything in the section below, on the same 128 stores and 480 days. The misses of the whole period were counted twice, the other rows once.

| 128 stores | Without | With |
|---|---:|---:|
| First choices missed, all requests | 13.7% | 13.5% |
| In the first 28 days of a launch | 43.8% | **38.6%** |
| In December | 18.6% | 18.7% |
| Stores over 30%, all 480 days | 3 | 3 |
| Units per item, times the real figure | 11.0 | 11.4 |

- **New shoes are missed less often, and busier stores carry that gain.** Of 126 stores with launches, 40 miss at least one point less there and 47 at least one point more. The world lane found the same (41.9% to 38.6%).
- **Over the whole period little moves:** 16 stores are a point better and 21 a point worse.
- **Store-7 of seed 11 misses 57% in its first year,** and 49% over 480 days. This is the store Shaurya's session asked about (55.4% there). The setting did not cause it: without it the year is 57% as well. Its owner guesses 55% of the traffic, opens with 3 weeks of stock, and has two suppliers who need 30 and 39 days. By Ishnoor's answer such an opening may happen. **But row 6 of the gate fails when one store misses over half,** so a full run with such a store does not pass. We do not move the limit.

## Owners who see the seasons coming

28 Dec 2026, 11:56 IST, code `ishnoor/wire-calendar` `721d993`. The setting `season_view` on top of everything in the section below. The same 128 stores and 480 days. The misses of the whole period, of October and of December were counted twice. January and February were counted once.

| 128 stores | `store_calendar` alone | + `season_view` |
|---|---:|---:|
| First choices missed, all requests | 14.6% | 13.7% |
| In October | 8.5% | 9.0% |
| **In December** | **23.1%** | **18.6%** |
| In January and February 2027 | 9.6% | 10.8% |
| Stores over 30% in December | 23 | 14 |
| Worst store, all 480 days | 48.7% | 48.7% |
| Units per item, times the real figure | 11.2 | 11.0 |

- **It helps where it should.** In December 57 stores miss at least one point less, and 3 at least one point more.
- **January and February get a little worse,** because owners hold back for a quiet winter. The world lane found the same.
- **It agrees with the world lane's own trial:** 23.0% to 18.8% there, over 30 November to 27 December.
- **The three stores over 30% are still there.** Their trouble is the opening stock, and a view of the seasons does not change that.
- **Off means off** on all four seeds.

## A calendar of their own, and what a wider range brings

28 Dec 2026, 11:40 IST, code `ishnoor/wire-calendar` `b2a9f50`. The same 128 stores and 480 days. **This is newer than the section below it.** `shaurya/simulation` brought two more demand habits: `size_lean` (a style can sell in other sizes than the store does) and `range_pull` (a wider range brings more requests). We wired `range_pull` and the new setting `store_calendar`. Counted twice, and every number agreed.

| 128 stores | Thirteen | Six new settings, first version | The same with the two new demand habits | + `store_calendar` |
|---|---:|---:|---:|---:|
| Requests | 2.18 million | 2.10 million | 2.39 million | 2.41 million |
| First choices missed, all requests | 13.5% | 12.6% | 13.3% | 14.6% |
| In October | 9.3% | 9.4% | 10.0% | 8.5% |
| **In December** | 10.5% | 10.9% | 12.0% | **23.1%** |
| Stores over 30% in December | 0 | 1 | 3 | **23** |
| Worst store, all 480 days | 25.6% | 47.6% | 44.9% | 48.7% |
| Stores over 30%, all 480 days | 0 | 4 | 3 | 3 |
| Units a day, 1 to 24 December against October | -1% | +1% | +2% | **+57%** |
| Units on Black Friday against a day in October | 0.84 | 0.87 | 0.86 | **1.85** |
| Stores that sell something on 25 December | 122 | 116 | 118 | **7** |

- **Off means off:** the four fingerprints are the same as before, on this code too.
- **The calendar does what it says.** There is a holiday season, and nearly every store is shut on Christmas Day.
- **The owners do not see it coming.** So shoppers miss 23% of first choices in December. Four stores miss over half. Owners who see a season coming (`season_view`) are in the section above.
- **The badly started stores are the same ones,** store-7 of seed 11 first. See the next section.

## Everything together

28 Dec 2026, 10:45 IST, code `ishnoor/wire-codex` `2f5eb9b`. Generated data only: seeds 42, 7, 11 and 23, 32 stores each, 480 days from 5 January 2026. Each column adds a setting to the one before it. "Thirteen" is the thirteen settings of the data card. Counted twice, with two separate programs. They agreed, except on "Stores over 50%, first 13 weeks": the first count cut the weeks by the day in UTC. The row now has the count by each store's own day.

| 128 stores | Thirteen | + `collections` | + `catalog_habits` | + `demand_habits`, `drawn_spells` | + `owner_habits`, `supplier_habits` |
|---|---:|---:|---:|---:|---:|
| First choices missed, all requests | 13.5% | 14.3% | 13.2% | 12.2% | 12.6% |
| The same, first 13 weeks | 26.6% | 26.7% | 25.2% | 24.3% | 22.7% |
| The same, after them | 10.4% | 11.3% | 10.5% | 9.3% | 10.2% |
| Worst store, all 480 days | 25.6% | 27.9% | 25.9% | 27.6% | **47.6%** |
| Stores over 30%, all 480 days | 0 | 0 | 0 | 0 | **4** |
| Stores over 50%, first 13 weeks | 0 | 0 | 4 | 4 | 5 |
| Units per item, times the real figure | 13.5 | 9.8 | 10.2 | 9.9 | 9.4 |

- **Off means off.** With the six new settings off, the four runs have the fingerprints they had before any of this work: `7fbfa85b` (42), `7c13d3c3` (7), `68f5d78a` (11), `2c75e0cd` (23).
- **On average nothing breaks.** Compared with the thirteen, 50 stores miss at least one point more and 56 at least one point less.
- **Four stores do badly, and only when everything is on.** Store-7 of seed 11 misses 47.6%, store-23 of seed 11 misses 34.5%, store-5 of seed 42 misses 33.0% and store-24 of seed 11 misses 31.0%.
- **It is mostly a bad start.** Store-7 misses 76% in its first 13 weeks and 26% after day 240. After day 240 no store misses over 30%.

### Why those four stores do badly

**All four owners expect too few shoppers and open with little stock.** They guess 54% to 70% of their true traffic and open with 3 to 4 weeks of stock by that guess. 11 of the 128 stores guess under 70% and open with less than 6 weeks. On average those 11 miss 48% in their first 13 weeks, and the other 117 miss 19%.

We made the four stores again and left out one setting each time. The table is counted once.

| First choices missed | Seed 11, store-7 | Seed 11, store-23 | Seed 42, store-5 | Seed 11, store-24 |
|---|---:|---:|---:|---:|
| All six on | 47.6% | 34.5% | 33.0% | 31.0% |
| Without `collections` | 42.5% | 27.6% | 31.6% | 29.4% |
| Without `catalog_habits` | 12.0% | 16.8% | 23.1% | 12.0% |
| Without `demand_habits` | 48.6% | 29.3% | 29.4% | 31.8% |
| Without `drawn_spells` | 46.4% | 32.4% | 35.6% | 26.4% |
| Without `owner_habits` | 56.9% | 19.1% | 12.6% | 31.3% |
| Without `supplier_habits` | 26.6% | 28.3% | 22.0% | 29.5% |
| None of the six | 7.6% | 3.1% | 11.6% | 8.9% |

- **`catalog_habits` matters in all four.** It holds the owner's guess and the opening stock. But alone it does not do this: with it and without the owner and supplier habits, no store misses over 30%.
- **The rest differs by store.** Store-7 has two slow suppliers, who need 30 and 39 days, and it does much better without the supplier habits. Store-5 and store-23 do much better without the owner habits.
- **Careful:** leaving out a setting also gives a store other suppliers, prices or styles. So this shows which settings matter, and not how much each one adds.

**For the founders:** can an independent shop open with stock for half its customers and miss most of them for months? **Answered by Ishnoor at 12:55 IST: yes, if it does not know the demand or has too little money.** That is so for the stores that miss most ([`OWNER-ANSWERS.md`](OWNER-ANSWERS.md)), so no floor is needed. **For whoever uses the data:** leave out the first 13 weeks. That was already advised, and it matters more now.

**Numbers that are still the same in every store** (`fixed.py`): four of the recorded ones. They are the chance of a wrong count at a delivery, the split of losses into theft and damage (two numbers), and how late an entry can be made. The share of returns that can be sold again now differs from store to store.

## Owners and suppliers alone, the first version

28 Dec 2026, `--owner-habits` and `--supplier-habits` as wired on `shaurya/wire-habits` at `feea9cd`, before its builder was done. Generated data only. Four runs of 32 stores for 480 days (seeds 42, 7, 11 and 23) with the thirteen settings: without habits, with each one, and with both. Every store is compared with itself. A separate agent recomputed the numbers with its own code.

**In short:** the stores differ much more, none of them breaks, and the largest gap hardly moves.

| 128 stores | Without | Owners | Suppliers | Both |
|---|---:|---:|---:|---:|
| First choices missed, all requests | 13.5% | 14.0% | 14.3% | 15.2% |
| The same, worst store | 25.6% | 35.3% | 28.1% | 35.6% |
| Stores that miss over 30% | 0 | 1 | 0 | 2 |
| Stores at least one point worse / better | | 50 / 48 | 68 / 37 | 68 / 40 |
| Units per item, times the real figure | 13.5 | 13.6 | 12.5 | 13.1 |
| Stores in the real range for weeks without a sale | 0 | 0 | 0 | 0 |

## What holds

- **Off means off.** With both settings off, the four runs have the same fingerprints on `feea9cd` as on `4a1cfc9`.
- **Shoppers do not change.** Visits are the same in every store. Requests change in 42 of 128 stores, because a discount makes a visitor ask more often.
- **The habits show in the tables a store can see:** promised days, late, early and split orders, days to pay, wrong bills, the depth of discounts, the wait before a markdown, and the packs of a first order.
- **The misses follow the owner.** Stores that review their stock less often, or keep a smaller safety margin, tend to miss more (rank correlations 0.37 and -0.34 with the change).
- **Fewer numbers are the same in every store:** five of the recorded ones instead of eight. These are left: the share of returns that can be sold again, the chance of a wrong count at a delivery, the split between theft and damage (two numbers), and how late an entry can be made.

## What to know before using them

1. **The first quarter can be bad.** store-13 of seed 23 misses about 52% in its first quarter with supplier habits, and 30% without. A yearly average hides it. Leave out the first 13 weeks when a model is trained or scored, or start stores with stock that fits their suppliers.
2. **A box can be 157 days late** (63 without habits). A delay of up to 120 days and the wait of a bad fortnight add up. `SUPPLIER-HABITS.md` names only the 120.
3. **Some recorded habits leave no trace.** 84 of 128 owners have a `doubt_days` but no doubts. How often items are counted hardly shows, because a count is only recorded when it finds a difference. We found no trace of the cash an owner keeps back. No model can learn these, so they must not be used as answers to learn.
4. **One supplier can have two payment terms in one store:** its own, and another for cartons. This was so before the habits. No table that a store sees says that an order came in cartons, so it looks like an exception without a reason. It deserves a line in the data card.
5. **A run still has four suppliers,** so 128 stores share 16 sets of supplier habits. Many small runs, or a larger pool of suppliers, are needed for variety here.

All ranges are assumptions of the builders and come from no real store.
