# Orders for a season, months ahead

Without this a first buy or a season's buy goes out when the supplier's box needs it, a few weeks before the season. So an owner always knows nearly all of the last season when they buy for the next, and no order is out for longer than some weeks.

**The founders' answer (Ishnoor, 29 December, for both founders):** there are two tracks. Orders for a season go out about twice a year, 4 to 8 months ahead, and some lines every quarter. Everyday shoes are ordered again weekly or even daily in fast shops, and monthly or once in mid-season in small boutiques. The second track is [`order_days`](ORDER-DAYS.md). This is the first.

**The setting is `season_orders`, off by default and not wired yet.** The code is `world/season_orders.py`. It needs [`core_styles`](CORE-STYLES.md), which says what is a season's shoe.

## How it works

- **Each brand closes its book 4 to 8 months before the season,** for all its shops. Some brands keep stock and take orders at any time, as now.
- **The owner sends the order in on the last evenings before that,** with what they know then: what the size sells in this shop, what they believe of the style, and the last season they have seen whole.
- **The box is promised for shortly before the season.** It is late, comes in parts or is called off like any other.
- **The brand shows its new styles before the book closes,** so a new style is on the shop's list that much earlier.
- **The money:** no owner has it 6 months ahead. They count the order against what they may spend only when its box is near. The bill comes with the box.
- **Nobody orders more ahead than they can hope to sell:** what is out for next season costs at most what the shop sells in 4 to 26 weeks. What the owner expects to sell most of goes first.
- **Whoever missed the date,** or had no room for it, buys as they would without this, a few weeks ahead.
- **A run begins in the middle of a shop's life.** So on its first evening the owner writes down every season order that would be out already.
- **Everyday shoes** go on as before, their first order too.

| What | Range | Why this range |
| --- | --- | --- |
| When a book closes (`CLOSES_DAYS`) | 120 to 240 days before the season, evenly, by brand | The founders |
| Brands that sell from stock at any time (`FROM_STOCK`) | 20 of 100 | Our assumption |
| New styles are shown before that (`SHOWS_DAYS`) | 14 to 45 days, by brand | Our assumption |
| The order goes in before that (`SENT_DAYS`) | 0 to 14 days, by owner | Our assumption |
| The owner counts it from so long before the box (`COUNTS_DAYS`) | 14 to 60 days, by owner | Our assumption. Ishnoor: 2 to 3 weeks of money in the bank "when the bills for the next season come" |
| The most an owner has out ahead (`AT_MOST_WEEKS`) | 4 to 26 weeks of what the shop sells, at cost, by owner | Our assumption |

## What it does

32 stores (seeds 42, 7, 11 and 23, 480 days), everything on, at `c602133`, computed once.

| | Without | With |
| --- | ---: | ---: |
| Units in orders for a season, sent in ahead | 0 | 171,099 |
| Of all that the shops order, by cost | 0% | 26% |
| Units ordered | 634,968 | 672,995 |
| Units sold | 444,967 | **439,091** |
| First wishes missed, average store | 42.0% | 42.4% |
| Stores that miss over half | 6 | **10** |
| Order evenings short of money | 33% | 34% |
| The same in the first 8 weeks, from 5 January | 25% | 28% |
| New styles that never came, of 3,233 | 363 | 322 |
| Shops that close | 5 | **7** |

- **It makes shops do a little worse, and that is what it is for.** Whoever buys half a year ahead knows less, so they buy more and sell less of it.
- **It is not the mend for the shops that run out of money.** The 11 that are short on half of their evenings are short on 52 of 100 in January and February, and 51 without it. We had hoped otherwise.
- **The limit matters.** Without `AT_MOST_WEEKS` one small shop had 73 of 100 dollars of its orders out for next season, and closed.

## What the runtime has to change to switch it on

1. **`WorldOptions.season_orders`,** off by default, refused without `core_styles`. `resolved["season_orders"]` holds `book_of(...)` of each supplier and `orders_ahead(...)`.
2. **`shown_on(book, launch, announced)`** takes the place of a new style's announced day in the catalog. A day that is not after the run's first is `None`, as now.
3. **For each item that is not core, on each evening:** the next start of its season that is after today, also when the season before is still on. If its buy was not made yet, ask `ahead_terms(...)` with `early_days` the owner's `launch_buffer_days`. On the run's first evening pass `first_evening=True`. With an answer the line gets the season from that start, with all its days, and those terms. While this season is still on, nothing of what is on the shelf is counted as there for the next.
4. **Such lines are not paid from tonight's money** and wait for no fixed order day. The brand's date decides.
5. **`as_many_as_they_dare(...)`** picks which of tonight's go out. Give it those with the most units first. `a_week_cents` is the same sum that `_shelves_short_cents` works out: `weekly_spending` of the goods sold, with `planned_goods_cents` for the days before the run.
   **With `smallest_order`, what it returns goes through `large_enough`** with `sells=[]` and money for any sum, also on the first evening (30 December, not wired yet). What is still
   too small is not sent ahead and not noted as bought, so it goes the usual way near the season. A brand asks for its smallest sum before a season first of all.
6. **The owner remembers for each variant the season it was bought for,** and does not buy for it again. If all of an order is called off, it is open again.
7. **`not_counted_yet(...)`** comes off what is on order when working out what may be spent. What goes home to the owner still goes by all of it.
8. **What is far away does not count as on its way** when this season's sizes are refilled.
9. **An order placed ahead says nothing about how long a supplier takes.** Leave it out of `_observed_lead_days`.
10. **Dice:** `season-book-v1/` (shared by a brand's shops on purpose) and `orders-ahead-v1/`.

## What it does not do

- **No plan by category.** An owner has one limit for the whole shop.
- **Nobody changes or cancels an order** between the evening and the box.
- **No deposit** and no better price for ordering early.
- **No second look:** what sells well in the first weeks of a season is refilled as [`core_styles`](CORE-STYLES.md) says, and not better because of this.
- **Brands do not close for all seasons at two dates in the year.** Each style's season has its own date here.
