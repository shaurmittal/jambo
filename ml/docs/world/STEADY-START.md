# A shop whose range is on the shelf when the run begins

Without this every shop renews a third of its range in the first 60 days of a run. Of each colour in the opening range a third went on sale before the first day, a third on it, and a third on one of the 60 days after. That comes from the first version of the catalog, when a run was short and nothing else ever was new.

**It is a fault of the world and no habit of an owner:**

- Since [`collections`](COLLECTIONS.md) each shop has a calendar of its own for what is new. A fifth of the shops never renew anything. They renew a third at the start all the same: 225 of 225 in the checks lane's 1,000 stores.
- In a whole year a shop's collections bring 10 to 80 of 100 as many styles as it opens with. The first 60 days bring as much as that in two months.
- A shop pays for all of it in January, and the money it opens with ([`owner_pay`](OWNER-PAY.md)) was never meant for it.

**The setting is `steady_start`, off by default and not wired yet.** The code is in `world/catalog.py` and `world/collections.py`.

## How it works

- **The whole opening range is there on the first day.** What had gone on sale before keeps its day.
- **The stock an owner opens with stays the same,** spread over all of the range and not over two thirds of it. So no shop starts richer.
- **What is new in the first 60 days comes with the shop's own collections,** like at any other time of the year. Many shops have none in those weeks, and some have one.

No number is drawn that was not drawn before, but one: which sizes of those shoes are missing on the first day (`steady-start-v1/`), in 12 of 100 as for all others.

## What it does

32 stores (seeds 42, 7, 11 and 23, 480 days), everything on, at `b2f3afd`, computed once. The shops are the same ones both times. 11 of them are short of money on half of their order evenings without the setting.

| | The 11, without | With | The 21 others, without | With |
| --- | ---: | ---: | ---: | ---: |
| Stock on the first day, average, dollars | 89,422 | 97,598 | 351,625 | 352,900 |
| In the bank on the first day | 41,651 | 41,975 | 262,132 | 260,844 |
| Shoes that go on sale in the first 60 days | 63 | 17 | 77 | 4 |
| **Order evenings short of money in the first 8 weeks** | **51%** | **16%** | 11% | 2% |
| Order evenings short of money, whole run | 83% | 64% | 7% | 5% |
| First wishes missed | 55.4% | **47.3%** | 35.0% | 35.8% |
| Stores that miss over half | 6 | 5 | 0 | 2 |
| Units sold | 37,972 | 42,483 | 406,995 | 373,289 |
| Shops that close | 5 | 6 | 0 | 0 |

- **It explains January, and not the rest of the year.** The short shops are short on 64 of 100 evenings all the same, and six of them close.
- **All 32 together miss 39.7% and not 42.0%.** The shops that had enough money miss a little more, for they have less that is new.
- **They sell 8 of 100 less in all,** since fewer new shoes come to a shop whose calendar brings few.
- **The short shops open with 9 of 100 more stock.** It is by chance, from rounding in small shops, and a part of what they gain may be that.

## What the runtime has to change to switch it on

1. **`WorldOptions.steady_start`,** off by default. It needs `collections`, or nothing would ever be new.
2. **`catalog(..., steady_start=True)`** wherever the range is made, also in `_number_of_the_shop`, and `collections_in_run(..., steady_start=True)` in `_collections_settings`.
3. **`LAUNCH_DAYS` is 0 with it,** in the two places that read it: until when a launch belongs to the opening range (`style_seasons`), and from when on a launch counts as a collection (`_look_at_the_range`).
4. **In `_ask_who_gives_credit`,** `sales_of_a_week(taken, days, planned_cents=...)` in place of `four_weeks / 4`, but not for a new opening, which nobody knows yet. The plan is `planned_goods_cents` times what the opening range is priced at over what it costs (the sum of its list prices by the sum of its costs). Without it an owner has next to no credit in the first four weeks, for the days before the run count as days without a sale.
5. **`realism/gate.py`** reads `arrival_days`, which now can lie in the first 60 days.

## What it does not do

- **It gives no shop more money.** A shop whose own collection falls into January still has to pay for it from what it opens with.
- **Without the setting nothing moves,** and the reference runs stay as they are.
