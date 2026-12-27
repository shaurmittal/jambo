# A store's own catalog habits

Until now every store had the same kind of catalog. Its prices came from one range and did not look
like prices. It bought from the same four suppliers as every other store of the run. It opened with 6
to 10 weeks of the stock its shoppers would really ask for, so one day of its records gave its hidden
demand away. And the first buy of a new style was the same whatever the style and the store. With this
setting each store draws its own. The code is `world/catalog_habits.py`, `catalog.py` and `buying.py`.

**Every number below is our assumption.** None was measured in a store, and none comes from a
dataset. Each range holds the value every store has today, and is as wide as we could make it without
an end that a shop owner would call impossible. Replace them when owners have answered.

**It is off by default.** Nothing changes until a caller passes `habits=` to `catalog` and a belief to
`plan`. `tests/world/test_catalog_golden.py` holds hashes of every row of 96 stores, asked for in
eight ways, made on the code before the change.

```python
from jambo_ml.simulate.world.catalog_habits import believed_appeal, catalog_habits

habits = catalog_habits(seed, store.store_id)  # hidden: only for the private manifest
rows = catalog(seed, store, start, None, own_range=True, habits=habits)
```

## The ranges

Each habit has a random stream of its own, keyed by the seed, the store and the habit's name. A store
keeps its habits for the whole run. "By ratio" means that half as much is as likely as twice as much.
"Evenly" means that every value in the range is as likely as any other.

| What | Today, in every store | Range | Drawn | Why this range |
| --- | --- | --- | --- | --- |
| The middle of what a style costs, in cents (`cost_middle_cents`) | 6,250 | 1,000 to 10,000 | By ratio | From a shop of $10 goods to one of $100 goods |
| How far costs go from that middle, as a share of it (`cost_width`) | 0.92 | 0.2 to 0.95 | Evenly | From one price class to everything from socks to boots. No cost is under $3 or over $150, so a very cheap or dear store has less room |
| The middle markup, price over cost (`markup_middle`) | 2.43 | 1.6 to 3.2 | By ratio | From a discounter to a boutique |
| How far markups go from it (`markup_width`) | 0.44 | 0.05 to 0.5 | Evenly | From one rule for everything to a feeling per item. No markup is under 1.2 or over 4 |
| Share of styles with the main ending, in a store with several (`main_ending_share`) | - | 0.5 to 0.95 | Evenly | From half and half to a few exceptions |
| From this price on, whole fives or tens, in cents (`whole_from_cents`) | never | 6,000 to 30,000 | By ratio | Where "dear" begins for the store |
| Weeks of stock the owner wants at the opening (`cover_weeks`) | 6 to 10 | 3 to 40 | By ratio | From a shop that is short of cash and restocks each week to a boutique that buys most of a year ahead |
| Shoppers the owner expected, as a multiple of those that come (`traffic_guess`) | 1 | 0.5 to 2 | By ratio | Half as many or twice as many. Nobody knows before the door opens |
| How well the owner judges a style before it sells (`eye`) | see below | 0 to 0.9 | Evenly | From no idea to good. Nobody is always right |
| Suppliers of the store (`suppliers`) | 4 | 1 to 6 | Evenly | From one wholesaler to a handful |
| Most colours of one style (`colors_most`) | 3 | 1 to 5 | Evenly | Each style has from one to this many |

What a store draws that is not one number:

- **How prices end.** 20% of stores keep the numbers as they come out, as today. 40% have one ending
  for everything. 40% have a main ending and one to three others. The main one is .99, .95, .00 or .50,
  in the ratio 4 to 2 to 3 to 1. Half of the stores with endings price dear goods in whole fives or
  tens. A price goes to the nearest such point that is above the cost. The cost is never rounded.
- **Which suppliers.** A run has 40 (`supplier-0` to `supplier-39`), and a store draws its own among
  them. Styles are split unevenly: in a store with two or more suppliers the largest usually has about
  half. We took 40 so that a run of 32 stores shows most of them, and two of its stores still share one
  now and then. A supplier in trouble should still hit more than one store.
