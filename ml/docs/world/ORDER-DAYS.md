# The evening on which an owner orders

Without this, each size of each shoe has an evening of its own on which its owner looks at it. So a brand gets its order one line at a time, and the middle shop orders on 252 days of a year. **In life an owner sits down on a day and orders everything from a brand at once.** It matters here, because an order to a supplier is one of the things that Jambo will propose.

**The setting is `order_days`, off by default and not wired yet.** The code is `world/order_days.py`, used by `world/buying.py` and `world/merchant.py`.

## How it works

Every number is our assumption. We asked the founders how often an owner orders again from the same brand (issue #1, 29 December, 14:45 IST), and have no answer yet.

- **45 of 100 owners have one evening for all brands,** 40 have an evening for each brand, and 15 order whenever they notice something, as every owner does today (`KINDS`).
- **How often is the owner's own habit,** `review_days` in `habits.py`, in the nearest number of whole weeks: 1 to 10 days are a week, 11 to 17 are two, and 18 to 21 are three. Nobody orders less often than that, because no owner of ours looks less often.
- **What sells fast is looked at every week by everybody,** on the same day of the week. That rule is as old as the owners.
- **An order has to last until the next one,** so whoever ordered daily now orders for a week.
- **A new shoe goes on the brand's next order,** when it still comes in time for its first day. Otherwise it is ordered at once. The same holds for a shoe that comes back for its season.
- **Skipping goes by the line, as before:** an owner who sits down may still forget a size.

## What it does

32 stores (seeds 42, 7, 11 and 23), 480 days, with `smallest_shop`, `largest_shop`, `nearest_box`, `owner_pay` and `rescues` on in both columns. Computed once, with a changed copy of the runtime.

| | Without | `order_days` |
| --- | ---: | ---: |
| Days of a year with an order, middle shop | 252 | **116** |
| Orders in a year, middle shop (all to one brand on one day are one) | 646 | **272** |
| Units in an order, middle shop | 16 | **31** |
| Units bought | 586,312 | **566,686** |
| Units sold | 440,451 | **425,290** |
| First choices missed, average store | 35.0% | **37.1%** |
| Stores that miss over 30% | 17 | **19** |
| Shops that close | 6 | **7** |

- **What gets worse:** owners who looked every day or two now wait up to a week. The worst case misses 51 and not 37 of 100 first choices (seed 23, store 6).
- **272 orders is still a lot.** A shop has several brands, and what sells fast is looked at every week.
- **The first version was harsher,** and I changed it after seeing it. It drew how often an owner orders anew, up to every four weeks, also for owners who look every day. That broke with the habit the owner has: 38.3% were missed. If the founders say that owners order once a month, `review_days` has to reach further.

## What the runtime has to change to switch it on

1. **`WorldOptions.order_days`,** off by default.
2. **When the buyer is made:** `replace(policy, order_days=order_days(seed, store_id, policy.review_days))`. Off, it is `None`.
3. **Every `Line` gets `supplier_id=row.supplier_id`.** `plan` refuses a line without one when the owner has fixed evenings.
4. **`resolved["order_days"]`** holds `kind` and `every_days`. It is as hidden as the other habits.
5. **Dice:** `order-days-v1/`.

`campaigns`, markdowns and the look at the range keep their own days.
