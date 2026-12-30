# The gap to real data

27 Dec 2026, task 2 of the brief. `PLAN.md` defines every measure. Our 128 generated stores are set beside 40 real shoe and clothing stores and ten Walmart stores. **This is a report. No range of the simulator may be chosen from it.**

## The short answer

- **One large gap: a product in our stores sells far more often than in these 40.** In the shoe and clothing stores a product goes without a sale on 95% to 99% of days, and in ours on 35% to 95%, depending on what counts as a product. All 40 real stores are outside our range, whichever way it is counted.
- **The likely reason is breadth.** Those stores spread their sales over many more products. A product there sold 1.8 to 3.3 units in 46 weeks, and a size here never fewer than 15.
- **The newest settings do not change that.** With a range per store and the buying fixes more real stores fall inside our range, because its ends are wider. The gap in how often a product sells stays (second section below).
- **Weekday and month patterns are nearly all inside our range** (38 of the 40 stores on one measure, all 40 on the other three). On three of the four, most of our stores are weaker than every real one.
- **Saturday stands out less in ours.** It is the best day in all 40 real stores and in 31 of our 128. The generator expects as many visits on a Sunday as on a Saturday, and only about a third of its stores are busier at weekends (`business.py`).
- **Walmart did not show the large gap.** All ten of its stores are inside our range there. Fewer days without a sale are to be expected from a store that sells about a million units.

## Beside 40 shoe and clothing stores

The data is "Retail Transactions and Stocks Data" (Mendeley, DOI 10.17632/27x8mjm8k4.1, CC BY 4.0). Shaurya's session had the files, ran our `measure_stores` on them over 46 weeks from 2 June 2025, and sent one row per store (handoff of 18:25). A separate agent on their side recomputed them. We rebuilt the comparison with our own runs and got the same number in every cell. A separate agent on this side checked every cell again.

**The file does not say what a product is.** Shaurya's session thinks that a "Product No" is one size of one shoe and a "Product Segment" is a style. So each is set beside its nearest match in our stores:

| Measure | Real product | Our single size | Below / inside / above | Real segment | Our style and colour | Below / inside / above |
|---|---|---|---:|---|---|---:|
| zero_days | 0.984 to 0.990 | 0.642 to 0.951 | 0 / 0 / 40 | 0.952 to 0.975 | 0.346 to 0.797 | 0 / 0 / 40 |
| zero_days_to_last_sale | 0.949 to 0.963 | 0.620 to 0.940 | 0 / 0 / 40 | 0.915 to 0.955 | 0.339 to 0.791 | 0 / 0 / 40 |
| zero_weeks | 0.933 to 0.968 | 0.268 to 0.786 | 0 / 0 / 40 | 0.796 to 0.886 | 0.076 to 0.511 | 0 / 0 / 40 |
| dispersion | 1.072 to 1.380 | 1.182 to 16.026 | 26 / 14 / 0 | 1.434 to 2.576 | 1.940 to 59.728 | 29 / 11 / 0 |
| top_fifth_share | 0.408 to 0.510 | 0.413 to 0.826 | 1 / 39 / 0 | 0.493 to 0.614 | 0.343 to 0.914 | 0 / 40 / 0 |

**These four do not depend on what a product is:**

| Measure | Real | Ours | Below / inside / above | Our stores below every real store |
|---|---|---|---:|---:|
| weekday_swing | 0.826 to 1.616 | 0.095 to 1.450 | 0 / 38 / 2 | 104 of 128 |
| weekday_strength | 0.186 to 0.562 | 0.003 to 0.765 | 0 / 40 / 0 | 85 of 128 |
| month_swing | 0.841 to 1.689 | 0.223 to 1.961 | 0 / 40 / 0 | 83 of 128 |
| month_strength | 0.349 to 0.629 | 0.098 to 0.878 | 0 / 40 / 0 | 57 of 128 |

**What we read in it**

