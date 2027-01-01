# The smallest and the largest shop

Without these settings the world has shops that no founder would call one: a third are made to sell less than a real storefront needs, and one sells over 10 million dollars a year.

**Decided by both founders (29 December): the smallest shop sells about 120,000 US dollars a year.** **The largest sells 3 to 5 million,** also by both. Both are the middle of a range. Every other number is our assumption.

**Two settings, `smallest_shop` and `largest_shop`, both off by default and not wired yet.** Each works alone. The code is `world/shop_limits.py`.

## How it works

1. **Each run draws its own two lines.** Four runs have four different smallest shops.
2. **What counts is what a shop is made to sell:** its visits, how many of them ask for something, and its average price. Not what it sold in the run. A shop that later sells less, or goes broke, stays in, or the data would have no failures.
3. **A shop beyond a line is drawn again as a whole new shop,** with an id of its own. Shop 7 becomes `store-1000007`, and if that is too small as well, `store-2000007`. It is not lifted to the line: a third of all shops would then have the same size.
4. **A shop between the lines is exactly the shop it was.** So a run with and without the setting can be laid side by side.

| What | Range | Why this range |
| --- | --- | --- |
| The smallest shop, in sales a year (`SMALLEST_DOLLARS`) | 100,000 to 140,000 US dollars | Around the founders' 120,000 |
| The largest shop (`LARGEST_DOLLARS`) | 3 to 5 million US dollars | The founders' own range |
| What a shop sells of what it is asked for (`SOLD_OF_ASKED`) | 0.7 | The founders' numbers are sales. In 32 of our shops the middle one sold 0.71 of what it was made to sell |
| Canadian dollars for a US dollar (`CAD_PER_USD`) | 1.4 | A round number |

**The 0.7 no longer holds in the rebuilt world (1 January 2027).** In 60 shops with the rebuilt settings (seeds 3401 to 3410, `d0ce9c0c`, one year, computed once) the middle one of those that existed already sold 0.46 of what it was made to sell, and the middle new opening 0.23. So 23 of 60 ended under 120,000 dollars. `fits_its_sales` had met the same thing and uses 0.5 (`SOLD_OF_ASKED` in `settled_stock.py`). `is_left_out` now takes that number from the runtime as `sells`, and the patch `trial/closings-runtime.diff` gives it when `fits_its_sales` is on. Shops differ so much that some still end under the line: 8 of 10 older shops lie between 0.26 and 0.64.

**What the corrected line does.** Six places whose shop changes were run for two years with both lines (seeds 5201 to 5211, `c8930fef`, computed once). Three of the six old shops closed, and none of the six that took their place. Six are few, and it touches only one place in eight, so a whole run changes by much less. The trial was stopped there to make room for others.

**On our 128 stores** (seeds 42, 7, 11, 23): 42 are too small and 3 too large. 45 shops are drawn again, one of them five times. After it the smallest is made for 114,000 dollars of sales a year and the largest for 3.3 million. 35 lie between 120,000
and 250,000, and Ishnoor wanted those in.

## What the runtime has to change to switch them on

1. **`WorldOptions.smallest_shop` and `largest_shop`,** off by default.
2. **One function finds the number of the shop,** and everything that asks for a store goes through it, `world_store_id` too. For `times` in 0, 1, 2, ...: `drawn_again(index, times)`, `business(...)`, the opening range as `world_store` makes it (without
   collections, or a longer run would have other shops), and `is_left_out(seed, store, preferences(seed, store).conversion, opening, smallest_shop=..., largest_shop=...)`. The first one that is not left out is the shop. **It must not depend on the
   length of the run.**
3. **In the manifest** `source["index"]` is the new number, because the gate and `forms.py` draw the shop again from it, and `store_id` goes with it. The first number stands beside it under a name of its own. The two lines are in the settings of the run.
4. **Dice:** `smallest-shop-v1/{seed}` and `largest-shop-v1/{seed}`. All stores of a run share them on purpose.

## What it changes besides

- **The mix of shops,** not only its ends. The middle shop is made for about twice the sales.
- **Runs take longer.** Larger shops have more shoppers and more shoes. Time a few before making 1,000.
- **How much stores differ in size** gets smaller. The rows of the gate on that have to be counted again.

## What it does not do

- **It does not look at the rent.** A shop just above the line can still have a low one.
- **It does not make small shops open longer or sell dearer.** They are not there.
