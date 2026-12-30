# Seasonal hits: who orders one again, and what the brand still has

Until now one throw per shoe decided whether a seasonal hit is ordered again in its season (`is_refilled` in [CORE-STYLES.md](CORE-STYLES.md)). The size of the hit did not count: a shoe that is gone in four weeks with twenty to go was left alone as often as one that sells a little faster than planned. Those shoes make many of the missed wishes.

**Ishnoor's answer, 30 December 2026** ([OWNER-ANSWERS.md](../realism/OWNER-ANSWERS.md)):

| A winter boot | Of 10 owners try to get more | What they get |
| --- | ---: | --- |
| Sold out in 4 weeks, 20 to go | 9 to 10 | 2 to 5 soon get a full run of the core sizes. The others get scraps, another colour or nothing |
| Sells 10 to 25% faster than planned | 2 to 4 | |
| All seasonal hits (28 December) | 3 to 4 are ordered again | |

**They are two settings, both off by default and both wired on 30 December 2026.** The code is `world/hits_again.py`. `seasonal_sells_out` stays off until an owner has answered the question below.

| Setting | What it is | How well it is supported |
| --- | --- | --- |
| **`hits_again`** | The wish: who tries to get more | All three of Ishnoor's numbers |
| **`seasonal_sells_out`** | What the brand still has | His 2 to 5 of 10, for the big hit alone. For every other seasonal shoe it is our assumption |

## The wish, `hits_again`

1. **The pace** is how fast the shoe sells against its owner's plan: the part of the pairs that is sold, over the part of the time that is gone. 1 is by plan. Gone in 4 of 24 weeks is 6. The owner can read all of it in their own records.
2. **The plan is this owner's own.** Who buys for half of a season, since they would rather sell out, meant to be out after half of it (`depth` in `core_styles`).
3. **At plan or slower nobody orders again.**
4. **Above it the chance grows with the pace.** At 1.25 times the plan it is the owner's own share of hits (`refilled_share`, 5 to 75%, drawn as before). When the pace doubles, the odds are 8 times as high.
5. **With less than 8 weeks left to sell the new box in, fewer take the trouble,** half as many with 4 weeks.
6. **One throw for a shoe and a season.** So it does not matter how often the owner looks, and who wants more of a hit wants no less when it sells faster still.
7. **A shoe that is gone in every size needs no other proof,** once 3 pairs are sold. The proof of [careful refills](CAREFUL-REFILLS.md) takes 1 to 6 weeks, and such a shoe is gone before.

### Do the three numbers fit together?

Yes, on our mix of hits, and only if "hit" means what the runtime calls a fast seller. 32 stores (the first 8 of the seeds 42, 7, 11 and 23), 480 days, `533f160` with everything, `steady_start`, `season_orders` and `supplier_kinds`, without `credit_line`. Computed once.

| Pace, the highest while a box would still come in time | Of 100 fast sellers | Ordered again today, of 100 | By this rule, of 100 |
| --- | ---: | ---: | ---: |
| Under 1.1 | 55 | 34 | 2 |
| 1.1 to 1.25 | 5 | 31 | 30 |
| 1.25 to 1.6 | 9 | 34 | 42 |
| 1.6 to 2.5 | 14 | 36 | 63 |
| 2.5 to 4 | 9 | 33 | 86 |
| Over 4 | 7 | 36 | 97 |
| **All fast sellers** | 100 | 34 | **30** |
| Only those that sell faster than planned | 45 | | **61** |

- **For the founders:** more than half of our fast sellers only sell fast beside the other shoes of the shop, and not faster than their owner planned. If Ishnoor's 30 to 40 of 100 were meant for shoes that beat the plan, the three numbers do not agree, and 61 is too many.
- **The curve was set by the three answers and by this mix of hits** (as it was at `17eb240`), before any run showed what it does to missed wishes. It was not changed after.

### Why a yes needs no least number of pairs

A yes can rest on one or two pairs: 342 of 1,071 do, by the world lane's count. A trial with at least 3 pairs for every yes missed 32.7 and not 32.4 of 100 first wishes (32 stores, computed once). **It was not put in,** for reasons that do not come from that table:

| By the formula, on the 3,954 fast sellers of the table above, computed once | As it is | At least 3 pairs |
| --- | ---: | ---: |
| Ordered again, of 100 fast sellers. Ishnoor: 30 to 40 | 30 | **26** |
| Of 100 that sell faster than planned | 61 | 53 |
| Yeses for a shoe that ends its season at plan or slower, of 100 | 32 | 31 |

- **It leaves Ishnoor's range,** and the 3 would be our own number.
- **It does not find the mistakes.** Of the yeses it takes away, 38 of 100 are for a shoe that ends at plan or slower, and of all yeses 32.
- **The sceptical owner is there already.** A shoe is asked about only after it has sold fast for a while, by the proof of [careful refills](CAREFUL-REFILLS.md). A yes on one pair comes when the other sales of that proof were before the season began. The 3 pairs of `gone_early` stand in for the proof where there is none.

## What the brand still has, `seasonal_sells_out`

Without it nearly everything that is ordered comes. An owner of a big hit who orders all the core sizes that are missing has them all within 6 weeks in 85 of 100 cases. In Ishnoor's answer it is the brand that has none.