- **Which colours.** From a list of twelve, where it was always black, blue and sand in that order.

**The guess of the traffic sets two things:** how many units a store opens with, and how many styles it
carries (`drawn_range` and `usual_range` take the habits too). An owner who expects twice the shoppers
carries more styles.

**No store aims at more than a year of stock.** The weeks an owner wants times the guess are the weeks
of what will really be asked for, and they are at most 52 (`MOST_WEEKS`). Both ranges stay. In a store
that wants more than 26 weeks the guess is drawn below 52 divided by those weeks, and not cut off
there, so no heap of stores sits at the cap. The luck of single styles still comes on top.

**The luck stays the same luck.** The sizes and launch days of a style do not move, and the first styles
of a store are the same ones.
A style that cost more than most of today's costs more than most of the store's own. So a run with
habits can be laid next to one without. New colours are new items, with an appeal of their own.

## The buyer's eye

One number says how well an owner judges a style before it has sold.
`believed_appeal(seed, store_id, style_id, color, eye)` is what the owner thinks: the hidden appeal
blurred by an error of their own. The eye is the correlation of the two (of their logarithms). At 0 the
belief says nothing at all. Beliefs are as far apart in every eye, because a poor judge has opinions
too. The same belief is used twice, so the two agree:

1. **The opening stock.** The owner moves this share of the units of each size towards the styles they
   believe in. Today half of the units move, and the owner knows the truth. Within a store the
   correlation of opening units with appeal is then 0.48. With an eye it goes from 0 at an eye of 0 to
   0.67 at 0.9, and equals today's at about 0.75. So today's strength is one that a store can draw.
2. **First buys.** `Buyer.belief_pull` says how far a first buy follows `Line.belief`. The usual number
   of packs is multiplied by the belief to that power. A pull of 0, the default, is today's rule. We
   propose the eye as the pull: an owner with a poor eye stays close to the usual packs. A first buy is
   never under one legal lot, a belief never makes it more than 6 times as large, and every rule about
   money holds.

If a store has its own spread of appeal (`demand_habits.py`), pass it as `appeal_spread=` to
`catalog_habits` and as `spread=` to `believed_appeal`. The owner then judges the styles the store
really has.

## First buys that follow what the store sells

The usual first buy is `launch_packs` packs of each size. That is the same in a store with 20 requests a
week and in one with 1,000, and the same for a common and a rare size. `Buyer.first_buy_by_sales`, off by
default, sizes it from the store's own records instead. It needs nothing hidden, and it works without
the catalog habits too.

- **The pace of a size** is what one item of that size sells in a day: the sales of all items of the size
  in the days the owner looks back on, over all their days in stock (`Snapshot.sold_28d` over
  `exposure_days`). It takes items on sale since before the run and launches that have sold, if they had
  stock in those days. The size is the last part of the variant's id.
- **It is an average and not the middle item.** On one summer evening of the 48 stores we looked at, the
  middle item of a size had sold nothing in four weeks for a quarter of all sizes. That would say
  nothing about the store. A few hits pull the average up: the middle item sells about half of it.
- **It has to last** until the first refill can be there: the wait this owner plans for (`cover_pct` of the
  promise, or the wait seen so far when that is longer) and the days to the next review (`review_days`).
  No new number is drawn.
- **A belief works on top,** as a multiple of it.
- **Rounded up to whole packs,** never under the least the supplier sells, and inside the same rules about
  money. With `flexible_launch` each first buy still gets one lot before any gets more.
- **The usual packs when the owner cannot tell yet:** no item of the size has sold, or none has been in
  stock for a week. So most launches of a run's first weeks are bought as before.
- **The limit of 6 times holds for the belief and not for the sales.** Six times the usual packs can be six
  units, where a busy store sells more than that in days. In the trial below that limit cost 5.5 points
  in a launch's first 28 days and saved no leftover stock.

## What it changes

Over generated catalogs, without a run. The rows down to the opening cash are 800 stores of eight
seeds, with a range of the store's own and the low traffic floor. The others are 400 stores of seed 42.

