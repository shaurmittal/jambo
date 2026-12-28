# How many products a store carries

Without this setting the middle store had 11 styles and ten of every size. **With it most stores are smaller or
mid-sized shops with 50 to 170 styles, and hold a few of each size.** The founders were asked in
[BREADTH-PROPOSAL.md](BREADTH-PROPOSAL.md), and Ishnoor answered on 28 December 2026, partly from a shop owner
(`docs/realism/OWNER-ANSWERS.md` of the checks lane).

**It is off by default.** `catalog(..., own_range=True, shop_sizes=True)` switches it on, and
`catalog_habits(..., many_suppliers=True)` goes with it. Without them every row is what it was
(`tests/world/test_catalog_golden.py`).

## What a store draws

| What | Without | With | Whose number |
| --- | --- | --- | --- |
| A smaller shop | | 50 to 100 styles, 65% of stores | **Ishnoor's decision** |
| A mid-sized shop | | 85 to 170 styles, 35% of stores | **Ishnoor's decision** |
| An exception | | One store in ten: half of them 15 to 50 styles, half 170 to 300 | That there are some: Ishnoor. How many and how far: our assumption |
| Which shop is mid-sized | | 15% of quiet stores (under 150 visits a week), 35% of the middle, 55% of busy ones (600 or more) | **That busier shops are more often mid-sized: confirmed by Shaurya on 28 December.** The three shares are our assumption. Together they are 35% |
| Suppliers | 1 to 6 | 1 to 60, half as many as likely as twice as many | The owner said 30 to 40. The range is ours, and wider |

**No number here comes from the comparison with real stores.** The first version drew the depth and let the styles
follow, as the proposal had it. Ishnoor then gave the styles, so now the depth follows. It was never pushed.

## What follows from it

1. **The stock stays what it was:** the weeks the owner wants to cover, times what they expect to sell. Spread over
   more styles it is thin in a quiet store and deep in a busy one.
2. **Every size on sale has at least one unit,** apart from the 12% that are sold out on the first day, as before.
   An owner who holds two of a size does not leave out the ends of the size run. Quiet stores hold more in all
   because of it. If one of every size would last over 40 weeks, the store has fewer styles. That is so in 6% of
   stores.
3. **Best sellers are deep in a shallow store.** An owner moves a part of the stock to what they believe in, as
   large as their eye is good. With a few of each size, rounding took nearly all of that away. Now it does not.
4. **Collections grow with the range,** because they bring a share of it.

**The shop that answered fits, and we did not aim at its numbers.** 256 stores with the settings for training (seeds
42, 7, 11 and 23, 64 each, computed once):

| Opening stock | The owner | Lowest tenth | Middle store | Highest tenth |
| --- | ---: | ---: | ---: | ---: |
| Styles | 50 to 170 | 51 | 80 | 149 |
| Units of a normal size | 2 | 1 | **2** | 11 |
| Units of the best item, in each of its three best sizes | 15 | 1 | **12** | 122 |
| Suppliers | 30 to 40 | 1 | 7 | 25 |

86% of the stores open with 50 to 170 styles. Over 6,000 stores 35.3% of the usual ones are mid-sized.

## One trial in the real runtime

32 stores of each of the seeds 42, 7, 11 and 23 for a year from 5 January 2026, with every setting that is wired at
`7a52b60`. Without `range_drops`, `style_markdowns`, `fixed_costs` and `lost_shoppers`. Computed once, by the session
that built this. All store-years reconciled.

| 128 stores | Without | With |
| --- | ---: | ---: |
| Sizes a store lists in the year, middle store | 158 | 1,095 |
| **Units sold of one size in a year, middle store** | **37** | **6** |
| Days without a sale, for one size | 90.8% | 98.3% |
| Styles that sell nearly every week, middle store | 80% | 21% |
| First choices missed | 14.1% | 15.0% |
| The same, from day 90 | 12.2% | 13.0% |
| Stores that miss over 30% | 2 | 4 |
| Sales | $133.3M | $130.5M |
| Cash in all stores at the end | $96.6M | $85.3M |
| Units on the shelf, first day and last | 565,000 and 497,000 | 569,000 and 870,000 |
| Rows with one size and one day | 9.2M | 47.1M |

- **The largest gap is mostly closed:** a size sells six times less often. How it now compares with the real stores
  is for the checks lane to measure.
- **"Nearly every week"** is a sale in 21 of the first 26 weeks. The owner said 50% to 60% of styles. Without this
  setting our middle store is above that, and with it below. The checks lane should count it their own way.
- **Shelves fill up over the year.** We looked at 24 stores. All of the growth is styles that launch after the first
  day: a third of the opening range in the first 60 days, and then the collections. The stock of what was there on the first day falls
  by 6%, and without this setting by a third, because a wide range keeps one unit of every slow size.
  `range_drops` is what takes slow items out, and the two belong together.

## What the runtime has to change to switch it on

**Done on 28 Dec 2026, on `ishnoor/wire-breadth`.** `shop_sizes` without `store_range`, and `many_suppliers` without
`catalog_habits`, mean nothing and are not refused. The dice are looked at with `audit.dice --shops`. The names are those of `assembly.py` at `7a52b60`.

1. **Two settings in `WorldOptions`,** both off by default. `shop_sizes` needs `store_range`. `many_suppliers` needs
   `catalog_habits`.
2. **The catalog.** `range_rule["shop_sizes"] = True`, so that both calls of `catalog` get it.
3. **The habits.** `catalog_habits(..., many_suppliers=True)`. **Three places work a store out again** and need the same:
   `assembly.py`, `realism/gate.py` and `audit/attacks.py`.
4. **The manifest.** `_range_settings` and `realism/gate.py` ask `sized_range` and not `drawn_range`. Add `draw.shop`
   to what is written. `factor` is always 1 here. Hidden truth, never a feature.
5. **The size of a run.** About five times the rows and 4.4 times the time. The slowest store took two and a half
   minutes for a year. By this trial, 1,000 stores for 480 days have about 480 million rows of one size and one day, so make them in parts, and look
   at the free disk first.
6. **Papers and tests.** The data card, the checks lane's list, and `FOR_TRAINING` in `simulate/audit/dice.py`.

## What it does not do

- **No very large shop.** Ishnoor decided that shops with thousands of styles come later or not at all.
- **The owner's sizes are not ours.** That shop keeps US men's 7 to 11, and our shoe stores have 6 to 12.
- **One owner answered.** A second and a third should be asked before anybody calls this usual.
- **No more shoppers for a wider range,** unless `demand_habits` is on, whose pull of the range compares a store
  with its own opening.