1. **For a refill of a seasonal shoe in its season,** the brand has the full run, some sizes, or none. It is one answer for the season.
2. **It goes by how wanted the shoe truly is** (`appeal`, hidden), and never by the pace in the shop. Two reasons: what a brand has must not depend on what one store orders, or two buying rules would not meet the same gaps ([SUPPLIER-STOCK.md](SUPPLIER-STOCK.md)). And a hit in one shop is not a hit in every shop.
3. **What is left is mostly the odd sizes.** The core sizes are the middle half of the run.
4. **A first buy, a buy for the season and an order ahead are not touched.** The brand makes those for the store.
5. **The brand answers like in `supplier_stock`,** and says that there is more after the season.

| Number | Value | Why |
| --- | --- | --- |
| Full run of a usual seasonal shoe (`FULL_RUN`) | 60 of 100 | So that a shoe wanted 2 to 4 times as much is at 46 to 33 of 100 |
| How much a wanted shoe is scarcer (`WANTED_ELSEWHERE`) | Twice as wanted: 0.57 times the odds | Our assumption |
| Gone in every size, of the rest (`ALL_GONE`) | 40 of 100 | Our assumption |
| Of the others, one core size is left (`CORE_LEFT`), one at the ends (`ENDS_LEFT`) | 25 and 75 of 100 | Our assumption. Core sizes run out first is Ishnoor's |

## One trial

The same 32 stores in a changed copy of the runtime, computed once. **Nothing was moved after it.**

| 32 stores | As today | `hits_again` | And `seasonal_sells_out` |
| --- | ---: | ---: | ---: |
| First wishes missed, average store | 35.6% | **32.3%** | 36.1% |
| Stores that miss over half | 4 | 3 | 4 |
| Stores better / worse by a point | | 21 / 0 | 9 / 14 |
| Order evenings short of money | 26.7% | 25.2% | 26.6% |
| Closed | 6 | 6 | 6 |
| Pairs sold | 443,930 | 455,161 | 440,284 |

What came of the wish, for shoes at 4 times the plan or more. "Full run" is every core size that was missing on the evening the owner decided.

| Of 100 | `hits_again` | And `seasonal_sells_out` |
| --- | ---: | ---: |
| Owners who try to get more | 97 | 97 |
| Full run within 4 weeks, of all who wanted one | 35 | 27 |
| The same, of those who ordered anything | 48 | 40 |
| Full run within 6 weeks, of those who ordered every missing core size within 2 weeks | 85 | 62 |

- **`hits_again` alone already gives 2 to 5 of 10,** but for another reason than Ishnoor's: a quarter of the owners order nothing at all, and of the others 4 in 10 do not order every missing core size. I did not find out why. Money, the ordering day and a size that sold little are the likely ones.
- **The brand's side takes back all that the wish wins,** since it holds for every seasonal shoe and not only for hits. Whether that is right nobody has told us.
- **Why it still matters:** with the wish alone, a rule that says "order all the sizes again" nearly always gets them. That would make Jambo's advice look better than it is in life.

**To ask a store owner:** "In the middle of the season you order a seasonal shoe again that sells as you planned. Of 10 times, how often does the brand still have all the usual sizes?"

## What the runtime has to change to switch them on

The names are those of `assembly_back_office.py` at `533f160`.

**`hits_again`,** only with `core_styles`:
1. **Once an evening, where `_note_what_sells_fast` is done,** for every item in `_seasons_begin` that is not dropped and whose season is on: `sold` since the season began, what is there by the record, and what is on its way. An order ahead for another season does not count (`_ahead`). `begins` is the latest of the season's first day, the run's first day and the launch.
2. **A shoe that was on the shelf on day one** counts with what was there that day, as bought for the days of the season that were left. So no buy has to be remembered.
3. `gone_early(sold=..., left=there + coming)`: such an item is asked about too, beside those in `_fast`.
4. `times = pace(sold=..., meant=sold + there + coming, days=..., season_days=..., depth=rule.depth)`. When nothing is there, `days` ends with the last day it sold.
5. `asks_again(seed, store_id, item, season_start, rule.refilled_share, times, days_left=...)`, where `days_left` is counted as in `_is_refilled_now`: from the day a box would come. **Once it is yes, it is yes for the rest of that season.** After the first refill the pace says nothing any more, since more was there.
   **Mended after the first wiring** (`4378638`): the yes lapsed when half of the sizes were gone, and now it holds.
6. **`_is_refilled_now`** asks for that yes in place of `is_refilled(...)`. "light season" stays as it is.
7. **`_is_bought_again`** is also true for an item of `gone_early` that is not dropped.
8. Hidden, for the private manifest or a hidden table: the evening of each yes, with the pace. The checks count the wish and what came of it as two things.

**`seasonal_sells_out`,** only with `core_styles` and `supplier_stock`:
1. **In `_none_left`,** after what is asked today, for an order that is no first buy, not in `_ahead`, and not in `_season_due`, of a style that is **truly** seasonal (`StyleSeasons.core`, not `called_core`), while its season is on.
2. `brand_has(seed, f"{supplier}/{store}/{style}/{color}", season_start, place, sizes, appeal=...)`, with `place` in the item's sizes in order and `appeal` from `lifecycle(..., spread=demand.appeal_spread)`.
3. If it is no: `NoneLeft(` the day after the season `)`. The store learns it when the brand answers, as today.

## What they do not do

- **No other colour, no waiting list and no other brand.** Ishnoor names all three.
- **A shoe that the owner takes for core is refilled as before.** `seasonal_sells_out` holds for it too, when it is really seasonal.
- **The pace takes the season as even.** A shoe that always sells most in its first weeks looks like a hit there.
