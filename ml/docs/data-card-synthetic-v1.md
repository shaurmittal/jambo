# Data card: synthetic retail data, version 1

This card is for someone deciding whether to trust a model trained on this data. It says what the data is, how it is made, what every column means, where every number comes from, and what the data cannot show.

**Not fit for training yet.** Shelves are empty far too often, and the best sellers most of all: over a year about six in ten shoppers do not get their first choice (see [Oddities worth knowing](#oddities-worth-knowing)). A model trained on this would learn stores that no owner would run. Use the data to build and check the tools until the buying rule orders enough of what sells.

## What this data is, and what it is not

- **It is generated.** A program makes up shoe and clothing stores and plays through their days: people walk in, ask for something, buy it, take something else or leave. No row describes a real store, product or person.
- **Almost every number in it is an assumption.** The ranges were chosen on purpose to be wide, so that a model meets quiet stores and busy ones. None was measured on real stores, and no public dataset was used to set one.
- **It is not realistic or representative, and nobody should say so.** We have not shown that it looks like any store in the US or Canada.
- **A good score on this data is not evidence.** It shows that a method can learn this program. Only a test on real data, which the model has never seen, says anything about real stores. Real data is the only evidence.

What it is good for: training a model on many different made-up stores, and checking methods against an answer that real stores can never give, which is what shoppers wanted when the shelf was empty.

## How to make it

From the `ml/` folder:

```bash
uv run python -m jambo_ml.simulate.generate --seed 42 --stores 2 --days 7 --first-day 2026-01-05 --check-repeat
```

- The run is one folder in `ml/data/synthetic_v1/`. Git ignores that folder, and generated data is never committed.
- The same settings and the same code give the same rows. `--check-repeat` makes everything twice and compares the two fingerprints (a fingerprint is a short code worked out from every value in the run).
- `manifest.json` in the run's folder holds the settings, the seed and the code version. `run_report.md` says what the run cost and what is in it. From the hidden layer it also shows first choices not met for each calendar month (a month the run only partly covers is marked), why they were not met (shelf and record both empty, stock the record had and the shelf did not, ran out during the day, or no evening before to look at), and how many weeks of demand each store's opening stock holds. Both hold things a model must never read.
- Start on a Monday if you want whole weeks.

### Settings you can change

| Setting | On the command line | What it does |
|---|---|---|
| `styles` | `--styles 24` | How many styles each store lists. Each comes in one to three colours |
| `conditions` | `--no-conditions` | Holidays, weather, sudden shocks and closed days |
| `seasonal` | `--no-seasonal` | Busier and quieter times of the year |
| `hourly` | `--no-hourly` | Busier and quieter hours of the day |
| `traffic_floor` | `--no-traffic-floor` | No store gets fewer shoppers than a small real shop: at least 30 to 40 requests in a usual week. Off, a store keeps its first draw, which can be as low as five requests a week over 260 items |
| `stock_multiplier` | Only in code | Multiplies the opening stock, to ask how the same shoppers would have met another shelf |
| `buying` | `--no-buying` | The owner at work. Without it nothing is ordered, delivered, counted or discounted |
| `markdowns` | `--no-markdowns` | Lower prices for stock that does not sell |
| `campaigns` | `--no-campaigns` | Offers that last a few days |
| `stock_aware_buying` | `--no-stock-aware-buying` | The owner works out how fast something sells from the days it was in stock, and not from all 28 days |
| `returns` | `--no-returns` | Shoppers bring items back and get their money back |
| `shrinkage` | `--no-shrinkage` | Units vanish from the shelf without a record: theft and damage |
| `receipt_errors` | `--no-receipt-errors` | Now and then a delivery is typed into the stock system wrong |
| `late_entries` | `--no-late-entries` | Now and then the last sales of a day are keyed into the records on the next open day |

## The two layers

Every run has two layers, in two folders that never share a file:

- **observed**: what the store's own systems would show. A forecast may read this folder and nothing else.
- **hidden**: the truth, which only the simulator knows. It is for checking the simulator and for scoring. Whether a model may be trained to predict hidden numbers is a decision the founders have not made yet.

`weekly.py` turns the observed layer into daily and weekly sales tables. `truth.py` turns the hidden layer into the answer key. `export.py` copies out what a model may be given. All three are in `ml/src/jambo_ml/simulate/`.

The baselines can be scored against the answer key as well as against sales: add `--score-against-demand` to `python -m jambo_ml.experiments.synthetic_baselines`. The hidden layer is read only after the last forecast is saved, and the scores go to `demand_scores.csv` next to the leaderboard. Both scores of a method use the scale and the weights of the sales before the cut-off, so the gap between them is the demand the sales do not show.

- **There is a second bar against demand.** Shelves are often empty, so sales are lower than what shoppers wanted, and a method can score better against demand by just forecasting more of everything. So `demand_scores.csv` also has the score of each method after all its forecasts are multiplied by one number, the one that makes their total equal the total wanted (`scale_to_total` and `wrmsse_scaled_to_total`, where lower is better). The lowest scaled score of any baseline is the number a model has to beat. A model that does not beat it has not shown that it knows where the unseen demand is, and not only how much there is. The number comes from the answer key, so no method may ever use it. A `demand_scores.csv` made before these columns existed is not added to: use a new folder with `--results-dir`.
- **They run on an export too, and should.** Give `--run` the export's folder. The forecasts are the ones its run gives, byte for byte. An export has no answer key, so to score against demand, add `--answer-key <the run it was made from>`. That run is not opened until the last forecast is saved. It is refused if its seed or its stores differ, or if a row of the export's catalog or sales is not in it.
- **A method sees each test date as it was.** Its history is what the systems had shown when the first store opened that morning, so a sale of the day before that is still to be keyed in is missing from it. The sales a forecast is scored against are complete. On an export of one moment they are what was keyed in by then.
- **The leaderboard does not say how to make a run again.** It has a fingerprint of the run or the export, and a short code for the seed. That is the same code as `made_from` in an export, so rows about runs and rows about exports of one seed can be recognised. An export made before there was a code gets "not known". The seed and the run's name are never in it. A small seed can still be found from the code by trying numbers.

### The export: what a model is given

**Give a model an export, and never the folder of a run.** In a run's folder the hidden layer, the seed and the run report lie right next to the observed tables. An export is another folder, with only what the stores' own systems had shown at one moment:

```bash
uv run python -m jambo_ml.simulate.export --run synthetic-v1-seed42-2stores-90days-20260105 --as-of 2026-03-01T00:00:00Z --out <a new folder>
```

- **What is in it:** all 13 observed tables, with the rows whose `available_at` is strictly before the moment. Without `--as-of` it is every row of the run, also sales that were keyed in after its last day. The columns are the ones named in `EXPORTED` in `export.py`. A new column stays out until someone adds it there on purpose.
- **What is not in it:** the hidden layer, `manifest.json`, the run report, the seed, the settings and the code version. The column `run_id` is left out too, because the usual run id has the seed in it. The command prints which run the export came from, and the export does not say. A path that gives the run away is refused, because a model can see the whole path of what it is given. The run's name, its id, the first 8 characters of its fingerprint and a seed of 8 digits or more may not be in the export's folder name or in any folder above it. Neither may `seed42` when 42 is the seed. A short seed by itself and the word "seed" are only refused in the last folder, because higher up they can be there by accident.
- **`export.json`** has the moment (`as_of`, empty for a whole run), the rows and columns of every table, a fingerprint of the exported rows, the warning below, and `made_from`: a short code that is the same for every run of one seed. The seed cannot be read from the code. Someone can guess a seed and check it against the code, but the `stores` table and the catalog already allow that, and there a guess takes about a hundredth of the time. So the code has no secret salt: everyone who compares exports would need the same one, and it would protect nothing more.
- **What it says about later days** is only what a store would know: its planned launches, the days suppliers promised, the days bills are due, and that day's closing time. An export of one moment is the same however long the run went on after it.
- `weekly.py` reads an export as it reads a run. `truth.py` cannot, because there is no hidden layer.
- An export holds more than a model may learn from. The list under the next heading still decides that.

**Warning: two runs made from one seed give each other away.** The same shoppers walk in at the same microsecond in both, so a sale that is in one and not in the other names a shopper who left with nothing.

- Never give exports of two runs made from one seed to the same model, and never put them on both sides of a train and test split. Nothing checks this for you yet. Before training, give all the exports of a split to `exports_that_share_a_seed` in `export.py`. It returns the groups that share a seed, and none is good news. `made_from_one_seed` compares two.
- **What they can tell.** With a `made_from` code in both exports the answer is certain for every practical purpose. That includes two moments of one run, other settings, another first day, a run split by store, renamed stores and an empty catalog, as long as `export.json` came along unchanged.
- **What they cannot tell.** An export made before the code was added (Dec 27, 2026) has none. Then the products are compared: the same store, style number, supplier, cost and price in both means one seed. If the two exports have no style of the same store to compare, there is no answer but an error. Treat such a pair as one seed, or export both runs again. "One seed" is wrong for about 1 pair of 32-store exports in 500,000, which will happen among hundreds of seeds. "Two seeds" is only right if the store ids were not changed and the same code generated the products.
- A seed used for testing must be large and random (128 random bits). A small seed can be found by trying seeds until the `stores` table matches.

### What a model may see

Only the numbers in `FEATURE_ALLOWLIST` (`observations/features.py`), and only from rows that were available before the moment of the forecast. Each is worked out per store, variant and day. A variant is one style in one colour and one size.

| Name | What it is | Made from |
|---|---|---|
| `units_sold` | Units sold that day | `units` in the sales table |
| `paid_cents` | What shoppers paid that day | `paid_cents` in the sales table |
| `adjustment_units` | The net change people made to the stock record that day | `delta_units` in the adjustments table |
| `recorded_units` | What the record said at closing time. Empty if the count is not in, which is not the same as 0 | `recorded_units` in the snapshots table |

In the tables below, the last column uses these words:

- **Yes**: one of the four numbers above is made from it.
- **To find rows**: it says which store, product or day a row is about. It joins tables and is not something to learn from.
- **Not on the list**: a real store knows it, so it is no secret, but no model may use it until someone adds it to the list on purpose.
- **Never**: ids, and everything in the hidden layer. The seed, the run's settings and a store's hidden habits (such as its expected visits and size weights) are never allowed either.

### The observed layer

#### Columns every observed table has

| Column | What it means | May a model see it? |
|---|---|---|
| `run_id` | The run this row belongs to. Store ids repeat between runs, so join on both | Never |
| `store_id` | The store | To find rows |
| `event_id` | The row's own number in the store's records | Never |
| `sequence` | The row's place in the store's records. It counts observed rows only | Never |
| `at` | When it happened, in UTC | Not on the list |
| `available_at` | When the store's systems first showed it, in UTC. A forecast uses only rows from before its cutoff. It equals `at`, except for a sale that was keyed in late | To find rows |

#### `sales`

One line on the till. It says what was sold, never what was first asked for. A sale that was keyed in late has the day and time it was made, and a later `available_at`. It takes its number at that later moment and not before, so the rows are in the order they reached the records, and at no moment do the numbers skip a sale that still has to be keyed in.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The date on the store's own calendar | To find rows |
| `variant_id` | What was sold | To find rows |
| `units` | Always 1 for now | Yes |
| `paid_cents` | What the shopper paid, with any discount already taken off | Yes |
| `currency` | USD or CAD. Never add the two together | Not on the list |
| `discount_bps` | The published discount in hundredths of a percent. 2500 is 25% off | Not on the list |

#### `snapshots`

What the stock system said at closing time, for every variant that has launched, every day.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The date on the store's own calendar | To find rows |
| `variant_id` | The variant | To find rows |
| `recorded_units` | Units on the record. A real shelf can hold something else | Yes |

#### `adjustments`

A change someone made to the stock record, for example after counting the shelf.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The date on the store's own calendar | To find rows |
| `variant_id` | The variant | To find rows |
| `delta_units` | Units added to the record, or taken off. 0 means the count agreed with the record | Yes |

#### `catalog`

One row per variant the store carries, written at the first opening. Launches still to come are listed too, because a store knows what it has planned.

| Column | What it means | May a model see it? |
|---|---|---|
| `variant_id` | One style in one colour and one size | To find rows |
| `style_id` | The style. The same id in two stores is not the same product: `style-7` in one store has nothing to do with `style-7` in another, so never use it as a feature across stores. (Until Ishnoor's `e9d8ea3` the generator gave one style number the same trend in every store. Runs made before it still have that) | To find rows |
| `color` | The colour | To find rows |
| `size` | The label on the box, for example 8 or M | Not on the list |
| `size_index` | The size's place in the size run, smallest first. Sort by this, because labels do not sort: "10" comes before "8" | Not on the list |
| `supplier_id` | Who the store buys it from | Not on the list |
| `launch_day` | The first day it could be sold | Not on the list |
| `cost_cents` | What the store pays for one unit | Not on the list |
| `list_price_cents` | The price before any discount | Not on the list |

#### `opening_stock`

What the record said when the store first opened in the run. Each row shares its `event_id` with the same variant's catalog row.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The run's first day | To find rows |
| `variant_id` | The variant | To find rows |
| `recorded_units` | Units on the record before the first shopper | Not on the list |

#### `purchase_orders`

One line the owner ordered from a supplier, written on the evening it was ordered.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day it was ordered | To find rows |
| `order_id` | The order | Never |
| `variant_id` | What was ordered | To find rows |
| `supplier_id` | From whom | Not on the list |
| `units` | How many | Not on the list |
| `unit_cost_cents` | The price of one unit | Not on the list |
| `promised_day` | When the supplier says it will come. Often it comes later | Not on the list |

#### `receipts`

One delivery, booked in on the morning it came. An order can come in two parts.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day it came | To find rows |
| `delivery_id` | The delivery | Never |
| `order_id` | The order it belongs to | Never |
| `variant_id` | What came | To find rows |
| `received_units` | Units that were typed into the stock system for this delivery. Usually what arrived, now and then one or two off (the true number is hidden). It can be 0 when the supplier only cancels | Not on the list |
| `cancelled_units` | Units of the order that will never come | Not on the list |

#### `price_changes`

A new price at the till, from that morning until the next change. A variant without a row sells at its list price.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The first day of the new price | To find rows |
| `variant_id` | The variant | To find rows |
| `price_cents` | The new price, discount included | Not on the list |
| `discount_bps` | The discount in it, in hundredths of a percent. 0 means back to the list price | Not on the list |

#### `postings`

One line in the store's books.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day it was booked | To find rows |
| `kind` | A sale, invoice, payment, credit or refund. A refund is posted on the evening an item comes back. Credits do not happen yet | Not on the list |
| `reference` | The sale or the invoice it is about | Never |
| `cents` | The amount | Not on the list |
| `due_day` | The last day to pay. Only an invoice has one | Not on the list |

#### `cash`

The store's money at the end of each day.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The date on the store's own calendar | To find rows |
| `cash_cents` | Money in the bank | Not on the list |
| `payable_cents` | All unpaid bills together, due or not | Not on the list |

#### `returns`

One item a shopper brought back.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day it came back | To find rows |
| `sale_id` | The sale it undoes: the `event_id` of a row in the sales table | Never |
| `variant_id` | What came back, which is what was sold | To find rows |
| `refund_cents` | What the shopper got back: exactly what they had paid | Not on the list |
| `restocked` | Whether it went back on the shelf and on the record. If not, the store wrote it off on the spot | Not on the list |

#### `stores`

What the store says about itself: one row per store, written at the first opening. This table and `store_days` have names and numbers of their own (`event_id`, `sequence`), apart from the numbers of the other rows.

| Column | What it means | May a model see it? |
|---|---|---|
| `timezone` | The store's time zone, for example America/Toronto | Not on the list |
| `currency` | USD or CAD | Not on the list |
| `open_hour` | The hour it opens, on its own clock, the same every day | Not on the list |
| `close_hour` | The hour it closes | Not on the list |

#### `store_days`

One row per store and day, written at that day's opening time. It says whether the store was open, and not why it was closed.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The date on the store's own calendar | To find rows |
| `opens_at` | The opening time, in UTC. On a closed day: when it would have opened | Not on the list |
| `closes_at` | The closing time, in UTC. On a closed day: when it would have closed | Not on the list |
| `is_open` | Whether the store was open that day | Not on the list |

### The hidden layer

No column here may ever be an input of a model.

#### Columns every hidden table has

| Column | What it means | May a model see it? |
|---|---|---|
| `run_id` | The run this row belongs to | Never |
| `store_id` | The store | Never |
| `event_id` | The event's own id | Never |
| `sequence` | The event's place in the store's run, counting every event. A gap in the observed numbers would give hidden events away, so the two are numbered apart | Never |
| `at` | When it happened, in UTC | Never |

#### `outcomes`

What one shopper asked for and how it ended. Every request has exactly one row.

| Column | What it means | May a model see it? |
|---|---|---|
| `first_choice` | The variant the shopper asked for first | Never |
| `alternatives` | What else the shopper would have taken, best first | Never |
| `fulfilled_variant` | What the shopper bought. Empty if they left with nothing | Never |
| `sale_event_id` | The line on the till, if there was one | Never |
| `return_after_days` | After how many days the shopper plans to bring it back. If the run is still going on that day, they do | Never |

#### `balances`

What was really on the shelf at closing time.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The date on the store's own calendar | Never |
| `variant_id` | The variant | Never |
| `physical_units` | Units really there | Never |

#### `adjustment_causes`

Why the stock record was changed.

| Column | What it means | May a model see it? |
|---|---|---|
| `variant_id` | The variant | Never |
| `observed_event_id` | The row of the adjustments table this explains | Never |
| `cause` | The true reason, for example a recount | Never |

#### `traffic`

How many people came in. Most real stores have no door counter, so this is hidden.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The date on the store's own calendar | Never |
| `visits` | Everyone who came in | Never |
| `requests` | Those who asked for something | Never |

#### `opening_balances`

What was really on the shelf before the first shopper.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The run's first day | Never |
| `variant_id` | The variant | Never |
| `physical_units` | Units really there | Never |

#### `delivery_plans`

What a supplier will really do about an order. It is written when the order is placed, so it is about the future. Some rows are about days after the run ended.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day the order was placed | Never |
| `order_id` | The order | Never |
| `delivery_id` | The delivery to come | Never |
| `arrives_day` | When it will really come | Never |
| `units_to_receive` | Units that will come | Never |
| `units_to_cancel` | Units that never will | Never |

#### `return_reasons`

Why a returned item could or could not be sold again.

| Column | What it means | May a model see it? |
|---|---|---|
| `variant_id` | What came back | Never |
| `request_id` | The request behind the sale: the `event_id` of a row in the outcomes table | Never |
| `observed_event_id` | The row of the returns table this explains | Never |
| `reason` | Unworn, worn or damaged | Never |

#### `losses`

Units that left the shelf without a record. The store has no row for them. A later count can find that they are gone.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day they went | Never |
| `variant_id` | The variant | Never |
| `units` | How many | Never |
| `cause` | Theft or damage | Never |

#### `receipt_errors`

A delivery that was typed into the stock system wrong.

| Column | What it means | May a model see it? |
|---|---|---|
| `variant_id` | What came | Never |
| `observed_event_id` | The row of the receipts table with the wrong number | Never |
| `true_units` | Units that came | Never |
| `typed_units` | Units that were typed in | Never |

#### `late_entries`

Why a sale reached the records late. The observed row only shows that it did.

| Column | What it means | May a model see it? |
|---|---|---|
| `entered_at` | When it was keyed in: the `available_at` of the sale. `at` is when the sale was made | Never |
| `variant_id` | What was sold | Never |
| `observed_event_id` | The row of the sales table this explains | Never |
| `cause` | Connection down or written on paper | Never |

## Where every number comes from

**Every row here is an assumption.** No measurement of a real store is behind any range. "Assumption (world)" means Ishnoor chose it: his register is in `ml/docs/world/README.md` and the code in `ml/src/jambo_ml/simulate/world/`. "Assumption (runtime)" means it was chosen in the rest of the simulator. "Interim" means it is a stand-in until `world/` has its own version.

"One of" means each is equally likely. A range means any value in it is equally likely.

### The store

| What | Range | Source |
|---|---|---|
| Kind of store | One of clothing (XS to XL) or footwear (6 to 12) | Assumption (world), `business.py` |
| Currency and place | One of USD in New York or Los Angeles, CAD in Toronto or Vancouver | Assumption (world), `business.py` |
| Opening hours | Opens at 8 to 11, closes at 17 to 21, every day the same | Assumption (world), `business.py` |
| Expected visits per week | One of three bands: 30 to 149, 150 to 599, 600 to 2,400 | Assumption (world), `business.py` |
| A weekend day compared with a weekday | One of the same, 0.4 to 0.95 times, or 1.1 to 3 times as busy | Assumption (world), `business.py` |
| Which sizes people want | One of flat, one peak, or two mirrored peaks. Width 0.65 to 2.2 places | Assumption (world), `business.py` |

### The products

| What | Range | Source |
|---|---|---|
| Styles and colours | 24 styles unless changed, 1 to 3 colours each | Assumption (world), `catalog.py` |
| Cost of a unit | 5 to 120 dollars | Assumption (world), `catalog.py` |
| List price | 1.35 to 3.5 times the cost | Assumption (world), `catalog.py` |
| Launch day | One of the run's first day, 1 to 180 days before it, or 1 to 60 days after it. The first style is always there on day one | Assumption (world), `catalog.py` |
| Sizes left out | One of 0%, 15% or 40% of the sizes. One size is always kept | Assumption (world), `catalog.py` |
| Opening units | A depth of 2, 8, 20 or 60, times the share of the size, times 0.3 to 1.7, rounded. 12% of launched variants are then set to 0. Launches still to come start at 0 | Assumption (world), `catalog.py` |
| Supplier | One of four | Assumption (world), `catalog.py` |

### Who walks in

| What | Range | Source |
|---|---|---|
| Moments of arrival | A Poisson process: each person comes on their own, around the expected number of visits for that hour | The method is a choice of the runtime, `demand/arrivals.py`. The expected numbers are an assumption (world) |
| Time of the year | One of no effect, or a yearly wave of 10% to 65% up and down | Assumption (world), `environment.py` |
| Time of the day | No effect with 15% chance. Otherwise one peak, 10% to 90% through the day, its width 8% to 32% of the day. Drawn per weekday | Assumption (world), `environment.py` |
| Weather | An index from -1 to 1, shared by a region for 3 days. It moves a store's visits by one of -35%, 0%, 50% or 90% of that index | Assumption (world), `scenarios.py` |
| Holidays | January 1, December 25 and 26, and July 1 (Canada) or July 4 (US). A store then has one of 0.55, 1, 1.8 or 3.5 times its visits | Assumption (world), `scenarios.py` |
| A closed day | 0.8% of days | Assumption (world), `scenarios.py` |
| A sudden shock | 2.5% of days, with one of 0.1, 2 or 6 times the visits | Assumption (world), `scenarios.py` |

### What shoppers want

| What | Range | Source |
|---|---|---|
| Visitors who ask for something | 5% to 65%, fixed per store | Assumption (world), `shopper.py` |
| Extra pull of a discount | One of none, or 0.2 to 4 times the discount. At 2, a 25% discount makes a product 50% more wanted | Assumption (world), `shopper.py` and `choice.py` |
| Shoppers who would take something else | One of none, or 10% to 95% per store. They accept up to three others in the same size | Assumption (world), `shopper.py` and `choice.py` |
| Shoppers who plan to return | 0% to 40% per store, after 1 to 30 days | Assumption (world), `shopper.py` |
| How wanted a style and colour is | A lognormal draw (most are ordinary, a few are far more wanted), kept between 0.05 and 15 | Assumption (world), `lifecycle.py` |
| How that changes over time | One of steady, a fad that halves every 7 to 90 days, slow growth over 7 to 90 days, or a yearly wave of 88% | Assumption (world), `lifecycle.py` |
| Trends | Every 14 days one of eight groups of styles gets a factor from 1, 1, 1, 0.2, 5 or 12, shared by a region | Assumption (world), `lifecycle.py` |
| Feeling for price | Every 91 days a region leans to cheap or dear products, from 0, 0, -0.5, 0.6 or 1 | Assumption (world), `lifecycle.py` |

### The owner

| What | Range | Source |
|---|---|---|
| Days between reviews | One of 1, 3, 7 or 14 | Assumption (world), `buying.py` |
| Reviews that are skipped | One of 0%, 10% or 35% | Assumption (world), `buying.py` |
| How much to order | Enough for the delivery time and one review, at the pace of the last 28 days, less what is there or on order | Assumption (world), `merchant.py` |
| The pace when a variant was out of stock | The sales of the last 28 days divided by the days it was in stock, and by 7 if there were fewer. So the pace is never more than 4 times what 28 days would give. In stock means the record was above zero at the close. In the first 27 days of a run the pace is over 28 days | Assumption (world), a stress assumption: see `docs/world/BUYING.md`. The runtime counts the days, in `assembly_back_office.py` |
| First buy of a launch | One of 1, 2 or 4 packs, one delivery time before the launch | Assumption (world), `buying.py` |
| Cash kept back | One of 0%, 10% or 30% | Assumption (world), `buying.py` |
| Counting the shelf | When stock has not sold for 28 days, or the record is below zero | Assumption (world), `merchant.py` |
| Rest between two counts | 28 days, unless the record is below zero | Interim assumption (runtime), `assembly_back_office.py` |
| Markdowns | After 60 days without a sale: one of 0%, 15%, 25% or 40% off | Assumption (world), `merchant.py` |
| When a markdown ends | The owner accepts every one, and it lasts until the record says 0 units | Interim assumption (runtime), `assembly_back_office.py` |
| Days between campaign decisions | 28, the first one 1 to 28 days into the run, drawn per store | Interim assumption (runtime), `assembly_back_office.py` |
| Campaigns | One of nothing, the whole store, a style, or a style and colour. 15%, 25% or 40% off for 1, 3, 7 or 14 days. The highest discount wins | Assumption (world), `promotions.py` |

### Suppliers and money

| What | Range | Source |
|---|---|---|
| Promised delivery time | One of 7, 14 or 28 days per supplier | Interim assumption (runtime), `assembly_back_office.py` |
| Pack size | One of 1, 6 or 12 per supplier. The smallest order is one pack | Interim assumption (runtime), `assembly_back_office.py` |
| Time to pay a bill | 30 days. It is paid in full from the due day on, once there is cash, oldest first | Interim assumption (runtime), `assembly_back_office.py` |
| Opening cash | Half the cost of the opening stock, plus four weeks of sales if that stock sold at list price in 13 weeks | Interim assumption (runtime), `assembly_back_office.py` |
| Late deliveries | 25% of orders, by 1 to 28 days | Assumption (world), `supply.py` |
| Orders in two parts | 20% of orders of more than one unit, the rest 1 to 14 days later | Assumption (world), `supply.py` |
| Cancelled for good | 5% of last parts | Assumption (world), `supply.py` |
| Trouble at a supplier | One of 0%, 8% or 25% chance per supplier and 14 days. It adds 3 to 35 days, and in 15% of cases the whole order is cancelled | Assumption (world), `network.py` |

### What goes wrong

| What | Range | Source |
|---|---|---|
| Returned items that can be sold again | 9 in 10. The others are worn or damaged, each as likely | Interim assumption (runtime), `troubles.py` |
| Units that vanish | Each unit on the shelf has a chance per day of 0.005%, 0.01% or 0.02%, one value per store. 70% theft, 30% damage. At most one unit of a variant a day | Interim assumption (runtime), `troubles.py` |
| Deliveries typed in wrong | 3% of deliveries that bring goods, off by 1 or 2 units either way, never below 0 | Interim assumption (runtime), `troubles.py` |
| Days with late sales | A chance per day of 0%, 1% or 3%, one value per store. From any moment of the opening hours until the close, every sale is late. The connection was down or the sales were written on paper, each as likely | Interim assumption (runtime), `troubles.py` |
| When a late sale is keyed in | On the next open day, 0 to 120 minutes after opening, all at one time. If the buyer brings the item back before that, at that moment. The stock record goes down then, after the deliveries, new prices and counts of the opening | Interim assumption (runtime), `troubles.py` |
| A return planned for a closed day | Made on the next open day, or never if the run is over by then | Interim assumption (runtime), `core/store_run.py` |

### How chance works

Everything random starts from the seed. Each use of chance has its own stream of numbers, named after what it is for. The arrivals have one stream per store and day. So adding a store or a day does not change what happens anywhere else.

## What it cannot do yet

- **One shopper asks for one unit.** There are no baskets, and nobody buys two sizes to try at home.
- **Returns are simple.** A buyer who planned to return comes back once, on the planned day or the next open one, with the one item, and gets back exactly what they paid. Nobody exchanges, returns late or returns to another store.
- **The record drifts from the shelf in three ways only:** a unit vanishes (theft or damage), a delivery is typed in one or two units off, or a sale is keyed in late. A count puts it right, except when it is made while a late sale still waits, on a closed day or at the opening of the day it is keyed in. The count then takes that unit off, the entry takes it off again, and the record is one too low until the next count. The rates are placeholders, not measured in any store. A wrong delivery can be found from the observed layer alone: the supplier's bill is for what really came.
- **Only sales can be late.** Returns, deliveries, counts and price changes are in the records at once. No sale is forgotten for good or keyed in twice.
- **The evening of a late day looks finished and is not.** The closing stock is in, so `weekly.py` treats the day as over, with too few sales. A table made after the entry has them all. A real store's export looks the same, so this is left as it is.
- **Stock never moves between stores**, and no store has a stockroom or a website.
- **Holidays only change how many people come.** They never close a store. The 0.8% of closed days fall at random. `store_days` says which days those were.
- **Boxes still arrive on closed days**, and the owner still counts, orders and pays. Only the shoppers stay away.
- **A shopper whose size the store does not carry looks like someone who only came to browse.** They are in the visits and not in the requests, so the hidden demand is too low for sizes left out of the range.
- **Shoppers have no memory.** Someone who finds an empty shelf comes back no less often, and nobody tells a friend.
- **A shopper who switches only switches within the same size.** Nobody takes half a size up.
- **No product is ever retired, and none launches after day 60.** In a run of a year the range gets old.
- **Costs and list prices never change**, and there is no tax, rent or wage. Nothing but bills for stock ever leaves the bank account.
- **The weather, holidays and shocks are not in the observed layer.** A real store could look those up.

## Oddities worth knowing

The counts here come from one run: seed 42, 32 stores, 365 days from 2026-01-05, with every effect on, made with the code at commit `761deb5`. Other runs differ. `run_report.md` has all of these numbers for the run you are looking at.

- **Shelves are empty too often.** 22% of variant-days ended with nothing on the shelf. 24% of requests ended without a sale, and 36% of shoppers did not get their first choice. Sales in this data are capped by stock far more than they follow demand. Look at `days_in_stock` in the weekly table before you score anything, and know that a week with stock in some size still misses the shoppers who wanted another.
- **The best sellers are the emptiest.** A variant asked for 40 times or more in 28 days had an empty shelf on 36% of days, and 48% of the requests for it were not met. One asked for 1 to 4 times in 28 days was empty on 13% of days, with 19% not met. A real store is the other way round. The buying rule orders at the pace of recent sales, and an empty shelf has no sales. Since commit `9864826` the owner divides those sales by the days the item was in stock (`stock_aware_buying`), which is why these numbers are no worse: with the switch off they are 61% and 74%, and 52% of all shoppers miss their first choice.
- **The first two months of a run are worse than the rest.** 51% of first choices were not met in January and 54% in February, then between 31% and 38% from March to August and between 27% and 33% from September to December. A store starts with 4 to 10 weeks of stock in the sizes its buyer guessed, and deliveries take four weeks. Treat the first 90 days of a run as a store finding its feet, and do not test a forecast on them. `run_report.md` has this table for every run. (Before Ishnoor's `edf583d` opening stock did not follow how busy a store was, and the bad start lasted half a year: 83% in January, 53% in April, 36% in June.)
- **Until Dec 27 a sold-out item was never ordered again.** The rule now aims for at least one unit of everything the store carries, so nearly every variant gets ordered. Data made before commit `da6b000` has the old behaviour.
- **Deliveries take about twice as long as promised.** The middle promised wait is 14 days and the middle real wait 28. About one order line in sixteen is cancelled whole, and as many again had brought nothing yet when the run ended.
- **Many variants open with 0 units.** The generator sets 12% to 0 on purpose. Others get there by rounding: a depth of 2 times a size share of 0.1 is less than half a unit.
- **Opening stock follows how busy a store is, which starves the smallest stores.** A store opens with between 4 and 10 weeks of what its shoppers will ask for (the middle store with 7.5). For the quietest store, with five requests a week, that is 22 units for its whole range of about 200 variants, and 89% of its shoppers miss their first choice all year.
- **Stores differ about two hundred times over in size.** The quietest store had 248 requests in the year and the busiest 48,395. The smallest sold 57 units in the year, about one a week.
- **Launch days are counted from the run's first day.** The same seed with another first day gives the same products with their launches moved along. Every run has its launches in its first 60 days, whatever the season.
- **About one sale in seven comes back** (14% of sales; the share per store runs from 1% to 37%), and nine in ten of those go back on the shelf.
- **The record and the shelf disagree on 8% of variant-days.** On 0.9% the record says there is stock and the shelf is empty, and 31,982 first choices (7.1% of all requests, one in five of those not met) failed on exactly that. Such a spell lasts 6 days at the median. Units lost without a record came to 1.0% of units sold, and 2.9% of deliveries that brought goods were typed in wrong. 2,665 of the 50,232 counts found a difference.
- **A wrong record can last for weeks.** The owner only counts a variant after 28 days without a sale, or when the record goes below zero. While the record says 1 and the shelf is empty, nothing is reordered either.
- **Cash piles up in busy stores**, because nothing but stock costs money. The 32 stores together went from 5.2 million in the bank to 28.0 million in the year (US and Canadian dollars added as plain numbers, only to show the size). The poorest store came down to 93.
- **Few sales are keyed in late:** 2,537 of 340,793 in the year.
- **Four suppliers serve every store.** Trouble at one delays the orders of all its stores in the same two weeks. Whether an order line is cancelled is drawn line by line.
- **`weekly.py` does not use the store's time zone yet.** The `stores` table has it. `weekly.py` treats a day as over once its closing stock count is in. Use the `day` column for the store's own date.
- **The first week of a launch is usually short.** `days_on_offer` in the weekly table says how many days it had.
