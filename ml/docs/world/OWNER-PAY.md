# What an owner takes out of the shop to live on

Without this setting no owner is ever paid. Every cent that a shop earns stays in its bank, for stock, and the first day is richer still. The middle store opens with money for 28 weeks of all that it spends
(the checks lane's count on 128 stores), and an owner hardly ever has to choose what to buy because money is short.

**Ishnoor's answer (29 December), a guide and no fixed value:** a typical shop could pay everything for 3 to 6 weeks from its bank, a tight one for 1 to 3, and one that is well off for 8 to 12 or more. It is 6 to 10 after the holidays and 2 to 3
when the bills for the next season come. In a healthy shop an owner takes home 3,500 to 6,500 dollars a month, with a wide spread, and hardly more in a large shop. In a shop that loses money it often falls to nothing. Most owners take a modest and steady pay, and take home what is over once or twice a year. Some put it into stock. Some take money whenever they need it and forget next month's bills.

**Every number below is our assumption.** Nothing was fitted to the surveys that the answer names, and nobody opened them.

**It is off by default and not wired yet.** The code is `world/owner_pay.py`. It needs `fixed_costs`, and is meant to go with [`smallest_shop`](SHOP-LIMITS.md): on the old mix of shops 13 of 32 closed with an earlier version of it.

## How it works

1. **The first day has a bank like a real January:** the owner's cushion, fuller by 1.7 from 26 December to 15 February. And whoever opens with less than 20 weeks of goods on the shelf has the money for the rest.
2. **The pay is what a person lives on,** and does not grow with the shop. It is never more than a month leaves by the owner's own plan, once rent, wages and the loan are paid.
3. **It comes last, and it is not a bill.** A steady owner pays themselves only from what is not owed and not needed for the next month of rent, wages and loan. So in a shop that loses money the pay falls to nothing by itself. No shop
   closes over it.
4. **What is over the cushion** goes home, goes into stock, or is spent, by the kind of owner:

| Kind | Of 100 | The pay | What is over |
| --- | ---: | --- | --- |
| `steady` | 60 | Once a month, from what nobody is owed | Goes home once or twice a year, after all that is owed and on order |
| `into stock` | 20 | The same | Stays. While there is some, a buy for a season is 1.1 to 1.6 times as deep |
| `as it comes` | 20 | On any day, about once a month, 0.3 to 2.5 times the pay each time. Only takes off what is late already | Goes home once or twice a year, with the bills to come forgotten |

5. **An owner who tries to save the shop** ([rescues](RESCUES.md)) may cut their own pay, and takes nothing home meanwhile.
6. **Most owners stop when the shop loses money** (new on 29 December, 19:05 IST, see the end). Before, one could go on taking a pay for months at a loss.

## What an owner draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Pays themselves nothing (`NO_PAY`) | All | 1 in 10 | | A pension, or a partner who earns |
| The pay a month, in the shop's own dollars (`PAY_DOLLARS`) | | 1,000 to 15,000, half under 3,900 | Half as much is as likely as twice as much | Wide around Ishnoor's answer. The plan caps it |
| The day in the month | | 1 to 28 | Evenly | |
| When what is over goes home (`HOME_WHEN`) | | After the holidays (10 January to 28 February) for half, after taxes (16 April to 31 May) for a quarter, both for a quarter | | Ishnoor's answer |
| Takes nothing after months at a loss (`STOPS_IN_A_LOSS`) | | 75 of 100, but nobody who takes it as it comes | | Ishnoor: an owner of a losing shop often takes nothing |
| The cushion, in weeks of all that the shop pays (`CUSHION_WEEKS`) | | 1 to 16, half under 4 | Half as many is as likely as twice as many | Ishnoor's answer, and exceptions on both sides |

## One trial

32 stores (seeds 42, 7, 11 and 23), 480 days, with `smallest_shop`, `largest_shop` and `nearest_box` on in every column. Computed once, with a changed copy of the runtime.

| | Without | `owner_pay` | And `rescues` |
| --- | ---: | ---: | ---: |
| Weeks of all it spends in the bank, middle store, after 2 months | 26 | **9** | 9 |
| After 6 months | 26 | **4.6** | 4.6 |
| After 15 months, of the shops still open | 27 | **3.9** | 3.7 |
| Shops with under 3 weeks after 6 months | 2 | **13** | 12 |
| Shops with over 8 weeks after 6 months | 30 | **9** | 10 |
| Shops that close | 2 | **7** | 6 |
| Shops that lose money | 11 | **15** | 15 |
| First choices missed, average store | 28.0% | **35.6%** | 35.0% |
| Units sold | 495,547 | **436,924** | 440,451 |

- **The bank is where Ishnoor put it:** 3 to 6 weeks for the middle shop, with a third under 3 and a third over 8. Nothing was moved to get there.
- **What the owner takes home:** in the 17 shops that earn money, 6,500 US dollars a month for the middle one, pay and what goes home together, and 1,100 and 14,500 for the quarters. The steady pay alone is lower than the answer: 1,100 for the
  middle one, because it comes last.
- **What gets worse:** four shops that earned money lose it now, five more close, and one first choice in three is missed. An owner who is short buys fewer sizes, sells less, and is shorter still. That happens in life, and whether it happens to so many
  is for the founders to say.
- **`rescues` changes little here too:** 25 of 32 owners try something, one shop fewer closes, and none that lost money earns it.
- **The first day** has 16 weeks in the middle shop: the cushion after the holidays, and the money for shelves that are not full yet.

## What the runtime has to change to switch it on

1. **The setting `owner_pay`** in `WorldOptions`, off by default, only with `fixed_costs`. `resolved["owner_pay"]` holds the draw.
2. **Once per store:** `owner_pay(seed, store_id, left_by_plan_cents)`, where the plan is `expected_margin(...) - weekly_cents(costs, loan)` (`rescues.py`), times 365 / 84, since a month has 365 / 84 weeks.
3. **The first day:** `opening_cents(rule, first_day, goods_cents=..., bills_cents=weekly_cents(...), stock_cents=...)` is all that is in the bank. It takes the place of `opening_cash_cents`, of `start_cents` and of the reserve of `fixed_costs`.
   `goods_cents` is the units that the owner expects to sell in a week (as for `start_cents`) times the average cost of what is on sale, and `stock_cents` the opening stock at cost. **The pack limit is worked out from the older sum, as today,** or
   suppliers would agree to other packs because of the owner's pay.
4. **In the evening, after the bills are paid and after the look of `rescues`, before the orders:**
   - `pay_tonight(rule, seed, store_id, today, cash_cents=..., late_cents=..., owed_cents=..., a_month_cents=weekly_cents(...) * 365 / 84, share=...)`. `share` is `own_pay` of `rescues` while that effort is on, and 1 otherwise.
   - `weekly_spending(paid_out, days, planned_cents=goods + bills)`, where `paid_out` is all payments of the last 91 days without the owner's own, and `days` how many of them there were.
   - `shelves_short_cents(goods_cents=..., stock_cents=...)` (new on 29 December, 15:45 IST). `goods_cents` is `weekly_spending(cost of what was sold in the last 91 days, days, planned_cents=goods)`, and `stock_cents` the recorded stock of what is on sale, with what is on order, at cost.
   - `over_cents(..., shelves_cents=...)`, with the cash after tonight's pay and with that sum. Left out it is 0, and then the owner behaves as before. It is 0 while the owner of `rescues` is `acting` or closing. On `goes_home(rule, today)` it leaves the bank.
   - `more_for_a_season(rule, line, over)` for every line, before `what_to_buy` of `rescues`.
5. **In the store's books** both are lines of their own (`owner/pay`, `owner/home`), and no cost of the shop. **They must not count when a table asks whether a shop loses money,** or every owner who lives well has a bad shop.
   The owner's look at the books (`cuts_hours`, `rescues`) leaves them out too.
6. **Papers:** the gate, the dice (`owner-pay-v1/`, `owner-pay-as-it-comes-v1/`), and the policy table: what a buying rule earns has to count what went home, or the better rule looks poorer.

## Mended after the wiring: money for the shelves stays

A shop opens with money to fill its shelves. **The integrator's helper found that an owner with a day in January took it home:** $95,742 of $141,093 on day 12. Now an owner keeps back what 20 weeks of goods cost, less what is there and on order. Who takes money as it comes still does not think of it. **So such an owner has none of it on the first day either** (since 29 December, 16:55 IST): the integrator's look found one who opened with 1.6 million dollars and took 1.4 million home within 240 days. That was money for shelves which this kind of owner never fills.

The same 32 stores, with `rescues`, computed once:

| | Before | Now |
| --- | ---: | ---: |
| Taken home beside the pay, US dollars | 3.30 million | **3.01 million** |
| Weeks of spending in the bank after a month, middle store | 10.9 | **12.0** |
| After six months | 4.8 | **4.7** |
| Shops that close | 6 | **6** |
| First choices missed, average store | 35.0% | **34.9%** |

So it mends single shops and moves the average little: 6 of 32 stores take less home, and one closes two months later. **Part of the bank is still over in January on purpose:** a shop is fuller of money after Christmas (`FULLER`).

## What it does not do

- **The pay never goes up** with a good year, but what goes home does.
- **No taxes.** They are in nobody's bills here. In life they are owed on the profit, also by whoever leaves it all in the shop.
- **Whoever puts money into stock buys deeper and no new brand.**
- **The bank does not swing with the year by itself,** but for the first day. It swings as far as sales and bills do.

## Added after the wiring: no pay while the shop loses money

The audit lane looked at six shops that close with `owner_pay` and not without. In 18 of 21 months with a pay the shop had lost money before the pay was taken. The rule only asked whether there was enough in the bank.

**Now 3 of 4 owners look at their books too.** When the last 91 days left less than nothing, they take neither a pay nor what is over. A shop is judged after 56 days, or a slow January would stop every pay. Whoever takes money as it comes looks at no books.

32 stores (seeds 42, 7, 11 and 23, 480 days, everything of `8579ebe` with `costs_of_sales`), computed once:

| | Without | With |
| --- | ---: | ---: |
| Pays that are not taken | | 55, by 12 owners |
| What owners take, all together | $8.7M | $8.2M |
| Shops that close | 2 | 2 |
| First choices missed, average store | 35.2% | 34.9% |
| Units sold | 471,703 | 472,855 |

It saves no shop. No store sells less with it.

**For the runtime:** each evening, before `pay_tonight`, `takes_nothing(rule, days, left_cents)`. `days` is how many of the last 91 days there were, and `left_cents` what `books_since` says of them, earned less owed. When it says yes, the pay is 0 and nothing goes home. What is over still buys a deeper season for an owner of that kind.

## Mended: a shop has saved for a large buy that is near (31 December, 23:20 IST)

**The fault.** What is in the bank on the first day did not look at when the year's buying falls. With the trade's calendar most new goods for spring come in late February. Shop 23/7 buys one collection a year. It opened with 139,000 dollars, and in the seventh week goods for about 360,000 came. It closed in June. A real shop that buys once a year in February has saved for it.

**The rule** (`goods_to_come`, `season_cents`, and `coming_cents` in `opening_cents`)
1. **What will come:** every new style of the next half year, and every seasonal item whose next season is still ahead. Each size as deep as the shop has in season today, less what is there of it.
2. **What sells until then brings back what it cost.** Only what is missing on the worst day has to be in the bank.
3. **It is not paid twice.** The first buys fill the shelves too, so the larger of that sum and of the money for empty shelves counts. And what the holidays left in the bank is a part of it.
4. **Not for a new opening,** which has spent its money on the opening stock, **and not for an owner who takes money as it comes.** Both can still fall over a large buy, and in life they do.

The half year is **our assumption**. The owner is taken to know about what comes, as they bought at the same time a year ago.

**The trial.** 32 shops (8 on each of seeds 42, 7, 11 and 23), 480 days, on `7912a77` with `goods`, `local_trade`, `trades_calendar` and `departments`. Computed once.

| | Before | Now |
| --- | ---: | ---: |
| Shops that open with more | | 5 of 32 |
| Of 100 first wishes missed | 33.4 | 33.0 |
| Shops that miss over half | 6 | 5 |
| Shops closed | 8 | 7 |
| Pairs and pieces sold | 392,589 | 426,014 |

| Shop | In the bank on the first day, thousand | What became of it |
| --- | ---: | --- |
| 23/7 | 139 to 635 | Open to the end, it was closed on day 166. Nearly all of the 33,000 more pieces are its own |
| 7/2 | 34 to 59 | 59 of 100 first wishes missed before, now 48 |
| 11/5 | 65 to 91 | 23 before, now 19 |
| 11/4 | 91 to 126 | No change |
| 11/2 | 14 to 23 | Closes on day 122 either way |

- **The other 27 shops are the same to the last pair.**
- **The sum is rough.** Shops really buy up to three times what it reckons for the new styles, and 23/7 buys two thirds of it (502,000 reckoned, 329,000 bought). Nothing was moved to get nearer.
- **Tried and left out:** an owner who also keeps such money back later in the year, before they take home what is over. It changes two shops of 32, and both hardly. What is ordered already is kept back as it is.

**What the runtime has to change:** `assembly.py` has to pass `coming_cents`. Without that nothing changes. This is the whole patch, as tried. With it the seven test files that switch on `owner_pay` or work out this sum pass (224 tests), and so do the world tests.

```diff
@@ -71,6 +71,7 @@
 )
 from jambo_ml.simulate.world.core_styles import (
     StyleSeasons,
+    season_of,
     style_seasons,
     wanted_by_the_owner,
 )
@@ -118,7 +119,12 @@
 from jambo_ml.simulate.world.on_the_wall import OnTheWall, Wants, on_the_wall, what_they_ask
 from jambo_ml.simulate.world.operations import OperationRules, operation_rules
 from jambo_ml.simulate.world.other_costs import other_costs
-from jambo_ml.simulate.world.owner_pay import opening_cents, owner_pay
+from jambo_ml.simulate.world.owner_pay import (
+    goods_to_come,
+    opening_cents,
+    owner_pay,
+    season_cents,
+)
 from jambo_ml.simulate.world.owner_time import owner_time
 from jambo_ml.simulate.world.owner_types import owner_type
 from jambo_ml.simulate.world.patient_shoppers import (
@@ -2371,6 +2377,23 @@
                 # Rent, wages and the loan of a usual week.
                 bills = weekly_cents(costs, 0 if others is None else others.loan_cents)
                 takes = owner_pay(seed, store.store_id, (margin - bills) / 7 * A_MONTH)
+                # What the seasons to come will cost, at the depth of what is in season today.
+                starts = {}
+                if known_seasons is not None:
+                    starts = {
+                        item: season_of(day, known_seasons.rule.season_days, first_day)[0]
+                        for item, day in known_seasons.begins.items()
+                        if item[0] not in known_seasons.called_core
+                    }
+                in_season = [
+                    row
+                    for row in opening
+                    if starts.get((row.style_id, row.color), first_day) <= first_day
+                ]
+                season_units = float(usual_depth(in_season, first_day) or 0)
+                coming = goods_to_come(
+                    rows, first_day, starts=starts, units=season_units, have=counted
+                )
                 # All that is in the bank, in the place of every sum above. The packs that
                 # suppliers agreed to were worked out before, or they would go by the owner's pay.
                 opening_cash = opening_cents(
@@ -2385,6 +2408,7 @@
                         if row.launch <= first_day
                     ),
                     is_new=begins is not None,
+                    coming_cents=season_cents(coming, goods_cents=goods),
                 )
                 planned_week_cents = goods + bills
         if options.stock_is_bought:
```