- **Breadth.** The real stores sold 1,509 to 5,874 units in the window, over 766 to 1,800 products, which is 1.8 to 3.3 units each. 65 of our stores sold as many units, over 31 to 151 sizes. Across all our stores a size sold 15 to 305 units.
- **Size does not explain it.** In those 65 stores a single size goes without a sale on 85% to 95% of days, still under the lowest real store (98%).
- **A product that sells often is easier to forecast.** So a model that does well on our data may do worse on real stores. We have not tested that.
- **The best day.** Ours by day, Monday to Sunday: 7, 20, 9, 12, 24, 31, 25. Shaurya's session counts 34 with Saturday where we count 31: adding up units by weekday gives their 34, and we average each week's shares. In 32 of our stores the best day is almost level with the second.
- **The best month.** Shaurya's session finds August or December in 36 to 38 of the 40. Ours are spread over all eleven months of the window, 29 of 128 in those two.

**Why it is weaker than it looks**

- **One chain.** Their weeks move together (an average correlation of 0.61, by Shaurya's session), so 40 stores say much less than 40 separate businesses would. Jambo's stores are independents.
- **The file may not hold everything.** Shaurya's session found no product that never sold, which a full catalog would show. With more products the gap would be wider still.
- **Many days without a sale are days without stock.** Counting only days with stock, Shaurya's session still gets 96% to 98% by product. That figure was not checked twice.

## The same 40 stores beside stores made with every new setting

Shaurya's session made four new 480-day runs (code `e587f14`, 32 stores each) with the range per store, the low traffic floor, the cash for the range, the per-store rules and the three buying fixes (handoff of 22:18). We made the same runs here, with the same four fingerprints, and every count in its tables is the same.

**All 40 real stores are now inside our range on more measures, but the middle of our stores moved little on most measures.** The second half of this table turns the question round: how many of our 128 stores are inside the range of the real ones. One size of ours beside one real product:

| Measure | Real stores inside our range, before | Now | Our stores inside the real range, before | Now |
|---|---:|---:|---:|---:|
| Days without a sale | 0 of 40 | 0 | 0 of 128 | 0 |
| The same, up to the last sale | 0 | 38 | 0 | 6 |
| Weeks without a sale | 0 | 0 | 0 | 0 |
| Unevenness of the weeks | 14 | 40 | 10 | 25 |
| Share of the best fifth of products | 39 | 40 | 11 | 4 |
| Weekday swing | 38 | 40 | 24 | 17 |
| Weekday strength | 40 | 40 | 35 | 17 |
| Month swing | 40 | 40 | 44 | 64 |
| Month strength | 40 | 40 | 41 | 48 |

- **Our range got wider at its ends.** That takes in more real stores, as Shaurya's session warned. It is what a range per store is for, and it says little about the middle. Part of it comes from very small stores: 18 of our 128 now sell fewer units than the smallest one before.
- **The large gap is still there.** No store of ours has as many days or weeks without a sale as any real one, by size or by style and colour. Only when days are counted up to a product's last sale do 6 of our 128 stores reach the real range, by size, and none by style and colour.
- **Closer:** the unevenness of the weeks and the month swing. Month strength is mixed. **Further away:** both weekday patterns. The share of the best fifth is about the same: fewer of our stores are inside by size, and a few more by style and colour (45 to 48). The weekday patterns went the same way when the traffic rules alone were tried, further down.
- **Many settings changed at once,** so this does not say which one did what. It is one chain, and no range may be chosen from it.

## Which setting does what

Asked by Shaurya's session at 22:51. The same 128 stores (four seeds, 32 stores, 480 days; the rows with one setting on or left out are from code `61af02f`, "all" from `e587f14`, "none" from earlier code), first with one setting switched on, then with all of them but one. Each cell counts our stores inside the range of the 40 real ones, by size. The three buying fixes count as one setting.

| Runs | Up to the last sale | Unevenness | Best fifth | Weekday swing | Weekday strength | Month swing | Month strength |
|---|---:|---:|---:|---:|---:|---:|---:|
| **None of them** | 0 | 10 | 11 | 24 | 35 | 44 | 41 |
| Only the traffic rules | 0 | 11 | 11 | **15** | **17** | **62** | 47 |
| Only the low floor | 3 | 17 | 11 | 25 | 35 | 45 | 43 |
| Only the range per store | 1 | 12 | 4 | 24 | 35 | 42 | 35 |
| Only the product rules | 0 | 18 | 8 | 24 | 35 | 44 | 40 |
| Only the cash for the range | 0 | 11 | 11 | 24 | 35 | 44 | 41 |
| Only the operation rules | 0 | 9 | 11 | 24 | 35 | 44 | 42 |
| Only the buying fixes | 0 | 11 | 11 | 24 | 35 | 43 | 39 |
| **All of them** | 6 | 25 | 4 | 17 | 17 | 64 | 48 |
| All but the traffic rules | 7 | 21 | 5 | **26** | **35** | **44** | 42 |
| All but the low floor | 1 | 24 | 4 | 15 | 17 | 60 | 47 |
| All but the range per store | 4 | 21 | 6 | 17 | 17 | 60 | 50 |
| All but the product rules | 5 | 22 | 8 | 17 | 17 | 63 | 49 |
| All but the cash for the range | 5 | 25 | 4 | 16 | 17 | 63 | 49 |
| All but the operation rules | 4 | 25 | 4 | 17 | 17 | 64 | 49 |
| All but the buying fixes | 6 | 25 | 4 | 16 | 17 | 64 | 49 |

Days and weeks without a sale are left out of the table. There the count is 0 of 128 in every row, so **no setting touches the large gap.**

- **The per-store traffic rules alone move the weekday patterns away, and they alone bring the month swing closer.** Switching them on alone and leaving them out agree.
- **The weekday swing is one switch in those rules.** `weekly` is off in 37 of these 128 stores (it is drawn on in 80%), and then a weekend is like any other day. Another 41 keep the switch and were drawn with a weekend factor of 1, so 78 of the 128 have flat weekends ([`FORMS.md`](FORMS.md)). With only the traffic rules on, none of the 37 is inside the real range. Without the rules 9 of them were for the swing and 13 for the strength.
- **Tested directly,** by making the traffic runs again with one rule fixed for every store:

| Only the traffic rules, and | Weekday swing | Weekday strength | Month swing | Month strength |
|---|---:|---:|---:|---:|
| as drawn | 15 | 17 | 62 | 47 |
| a weekly pattern in every store | **26** | **30** | 64 | 47 |
| plain random counts in every store | 14 | 23 | 55 | 50 |
| both | 24 | 36 | 55 | 50 |
| no yearly wave in any store | 16 | 16 | **16** | **10** |

- **So the weekly switch explains all of the swing and most of the strength** (24 and 35 without the rules). The random busy and quiet days (`counts`) are the rest. The month patterns come from the yearly wave.
- **The low floor and the product rules** bring the unevenness of the weeks closer when switched on alone. **The range per store** takes the share of the best fifth further away when switched on alone, and the product rules add to it.
- **Differences of one or two stores mean nothing.** The cash, the operation rules and the buying fixes move no count by more than two.

**What this does not say.** The real stores are one chain, where Saturday leads everywhere. Independents may well have weekends like other days, and a store without a weekly pattern is a useful test of a model. No setting should be changed to fit this table: a weekly pattern in every store would be tuning to one chain.

## How far off the slow sellers are

The largest gap in one number: **units sold of each item in 46 weeks.** The 128 stores with the settings of the third report above, by size, beside the 40 real stores.

| | Lowest | Middle store | Highest |
|---|---:|---:|---:|
| Real: units of each product | 1.8 | 2.4 | 3.3 |
| Ours: units of each size | 4.3 | 41 | 263 |
| Real: products sold | 766 | 1,179 | 1,800 |
| Ours: sizes sold | 21 | 116 | 543 |

- **This one number nearly decides the gap.** Over our own stores, the fewer units per item, the more weeks without a sale (rank correlation -0.96).
- **It is the number of items, and not the size of the store.** 43 of our stores sold as many units as the real ones. They sold them over 38 to 269 sizes, and the real ones over 766 to 1,800 products. The middle one of the 43 sells 33 units of each size, against 2.4 of each product in the middle real store. So one of our sizes sells about 13 times as much as one of their products (4 to 30 times over the 43 stores).
- **The range per store and the low floor help a little.** 30 of the 128 stores now sell 20 or fewer of each size. Without any of the settings it was 3.
- **A part of it may be the missing new collections.** No style is launched in our stores after day 60 of a run, and none is ever dropped ([`RANDOMISATION.md`](RANDOMISATION.md)). A store that changes its range through the year sells many more items, and fewer of each. We have not measured how much this explains. **It cannot be all of it.** Worked out and not measured: a store that replaced its whole range every season would sell about four ranges in these 46 weeks. At the same sales that is a quarter of the units per item, and the 13 times would become about 3. So a store also has to carry more items at one time.
- **We do have slow items, but few of them.** Of all sizes that sold, 6% sold once and 15% sold up to three times. The middle one sold 23.

**What this is for.** It shows how large the job is. It must not be used to set the width of a range: that number has to come from shop owners, because the real stores are the test. We do not know whether a product of the real set is one size or a whole style. Against our styles and colours the gap is larger still, about 59 times.

## What new collections do to it

28 Dec 2026, the first version of `collections` (code `ebac493`), on top of the thirteen settings. The same 128 stores with it and without it.

| | Without | With | Real |
|---|---:|---:|---:|
| Units per item, middle store | 41 | 30 | 2.4 |
| The same, in our stores that sell as many units as a real one | 32.9 | 23.9 | 2.4 |
| **Times the real figure** | **13.5** | **9.8** | 1 |
| Weeks without a sale, middle store | 61% | 66% | 93% to 97% |
| Stores in the real range for that, of 128 | 0 | 0 | |

- **It works in the right direction, store by store.** 101 stores add 826 styles to their 1,584 opening ones. 100 of the 101 have more weeks without a sale. The 27 stores that add none have the same records as before, row for row.
- **Mostly because the same shoppers spread over more items.** About a quarter of the fall in units per item is only that later styles were on offer for fewer weeks.
- **It costs little.** No store misses over 30% of first choices. 36 stores miss at least one point more, and 8 at least one point less. The largest rise is 10 points.
- **It is not enough.** One of our sizes still sells about 10 times as much as one product of a real store. Nothing is dropped yet, and a store does not carry more items at one time than before, apart from what collections add.

A separate agent recomputed all of it with its own code. **The final version (`bf6c0fc`) gives the same table.** Every store has the same share of weeks without a sale as with the first version, and its units per item differ by less than 0.002%.

## What all the new settings do to it

28 Dec 2026, 10:45 IST, code `2f5eb9b`, the same 128 stores with one group of settings added at a time. Beside the published rows of the 40 real stores. No real file was opened for it. Counted twice.

| | Thirteen | + `collections` | + `catalog_habits` | + `demand_habits`, `drawn_spells` | + `owner_habits`, `supplier_habits` | Real |
|---|---:|---:|---:|---:|---:|---:|
| Units per item, middle store | 41 | 30 | 33 | 32 | 30 | 2.4 |
| The same, in stores that sell as many units as a real one | 32.9 | 23.9 | 24.8 | 24.0 | 22.9 | 2.4 |
| **Times the real figure** | **13.5** | **9.8** | **10.2** | **9.9** | **9.4** | 1 |
| Weeks without a sale, middle store | 61% | 66% | 62% | 61% | 60% | 93% to 97% |
| Stores in the real range for that, of 128 | 0 | 0 | 1 | 1 | 1 | |

- **The largest gap stays open.** One of our sizes still sells about nine times as much as one product of a real store.
- **Only `collections` moved it.** The other five settings together change it from 9.8 to 9.4 times, which is little.
- **One store of 128 is now in the real range for weeks without a sale.** Before it was none.
- **What is needed has not changed:** stores that carry many more items at one time. That waits for Ishnoor's numbers on styles and sizes. No range may be chosen from this table.

**With the later settings the gap grows a little again** (28 Dec 2026, 11:40 IST, code `b2a9f50`, counted twice). With `range_pull`, which came later, a wider range brings more requests: 14% more in all. So each item sells more. The figure is 10.7 times the real one, 11.2 with `store_calendar`, and 11.0 with `season_view` as well (code `721d993`). **With the wider shops (`shop_sizes`, code `76fcc08`) it is 1.9 times.** Without `range_pull` it was 9.4.

## Can a classifier tell our products from theirs

**Yes, but selling rarely is enough on its own for most of that.** Shaurya's session ran `tell_apart` on the rows of the 40 stores (handoff of 18:45, computed once). The AUC is the chance that, given one product of each, it ranks the two the right way round. 0.5 is guessing.

| Pair | On how much sells (`LEVEL`) | On how it moves (`SHAPE`) |
|---|---:|---:|
| Real product and one of our sizes | 0.925 | 0.943 to 0.944 |
| Real segment and our style and colour | 0.929 to 0.931 | 0.955 to 0.956 |

They suspected that `SHAPE` finds the one large gap again, because a product that sells once or twice has its shape fixed by that. **We tested it on our own data, and the test supports them.** We took the sizes of seeds 11 and 23 and removed units at random, which changes how much sells and nothing else. Then we set them beside the sizes of seeds 42 and 7:

| Units per size that still sells | `SHAPE`, all products | `SHAPE`, pairs with equal units | Of these, 3 units or more |
|---:|---:|---:|---:|
| nothing removed | 0.518 to 0.529 | 0.524 to 0.536 | 0.524 to 0.540 |
| 4.4 | 0.870 to 0.871 | 0.515 to 0.531 | 0.527 to 0.535 |
| 3.2 | 0.902 to 0.903 | 0.488 to 0.535 | 0.474 to 0.503 |
| 2.6, about as rare as the real products (2.5) | 0.921 to 0.924 | 0.492 to 0.514 | 0.494 to 0.536 |

- **Selling as rarely as a real product gives 0.92 on `SHAPE` by itself,** against 0.94 on the real rows. So 0.94 does not show that real sales move differently, nor that they move alike.
- **Pairs with equal units take the level away.** They bring the score back to guessing where only the level differs.
- **They still find a large true difference.** We moved half of the sales of the rarest set to the Saturday of their week: 0.83 to 0.84 on the pairs, 0.89 to 0.90 with 3 units or more. Moved to the day of another sale: 0.76 to 0.77, and 0.85 to 0.86.
- **Small differences are missed.** A separate agent moved a tenth of the units to Saturday and got 0.55 to 0.58, close to nothing at all.

**On the real rows the pairs give 0.68 to 0.70.** Shaurya's session ran it (handoff of 19:38, computed once), one size of ours beside one real product:

| Products | `LEVEL` | `SHAPE` | Products on each side |
|---|---:|---:|---:|
| all | 0.925 | 0.944 to 0.945 | 16,799 and 28,661 |
| pairs with equal units | | 0.680 to 0.683 | 3,804 and 3,804 |
| pairs with equal units, 3 or more | | 0.691 to 0.700 | 2,534 and 2,534 |

Which number of `SHAPE` carries it, for the pairs with 3 units or more. All of them together give 0.694:

| Number | Alone | Without it | Average, ours | Average, real |
|---|---:|---:|---:|---:|
| Quiet spell at the end, share of the history | 0.612 | 0.681 | 0.193 | 0.311 |
| Share sold on Saturdays | 0.601 | 0.660 | 0.156 | 0.216 |
| Unevenness of the weeks | 0.600 | 0.689 | 1.091 | 1.263 |
| Share sold in the second half | 0.591 | 0.692 | 0.432 | 0.352 |
| One week like the next | 0.591 | 0.689 | 0.015 | 0.086 |
| Share of the best week | 0.589 | 0.694 | 0.266 | 0.310 |
| Weekday swing | 0.527 | 0.696 | 2.696 | 2.801 |

- **So most of the 0.94 can come from the level, and something smaller is left.** It is more than sets that differ in level only give, and less than either difference that we planted.
- **No single number carries it.** Six of the seven give about 0.6 alone, and taking one away costs little. Without the Saturday share it falls the most, from 0.694 to 0.660.
- **The firmer findings are Saturdays and clusters.** In these pairs the real products sell more on Saturdays, and more of their units in the same weeks. Nothing we tried below makes both.
- **They also sell more in the first half of their history and are quiet for longer at the end.** Two plain causes are ruled out or weak:
  - **No store's file stops early.** All 40 stores still sell in week 46, the last of the window (handoff of 19:55). It was worth asking: cutting the last four weeks from every one of our own stores gave 0.73. Files could still thin out near the end, but the weekly totals do not collapse. Leaving out the last weeks for 30% of our stores or products gave only 0.55.
  - **The chain's year is not enough.** It sells most in August and December, with a smaller rise in February and March. We laid its weekly totals over our own thinned sizes: 0.52 to 0.55 on pairs with 3 units or more, against 0.52 to 0.54 without. The quiet spell goes from 0.183 to 0.207 and the unevenness from 1.03 to 1.07, far from the real 0.311 and 1.263. The second half does not move. The chain even sells slightly more in the second half of the window (52%), so its year cannot make products sell early.
  - **What is left:** products that stop, and products with seasons of their own, such as sandals and boots. We did not test the second.
- **Products that stop selling could be part of it too,** as Shaurya's session suggests. When half of our rarest products stop for good on a random day, the score is only 0.51 to 0.55. But products that stop often sell too little to be scored, so only about 3 in 10 of the scored ones had stopped. When all of them stop it is 0.74. This does not raise the Saturday share, and it raises the unevenness only a little. We tried none, half and all, and did not look for a share that fits.
- **It may belong to this one chain.** The 40 stores share an owner, so a habit of that chain is learned from some of its stores and recognised in the others. It need not hold for shoe stores in general.
- **It is about part of the products:** 23% of our sizes and 13% of theirs. The pairs are mostly our slowest sizes, beside their products that sold more than once or twice.
- **`SHAPE` here includes the Saturday share,** which the run of 18:45 did not have.

The command, with the four 480-day runs and Shaurya's file. It first prints in which week each store has its last sale, and `--weeks 42` would end both sides four weeks earlier:

```bash
uv run python -m jambo_ml.simulate.realism.tell_apart --runs <the four 480-day runs> --real <parquet> --start 2025-06-02 --one-size --by-number
```

The file has one row per store, product and day, with returns taken out. The rows stay on Shaurya's Mac.

A separate agent did the same with its own features and another kind of classifier: 0.93 on all products at the rarest level, and 0.50 to 0.54 on pairs made after the split.

## Beside ten Walmart stores

Shaurya's session ran our `measure_stores` on M5 and sent the ten rows (handoff of 17:30). The window is 46 weeks from 1 June 2015, the same months as the generated one.

| Measure | Generated | Real | Real stores below | Inside | Above | No value |
|---|---|---|---:|---:|---:|---:|
| zero_days | 0.346 to 0.797 | 0.481 to 0.633 | 0 | 10 | 0 | 0 |
| zero_days_to_last_sale | 0.339 to 0.791 | 0.473 to 0.623 | 0 | 10 | 0 | 0 |
| zero_weeks | 0.076 to 0.511 | 0.132 to 0.232 | 0 | 10 | 0 | 0 |
| dispersion | 1.940 to 59.728 | 4.415 to 15.132 | 0 | 10 | 0 | 0 |
| top_fifth_share | 0.343 to 0.914 | 0.614 to 0.718 | 0 | 10 | 0 | 0 |
| weekday_swing | 0.095 to 1.450 | 0.200 to 0.521 | 0 | 10 | 0 | 0 |
| weekday_strength | 0.003 to 0.765 | 0.183 to 0.789 | 0 | 9 | 1 | 0 |
| month_swing | 0.223 to 1.961 | 0.124 to 0.419 | 7 | 3 | 0 | 0 |
| month_strength | 0.098 to 0.878 | 0.473 to 0.690 | 0 | 10 | 0 | 0 |

**Why this is a weak comparison**

- **Other goods.** M5 is groceries, household goods and hobbies. Food probably has a flatter year than shoes and clothes. The shoe and clothing stores above do have larger month swings (0.84 to 1.69), so the gap in `month_swing` against Walmart may come from the kind of goods.
- **Other sizes.** A Walmart store sold 0.8 to 2.0 million units of about 3,040 products in the window. Our largest sold 70,421 units. In a large total chance evens out. That can make a pattern look stronger and a swing smaller. But among our own stores the larger ones do not have clearly smaller month swings (rank correlation -0.15), so size alone probably does not explain that gap.
- **Other products.** A generated product is a style in one colour with its sizes added up. A Walmart product is one item.
- **Few stores.** Ten, all of one company, in three states.

## Do the optional traffic rules bring the stores closer

Codex and Shaurya's session keep `store_traffic_rules` off until this lane has compared it with observed data. The same four seeds and 128 stores were made again with it on, and each store compared with itself.

| Measure | Generated, rules on | Walmart stores inside, off | On | Generated stores up | Down | Generated stores inside the Walmart range, off | On |
|---|---|---:|---:|---:|---:|---:|---:|
| zero_days | 0.342 to 0.819 | 10 | 10 | 95 | 31 | 27 | 28 |
| zero_days_to_last_sale | 0.336 to 0.793 | 10 | 10 | 90 | 36 | 26 | 31 |
| zero_weeks | 0.088 to 0.577 | 10 | 10 | 78 | 47 | 36 | 32 |
| dispersion | 2.120 to 71.237 | 10 | 10 | 83 | 43 | 61 | 64 |
| top_fifth_share | 0.340 to 0.913 | 10 | 10 | 61 | 65 | 58 | 54 |
| weekday_swing | 0.050 to 1.620 | 10 | 10 | 67 | 59 | 49 | 60 |
| weekday_strength | 0.000 to 0.660 | 9 | 6 | 42 | 84 | 43 | 20 |
| month_swing | 0.228 to 1.747 | 3 | 3 | 77 | 49 | 21 | 7 |
| month_strength | 0.039 to 0.848 | 10 | 10 | 62 | 64 | 36 | 40 |

Two stores drew rules that equal the old behaviour and did not change at all, and a third kept the same `zero_weeks`. They are in neither column.

- **Beside these ten stores, no.** With the rules on, 6 instead of 9 Walmart stores are inside the range on `weekday_strength`, and the other counts of Walmart stores do not change.
- Seen from the other side, fewer generated stores fall inside the Walmart range on `weekday_strength` (20, not 43) and `month_swing` (7, not 21). More do on `weekday_swing` (60, not 49). The other six move by 5 stores or fewer.
- **This is no reason to drop the rules.** They were made to vary how stores differ and not to match Walmart. The shoe and clothing stores say more, see below.
- Units sold in the 46 weeks change by -0.2% in all stores together, and by -15% to +15% in single stores.

**Beside the 40 shoe and clothing stores the answer is mixed.** The four patterns, as our stores below / inside / above the range of the real ones:

| Measure | Rules off | Rules on |
|---|---:|---:|
| weekday_swing | 104 / 24 / 0 | 112 / 15 / 1 |
| weekday_strength | 85 / 35 / 8 | 109 / 17 / 2 |
| month_swing | 83 / 44 / 1 | 65 / 62 / 1 |
| month_strength | 57 / 41 / 30 | 55 / 47 / 26 |

With the rules on, more of our stores have months like the real ones, and fewer have weekdays like them. Saturday is the best day in 23 of 128 stores, not 31. The rules take the weekend pattern away from about one store in five by design, and from 37 of these 128 (9 of them had none anyway). The large gap in days without a sale does not change. **So the evidence is mixed,** and whether to turn them on is a question of variety, not of realism.

## The generated side

Four development seeds, 32 stores each, 480 days from 5 January 2026. Measured over 46 weeks, 1 June 2026 to 18 April 2027, from the observed tables only.

| Measure | Lowest | 5% are below | 5% are above | Highest | What it is |
|---|---:|---:|---:|---:|---|
| zero_days | 0.346 | 0.454 | 0.761 | 0.797 | share of product-days without a sale |
| zero_days_to_last_sale | 0.339 | 0.443 | 0.745 | 0.791 | the same, up to each product's last sale |
| zero_weeks | 0.076 | 0.130 | 0.409 | 0.511 | share of product-weeks without a sale |
| dispersion | 1.940 | 2.479 | 26.095 | 59.728 | how uneven a product's weeks are; about 1 is pure chance |
| top_fifth_share | 0.343 | 0.497 | 0.759 | 0.914 | share of units from the best-selling fifth of products |
| weekday_swing | 0.095 | 0.113 | 1.256 | 1.450 | busiest minus quietest weekday, in average days |
| weekday_strength | 0.003 | 0.010 | 0.620 | 0.765 | share of the day-to-day differences the weekday explains |
| month_swing | 0.223 | 0.277 | 1.489 | 1.961 | busiest minus quietest month, in average weeks |
| month_strength | 0.098 | 0.145 | 0.807 | 0.878 | share of the week-to-week differences the month explains |

The range over the 32 stores of each seed:

| Measure | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| zero_days | 0.448 to 0.796 | 0.346 to 0.781 | 0.454 to 0.797 | 0.459 to 0.794 |
| zero_days_to_last_sale | 0.436 to 0.791 | 0.339 to 0.774 | 0.442 to 0.786 | 0.443 to 0.786 |
| zero_weeks | 0.120 to 0.466 | 0.076 to 0.415 | 0.128 to 0.511 | 0.132 to 0.504 |
| dispersion | 2.344 to 52.543 | 2.073 to 59.728 | 1.940 to 23.934 | 2.257 to 18.250 |
| top_fifth_share | 0.441 to 0.779 | 0.343 to 0.715 | 0.385 to 0.914 | 0.463 to 0.827 |
| weekday_swing | 0.114 to 1.140 | 0.113 to 1.450 | 0.109 to 1.404 | 0.095 to 1.375 |
| weekday_strength | 0.011 to 0.648 | 0.007 to 0.765 | 0.003 to 0.761 | 0.003 to 0.630 |
| month_swing | 0.233 to 1.567 | 0.300 to 1.615 | 0.223 to 1.961 | 0.228 to 1.499 |
| month_strength | 0.130 to 0.878 | 0.098 to 0.851 | 0.157 to 0.835 | 0.110 to 0.863 |

- The ranges are wide. The four seeds overlap on every measure, but one seed is not enough: seed 7 has the lowest value on 5 of the 9 and the highest on 3 others.
- In every store, the products' weeks taken together are more uneven than pure chance at a steady rate would make them: the lowest dispersion is 1.94. That is not true of every single product.
- **The control for the classifier:** each seed against each other seed, 32 stores a side, gives an AUC between 0.47 and 0.56 over the six pairs and three groups of numbers. 0.5 is guessing.

**How it was checked.** A separate agent recomputed the generated tables with its own code, and all 108 cells matched. Its own classifier, with other features, also landed near 0.5 (0.47 to 0.55 over the six pairs). The four runs carry three commit names (`b5aacf7`, `8654590`, `0e4b786`). Only files of this lane differ between them. The runs with the traffic rules on are from `8df9b44`, with uncommitted files of this lane. The new tables were recomputed too: 115 of 117 cells matched and the other two are corrected. The Walmart rows are as Shaurya's session sent them; this lane has no M5 data to recompute them from.
