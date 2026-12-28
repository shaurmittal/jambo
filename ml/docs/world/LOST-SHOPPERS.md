# Shoppers who stay away after an empty shelf

Without this setting an empty shelf costs one sale. The next day just as many people come. In a real shop
some of those who left with nothing do not come back for a while, so a bad month also costs the months after
it. The code is `world/lost_shoppers.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a dataset.

**It is off by default.** No other file of the world uses it, so nothing changes until the runtime calls it.

## Three ways, and the one we chose

| Way | For | Against |
| --- | --- | --- |
| **1. The same crowd, and some of it stays at home** (chosen) | Two buying rules still face the same people. Small | Nobody has a face: we know how many stay away, and not that it is the same person |
| 2. Real customers, each with a memory | Nearest to life | Today every visit is a new person. Shoppers, returns and all checks would have to be made again |
| 3. Fewer visits are drawn after a bad month | Simplest | Every later draw moves. Two rules would then face different people, and we could no longer say which rule was better |

## How it works

1. **The day's crowd is drawn as before:** who might come, when, for what, and what they take instead.
2. **Every one of them has one throw of the dice** for whether they stay at home. The chance is the share of the
   store's shoppers who lately left with nothing, times how much this store's shoppers mind.
3. **After the close the store's name is brought up to date.** Someone who found another size or shoe is not
   disappointed. Who stayed at home is not disappointed again, so a bad name wears off.

It goes by what happened to shoppers. It is never told what is on the shelf.

## What a store draws

| What | Today | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| Who minds (`strength`) | Nobody | Nobody in one store of three. In the others 0 to 100% of those lately let down | Evenly | From the only shop in town to one with a rival next door |
| How long it lasts (`half_life_days`) | | Half forgotten after 14 to 90 days | Evenly | From two weeks to a season |

## What stays equal between two buying rules, and what does not

| Equal | Not equal |
| --- | --- |
| Who might come, at which minute, and what they would ask for at the same prices | Who does come |
| Each visitor's throw. With a better name everybody still comes who came with a worse one | The number of requests, and with it sales and returns |

**Two rules can then no longer be compared by the share of first choices missed.** The rule that empties the
shelves drives away the people who would have been let down, and its share looks better for it. Compare units
sold, margin or money, or count who stayed at home as missed.

**The demand a forecast is scored against now depends on the buying.** With one rule in all runs that
does no harm. The tests that say "the same requests whatever the owner does" hold only with this setting off.

## One trial in the real runtime

32 stores of each of the seeds 42, 7, 11 and 23 for a year from 5 January 2026, with the thirteen settings
proposed for training, `collections`, all the habits, the calendar and the four newest pieces on, without rent
and wages. Computed once, by the session that built this. All store-years reconciled.

| 128 stores | Without | With |
| --- | ---: | ---: |
| Requests | 1,666,816 | 1,615,627 |
| Who stayed at home with a request | | 51,140 (3.1%) |
| Sales | $117.5M | $115.0M |
| First choices missed, of those who came | 13.8% | **13.6%** |

- **The last row shows the trap:** the stores sell less, and the share looks better.
- **39 stores have shoppers who never stay away.** In the middle one of the other 89, 3% of requests stay at
  home over the year, and in the worst 14%.
- **58 stores sell over 2% less, and none sells over 2% more.** The worst sells 15% less.

## Together with rent and wages

The same stores for 480 days with [FIXED-COSTS.md](FIXED-COSTS.md) on, without and with this setting (computed once):

| 128 stores | Rent and wages | And shoppers who stay away |
| --- | ---: | ---: |
| Stores that close | 4 | 4, the same ones |
| The days they close | 240, 317, 416, 448 | 240, 317, 372, 148 |
| Sales | $149.7M | $146.2M |
| First choices missed, of those who came | 13.7% | 13.4% |

**No more stores go broke, but two of them go sooner,** one of them 300 days sooner (seed 11, store-10). There
is no landslide.

## What the runtime has to change to switch it on

Nothing here is wired. The names are those of `assembly.py` and `core/store_run.py` at `2d937fc`.

1. **A setting in `WorldOptions`,** off by default: `lost_shoppers`.
2. **The demand has to hear how the day went.** Today `requests_for` is told nothing, on purpose. It needs three
   numbers of the evening before: who asked, who left with nothing, and who stayed at home. Not which item, and
   not the stock.
3. **The memory.** Begin with `first_memory(rule, weekly requests of the store)`. Call `after_a_day` once for every day
   on the calendar, also a closed one.
4. **The day.** Make the visits and requests as now, then leave out every visit with `stays_away(...)`, also of
   those who only look around. The visits counted at the door are those that are left. The ids of the others stay
   as they are, so visit ids have gaps. They are hidden already, and must stay so.
5. **Hidden truth.** Per store and day: how many stayed at home, and how many of them had a request.
   `resolved["lost_shoppers"]` holds the two numbers of the draw. Neither is ever a feature.
6. **Days in order.** `requests_for` can no longer be asked for one day alone. A short run is still the beginning
   of a longer one.
7. **Papers and tests.** The data card, the checks lane's list, `FOR_TRAINING` in `simulate/audit/dice.py`, and
   the tests of equal requests (they stay, with this off).

## What it does not do

- **No good name.** A store that never lets anybody down gains nobody.
- **All sizes alike.** Someone with size 12 who never finds a shoe stays away no more than the others.
- **Only an empty shelf counts.** Not the price, the service or a wrong refund.
