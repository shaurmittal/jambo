# A shop whose range is on the shelf when the run begins

Without this every shop renews a third of its range in the first 60 days of a run. Of each colour in the opening range a third went on sale before the first day, a third on it, and a third on one of the 60 days after. That comes from the first version of the catalog, when a run was short and nothing else ever was new.

**It is a fault of the world and no habit of an owner:**

- Since [`collections`](COLLECTIONS.md) each shop has a calendar of its own for what is new. A fifth of the shops never renew anything. They renew a third at the start all the same: 225 of 225 in the checks lane's 1,000 stores.
- In a whole year a shop's collections bring 10 to 80 of 100 as many styles as it opens with. The first 60 days bring as much as that in two months.
- A shop pays for all of it in January, and the money it opens with ([`owner_pay`](OWNER-PAY.md)) was never meant for it.

**The setting is `steady_start`, off by default.** The code is in `world/catalog.py` and `world/collections.py`.

## How it works

- **The whole opening range is there on the first day.** What had gone on sale before keeps its day.
- **The stock an owner opens with costs the same,** spread over all of the range and not over two thirds of it. A small shop holds one pair of most sizes and cannot spread it thinner. So there **a few of the late shoes are not in the range at all,** until the store is as near as it gets to what it had.

| 256 stores (64 of each development seed), by units on the first day | Stock at cost, with by without: middle store | Range | Shoes on the first day, middle store | Of all that the shop had by day 60 |
| --- | ---: | ---: | ---: | ---: |
| Smallest quarter | 1.00 | 0.94 to 1.01 | 102, now 119 | 156 |
| Second | 1.00 | 0.81 to 1.00 | 122, now 171 | 185 |
| Third | 1.00 | 0.88 to 1.00 | 134, now 192 | 200 |
| Largest quarter | 0.99 | 0.85 to 1.00 | 131, now 188 | 190 |

The average shop has 2 of 100 less, since nothing is added for a shop that comes out lower. The first version (`2a18a2a`) had no such rule, and small shops opened with 1.42 times the stock. The checks lane found it.
- **What is new in the first 60 days comes with the shop's own collections,** like at any other time of the year. Many shops have none in those weeks, and some have one.

No number is drawn that was not drawn before, but one: which sizes of those shoes are missing on the first day (`steady-start-v1/`), in 12 of 100 as for all others.

## What it does

The first 8 stores of the seeds 42, 7, 11 and 23, 480 days, everything on (`b2f3afd` and the stock held as in `119d9f7`), computed once. The shops are the same ones in every column.

| 32 stores | As it is | Credit of the first weeks alone | `steady_start` | Both |
| --- | ---: | ---: | ---: | ---: |
| Stock on day one, dollars, average | 261,493 | 261,493 | 255,622 | 255,622 |
| Bank on day one | 186,341 | 186,341 | 187,111 | 187,111 |
| Order evenings short of money, first 8 weeks | 25% | 24% | **6%** | 5% |
| The same, whole run | 33% | 33% | 26% | 26% |
| First wishes missed, average store | 42.0% | 41.9% | **40.8%** | 40.8% |
| Stores that miss over half | 6 | 7 | **8** | 8 |
| Closed | 5 | 4 | 5 | 5 |
| Units sold | 444,967 | 444,945 | 414,160 | 414,045 |

- **It mends January:** the 11 shops that were short on half of their order evenings are short on 15 and not 51 of 100 evenings in their first 8 weeks, with the same stock and the same bank on day one.
- **It does not mend the rest of the year.** Those 11 are short on 64 of 100 evenings over the run (83 without), and miss 48.6 and not 55.4 of 100. A part of that is that they were picked for being the worst: the other 21 go from 35.0 to 36.6.
- **What gets worse:** two shops more miss over half, and 7 of 100 fewer pairs are sold, since less is new.
- **The credit of the first four weeks does nearly nothing.** It is right all the same.

An older table of this paper was of the first version, in which small shops started richer. It does not count.

## What the runtime has to change to switch it on

1. **`WorldOptions.steady_start`,** off by default. It needs `collections`, or nothing would ever be new.
2. **`catalog(..., steady_start=True)`** wherever the range is made, also in `_number_of_the_shop`, and `collections_in_run(..., steady_start=True)` in `_collections_settings`.
3. **`LAUNCH_DAYS` is 0 with it,** in the two places that read it: until when a launch belongs to the opening range (`style_seasons`), and from when on a launch counts as a collection (`_look_at_the_range`).
4. **In `_ask_who_gives_credit`,** `sales_of_a_week(taken, days, planned_cents=...)` in place of `four_weeks / 4`, but not for a new opening, which nobody knows yet. The plan is `planned_goods_cents` times what the opening range is priced at over what it costs (the sum of its list prices by the sum of its costs). Without it an owner has next to no credit in the first four weeks, for the days before the run count as days without a sale.
5. **`realism/gate.py`** reads `arrival_days`, which now can lie in the first 60 days.

## What it does not do

- **It gives no shop more money.** A shop whose own collection falls into January still has to pay for it from what it opens with.
- **Without the setting nothing moves,** and the reference runs stay as they are.