| | Today | With habits |
| --- | ---: | ---: |
| Correlation of a store's opening units with its hidden weekly requests (both as logarithms) | 0.97 | 0.84 |
| The same for its number of styles | 0.86 | 0.84 |
| What the two together explain of the differences in requests | 95% | 80% |
| Weeks of requests that the opening stock covers: 5%, middle, 95% of stores, and the most | 4.5, 7.8, 12, 19 | 2.5, 11, 42, 73 |
| Stores that open with more than 40 weeks, and with more than 52 | none | 6.8%, 2.1% |
| Largest opening cash | $1.1M | $5.3M |
| Styles whose price ends in .99, .95 or .00 | 3% | 73% |
| Middle price of a store: a tenth of stores is under, half are under, a tenth is over | $93, $140, $194 | $26, $65, $175 |
| Suppliers over all stores | 4 | 40 |

## One trial in the real runtime

The real runtime ran 32 stores of seed 42 and 32 of seed 7 for a year from 5 January 2026, with the
thirteen settings proposed for training and `collections`. The changes of the list below were patched in
memory, and nothing of that script is kept. All 64 store-years reconciled in each arm.

| | Today | Habits, usual first buys | Habits, first buys by sales | The same, and each owner's eye |
| --- | ---: | ---: | ---: | ---: |
| First choice not met in a launch's first 28 days | 61.3% | 60.2% | 41.9% | 39.9% |
| The same, busiest 21 stores | 65.1% | 64.6% | 42.6% | 40.5% |
| The same, middle 22 | 47.6% | 45.4% | 39.7% | 38.6% |
| The same, quietest 21 | 38.1% | 36.9% | 37.3% | 33.5% |
| The same, only launches after the run's first 60 days | 51.6% | 55.4% | 26.3% | 24.8% |
| First choice not met, whole year | 17.9% | 15.7% | 13.4% | 13.2% |
| From day 91 | 13.8% | 12.1% | 9.8% | 9.6% |
| Launched styles: units left at the end, of those bought | 24.9% | 24.6% | 20.8% | 21.1% |
| The same, middle store | 34.2% | 28.5% | 28.0% | 27.9% |
| Cash at the end, middle store | $433,000 | $183,000 | $190,000 | $190,000 |

- **Following the sales is what helps launches.** It moves units to the stores that sell them, so less is left
  over and not more. A first buy is 11.9 units of a size in the busiest stores where it was
  8.7, and 5.3 in the quietest where it was 8.0. Of 64 stores, 49 end with more cash and 11 with less.
- **It does not help every store.** Of the 63 stores with at least 20 such requests, 30 miss fewer in a
  launch's first 28 days and 22 miss more. The quietest stores buy less than before.
- **The eye adds about 2 points,** and 3.8 in the quietest stores.
- **Most of what is left are the launches of the first 60 days.** Many are bought before the store has
  sales to go by.
- **Fewer first choices are missed with the catalog habits alone.** We did not measure which habit does
  that. Whoever compares a run with habits to an older run has to know that the level moved.
- **Cash is lower with habits** because the middle store is cheaper (see the prices above).
- An earlier trial, before the guess set the number of styles, had the eye without the sales: 55.6% in a
  launch's first 28 days against 59.0%.
- Two development seeds show that the settings work together, and not how large each effect is.

## What a price level does

- **Shoppers do not mind it.** A store where everything costs seven times as much has the same requests
  for the same items. The mood for cheap or dear goods compares a price with the others of the same size
  in the same store, and a common factor cancels. Nobody stays away because a store is dear.
- **The mood does less inside most stores,** because their prices are closer together: the spread of
  the logarithm of price is 0.33 in the middle store, where it was 0.77.
- **Money follows it in proportion:** the opening cash (`opening_cash_cents`), the floor of
  `cash_for_range`, every order and bill, and a carton's price per unit. A carton's size, price breaks
  and least order do not look at the price.
- **The opening cash also follows the opening stock,** by the rule there was. A store that opens with 40
  weeks of stock has the cash to match, and one with 3 weeks has little. The largest of 800 opened with
  $5.3M: 41 weeks, in a dear store with 1,065 requests a week. The cap on weeks does little about that
  (it was $6.6M without). A cap of 40 weeks would give $4.6M. The cause is the rule that turns stock into
  cash. `cash_for_range` lifts 10% of
  stores with habits, against 7% today.
