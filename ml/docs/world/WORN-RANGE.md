# An old shoe costs the shop itself, and not the shoppers of the new ones

Two other sessions found that the shops that stay open sell 12% to 17% less in their second year, and that it goes away when shoes do not age ([TWO-YEARS.md](https://github.com/shaurmittal/jambo/blob/cloud/two-years/ml/docs/rebuild/TWO-YEARS.md), on the branch `cloud/two-years`). This page says which sentence of the simulator does it, and what `worn_range` changes.

**The setting is `worn_range`, off by default and not connected yet.** It needs `goods`, `core_styles` and `demand_habits`. The code is `world/worn_range.py`, with a few lines in `goods.py`, `choice.py` and `lifecycle.py`. The patch for the runtime is [trial/worn-range-runtime.diff](trial/worn-range-runtime.diff).

## What is wrong without it

- **How many visitors ask for anything goes by the average wish over every shoe that the shop ever launched.** What a shoe loses by its age is in that average.
- **No shoe ever leaves the average.** So a pair that nobody wants any more does not only sell badly. It keeps people from asking for the new ones too.
- An example: take a shop with 100 fresh shoes, and lay 300 dead ones beside them. It then has a quarter of the buyers, though nothing it had is gone.

## What it does

Age does two things and no third:

1. **A worn shoe is wanted less next to the others,** exactly as before.
2. **It is less range.** How many ask goes by how much there is to want in the whole range today, against the first day. Every shop has such a rule already, with a strength of its own (`range_pull`, 0 to 0.6, [DEMAND-HABITS.md](DEMAND-HABITS.md)). Until now it took an old shoe for a new one.

A worn shoe is one that is past its first season, last year's model, one whose next version came, or one that its supplier stopped. An item has the largest of these losses and never two.

**Nothing is drawn, and no number is new.** What the weather, the season and the price do to how many ask stays as it is. All of it is hidden.

## What it changes in how many ask

The demand alone, without any owner: the chance that a visitor asks for anything, every second week for two years. 48 shops (12 of each of the seeds 42, 7, 11 and 23), `REBUILT`, computed once.

| | Year 2 against year 1, middle shop | Lower in |
| --- | ---: | ---: |
| As it is | **-10.3%** | 43 of 48 |
| `worn_range` | **-4.4%** | 37 of 48 |
| No loss by age at all, for comparison | +0.8% | 21 of 48 |

**More people ask, in both years:** 10% more in the first and 17% more in the second, in the middle shop. Every shop moves, so its sales level does too.

**What is left of the slide depends on what the shop takes in:**

| Collections a year | Shops | As it is | `worn_range` |
| --- | ---: | ---: | ---: |
| None | 10 | -10.7% | **-12.5%** |
| 1 | 12 | -5.3% | -0.8% |
| 2 | 12 | -14.7% | -3.8% |
| 4 | 10 | -7.6% | -5.4% |

The four shops with six collections are too few for a line. **A shop that never takes in a new shoe wears out, and that is as it should be.** But it is our assumption that one shop in five never does ([COLLECTIONS.md](COLLECTIONS.md)). That is question 39 for the founders.

## What it does to whole shops

The same 48 shops with their owners, 728 days, `REBUILT` on `d0ce9c0` with the mend of `1393531`, computed once. Every row adds up in every shop. 33 shops are open to the end in both runs, and the lines on sales are of those. In brackets the range in which the middle shop lies in 90 of 100 draws.

| | As it is | `worn_range` |
| --- | ---: | ---: |
| Closed in the first year / in the second | 5 / 10 | 5 / 8 |
| Who asks, year 2 against year 1 | -13.4% (-22.4 to -3.8) | -8.2% (-13.1 to +0.9) |
| **Pairs sold, year 2 against year 1** | **-17.7%** (-24.2 to -12.0) | **-8.4%** (-13.1 to -2.1) |
| Shops that sell more in year 2 | 5 of 33 | 10 of 33 |

- **About half of the slide in sales is gone, and half is not.** So this is not the whole answer.
- **Shops sell more:** 7.7% more pairs in the first year (+5.1 to +10.7) and 18.4% more in the second (+10.2 to +22.3).
- **Two closings fewer of 15 says nothing.** As the third cloud Claude found, closings are a matter of money and not of this.
- The same number of people come in, to a tenth of a percent.

## What we tried and left out: a shop that begins with older shoes

Every seasonal shoe that is there on the first day began its season the year before and never earlier. So we gave each one an age by the shop's own pace of renewal, and by how long such a shoe stays wanted. **That alone takes the slide from -10.1% to -7.0%.** With `worn_range` on it adds little: -4.4% becomes -3.9%. It would need a change in what the owner buys, remembers and has in stock. That is a lot of rules for half a point, so it is not built.

## What to know

- **It is no dial.** We did not choose a strength by what the second year looks like. Each shop's `range_pull` is what it was.
- **The range still counts shoes that the owner has dropped or that sold out for good.** They are worn by then, so they count for little, but not for nothing.
- **Two runs that differ only in this setting do not have the same requests.** The same people come in, and more of them ask.
