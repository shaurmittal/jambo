# Plan: does the generated data look like real stores

Written 27 Dec 2026, before the measuring code. It covers task 2 of `ml/docs/checks-session-brief.md`: three measures, worked out by the same code on generated and on real stores. The result is reported. It never sets a range in the simulator.

## What goes in

One table per dataset, one row per product, store and day: `store_id`, `series_id`, `date`, `y` (units sold).

- **A product** is one style in one colour, with its sizes added together, in the generated data. In the real sets it is whatever their product column names. That difference can move the numbers and is repeated beside the results.
- **Only what a real store has.** The generated table comes from the `observed/` folder.
- **The same months everywhere.** 46 whole weeks from the first Monday of June. The Mendeley set covers 1 June 2025 to 24 April 2026, so nothing longer fits. For generated runs that is 1 June 2026 to 18 April 2027, which also leaves out the first 90 days of a run, when a store is finding its feet. It needs runs of 480 days.
- **A product counts from its first sale inside the window.** A real file rarely says when a product went on offer. We apply the rule to generated stores too, although there we know the launch day. A product with no sale in the window is left out everywhere.
- **And until when?** A product that was dropped looks like one that stopped selling. So the share of periods without a sale is given twice: up to the end of the window, and up to the product's last sale.

## The measures

Each is one number per store.

### 1. Periods with no sales

- `zero_days`: of all product-days, the share with 0 units. `zero_weeks`: the same for product-weeks, using only weeks the product was counted for in full.
- `zero_days_to_last_sale`: the same as `zero_days`, with the days after a product's last sale left out.

*By hand.* Boots sell 0, 2, 0, 1, 0 on five days. They count from day 2, so the days are 2, 0, 1, 0: 2 of 4 are zero, 0.5. Up to the last sale the days are 2, 0, 1: 1 of 3, 0.333.

### 2. Spread of sales

- `dispersion`: how much a product's weeks differ from each other, compared with its average week. Add up the variances of all products and divide by the sum of their averages. If sales came purely at random at a steady rate, this would be about 1. A product with a single whole week has no variance and is left out of both sums.
- `top_fifth_share`: the share of units that comes from the best-selling fifth of the products (rounded up).

*By hand.* Boots sell 4, 2, 0 in three weeks: average 2, variance ((2² + 0 + 2²) / 2) = 4. Sandals sell 1, 1, 1: average 1, variance 0. Dispersion is (4 + 0) / (2 + 1) = 1.333. With five products that sold 6, 1, 1, 1, 1, the best fifth is one product: 6 of 10, 0.6.

### 3. Weekly and yearly patterns

Both use the store's total, all products together. Each comes as a size and a strength.

- **Weekly.** Divide each day by the average day of its own week. Average these ratios for each weekday. `weekday_swing` is the highest of the seven minus the lowest. `weekday_strength` is the share of the variance of the ratios that the weekday explains, from 0 to 1. Weeks without any sale are left out.
- **Yearly.** Divide each week by the average week. Give a week the month its Monday is in and average the ratios for each month. `month_swing` and `month_strength` are worked out the same way.

*By hand.* Two weeks sell 1 on Monday to Friday, 3 on Saturday and 6 on Sunday. The average day is 14 / 7 = 2, so the ratios are 0.5, 1.5 and 3. The swing is 3 - 0.5 = 2.5. Both weeks are alike, so the weekday explains everything: strength 1. Four weeks sell 10 and 10 in June, then 30 and 30 in July: the ratios are 0.5 and 1.5, the swing 1, the strength 1.

**Which day and which month.** The swings say how far apart the best and the worst are, and not which is best. `peaks` gives the best weekday and the best month of each store, from the same averages. Of two equally good ones it gives the earlier. A store with almost no pattern still has a best day, by chance. May is never the best month, because no Monday of the window is in May.

**What the yearly numbers cannot say.** 46 weeks are one pass through less than a year. A store that simply grows looks seasonal. We compare how much the months differ, and do not call it proof of a season. With few weeks to a month, chance alone also gives a strength above 0.

## How the comparison is reported

For each measure: the lowest and highest value over the generated stores, the values that 5% of them lie below and above, and **how many** real stores fall below, inside and above the generated range. Counts, not two middle values. The four development seeds 42, 7, 11 and 23 with 32 stores each are shown one by one as well.

A real store inside the range on every measure is not proof that the data is realistic. It means these measures found no gap.

## Real data

| Set | State |
| --- | --- |
| Retail Transactions and Stocks Data (Mendeley, DOI 10.17632/27x8mjm8k4.1, CC BY 4.0) | Not here yet. The site turned the automatic download away with a check for human visitors, so a person has to download it in a browser |
| M5 (Kaggle) | Not here yet. It needs a person's Kaggle account and agreement to the terms |

VN2 and the LemeBase bundle stay closed. The loader for the Mendeley set is written when its columns can be read.

## After that: can a classifier tell them apart

`tell_apart.py` describes every product with eleven numbers and lets a LightGBM classifier guess which set it came from. The score is the AUC: take one product from each set, and it is the chance that the two are ranked the right way round. 0.5 is guessing, 1 is always right.

- **Two groups of numbers, scored apart and together.** `LEVEL` says how much a product sells. `SHAPE` says how its sales move. A gap in level alone can simply mean that the real stores are larger or smaller.
- **Whole stores are held out,** in five folds. Products of one store are alike, and a classifier that knew the store would look better than it is.
- **Every store counts the same,** and so does each set.
- **A control first.** Two generated runs with different seeds should score about 0.5. If they do not, the test is broken.
- **Pairs with equal units.** A product that sold twice has most of its shape fixed by that: its best week holds half or all of it. So shape is not free of level when products sell little. `pair_up` keeps as many products of each set for every number of units sold and every length of history in weeks, and drops the rest. Then every product counts the same, not every store. The stores are split first and the pairs are made within each part, because pairs made before the split score below 0.5 where nothing differs. What the classifier still finds in the pairs is hardly a difference in how much is sold. `--weeks` makes the window shorter on both sides, and the command first prints in which week each store has its last sale: a file that ends early looks like products gone quiet. **It cannot see small differences:** a score near 0.5 means that no large one was found.
- **It trains nothing for the product.** The classifier is thrown away after it is scored.

*By hand.* A product sells 4 units every other Monday for eight weeks. It averages 2 a week, half its weeks are empty, its best week holds a quarter of its units, and the last of its eight weeks is empty, so its quiet end is 1/8.