- **The size of suppliers' packs follows the opening depth** (`opening_pack_limit`). So a store that
  opens shallow is sold smaller packs, and one that opens deep larger ones.

## What the runtime has to change to switch it on

Nothing here is wired. The names are those of `assembly.py` and `assembly_back_office.py` at `0e0be75`.

1. **A setting in `WorldOptions`,** off by default, for example `store_catalog_habits`.
2. **The habits.** In `world_store`, with the setting on, `habits = catalog_habits(seed,
   store.store_id)`. If the store has demand habits too, add
   `appeal_spread=demand_habits.appeal_spread`.
3. **The catalog.** Pass `habits=habits` in **both** calls of `catalog`, the one for the opening range
   and the one with collections. Otherwise the rows of the two do not agree. Add it to `range_rule`.
4. **The range for the manifest.** `_range_settings` asks for the range a second time. Give it the same
   habits: `(drawn_range if options.store_range else usual_range)(seed, store, habits=habits)`.
   Otherwise the manifest names another number of styles than the store has. `weekly_requests` in that
   answer is still what really comes, as `realism/variety.py` checks. The guess is only in the habits.
5. **The belief.** Give `WorldBackOffice` the habits. In `__post_init__` work out one belief for each
   style and colour, `believed_appeal(seed, store_id, style_id, color, habits.eye,
   spread=habits.appeal_spread)`, and set `belief_pull=habits.eye` on the policy with `replace`. In
   `_line` pass `belief=` for the row's style and colour. `plan` needs no new argument for it. The policy
   that is given to `plan` a second time under a simple buying rule keeps the pull by itself.
6. **First buys by sales.** A setting of its own, off by default, because it is about the owner and not
   the catalog, for example `first_buys_by_sales`. Set `first_buy_by_sales=True` on the policy with
   `replace`. The lines the owner decides on are enough for `plan`. Only under a simple buying rule,
   `_decide` asks a second time with the waiting launches alone. That call needs `sales_from=lines`, with
   all of tonight's lines. Without it those first buys are the usual packs, and nothing says so.
7. **The manifest.** Write `resolved["catalog_habits"] = asdict(habits)`, with the tuples as lists. It
   is hidden truth and never a feature. So are the beliefs, which follow from the seed and the eye. No
   table of the store may show either.
8. **Papers and tests.** The data card needs a row for each setting, and the checks lane has to know
   both names.

**Nothing in the runtime assumes four suppliers.** `supplier_terms`, `supplier_habits`, `disruption`,
billing and cartons take any id, and the runtime makes its `suppliers`, `terms` and `billing` from the
ids that are in the rows.

`made_from_one_seed` in `export.py` compares products where an export has no code for its seed. Prices
at points and costs that are close together make an accidental match a little likelier. Exports with a
code are not touched by that.

## What it does not do

- **The number of styles still says much about the traffic** (0.84). It grows with the square root of
  the traffic, so an owner who expects twice the shoppers carries only 1.4 times the styles. A real
  busy store has more styles too, so we did not weaken that link further.
- **First buys by sales do not look at the season, the price or the kind of style.** A launch is taken for
  an average item of its size. Hits in the range make that average high, and an owner with a belief takes
  1 for a usual style, so the two together lean to buying more.
- **A dear store has no fewer shoppers,** and no segment is dearer than another: shoes and clothes draw
  from the same ranges.
- **Endings do not change demand.** A price of 49.99 is worth one cent less than 50.00 and no more.
- **A markdown or a campaign does not end in a price point.** It is a percentage of the list price.
- **An owner's eye does not get better,** and it is the same for every kind of style.
- **The habits are drawn apart from each other.** A dear store is no more likely to buy deep, or to have
  round prices.
- **Two styles of one store are not alike because they share a supplier.**
- It does not show that a model gets better on a real store. Only a trained model on real data can show
  that.
