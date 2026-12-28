# A store's own catalog habits

Until now every store had the same kind of catalog. Its prices came from one range and did not look
like prices. It bought from the same four suppliers as every other store of the run. It opened with 6
to 10 weeks of the stock its shoppers would really ask for, so one day of its records gave its hidden
demand away. And the first buy of a new style was the same whatever the style. With this setting each
store draws its own. The code is `world/catalog_habits.py`, `catalog.py` and `buying.py`.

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
| Weeks of stock at the opening (`cover_weeks`) | 6 to 10 | 3 to 40 | By ratio | From a shop that is short of cash and restocks each week to a boutique that buys most of a year ahead |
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

**The luck stays the same luck.** The sizes, launch days and number of styles of a store do not move.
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
   never under one legal lot and never over 6 times the usual one, and every rule about money holds.

If a store has its own spread of appeal (`demand_habits.py`), pass it as `appeal_spread=` to
`catalog_habits` and as `spread=` to `believed_appeal`. The owner then judges the styles the store
really has.

## What it changes

Over generated catalogs, without a run. The first two rows are 800 stores of eight seeds, with a range
of the store's own and the low traffic floor. The others are 400 stores of seed 42.

| | Today | With habits |
| --- | ---: | ---: |
| Correlation of a store's opening units with its hidden weekly requests (both as logarithms) | 0.97 | 0.83 |
| Weeks of requests that the opening stock covers: 5%, middle, 95% of stores | 4, 8, 12 | 3, 11, 51 |
| Styles whose price ends in .99, .95 or .00 | 3% | 73% |
| Middle price of a store: a tenth of stores is under, half are under, a tenth is over | $93, $140, $194 | $26, $65, $175 |
| Suppliers over all stores | 4 | 40 |

## One trial in the real runtime

The real runtime ran 32 stores of seed 42 and 32 of seed 7 for a year from 5 January 2026, with the
thirteen settings proposed for training and `collections`. The changes of the list below were patched in
memory, and nothing of that script is kept. All 64 store-years reconciled in each of the five arms.

| First choice not met | In a launch's first 28 days | Over the year | From day 91 |
| --- | ---: | ---: | ---: |
| Today | 61.3% | 17.9% | 13.8% |
| With habits, first buys the usual size | 59.0% | 15.5% | 12.2% |
| With habits, first buys sized by each owner's eye | 55.6% | 15.1% | 11.9% |
| With habits, and every eye at 0.9 for first buys | 47.2% | 13.9% | 10.7% |
| Today's catalog, and every eye at 0.9 for first buys | 47.7% | 16.3% | 12.4% |

- **Sizing first buys by the owner's own eye helps a little:** 3.4 points of the first 28 days. Of the 63
  stores with at least 20 such requests, 25 missed fewer, 14 missed more and 24 the same. Eyes are drawn
  evenly from none to good, so many owners judge badly.
- **Even a good eye leaves nearly half unmet, and what we see behind it is how busy the store is.** All
  numbers here are from the third row. The busiest 21 stores have 79% of the requests for new launches.
  Their first buys are no larger than in the 22 stores in the middle (10 units of a size against 12),
  but each size is asked for 2.4 times as often. They miss 60% in the first 28 days, and the quietest 21
  stores miss 35%. A first buy that also followed what the store sells would be the next step. We did
  not try it.
- **Fewer first choices are missed with habits even without the eye.** We did not measure which habit
  does that. Whoever compares a run with habits to an older run has to know that the level moved.
- Two development seeds show that the habits work together, and not how large each effect is.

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
  weeks of stock has the cash to match, and one with 3 weeks has little. `cash_for_range` lifts 9% of
  stores with habits, against 7% today.
- **The size of suppliers' packs follows the opening depth** (`opening_pack_limit`). So a store that
  opens shallow is sold smaller packs, and one that opens deep larger ones.

## What the runtime has to change to switch it on

**Done on 28 Dec 2026** as the setting `catalog_habits` (`--catalog-habits`), all six steps and the seed
attack below, but without the spread of appeal from `demand_habits`, which the runtime does not switch on
yet. The list is kept as the record of what was changed. The names are those of `assembly.py` and `assembly_back_office.py` at `0e0be75`.

1. **A setting in `WorldOptions`,** off by default, for example `store_catalog_habits`.
2. **The habits.** In `world_store`, with the setting on, `habits = catalog_habits(seed,
   store.store_id)`. If the store has demand habits too, add
   `appeal_spread=demand_habits.appeal_spread`.
3. **The catalog.** Pass `habits=habits` in **both** calls of `catalog`, the one for the opening range
   and the one with collections. Otherwise the rows of the two do not agree. Add it to `range_rule`.
4. **The belief.** Give `WorldBackOffice` the habits. In `__post_init__` work out one belief for each
   style and colour, `believed_appeal(seed, store_id, style_id, color, habits.eye,
   spread=habits.appeal_spread)`, and set `belief_pull=habits.eye` on the policy with `replace`. In
   `_line` pass `belief=` for the row's style and colour. `plan` needs no new argument. The policy that
   is given to `plan` a second time under a simple buying rule keeps the pull by itself.
5. **The manifest.** Write `resolved["catalog_habits"] = asdict(habits)`, with the tuples as lists. It
   is hidden truth and never a feature. So are the beliefs, which follow from the seed and the eye. No
   table of the store may show either.
6. **Papers and tests.** The data card needs a row for the setting, and the checks lane has to know its
   name.

**Four suppliers are assumed in one place,** and it is not the runtime. `small_seed` in
`simulate/audit/attacks.py` tries seeds against today's draw, `supplier-<0 to 3>` and a cost of $5 to
$120. With habits on it finds no seed, and that would be read as "the seed is safe" when it is not. It
has to ask `catalog(...)` or the new draws. Everything else takes any supplier id: `supplier_terms`,
`supplier_habits`, `disruption`, billing, cartons, and the runtime's `suppliers`, `terms` and `billing`,
which are made from the ids that are in the rows.

`made_from_one_seed` in `export.py` compares products where an export has no code for its seed. Prices
at points and costs that are close together make an accidental match a little likelier. Exports with a
code are not touched by that.

## What it does not do

- **The number of styles still follows the true traffic.** `drawn_range` does not know the owner's wrong
  guess. The number of styles alone has a correlation of 0.86 with the hidden weekly requests, more than
  the opening stock with habits has. The two together explain 83% of the differences between stores, down
  from 95%. An owner who expects twice the shoppers would also carry more styles. That needs a change in
  `drawn_range` and in the runtime, which asks it a second time for the manifest.
- **A first buy does not look at the store's traffic or at sizes.** It is a number of packs, the same for
  a store with 20 requests a week and one with 1,000, and the same for a common and a rare size.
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
