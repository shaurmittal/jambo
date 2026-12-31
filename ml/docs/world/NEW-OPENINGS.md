# What a new shop does not have yet

The founders said that our shops are a mix: most exist already, and some open on the first day. [COSTS-OF-SALES.md](COSTS-OF-SALES.md) draws which is which, 10 to 30 of 100 being new, and gives a new one a rent that fits its owner's hopes. All else is the same for both, and that is wrong in both ways:

- **A shop that exists already has an owner who may think that twice as many come as really do.** They have stood there for years and know better.
- **A new shop is known to everybody on its first day,** and in its first January its owner takes home what Christmas left over. It had no Christmas.

**The setting is `new_openings`, off by default and connected since 30 December.** The code is `world/new_openings.py`. It needs `costs_of_sales`.

## How it works

Every number is our assumption. The founders gave none.

| What | Range | Why this range |
| --- | --- | --- |
| **New:** how many come on the first day, of those who will come once it is known (`COME_AT_FIRST`) | 30 to 100 of 100 | From a side street to a corner that everybody passes |
| **New:** days until it is known (`KNOWN_AFTER_DAYS`) | 90 to 540, a few more each day | One season, or a year and a half |
| **New:** the owner takes a pay from the first month (`PAID_AT_ONCE`) | 30 of 100. The others wait 60 to 365 days (`NO_PAY_DAYS`) | Many live on savings at first |
| **New:** days until anything that is over goes home (`NOTHING_HOME_DAYS`) | 365 | Nobody knows what is over before a full year |
| **New:** the bank on the first day | The owner's cushion only | The rest is in the opening stock, and there were no holidays before |
| **New:** the owner's eye for what sells (`NEW_EYE`) | Half of what they draw | They have not seen these shoppers buy |
| **Exists:** what is left of a wrong guess at how many come (`STILL_WRONG`) | A guess of twice as many becomes 1.27 times | They have seen them come |

## What it does

32 stores (seeds 42, 7, 11 and 23, 480 days), everything on that was wired at `8579ebe`, with `costs_of_sales` and with owners who [stop their pay in a loss](OWNER-PAY.md). Computed once. 24 exist already and 8 are new.

| | Exist, without | Exist, with | New, without | New, with |
| --- | ---: | ---: | ---: | ---: |
| Shops that close | 2 of 24 | 2 of 24 | 0 of 8 | **3 of 8** |
| Shops that lose money, without the owner's pay | 8 | 7 | 3 | **4** |
| What a shop keeps of 100 dollars before the owner's pay, average | 8 | 7 | 8 | **-6** |
| First choices missed, average store | 33.8% | 34.2% | 38.3% | **41.5%** |
| Units sold | 345,512 | 341,018 | 127,343 | **105,854** |
| What the owners take home | $4.1M | $4.0M | $4.1M | **$2.5M** |

- **New shops now live dangerously, and the others do not.** The founders said 1.6 to 2.7 or more of 10 new ones close within 16 months, and 1.1 to 1.4 of 10 of the others. 3 of 8 and 2 of 24 do not contradict that, and are far too few to confirm it. Nothing was moved to get there. The 128 stores of the audit lane will say more.
- **The three that close do so on days 196, 373 and 449.** Their rent was 27, 47 and 11 of 100 dollars that they sold.
- **An owner who knows how many come does not always do better.** In single shops the misses move by up to 11 points, both ways: who hoped for too many had more on the shelf.

## What the runtime has to change to switch it on

`trial/new-openings-runtime.diff` is the copy that I ran, with `costs_of_sales` and the pay in it.

1. **`WorldOptions.new_openings`,** off by default, only with `costs_of_sales`. `resolved["new_openings"]` holds `new_opening(seed, store_id)`, or null for a shop that exists. It is hidden.
2. **In `_range_rule`,** once the catalog habits are drawn: `habits = what_the_owner_knows(rule, habits)`. Everything after that takes the new ones, `costs_of_sales` too. With `smallest_shop` and `largest_shop` a few places then get another shop.
3. **In `_traffic`,** beside `share_that_comes`: the calendar factor times `share_that_knows(rule, first_day, day)`.
4. **`opening_cents(..., is_new=rule is not None)`.**
5. **In `_pay_the_owner`:** no pay before `takes_a_pay(rule, first_day, today)`, and nothing goes home before `takes_home(rule, first_day, today)`.
6. **Without `owner_pay`** 4 and 5 do nothing.
7. **Dice:** `new-opening-v1/`, with `/at-first`, `/known` and `/pay` behind the store.

## What it does not do

- **Nobody is curious.** Some new shops are full in their first weeks and empty afterwards.
- **A new shop that nobody ever finds** is only one with few shoppers.
- **A shop that exists starts with a perfect till,** although its records have been going wrong for months.
- **It has no old stock either,** beyond what the range already draws. **Since 1 January the new one has none at all** (last section).

## Mended: a shop that opens today has nothing of last summer (1 January, 00:43 IST)

**The fault.** The opening range has styles for all seasons, and every size of what is out of season kept at least one pair, as leftovers. That holds for a shop that exists. A shop that opens on 5 January had sandals from a summer in which it did not exist: 20 of 100 pairs in the middle one of 25 new shops, and 71 in the worst.

**The rule.** A new opening has nothing of what is out of season (`wanted_by_the_owner(..., just_opened=True)`, `stock_in_season`). What is in season is as deep as it was drawn. **What the rest would have cost is still in the bank** (`not_spent_cents`), and the owner buys the summer range when its time comes. What went out of season less than three weeks ago, or comes in within three, still is there. A shop that exists opens as before.

**The trial.** All 25 new openings among the first 24 places on each of seeds 42, 7, 11 and 23, 480 days, both columns with the money for a near season ([OWNER-PAY.md](OWNER-PAY.md)). Computed once.

| | Before | Its pairs go to what is in season | **The money stays in the bank** |
| --- | ---: | ---: | ---: |
| Of 100 first wishes missed, average | 42.6 | 44.3 | **43.7** |
| Shops closed | 9 | 10 | **9** |
| Pairs and pieces sold | 296,399 | 289,010 | **299,536** |
| Evenings on which money was short, share | 0.48 | 0.51 | **0.42** |

- **Nothing moves beyond chance:** missed wishes +1.1 (chance alone gives 1.3), worse in 19 of 25 shops. So a few more are missed in most shops, which has its reason: before, the first summer shoes were a present.
- **I built the middle column first and threw it away.** It filled a new shop with winter goods at the end of the winter, and left no money for spring.
- **Not touched:** in a shop that exists 88 of 100 sizes of what is out of season are there in January, about two pairs each. In the same shops a year later it is 61 of 100 sizes, and six pairs each. A quarter of all pairs is out of season then, against 13 of 100 on the first day. So these shops do not begin with too many old pairs, as was thought. They are only spread too evenly. That is left for a later round.

**What the runtime has to change:** three small places in `assembly.py`, in [trial/opening-runtime.diff](trial/opening-runtime.diff). Without them nothing changes. With the patch the four test files about seasons, new openings, the owner's pay and the first day pass (144 tests).
