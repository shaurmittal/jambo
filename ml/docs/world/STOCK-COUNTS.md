# How an owner keeps the stock record right

Without this every size that has not sold for some weeks is counted, and counted again a few weeks later, in every shop. One shop with 3,192 sales has 47,993 counts in 16 months, up to 1,289 sizes in one morning. **So the record is right on nearly every day.** In a real shop a till that says "one pair left" beside an empty shelf is one of the main things that Jambo will have to live with.

**The setting is `stock_counts`, off by default and not wired yet.** The code is `world/stock_counts.py`.

## How it works

Every number is our assumption. We asked the founders how often a small shop counts all of its stock, and how many numbers are wrong then (issue #1, 29 December, 16:07 IST).

| What | Range | Why this range |
| --- | --- | --- |
| The whole shop is counted (`TIMES_A_YEAR`) | Once a year in 50 of 100 shops, twice in 36, four times in 7, never in 7 | **The founders said once or twice** (29 December), with 7 in 100 on each side as exceptions. Before that answer it was 50, 20, 10 and 20, and the numbers below are from then |
| It begins (`AFTER_CHRISTMAS`, `QUIET_DAYS`) | Between 2 January and 28 February for 60 of 100, on any day for the others | The shelves are emptiest then, and the shop is quiet |
| Sizes counted before the shop opens (`SIZES_A_MORNING`) | 150 to 1,500 | One person with a list, or four with a scanner. A big shop takes several mornings |
| Odd items looked into on an evening (`ODD_A_NIGHT`) | None for 30 of 100 owners (`NEVER_LOOKS`), 1 to 20 for the others, and few look into many | What sold best until it stopped comes first |
| The till says there is one, somebody asks, and the shelf is empty (`WRITES_DOWN`) | 20 to 100 of 100 times it is put right the same day | Today nobody notices that |

- **A record below zero is counted at once by everybody,** as before.
- **Which items are odd** is as before too: those that `plan` in `buying.py` would like to have counted, and that were not counted lately (`recount_rest_days`).

## What it does

32 stores (seeds 42, 7, 11 and 23), 480 days, everything on that was wired at `2bf3f77`. Computed once, with a changed copy of the runtime. The last column also has [`wrong_rings`](WRONG-RINGS.md).

| | Without | `stock_counts` | and `wrong_rings` |
| --- | ---: | ---: | ---: |
| Counts of a size in a year, middle store | 6.5 | **2.0** | 2.0 |
| All counts in 32 stores | 462,863 | **144,579** | 146,321 |
| Counts that find the record right, middle store | 96% | **90%** | 87% |
| Days on which the record of a size is wrong, middle store | 1.0% | **3.7%** | 4.2% |
| The worst store | 10.4% | **27.3%** | 27.3% |
| Stores where it is wrong on over 5% | 5 | **14** | 15 |
| The till says there is some and the shelf is empty, average store | 0.17% | **0.48%** | 0.65% |
| First choices missed, average store | 36.8% | **36.4%** | 36.8% |
| Units sold | 434,835 | **437,142** | 436,338 |
| Shops that close | 6 | **6** | 6 |

- **A wrong record is no longer rare,** and in some shops it is common.
- **It hardly costs sales,** because somebody who finds the shelf empty now says so.

## What the runtime has to change to switch it on

1. **`WorldOptions.stock_counts`,** off by default. `resolved["stock_counts"]` holds the draw, `stock_counts(seed, store_id)`. It is as hidden as the other habits.
2. **A new list for the owner:** what somebody asked for today when the record said there was some and the shelf had none. Only what they really asked for: the first choice, and the others up to the one they got. It is the one thing here that comes from the shelf and not from the records. Somebody of the shop stood there and saw it, so an owner may know it.
3. **In the review, where `_to_count` is made:** the recounts of the policy that are due stay the odd ones. Then `counts_tonight(rule, seed, today, odd=their snapshots, empty=that list, known=...)`, where `known` is every variant whose launch day has come and that is not being cleared tonight.
4. **`_count_asked` gets all of them,** so that what was counted with the whole shop is not odd again a few days later.
5. **Dice:** `stock-counts-v1/`, `stock-counts-empty-v1/`.

## What it does not do

- **A count is never wrong itself,** and it costs no hours.
- **The shop does not close for it.**
