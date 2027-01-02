# Data card: synthetic retail data, version 1

This card is for someone deciding whether to trust a model trained on this data. It says what the data is, how it is made, what every column means, where every number comes from, and what the data cannot show.

**Not frozen yet, and no model has been trained on it.** The settings proposed for training data are the thirteen under [The settings proposed for training data](#the-settings-proposed-for-training-data). With them, over a year between 11.5% and 16.9% of shoppers do not get their first choice, depending on the seed, and in a run's first 90 days between 19.5% and 32.7% (see [The newest runs in numbers](#the-newest-runs-in-numbers)). The variety gate (`ml/docs/realism/GATE.md`) passed on four seeds of 1,000 stores with twelve of the thirteen. Its verdict with the thirteenth, `flat_weekends_27`, was still awaited on Dec 28, 2026 at 01:38. The founders have not both confirmed the settings. Use the data to build and check the tools until they have.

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
- `manifest.json` in the run's folder holds the settings, the seed and the code version. For each store the manifest also says what it really got, under `resolved`: its number of styles, whether its opening stock was informed, whether `trends` and `price_replay` were on, its opening cash, what each supplier agreed to and, with `store_traffic_rules`, `store_product_rules` or `store_operation_rules`, its own rules for traffic, for products or for what goes wrong. With `record_habits` it has how the store keeps its records. With `store_range` or `low_traffic_floor` it has whether a limit moved the store's range or its traffic (`limits`) and the requests a week that the range was set from (`weekly_requests`), and with `store_range` also how the range was drawn (`range`: the store's own factor, and the number of styles before the limits). With `collections` it has the store's habit, the launch days of the collections it heard of by the run's last day (some can be after that day) and how many styles they bring together (`collections`), and the number of styles is still that of the opening range. With `cartons` it has each supplier's carton terms (`carton_terms`): the least number of cartons, the price breaks and the days to pay. With `supplier_bills` it has how each supplier makes out its bills (`billing_rules`). With `supplier_stock` it has the three numbers of each supplier and the shoes that were stopped by the run's last day, each with its day (`supplier_stock`). A store whose own rule has no trends says that `trends` are off. `run_report.md` says what the run cost and what is in it. From the hidden layer it also shows first choices not met for each calendar month (a month the run only partly covers is marked), why they were not met (shelf and record both empty, stock the record had and the shelf did not, ran out during the day, or no evening before to look at), how many weeks of demand each store's opening stock holds, and how many order lines each store put off for lack of money and on how many evenings. Both hold things a model must never read. With `owner_habits` it has every number the owner drew (`owner_habits`), with `supplier_habits` every number each of the store's suppliers drew (`supplier_habits`), with `range_drops` how the owner drops items (`range_drops`), with `style_markdowns` how the owner marks a shoe down (`style_markdowns`), with `markdown_steps` what they do with it after that (`markdown_steps`), with `fixed_costs` the rent, the wages and how long the store can go on without paying them (`fixed_costs`), with `costs_of_sales` whether the store is a new opening (`costs_of_sales`), and the rent and the wages under `fixed_costs` are then the new ones, with `new_openings` how a new opening begins, and `null` for a shop that exists already (`new_openings`), while `catalog_habits` then has the guess and the eye that the owner buys with, with `cuts_hours` when the owner looks at the books and what they do with the hours of the staff after a loss (`cuts_hours`), with `rescues` when the owner looks at the bank balance, when it is bad enough, what they then try in which order and by how much (`rescues`), with `nearest_box` for how many of the everyday shoes the owner still takes the box more (`nearest_box`), with `order_days` whether the owner orders on fixed evenings and every how many days (`order_days`), with `smallest_order` what each brand of the store sends at least and how much more than they need this owner takes (`smallest_order`), with `price_rises` every rise of the run by style, with its day and by how much (`price_rises`), with `season_orders` until when each brand takes orders for a season and when it shows its new styles, and how this owner goes about such orders (`season_orders`), with `one_shipment` for each supplier the share of the sizes that it sends apart and the days of the week without a box, Monday being 0 (`one_shipment`), with `supplier_kinds` for each supplier what kind of brand it is and in how many of its boxes something is missing (`supplier_kinds`), and the numbers under `supplier_habits` are then those that fit the kind, with `stock_counts` how often and when the owner counts the whole shop, how many odd sizes they look into and how often an empty shelf is put down (`stock_counts`), with `wrong_rings` the share of the store's sales that are rung up as another size or colour (`wrong_rings`), with `wrong_boxes` the share of the people who ask after whom a pair is in the wrong box (`wrong_boxes`), with `runs_small` each style that is not true to size, how many of its shoppers need the other size and whether that is the larger one, and for the store how many of them find out before they pay and how many of the others come back (`runs_small`), with `smallest_shop` or `largest_shop` the lines of the run and the store's place in it (`shop_limits`), with `owner_pay` what kind of owner it is, their pay and its day, when they take home what is over, how much they like to have in the bank, and whether they take nothing in a loss (`stops_in_a_loss`) (`owner_pay`), with `credit_line` the limit of the shop's line, how much of it the owner counts on, for how many days they stay in debt, the interest and its day and what they keep before they pay back, and `null` for a shop without one (`credit_line`), with `fair_beliefs` what the owner's belief does to a buy on average over the opening range (`fair_beliefs`, which follows from hidden numbers and is as hidden as they are), and with `lost_shoppers` how much shoppers mind an empty shelf and for how long (`lost_shoppers`). A habit that can do nothing because another one is 0 is `null` there, such as how long a doubt lasts for an owner who has none, or how much more comes off for one who never takes more off, or how large a cut is for one who never looks at the books, or how much a loan is for one who never asks a bank, or the day of the pay for an owner without one, or every how many days somebody orders who does it whenever they notice something, or on which day a count of the whole shop begins that is never made. So are the owner's habits that a simple `buying_rule` never asks about, and with `markdown_steps` an owner's rule to order no more of what is on sale.
- Start on a Monday if you want whole weeks.

### The final dataset

The final dataset is many runs, each from a large random seed of its own and each in one split. One command makes it. The numbers and the settings are the founders', and are set at the freeze:

```bash
uv run python -m jambo_ml.simulate.make_dataset plan --name <name> --split train=40 --split validation=5 --split test=5 \
  --stores 80 --days 480 --first-day 2026-01-05 <the settings, as below>
uv run python -m jambo_ml.simulate.make_dataset make --name <name> --jobs 8
uv run python -m jambo_ml.simulate.make_dataset check --name <name> --runs 3
uv run python -m jambo_ml.simulate.make_dataset report --name <name>
```

- **A model gets `exports/` and never `private/`.** The seeds are in `private/plan.json` and in the private runs. Whoever has a seed can make the hidden layer again.
- **`make` can be stopped and started again.** It refuses other code than the plan's, a plan that was edited, a run that is not the plan's, and a seed that is there twice. It stops when the disk is nearly full.
- **Load a split with `exports_of`** in `make_dataset.py`. It refuses a dataset that is unfinished or was changed. It also hands on the start-up days: the first 90 days of a run are neither trained nor tested on, unless the plan says another number.
- **Every run has a `store-0`.** They are different stores, so a store is known by its export and its `store_id` together.

### The settings proposed for training data

```bash
uv run python -m jambo_ml.simulate.generate --seed 42 --stores 32 --days 365 --first-day 2026-01-05 \
  --price-replay --store-product-rules --store-operation-rules --store-traffic-rules \
  --cartons --supplier-bills --store-range --low-traffic-floor --cash-for-range \
  --flexible-launch --partial-refills --sold-is-established --flat-weekends-27 --jobs 6
```

- **A proposal, recorded in `docs/DECISIONS.md` on Dec 28, 2026.** Ishnoor decided the last one, the share of stores with weekends like weekdays. The founders have not both confirmed the list, and nothing is trained until Shaurya says so.
- **Every setting not named is as it is by default,** and the buying rule is the owner.
- **The name of such a run is shortened.** With this many settings changed, the folder is called `synthetic-v1-seed42-32stores-365days-20260105-13-settings-` and a short code. `manifest.json` and `run_report.md` list every setting.
- **Make many seeds of fewer stores, not few seeds of many.** The same four suppliers serve every store of a run, so four seeds hold 16 suppliers however many stores there are (`ml/docs/realism/FORMS.md`).
- **Leave a run's first 90 days out of training and testing.** They are a store finding its feet.

### Settings you can change

| Setting | On the command line | What it does |
|---|---|---|
| `styles` | `--styles 24` | How many styles each store lists. Each comes in one to three colours. Left out, the number follows how busy the store is, from 6 to 24. A number given here is the same for every store |
| `informed_opening` | `--no-informed-opening` | The buyer roughly knew which styles sell when the opening stock was bought. It works only while the number of styles is left out. With `--styles` it changes nothing, and the opening stock is spread without looking at which styles sell |
| `store_range` | `--store-range` | Off unless asked for. Each store draws how broad its range is, from 2 to 120 styles, so that two stores with the same shoppers can be a specialist and a generalist. Off, the number of styles follows the traffic alone. It cannot go with `--styles` |
| `conditions` | `--no-conditions` | Holidays, weather, sudden shocks and closed days |
| `seasonal` | `--no-seasonal` | Busier and quieter times of the year |
| `hourly` | `--no-hourly` | Busier and quieter hours of the day |
| `trends` | `--no-trends` | For a fortnight at a time, one group of styles is wanted up to 5 times as much or a fifth as much. That it is never more than 5 times has no switch |
| `price_replay` | `--price-replay` | Off unless asked for. Every visitor has a fixed taste for each item, so an offer only wins visitors for the items on offer. Off, a discount on one item can move a visitor from one full-price item to another, which makes a comparison of prices wrong. Use it on both sides of such a comparison, and never compare a run that has it with one that has not: the same visitors come, but they ask for other items |
| `store_product_rules` | `--store-product-rules` | Off unless asked for. Each store gets rules of its own for its products: whether it has trends at all, which kind of style it has most of, and how its shoppers react to a discount. Off, all stores share one way of working these out. `--no-trends` still takes trends away from every store |
| `markdown_response_share` | `--markdown-response-share 0.5` | The chance, from 0 to 1, that a store's shoppers react to a deep discount at all. Left out, it is the world's own: 37.5% with `store_product_rules` and 50% without. Nobody has chosen a number yet. A shopper who reacts does not always buy more. More in `ml/docs/world/MARKDOWN-SHARE.md` |
| `traffic_floor` | `--no-traffic-floor` | No store gets fewer shoppers than a small real shop: at least 30 to 40 requests in a usual week. Off, a store keeps its first draw, which can be about two requests a week (the quietest of 1,000 stores had 1.7 to 2.8 on four seeds) |
| `low_traffic_floor` | `--low-traffic-floor` | Off unless asked for. The floor of the row above is 4 to 6 requests in a usual week and not 30 to 40, so that the quietest stores differ from each other. With `--no-traffic-floor` it does nothing |
| `cash_for_range` | `--cash-for-range` | Off unless asked for. No store opens with less money than two units of every size in its catalog cost. Without it the opening cash is a share of the opening stock alone, and a very small shop opens with too little to ever fill its range. A store without an owner has no cash |
| `store_traffic_rules` | `--store-traffic-rules` | Off unless asked for. Each store gets rules of its own for its traffic: which kind of yearly wave, whether weekends and hours differ, and how uneven its days are. Off, all stores share one way of working it out, only with other numbers |
| `traffic_yearly` | `--no-traffic-yearly` | Only with `store_traffic_rules`: no store has a yearly wave. `--no-seasonal` then does the same |
| `traffic_weekends` | `--no-traffic-weekends` | Only with `store_traffic_rules`: in every store a weekend day expects as many visits as a weekday |
| `traffic_hours` | `--no-traffic-hours` | Only with `store_traffic_rules`: in every store all hours of a day expect the same. `--no-hourly` then does the same |
| `traffic_counts` | `--no-traffic-counts` | Only with `store_traffic_rules`: no store has days that are more uneven than plain chance makes them |
| `flat_weekends_27` | `--flat-weekends-27` | Off unless asked for. Fewer stores whose weekends are like their weekdays. Off, the world gives a third of all stores a weekend that expects exactly what a weekday expects, and `store_traffic_rules` takes the weekly pattern away from another fifth, so about 47% of stores have such weekends. On, the world gives it to 8.75% of stores, and with `store_traffic_rules` that makes 27%. The 27% is a founder's judgement (Ishnoor, Dec 28, 2026) and comes from no real store. Use it with `store_traffic_rules`: without them only the 8.75% are flat. The stores that lose their flat weekend become busier or quieter at weekends, half each, and nothing else about any store changes |
| `collections` | `--collections` | Off unless asked for. New styles arrive through the year. Each store draws how many collections a year it brings in (none, 1, 2, 4 or 6), what share of its range they renew in a year (10% to 80%), and how long before each one it hears of it (30 to 120 days). A style is in the `catalog` table from the day the store hears of it, also when it launches after the run, and has no row in `opening_stock`. The opening range and the money a store opens with stay as they are. All of it is an assumption and comes from no real store. Off, every style is on sale by day 60 of a run and none comes later. Nothing is dropped, on or off, without `range_drops`. More in `ml/docs/world/COLLECTIONS.md` |
| `keeps_up` | `--keeps-up` | Off unless asked for, and refused without `collections`, `core_styles` and `carry_over`. **A shop takes in about as much new as its range loses in a year.** Without it how much comes has nothing to do with the shop, and one shop in five never takes in a new shoe. With it what wears out follows from how many of its styles go with a season and how many of those come back, and most shops replace 70 to 140 of 100 of that. 12 shops in 100 let their range run down, and half of them take in nothing. The dates stay. What the shop drew is in the manifest under `resolved`, in `collections`. Every number is our assumption. More in `ml/docs/world/KEEPS-UP.md` |
| `steady_start` | `--steady-start` | Off unless asked for, and refused without `collections`. A run begins with the shop's whole range on the shelf. The stock costs what it costs without it and is spread over the whole range, and one size in eight is missing on the first day, as everywhere. A small shop, whose shoes cannot get thinner than one pair of a size, has fewer shoes instead, so a whole style can be missing from its range; the others keep their numbers, and the manifest has both the styles the shop opens with (`styles`) and the styles that were drawn (`styles_drawn`). What is new after the first day comes only with the shop's own collections, which can now come in the first 60 days too, and many shops have none then. With `supplier_credit` the days before the run count as the owner had planned them, and not as days without a sale, so a shop that exists already has credit from the first evening. The plan is hidden. A new opening (`new_openings`) has no such days, and its credit grows from nothing as without the setting. No table says that the setting is on: the launch days in `catalog` are the ones the shop has. It assumes no new number. Off, every shop gets a third of its opening range in the first 60 days, whatever its habits, and has next to no credit in the first four weeks. More in `ml/docs/world/STEADY-START.md` |
| `catalog_habits` | `--catalog-habits` | Off unless asked for. Each store has a catalog of its own: cheap or dear, its own markup and price endings, 3 to 40 weeks of stock at the opening, 1 to 5 colours at most, and 1 to 6 suppliers out of 40. Its owner guesses the traffic wrong by up to a factor of two, and judges a style before it sells anywhere from not at all to well, which shapes the opening stock and the first buys. All of it is an assumption and comes from no real store. The habits are in the manifest under `resolved` and never in the store's tables. Off, every store draws these in one way from the same four suppliers. More in `ml/docs/world/CATALOG-HABITS.md` |
| `demand_habits` | `--demand-habits` | Off unless asked for. Each store has demand of its own: how unequal its styles are, how fast they age, how far trends reach it, how often it is shut or has an odd day, what a holiday and the weather do, how late things are brought back (up to 120 days), how many of them can be sold again (50% to 100%), how far a style sells in other sizes than the store does, and how many more people ask for something when the range grows. All of it is an assumption and comes from no real store. The habits are in the manifest under `resolved` and never in the store's tables. It lowers the number of requests by about 5%, so do not compare such a run with one without it as if nothing else had changed. More in `ml/docs/world/DEMAND-HABITS.md` |
| `drawn_spells` | `--drawn-spells` | Off unless asked for. A region's trends, and its mood for cheap or dear goods, begin on any day and have lengths and sizes of their own. Off, they change on one fixed grid of 14 and 91 days. An assumption too. More in `ml/docs/world/DEMAND-HABITS.md` |
| `store_calendar` | `--store-calendar` | Off unless asked for. Each store has a calendar of its own: a run-up to Christmas, Black Friday, the week after Christmas, back to school and a quiet winter, each of a strength of its own or not at all, holidays on which it is shut, for some stores a day off every week, days of the week that differ, and good and bad months. The dates are public facts. Every strength is an assumption and comes from no real store. The calendar is in the manifest under `resolved` and never in the store's tables. Without `season_view` no owner sees a season coming. With `--no-conditions` it does nothing. More in `ml/docs/world/CALENDAR.md` |
| `season_view` | `--season-view` | Off unless asked for. Without `--store-calendar` it does nothing. Seven owners in ten see the seasons of their store coming, some well and some badly, and order for them. The other three order as if every month were like the last weeks. What an owner expects is in the manifest under `resolved` (empty for one who sees nothing) and never in the store's tables. An assumption that comes from no real store. A simple `buying_rule` follows no season. More in `ml/docs/world/SEASON-VIEW.md` |
| `owner_habits` | `--owner-habits` | Off unless asked for. Each owner has habits of their own, 20 of them, which a store draws once and keeps for the whole run: how far back they look, when and how deep they mark down, how often they think about an offer, how much they keep extra, how often they count, how often they review the buying, and how often an order is not what the rule says. About one owner in four always orders what the rule says. Off, every owner goes by the numbers under [The owner](#the-owner). The ranges are in `ml/docs/world/OWNER-HABITS.md`. All of them are assumptions and come from no real store. With `--buying-rule last_month` or `weeks_of_stock` five of the habits do nothing: the days looked back on (always 28), the two that say how much to keep, and the two about slow items the owner does not reorder for now. Those rules read four weeks of sales and decide about refills themselves. The other habits still count: markdowns, offers, counts, first buys, cash kept back, and the owner's hand, which then only changes first buys. Without an owner (`--no-buying`) it does nothing |
| `supplier_habits` | `--supplier-habits` | Off unless asked for. Each supplier has habits of its own, 22 numbers that are the same in all its stores: how soon it promises, its pack, the days to pay, how often it is late or early and by how much, how often it splits an order or never sends the rest, how often it has a bad fortnight and, only with `supplier_bills`, how its bills go wrong and what it gives a credit for. Off, every supplier is late equally often and gives 30 days to pay. The ranges are in `ml/docs/world/SUPPLIER-HABITS.md`. All of them are assumptions and come from no real store. Cartons follow the same habits, but keep payment days of their own. Without an owner (`--no-buying`) it does nothing |
| `first_buys_by_sales` | `--first-buys-by-sales` | Off unless asked for. The owner sizes the first buy of a launch by what the store itself has sold of the same size in the days the owner looks back on. It has to last until the first refill can be there: the delivery time the owner plans for and the days to the next review. It is rounded up to whole packs, and never less than the supplier sells. When nothing of that size has sold in those days, or none of it was in stock for a week, it is the usual packs. With `catalog_habits` what the owner believes of the style works on top. Off, a first buy is the owner's usual number of packs, the same in a quiet store and in a busy one. This is an assumption about owners and comes from no real store. It works under all three values of `buying_rule`. The manifest has it under `resolved` when it is on, and no table of the store shows it. More in `ml/docs/world/CATALOG-HABITS.md`. Without an owner (`--no-buying`) it does nothing |
| `shop_sizes` | `--shop-sizes` | Off unless asked for. Without `--store-range` it does nothing. Most stores are smaller shops with 50 to 100 styles (65%) or mid-sized ones with 85 to 170 (35%), and one in ten is an exception with 15 to 50 or 170 to 300. The stock in units stays about the same, so a store holds a few of each size and more of what its owner believes in. The numbers of styles and the mix were decided by Ishnoor on 28 Dec 2026. The exceptions are an assumption. What a store was drawn as is in the manifest under `resolved`, in `range`. **A run has about five times as many rows of one size and one day.** More in `ml/docs/world/BREADTH.md` |
| `many_suppliers` | `--many-suppliers` | Off unless asked for. Without `--catalog-habits` it does nothing. A store buys from 1 to 60 suppliers out of 400, and not from 1 to 6 out of 40. A shop owner said 30 to 40, and the range is an assumption and wider than that. More in `ml/docs/world/BREADTH.md` |
| `range_drops` | `--range-drops` | Off unless asked for. Now and then an owner looks at the range and drops some of what sells least, a style in a colour at a time. A dropped item is never ordered again, under every `buying_rule`. What is on its way still comes, and what is left is sold, counted and marked down as before. Each store draws how many go: none, half as many or as many as a collection brings in, and in a store without collections up to a twentieth of the range every 13 weeks. The owner goes by the store's own sales and a liking of their own, so now and then something goes that shoppers still ask for, and they go on asking. No observed table says that an item was dropped: the orders for it only stop. The hidden table `range_drops` says which item and when, and what the store drew is in the manifest under `resolved`. All of it is an assumption and comes from no real store. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/RANGE-DROPS.md` |
| `level_shelves` | `--level-shelves` | Off unless asked for, and it needs `range_drops` and `catalog_habits`. Owners keep the stock about level over a year. Four things change. **What goes:** most owners drop an item for each one that arrives (instead of the draw of `range_drops`). **What is left of it leaves the store** some weeks after the drop, before the store opens, to somebody who buys in bulk. A box or a return that comes later goes the next morning. This is no sale: the stock record gets a row in `adjustments`, and the books a line of the kind `clearing` that evening. In some stores the leftovers stay. **A first buy** is as deep as the store opened, while nothing tells what sells. **The money on the first day** is enough for the weeks of sales the owner drew, or what it was if that is more. The hidden table `clearances` says what left. What the store drew is in the manifest under `resolved`, with that money as `start_money_cents`. All of it is an assumption and comes from no real store. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/LEVEL-SHELVES.md` |
| `one_back` | `--one-back` | Off unless asked for. Half of the owners buy one back after a single sale and no more. The others take one sale for a pace and buy for the weeks to come. It keeps the shelves of small stores level, and more shoppers go without. What the store drew is in the manifest under `resolved`. An assumption that comes from no real store. It changes nothing under the two simple buying rules, and nothing without an owner (`--no-buying`). More in `ml/docs/world/LEVEL-SHELVES.md` |
| `owner_types` | `--owner-types` | Off unless asked for. Habits come in bundles: each owner has one hidden number, how careful they are, and the habits that are their own lean with it. A careful owner marks down sooner, reviews and counts more often, keeps more cash back, and more often cancels a late order, clears leftovers soon and sees a season coming. It works on the habits of `owner_habits`, `late_patience`, `range_drops`, `level_shelves` and `season_view`, whichever are on, and with none of them it changes nothing. A habit keeps its range and its spread over the stores: only which habits go together changes. The number is hidden truth: it is in the manifest under `resolved`, in no table and never a feature. How strongly a habit leans and which ones do are assumptions and come from no real store. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/OWNER-TYPES.md` |
| `late_patience` | `--late-patience` | Off unless asked for. Two owners in three cancel what is still missing of an order some time after the promised day, and each draws how long they wait. Nothing is received and nothing is paid for what was cancelled, and a first buy that was cancelled whole is ordered again. `receipts` shows the cancelled units on that day, as when a supplier cancels, and does not say who did it. The hidden table `owner_cancellations` does. An owner would know, so our records show a little less here than a real store's: a column for it would have changed every run made so far. What the store drew is in the manifest under `resolved`. All of it is an assumption and comes from no real store. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/LATE-ORDERS.md` |
| `careful_refills` | `--careful-refills` | Off unless asked for. Nine owners in ten put back no more of a size than was sold, until the shoe has sold fast for a while, usually about 2 weeks. Then they refill for the weeks to come, as every owner does without it, and they are careful again when it slows down. The rule and the 2 weeks are Ishnoor's. Every other number is an assumption, and none comes from a real store. What the owner drew is in the manifest under `resolved`. It does nothing under a simple buying rule or without an owner (`--no-buying`). More in `ml/docs/world/CAREFUL-REFILLS.md` |
| `core_styles` | `--core-styles` | Off unless asked for. About 4 styles in 10 are core, and the others seasonal. Core ones are refilled all year. Seasonal ones are bought once for their season, which comes back every year, and only a few that sell fast are refilled in it: one throw for each decides, or with `hits_again` how large the hit is. Shoppers want them mostly in their season. The owner is sometimes wrong about a style. The 4 in 10 and the one buy are Ishnoor's. Every other number is an assumption, and none comes from a real store. What was drawn, and how many styles are core, is in the manifest under `resolved`. **It is hidden truth and the owner's private opinion, and must never be a feature of a model.** It does nothing under a simple buying rule or without an owner (`--no-buying`). More in `ml/docs/world/CORE-STYLES.md` |
| `shopper_types` | `--shopper-types` | Off unless asked for. Most stores have shoppers of different kinds: the usual one, one who comes for the price, one who wants one exact shoe, one who takes something else easily, and one who brings a lot back. And some visitors who ask for nothing try a shoe on, to buy it online or not at all. A till sees neither, so both are in hidden tables only (`shopper_kinds`, `tried_on`). **Who only tried something on is no request, no sale and no missed demand.** What the store drew is in the manifest under `resolved`. All of it is an assumption and comes from no real store. Of the audit's two yardsticks that work the shoppers out again, `luck.py` knows the kinds, and `ceiling.py` knows one kind only and refuses such a run. More in `ml/docs/world/SHOPPER-TYPES.md` |
| `baskets` | `--baskets` | Off unless asked for. Some shoppers want two things in one visit, in the same size, and most of them ask for the second only when they got the first or something instead of it. So an empty shelf can cost two sales. A store does not want more units a week for it: it has fewer buyers. **Two lines of `sales` with the same store and the same `at` are one receipt.** A second wish that was asked is an ordinary row of `outcomes` with `/2` behind the id of the first. One that was never asked is in the hidden table `unspoken_wishes`, and in no count of demand. `traffic` and what `lost_shoppers` hears count people: whoever got neither thing is one person who left with nothing, and whoever got one of the two is not let down. **With `comes_again` they come again for the first thing only,** and with `patient_shoppers` they come back for the first thing only. So a second wish that was never spoken never comes up again. The table that compares buying rules takes runs with `baskets`: it counts a second wish that nobody heard as lost, at list price, and has a line for them. What the store drew is in the manifest under `resolved`. All of it is an assumption and comes from no real store. More in `ml/docs/world/BASKETS.md` |
| `style_markdowns` | `--style-markdowns` | Off unless asked for. An owner marks down the shoe and not the size: a style in a colour gets one discount, and a size that comes back into stock gets the tag of the others. Each store draws how many of the sizes in stock have to be stuck first (30% to 100% of them), and how often all sizes are then reduced (for 50% to 100% of its shoes) and not only the stuck ones. When a size counts as stuck and how deep the discount is stay as they are. Off, each size has a discount of its own, so size 8 can be 40% off while size 9 of the same shoe keeps its price. What the store drew is in the manifest under `resolved`. Both ranges are assumptions and come from no real store. Without an owner (`--no-buying`) or with `--no-markdowns` it does nothing. More in `ml/docs/world/STYLE-MARKDOWNS.md` |
| `markdown_steps` | `--markdown-steps` | Off unless asked for, and it does nothing without `style_markdowns`. What follows a markdown. Eight owners in ten ask when the shoe last sold, and not when each size did, before they mark it down. Three in four take more off when it still does not sell for some days at the lower price. Half order no more of a shoe that is on sale until the marked-down pairs are gone, three in ten refill it as before, and two in ten put it back to the full price on the morning after a delivery was typed in that brought at least half of the sizes that are there. They go by what was typed in: a delivery that nobody entered puts nothing back. `price_changes` shows every step, also the one back to the full price. After each change of the price tag the days are counted from the start. Off, a shoe is marked down once, by one amount, until its last pair is gone. What the owner drew is in the manifest under `resolved`. **It is hidden truth and must never be a feature of a model.** Every number is an assumption, and none comes from a real store. Under a simple buying rule the refills go on. Without an owner (`--no-buying`) or with `--no-markdowns` it does nothing. More in `ml/docs/world/MARKDOWN-STEPS.md` |
| `fixed_costs` | `--fixed-costs` | Off unless asked for. The store owes rent every month and wages every week or two, whether it sells or not. Each store draws both as a share of what its owner expects to earn, and opens with some money for them on top of the money for stock. Rent and wages are paid before any supplier. When the cash does not cover one, some owners pay it with money of their own. In the others it stays owed, and **a store that is behind for 30 to 90 days closes for good.** It has no rows after that evening, in any table, and the hidden table `closings` says which day it was. **The table that compares buying rules leaves a store that closed under any rule out of the money of all of them.** It says at the top which store closed under which rule and on which day, and at its end what each rule did there. The owner also keeps some of the next rent and payday out of the money for stock. The rent and the wages are ordinary lines in `postings`, with a `reference` that begins with `landlord/` or `staff/`, so not every invoice there is for goods. What the store drew is in the manifest under `resolved`, and `opening_cash_cents` there has the extra money in it. All of it is an assumption and comes from no real store. Off, a store pays for goods and for nothing else, and never closes. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/FIXED-COSTS.md` |
| `lost_shoppers` | `--lost-shoppers` | Off unless asked for. An empty shelf costs more than the one sale: when many shoppers have lately left with nothing, some of the store's shoppers stay at home for a while. Each store draws how much they mind (not at all in one store of three) and how long it lasts. The day's crowd is made as before, and each of them has one throw of the dice for staying at home, so those who come keep their time, their wishes and their names. The hidden table `stayed_home` says how many did not come. It goes by who left with nothing, and never by the shelf. What the store drew is in the manifest under `resolved`. **Never compare two buying rules by the share of first choices missed alone with this on:** the worse one keeps the people away whom it would have let down, and looks better for it. The table that compares buying rules takes such runs. It has those who stayed at home, the lost regulars, in two lines right under that share, and puts no money on them, because nothing says what they wanted. Both ranges are assumptions and come from no real store. Off, just as many people come whatever happened to them. More in `ml/docs/world/LOST-SHOPPERS.md` |
| `patient_shoppers` | `--patient-shoppers` | Off unless asked for. Shoppers learn that prices come down. The more of the store was marked down lately, the more of those who would ask at the full price go home instead. Some of them come back once enough is off that one shoe, and ask for it and for nothing else. Each store draws how much its shoppers wait (not at all in one store of three), how long they remember the prices, how long they wait, how much has to be off and how many notice. Who is not moved by a discount never waits. The hidden table `waiting_shoppers` says who went home and when they came back. **Who went home to wait is no request, no sale and no missed demand,** because the shoe was for sale, so they are not in the demand that a forecast is scored against. Whoever comes back is an ordinary visit and request of that day. It goes by the published prices and never by the shelf. What the store drew is in the manifest under `resolved`, and none of it is ever a feature. **Never compare two buying rules or two markdown rules by the share of first choices missed alone with this on:** they do not meet the same people. The table that compares buying rules takes such runs. It checks who set out for the store and not who came in, and says how many went home to wait, how many came back, and the list price of what the others wanted. Without an owner (`--no-buying`), or without markdowns and campaigns, nobody waits. All ranges are assumptions and come from no real store. Off, a markdown only ever brings more people. More in `ml/docs/world/PATIENT-SHOPPERS.md` |
| `comes_again` | `--comes-again` | Off unless asked for. Some of those who left with nothing come again for the size that was gone. Some look in after some days and do not know whether it is there. Others left their name: when a box brings that size the store calls, and they come within four days. Nobody puts it aside for them. Who finds it gone again may try once more, and nobody waits for ever. Whoever comes again asks for what they first asked for, pays that day's price, and is an ordinary visit and request of that day. The `event_id` of that request in `outcomes` is the first one with `/again-1`, `/again-2` or `/again-3` after it. **One person who comes three times for one pair is one missed wish.** So the demand that a forecast is scored against (`truth.py`), the first choices missed in the run report and what `lost_shoppers` hears have only the first time each person asked. `traffic` counts everybody who came in. **So a later sale has no demand of its own day,** and a daily score against demand marks a forecast that rightly expects it as too high: see [the answer key](#what-counting-persons-does-to-a-score). Nothing a store sees tells that somebody was there before. It goes by who left with nothing and by what came in, and never by the shelf. What the store drew is in the manifest under `resolved`, and none of it is ever a feature. **Never compare two buying rules by what the store heard with this on:** they do not meet the same people. The table that compares buying rules takes such runs. It counts everybody once, by the first ask, and says how many came again, how many then left with something, and what that was worth. All ranges are assumptions and come from no real store. Off, an empty shelf is always a sale lost, and never one that comes later. More in `ml/docs/world/COMES-AGAIN.md` |
| `next_size` | `--next-size` | Off unless asked for. Some shoppers whose size is gone take the size beside it of the same shoe, a size up or down, before they look at any other shoe. Each has one direction, and nobody goes further than one size or to a size the shoe does not have in this store. Each store draws how many would, and how many of them go up. **What they came for stays what it was:** `first_choice` in `outcomes` is the size they wanted, so it is still a missed first choice and a demand of that size, and the sale is a plain row of the size they took. Nothing a store sees says that somebody left with another size than theirs, so sales by size say too little of a size that was gone and too much of the ones beside it. The run report counts them apart from those who took another style or colour. With `baskets` the second wish can end the same way, and one person goes up or down for both. Who comes back for a markdown (`patient_shoppers`) takes nothing else, as before, and who comes again (`comes_again`) would still take what they would have taken the first time. What shoppers want does not depend on the shelf, so the table that compares buying rules takes runs with `next_size`. What the store drew is in the manifest under `resolved`, and none of it is ever a feature. Both ranges are assumptions and come from no real store. Off, whoever takes something else takes another shoe in their own size. More in `ml/docs/world/NEXT-SIZE.md` |
| `on_the_wall` | `--on-the-wall` | Off unless asked for. Shoppers see which shoes are there. A shoe is a style in one colour, and it is there when any size of it has a unit at the opening, that morning's boxes included. Who wants one that is there in no size may still ask for it by name, and the longer it is gone the fewer do. The others ask for another shoe that is there: the first of what they would have taken anyway, or something else they find. Or they leave without a word. A shopper who wants one exact shoe never picks another. **What people wanted and what they asked for are then two things.** The hidden table `not_on_the_wall` has both for every wish that changed. The answer key (`truth.py`) goes by what they wanted, also for who left without a word. `outcomes`, the first choices missed in the run report and what `lost_shoppers` hears go by what they asked for, as a person at the counter would. The report shows both. Who left without a word is a visit and no request. They were not told no, and they named no size, so nobody comes again for it (`comes_again`). With `baskets` they have not met their first wish, so they only speak of the second if they want that anyway. It is then the only request of that person, and its `event_id` still ends in `/2`. Nobody goes home with one pair twice: what is in the first wish now comes out of the second, which falls away if that was its choice. Who wanted two of the same asks for two of another. Who comes back for a markdown or for their size asks by name. Who picks another shoe can still go home to wait for a markdown of it (`patient_shoppers`), and is then no request, like everybody who waits. **Never compare two buying rules by what was asked for with this on:** that goes by the shelf. The table that compares buying rules takes such runs, because it goes by what was wanted. Nothing a store sees says any of it. What the store drew is in the manifest under `resolved`, and none of it is ever a feature. All ranges are assumptions and come from no real store. Off, a shoe that is gone is asked for like any other, for as long as the run lasts. More in `ml/docs/world/ON-THE-WALL.md` |
| `wall_room` | `--wall-room` | Off unless asked for, and refused without `on_the_wall`. The wall has places for the shoes a shop opened with, times 1.0 to 1.4. What does not fit waits in the back, and only who asks for it by name gets it. 7 in 10 owners hang what is new and what sells, and the others leave what hangs there. Every number is our assumption. More in `ml/docs/world/WALL-ROOM.md` |
| `supplier_stock` | `--supplier-stock` | Off unless asked for. Needs `on_the_wall`. A supplier can have none left. Each size of a shoe is made in runs, and some runs are sold out before the next one. Some shoes are not made any more from one day on, in all sizes at once. An order for such an item is refused as a whole, 1 to 5 days later, and the supplier says from which day there is more, or that there never will be. The owner goes by that answer and by nothing else: they do not order the item before that day, or the shoe never again in any size. Until the supplier has answered they know nothing. The answer is in the observed table `supplier_answers`, and in no export. In every other table a refused order looks like any other that was cancelled. A first buy is always filled, and an order ahead for a season (`season_orders`) is refused only for a shoe that is not made any more. With `cartons` one size that is gone refuses the whole carton. Fewer and fewer people want a shoe that is not made any more, and they want another one instead. That goes by the day and never by the shelf. So the answer key goes on counting wishes for a shoe that no buying rule can get. The numbers of each supplier, which are the same in all its stores, and the shoes that were stopped by the run's last day are in the manifest under `resolved`, and none of it is ever a feature. The run report counts the refused order lines and the shoes. The table that compares buying rules takes runs with it. All ranges are assumptions and come from no real store. Off, a supplier has everything for ever, and an order is only cancelled by chance or in a bad fortnight. More in `ml/docs/world/SUPPLIER-STOCK.md` |
| `exchanges` | `--exchanges` | Off unless asked for. Some of those who bring back something unworn do so because of the size. Part of them ask for the size beside it, right after the refund, and get it at that day's price if it is there. The others only take their money. Each store draws how much of what comes back is for the size, how much of that was too small and not too large, and how many ask for another size. Whoever had left with the size beside theirs (`next_size`) asks for the one they came for. Nobody brings back more than without the setting, and nobody exchanges twice. A shop that swaps no size is one that takes nothing back at all (final sale), so with `store_operation_rules` more shops take nothing back in a run with the setting: each run draws its own share between two and four in ten, where it is two in ten without, and they are the same shops as without it and some more. In the store's records it is a line of `returns` and a line of `sales` at the same moment, and nothing says that they go together. With the setting the time of every return has a part of a second, as the time of a sale has, so that a sale in exchange does not stand out by its clock; without it a return is on the whole second. **It is a demand and no new person.** The request is a row of `outcomes` with `/exchange` behind the id of the request they bought it with. The answer key (`truth.py`) has it in a column of its own, `exchange_requests`, on the day of the return, and a score against demand adds that to what people asked for first. It is in no count of visits, of people or of first choices missed, met or not, and the run report shows it apart. No other setting hears of it: who does not get the other size does not come again for it and does not count as let down. **Stores earn more with it, without one shopper more,** because part of the returns are no longer a sale undone. So say whether it was on when you count the stores that lose money. The table that compares buying rules takes runs with it: the same people walk in and want the same. Who has something to bring back goes by what they could buy, so the table leaves these asks out of its requests and lost sales, and has their sales in the money. What the store drew is in the manifest under `resolved`, and none of it is ever a feature. It does nothing in a store that takes nothing back. All of it is an assumption and comes from no real store. Off, every return is money back, and no size comes back more than another. More in `ml/docs/world/EXCHANGES.md` |
| `runs_small` | `--runs-small` | Off unless asked for. Some styles run small and fewer run large, in all their colours and for good. Of the people who want such a style, many need the size beside their own. Most of those find out in the shop and ask for that size, so the style sells larger or smaller sizes than the others. The rest ask for their own size, and most of them are back within two weeks. With `exchanges` they then ask for the size that fits and get it if it is there, before that setting's own rule is asked. Without it they only take their money, and in a store that takes nothing back they keep what does not fit. Each style draws how many need the other size, and each store draws how many find out and how many come back. **It changes the size that somebody asks for, and never which shoe they like or how many people come.** `first_choice` in `outcomes` is the size they asked for. For whoever found out, that is the size that fits, and it is what the answer key (`truth.py`) counts. What else they would take is still in their own size, except the next size of the same shoe (`next_size`), which goes by the size they asked for. Where the shop has no such size of the shoe, they ask for their own. With `baskets` one person has one foot for both things: whoever wants two of one shirt asks for one size of it. The plan to be back takes the place of the one they had, also when they leave with something else, and then the older rule says what they want. What shoppers want does not depend on the shelf, so the table that compares buying rules takes runs with it. **Which styles they are is in no table that a store has.** That more of them come back, and that their sizes are shifted, can be found in the sales and the returns, and is meant to be. The owner is told nothing: a refill follows what each size sells, and a first buy still goes by the sizes of the whole shop. What the styles and the store drew is in the manifest under `resolved`, and none of it is ever a feature. All of it is an assumption and comes from no real store. Off, a 9 is a 9 in every shoe. More in `ml/docs/world/RUNS-SMALL.md` |
| `record_habits` | `--record-habits` | Off unless asked for. Each store keeps its records in its own way, which it draws once and keeps for the whole run: how often a delivery is typed in wrong, by how much and which way, how often sales are late and by how long, how much stock vanishes, and why. Off, every store goes by the numbers under [What goes wrong](#what-goes-wrong). The ranges are there too. All of them are assumptions and come from no real store. It never gives a store something that `returns`, `shrinkage`, `receipt_errors`, `late_entries` or `store_operation_rules` takes away |
| `supplier_credit` | `--supplier-credit` | Off unless asked for. Owners buy on credit: on top of the cash they spend up to 8 weeks of the sales to come, as far as their suppliers' limits allow. One owner in five never does. A supplier whose bill is too late wants cash on delivery, and later takes no orders until it is paid. Off, an owner only orders what the cash covers after all that is owed and on order, so hardly a bill is ever late. What the store and its suppliers drew is in the manifest under `resolved`. All of it is an assumption and comes from no real store. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/SUPPLIER-CREDIT.md` |
| `markdown_coin` | `--markdown-coin` | Off unless asked for, and **an experiment that a made-up shop runs, no habit of shops**. It does nothing without `buying` or `markdowns`. On the evening on which a shoe would get its first markdown a coin is tossed, once for the shoe and all its sizes. Half are cut as usual. The others keep their price for 13 weeks, and then the owner does as they like. The hidden table `markdown_coins` has every coin. Without it a markdown cannot be told from what the owner saw in the shoe. More in `ml/docs/world/MARKDOWN-COIN.md` |
| `pays_first` | `--pays-first` | Off unless asked for, and refused without `supplier_credit`. When the money does not cover everybody, the owner picks. **Four owners in five look 7 to 21 days ahead,** day by day, and keep the money for the rent, the wages and the like. The one or two brands that the shop buys most from come next, and the small suppliers wait, each for 10 to 30 days at most while the rent and the wages are covered. One in five pays the oldest bill first, as every owner does without it. **With `supplier_kinds` a large brand loses patience sooner:** after 3 to 20 days late it wants cash, and a small one after 10 to 45. Whoever has waited that long keeps the boxes that are ready to go until the bill is paid, so a delivery can come later than `delivery_plans` says. What the owner and the brands drew is in the manifest under `resolved` and never in the store's records |
| `supplier_ends_it` | `--supplier-ends-it` | Off unless asked for, and refused without `supplier_credit` and `fixed_costs`. Without it only the landlord and the staff can close a shop, and a supplier who is not paid waits for ever. With it a supplier has had enough once its oldest bill is 60 to 120 days late (an established brand) or 90 to 240 (any other). **It never gives credit again,** and does one of three things: it lets the money go, it sends a collector, or it goes to court, if enough is late to be worth it. An owner who is chased pays that one before the other suppliers. 45 to 180 days after it sued, the court takes what was claimed from the bank before the rent and the wages. **A shop that does not have it closes for good.** Each ending is in the hidden table `supplier_endings`, and what each supplier drew is in the manifest under `resolved` (`supplier_ends_it`). Every number is an assumption, and none comes from a real store. More in `ml/docs/world/ENDS-IT.md` |
| `owner_leaves` | `--owner-leaves` | Off unless asked for, and refused without `rescues` and `costs_of_sales`. Without it every shop that closes does so for want of money. With it 1.3 to 2.2 of 100 owners of shops that exist already retire in a year and 0.3 to 0.6 fall ill or die, a share of its own for each run. It is worked out from US census figures on why retailers close. Nothing is ordered after that evening. Who retires sells everything at 20 to 50% off for 42 to 120 days, and who falls ill closes within 28 days without a sale. The books do not say why, and the bank can be full. The day and the reason are in the hidden table `rescue_steps` and in the manifest under `resolved` (`owner_leaves`, empty for a new opening). How long and how deep is an assumption. More in `ml/docs/world/OWNER-LEAVES.md` |
| `lasting_loss` | `--lasting-loss` | Off unless asked for. In three stores of ten fewer people come from one day on, for months or for good, as when a big neighbour leaves or a road is dug up. It begins 60 to 730 days after the run does, so a shorter run has fewer of them. The store's records do not say so. The hidden table `lasting_losses` says which day it begins, and what the store drew is in the manifest under `resolved`. Off, every good or bad stretch turns round by itself. All of it is an assumption and comes from no real store. More in `ml/docs/world/LASTING-LOSS.md` |
| `other_costs` | `--other-costs` | Off unless asked for. It does nothing without `fixed_costs`. A store also pays card fees on what it sells, in most stores freight on what it buys, in 40% of stores a loan, and its rent goes up once a year. All of it is paid before any supplier, and a store that stays behind with it closes, as with rent. They are ordinary lines in `postings`, with a `reference` that begins with `bank/` or `carrier/`, so not every invoice there is for goods. Off, what is left after goods, rent and wages stays in the bank. What the store drew is in the manifest under `resolved`. All of it is an assumption and comes from no real store. More in `ml/docs/world/OTHER-COSTS.md` |
| `goods` | `--goods` | Off unless asked for, and refused without `core_styles`. Seasonal shoes are for the cold or the warm months, begin when the trade puts them out, follow the weather, and are wanted less a year later. Every number is our assumption (`docs/rebuild/evidence/`) |
| `tag_price` | `--tag-price` | Off unless asked for. A dearer price brings fewer shoppers and a cheaper one more, by a price elasticity that each shop draws (1.4 to 3.5, likeliest 2.2). What counts is the price asked in the end, the tag and the markdown together: a tag put up and marked back down sells as before. Above the usual price the wish falls faster the further the price goes, and there is no least, so nothing is won by asking far too much. A markdown is a bargain, and moves a little more than a low tag, only for its own part of the way below what shoppers took the shoe to cost. A bargain hunter (`shopper_types`) minds every price 1.2 to 2.2 times as much. Where the owner made a shoe cheaper than the shop's own tag, only a share of the buyers it wins are new (each shop draws it, 0.45 to 0.75) and the rest are taken from the shoes beside it. A shop as it was drawn is not touched. With it the older rules of who a discount moves are not asked. Every number is our assumption (`docs/rebuild/evidence/`) |
| `price_elsewhere` | `--price-elsewhere` | Off unless asked for. Shoppers know what each shoe costs in other shops. Each shop draws it on the first day, and it is hidden: between what the trade asks for goods of that cost (2.26 times the cost) and the shop's own tag. Of what makes a shop or a shoe dearer or cheaper than others a part has a reason (0.4 to 0.9), and one shoe is off by up to 8% for none. Above that price every buyer lost is lost to the shop and every buyer won back is new. Below it only the share of `tag_price` is. Without it the usual price is the shop's own middle markup on the cost, so no shop is too dear as a whole. Needs `tag_price`. Every number is our assumption |
| `worn_range` | `--worn-range` | Off unless asked for. A shoe that is not new any more is wanted less next to the others, and it is less range: how many visitors ask for anything goes by how much there is to want in the whole range against the first day, by the shop's own pull of the range. Without it how many ask goes by the average wish over every shoe the shop ever launched, so each old pair drives people off the new ones and every shop is asked for less from year to year. Nothing is drawn for it, and it is hidden. Needs `goods` and `demand_habits` |
| `shared_shoppers` | `--shared-shoppers` | Off unless asked for, and refused without `core_styles`. An owner who buys for a season sets the sizes that were on offer when their sales were made beside the sizes that will be on offer then, and expects less of each if there will be more. One owner in five never thinks of it, and the others allow for 30 to 100 of 100 of it. Without it every owner bought as if each of two or three times as many shoes would sell as much as one does now. It changes season buys only, and no refill. What was drawn is in the manifest under `resolved`. **It is the owner's private way and must never be a feature of a model.** Every number is an assumption. More in `ml/docs/world/SHARED-SHOPPERS.md` |
| `sale_draws` | `--sale-draws` | Off unless asked for, and refused without `tag_price`. A sale that can be seen from the street brings more people in: with the whole shop 20% off 0 to 35% more, likeliest 10%, which each shop draws. Nobody notices when fewer than a tenth of the shoes are on offer, shoes whose season is over draw 0.2 to 0.8 of that, and a cut that has been there for long draws little. 0.2 to 0.8 of those who come would have come in the four weeks after. That a sale draws, and a wide one most, is from a study; every number is our assumption. More in `ml/docs/world/SALE-DRAWS.md` |
| `fits_its_sales` | `--fits-its-sales` | Off unless asked for, and refused without `settled_stock`, `shop_sizes` and `steady_start`. A shop that exists already holds 9 to 34 weeks of what it really sells, 17 in the middle, has no more shoes than that is enough for, and pays rent and staff that fit. Without it the middle shop held 40 weeks. The guide is a founder's answer (13 to 20 weeks in most independent shoe shops), and two factors are read off this world. More in `ml/docs/world/FITS-ITS-SALES.md` |
| `plans_by_sales` | `--plans-by-sales` | Off unless asked for, and refused without `fits_its_sales` and all that it needs. With that one the stock, the rent and the staff of a shop that exists already fit what it sells, and its owner's plans do not: the goods of a usual week, the money in the bank on the first day, what is left for the owner's pay and what the brands expect it to buy are all for about twice the sales. With this one they are for what such a shop sells, half of what it is asked for. A new opening still goes by what its owner hoped. The half is read off this world. More in `ml/docs/world/ONE-PLAN.md` |
| `hopes_in_sales` | `--hopes-in-sales` | Off unless asked for, and refused without `new_openings` and `plans_by_sales` with all that they need. Without it a new owner plans, stocks up and signs the lease by all that the shop could be asked for, about twice what any shop here sells. With it those are by what such a shop sells. The first stock is as many weeks of that as older shops hold. What the owner hopes on top stays whole, and older shops are not touched. There is no new number in it. More in `ml/docs/world/HOPES-IN-SALES.md` |
| `stocks_as_meant` | `--stocks-as-meant` | Off unless asked for, and refused without `owner_habits` and `fits_its_sales` with all that it needs. Without it the weeks an owner means to hold, the number of shoes and the spare of a size that sells are three dice, and after a year the stock hardly goes with what the owner means. With it they are one person's. No range changes, and there is no new number. More in `ml/docs/world/STOCKS-AS-MEANT.md` |
| `settled_mix` | `--settled-mix` | Off unless asked for, and refused without `core_styles` and `fits_its_sales`. Without it the first day of an older shop is spread nearly evenly: 37 weeks of a size that hardly sells and 6 of the ones that sell most, so the stock grows by a third in nine months. With it the same money lies where a year of sales has shown that it sells, as well as a year can tell, and every size keeps one pair. A new opening is left alone. What it does is in [its page](world/SETTLED-MIX.md) |
| `pay_by_books` | `--pay-by-books` | Off unless asked for, and refused without `owner_pay`, which needs `fixed_costs`. Without it an owner's monthly pay is worked out once, from the plan of the first day, and holds for the whole run. With it the pay is what a month left by the shop's own books in the last 91 days: the margin of what was sold, less rent, wages and the other bills. Days that the shop has not had yet go by the plan, and nobody takes more than they live on. Who takes money as it comes looks at no books. It has no new number. More in `ml/docs/world/PAY-BY-BOOKS.md` |
| `slow_shoes` | `--slow-shoes` | Off unless asked for, and refused without `core_styles` and `range_drops`. Without it every size that sells is put back, also of a shoe that sells once a month. With it 80 of 100 owners put nothing back of an all-year shoe while what is there and on its way lasts longer than their own line of 20 to 40 weeks, by its last 91 days. It starts on the 91st day of a run, and seasonal shoes stay as they are. Every number is an assumption around a founder's guide. More in `ml/docs/world/SLOW-SHOES.md` |
| `year_memory` | `--year-memory` | Off unless asked for, and refused without `core_styles`. Without it an owner judges a size by the last two to eight weeks and no more, so a lucky month is ordered for and the quiet one after it takes nothing back. With it 70 of 100 owners also go by what an all-year size sold in the year before those weeks, as much as by 4 to 12 weeks that they see, and never for more than the evenings on which it was there. Seasonal shoes stay as they are. The records begin with the run, so it hardly counts in the first months. What was drawn is in the manifest under `resolved`, and **must never be a feature of a model.** Every number is an assumption. More in `ml/docs/world/YEAR-MEMORY.md` |
| `place_year` | `--place-year` | Off unless asked for, and refused without `store_calendar`, `conditions` and `departments`. Without it two shops in three have a wave over the year whose best day is any day, and their owners never hear of it. With it that wave is gone, and the twelve months of a shop follow where it stands, by numbers that Ishnoor gave as middles of ranges, and what it sells. An owner knows what is usual in their town, and of their own shop as much as they see of its seasons. What was drawn is in the manifest under `resolved`, and **must never be a feature of a model.** More in `ml/docs/world/PLACE-YEAR.md` |
| `winters` | `--winters` | Off unless asked for, and refused without `departments`. Without it a mild winter takes some 15 of 100 from goods for the cold. With it they wait for the first snow, which one winter in five does not bring before January. What was drawn is in the manifest under `resolved`, and **must never be a feature of a model.** More in `ml/docs/world/WINTERS.md` |
| `price_levels` | `--price-levels` | Off unless asked for, and refused without `catalog_habits` and `fixed_costs`. Without it a shop asks any level from 1.6 to 3.2 times its cost. With it most ask about 2.2 to 2.5, one in ten asks 1.6 to 1.9 and lives by a cheap place or few staff, and 7 of 100 sell their own label at 2.8 to 3.6. What was drawn is in the manifest under `resolved`, and **must never be a feature of a model.** More in `ml/docs/world/PRICE-LEVELS.md` |
| `moves_on` | `--moves-on` | Off unless asked for, and refused without `on_the_wall`. Without it every shoe a shop ever had goes on having people who want it. With it half of them have forgotten it after 30 to 120 days, and want one that is there as far as the shop's `range_pull` says. The answer key counts what they then want. More in `ml/docs/world/MOVES-ON.md` |
| `old_street` | `--old-street` | Off unless asked for, and refused without `lasting_loss`. In a shop that is no new opening, people are lost to the street and come to it at the same pace in every year, the years before the first day too. What happens is in the manifest under `resolved` and in no table: `lasting_losses` has no row for such a shop. More in `ml/docs/world/OLD-STREET.md` |
| `fills_gaps` | `--fills-gaps` | Off unless asked for, and refused without `brand_swaps`, `range_drops` and `collections`. A shoe that went back to its brand leaves a place, and the next new shoe takes that before another old one has to go. Only for owners who let shoes go for new ones. More in `ml/docs/world/FILLS-GAPS.md` |
| `older_range` | `--older-range` | Off unless asked for, and refused without `carry_over`, `keeps_up` and `worn_range`. In a shop that is no new opening, some of the seasonal shoes of the first day came one to three years before. Which ones is in the manifest under `resolved`, hidden. More in `ml/docs/world/OLDER-RANGE.md` |
| `season_ends` | `--season-ends` | Off unless asked for, and refused without `core_styles`, `level_shelves` and `buying`. Two to ten weeks after a season most owners drop the seasonal shoes that did not sell well, and 3 in 10 pack all away. The owner's way is in the manifest under `resolved`. More in `ml/docs/world/SEASON-ENDS.md` |
| `sale_ladder` | `--sale-ladder` | Off unless asked for, and refused without `reasoned_sales`. First cut about 25 percent, then 45, then 65, a month or more apart. Half of the owners hold on 3 to 6 weeks too long, and 7 in 10 clear the last 1 to 3 odd pairs of a seasonal shoe in mid-season. The steps are a founder's answer, the shares our assumption. More in `ml/docs/world/SALE-LADDER.md` |
| `steady_hours` | `--steady-hours` | Off unless asked for, and refused without `staff_roster` and `paid_cover`. Somebody who loses more than 10 to 50 of 100 hours (likeliest 27) for some weeks may leave, and showing somebody new round is paid. More in `ml/docs/world/WORN-OUT.md` |
| `tired_owner` | `--tired-owner` | Off unless asked for, and refused without `able_staff` and `paid_cover`. An owner who works more than 45 to 65 hours a week, the office included, serves worse, makes more mistakes and is ill more often. What tiredness does is our assumption. More in `ml/docs/world/WORN-OUT.md` |
| `price_level` | `--price-level 1.1` | Every price times this number, for asking what a dearer shop would sell. What the shop planned with stays the same. Every number is our assumption (`docs/rebuild/evidence/`) |
| `local_trade` | `--local-trade` | Off unless asked for, and refused without `conditions`. Weather in spells, good and bad months that the shops of a region share, and no day with eight times the visitors. Every number is our assumption (`docs/rebuild/evidence/`) |
| `economy` | `--economy` | Off unless asked for. Slumps of 6 to 18 months and good times of 2 to 10 years that all shops of a run share, and a large employer or new homes in the town of some. In a slump fewer people come and they mind prices more. How long slumps last and how much shoe shops lost in 2009 is from public statistics, all else is our assumption. What the shop drew is in the manifest under `resolved`. More in `ml/docs/world/THE-STREET.md` |
| `neighbours` | `--neighbours` | Off unless asked for. Similar shops near by open, sell out, close and hold sales, and large ones that draw people to the street come and go. The records do not say so. How often is our assumption. What the shop drew is in the manifest under `resolved`. More in `ml/docs/world/THE-STREET.md` |
| `opening_hours` | `--opening-hours` | Off unless asked for. Shorter Sundays and winter days in some shops, and an owner who opens late or shuts early now and then, some nearly every week. The hours on the door (`open_hour`, `close_hour`) are the longest of the year. Every number is our assumption. More in `ml/docs/world/THE-STREET.md` |
| `closeouts` | `--closeouts` | Off unless asked for, and refused without `core_styles`. A brand that wants to be rid of a shoe whose season is over offers it 20 to 60% cheaper for a few days, in broken sizes. Some owners never look at these, the others buy what they think they sell in 6 to 26 weeks. Every offer is in `supplier_offers`, the refused ones too. See `docs/world/SUPPLIER-OFFERS.md` |
| `booking_discount` | `--booking-discount` | Off unless asked for, and refused without `season_orders`. Half of the brands give 2, 4, 6 or 8% off what is ordered a season ahead, by the size of the booking, and more days to pay. It comes as a credit on the bill. Some owners buy a little more to reach the next step. See `docs/world/SUPPLIER-OFFERS.md` |
| `brand_swaps` | `--brand-swaps` | Off unless asked for. An owner asks a brand once in half a year to swap the shoes that nobody bought for 13 to 52 weeks, and mostly hears no. One brand in five takes new goods back for a fee. The credit comes off later bills. Everything asked is in `brand_deals`. See `docs/world/SUPPLIER-OFFERS.md` |
| `overheads` | `--overheads` | Off unless asked for, and refused without `costs_of_sales`. Bills of every month that are neither rent nor staff (energy, insurance, phone, software, accountant, advertising): 2 to 9% of what the shop usually sells, on a bill `premises/overheads` on the first of the month. They come off the wages, which held them. See `docs/world/COSTS-OF-SALES.md` |
| `mishaps` | `--mishaps` | Off unless asked for, and refused without `fixed_costs`. Repair bills that nobody planned for (`premises/repair`), and now and then a building that cannot be used for 2 to 14 days (`premises/damage`). A usual year of it comes off the rent, so no shop pays more in all. Every number is our assumption. More in `ml/docs/world/THE-STREET.md` |
| `known_dates` | `--known-dates` | Off unless asked for. A tax holiday in August in some American shops, the days before Easter, the weeks of tax refunds, and a street fair in six shops of ten. They are public dates; what they do to a shop is hidden and in the manifest under `resolved`. The tax holiday and Easter go by studies, all else is our assumption. More in `ml/docs/world/THE-STREET.md` |
| `stock_costs` | `--stock-costs` | Off unless asked for, and refused without `fixed_costs`. Keeping stock and taking it in cost money, the back room has a size, and now and then a pair is not found. Every number is our assumption (`docs/rebuild/evidence/`) |
| `owner_hears` | `--owner-hears` | Off unless asked for. The owner hears of some who did not get what they asked for and orders by it. Some shops write it down (`request_notes`). Every number is our assumption (`docs/rebuild/evidence/`) |
| `adviser` | Only in code | Left out: there is none. Otherwise a short list of refills and "do not buy" each evening, by a plain rule that knows `sales`, `notes` (sales and the shop's notebook) or `all-requests`, a diagnosis that no shop could give. The notes count for what they are: the share that is written down is reckoned from the shop's own records. The owner approves, changes, puts off or skips each, and follows more after advice that turned out well by the shop's own records: units that sold once they had come, or units left out that nobody missed. Our assumption. More in `ml/docs/world/ADVISER.md` |
| `always_follows` | `--always-follows` | Off unless asked for. The owner does all that the adviser says. For asking what the advice itself is worth. No owner is like that |
| `sound_returns` | `--sound-returns` | Off unless asked for. 2 to 16% of what is sold comes back, 7% in the middle, within the shop's own window, and four shops in five refuse worn goods. Off, a shop draws any share up to 40%. Our assumption (`docs/rebuild/evidence/customers.md`) |
| `settled_stock` | `--settled-stock` | Off unless asked for, and refused without `catalog_habits`. A shop that exists already begins the run with 10 to 40 weeks of stock, where `catalog_habits` draws 3 to 40. New openings stay as they are. On 18 such shops (seeds 1109 and 1213, six weeks) 17.8% of first choices were missed with it and 24.1% without. Our assumption, on weak evidence (`world/settled_stock.py`) |
| `sound_shops` | `--sound-shops` | Off unless asked for, and refused without `costs_of_sales`. The rent and the staff of a shop that exists already fit what it keeps of its sales. New openings stay as they are, and can be hopeless. With `other_costs` what a shop pays back on a loan is 0.5 to 7% of its sales, likeliest 2%. Our assumption (`docs/rebuild/evidence/money.md`) |
| `reasoned_sales` | `--reasoned-sales` | Off unless asked for, and refused without `core_styles`. Four owners in five clear what is left of a season before it ends, in steps, and put everything on sale at most twice a year. Off, a sale falls on any style or the whole shop by chance. A first cut waits for what the owner goes by: the days they look back on have to be in the run, a shoe out of season is a leftover only when a season of it ended in the run, and a classic is dead by the days it did not sell in the run. Our assumption |
| `trades_calendar` | `--trades-calendar` | Off unless asked for, and refused without `goods` and `collections`. New styles come in late February and late August, with smaller lots between, and have the season of the trade. Every date is our assumption (`docs/world/TRADES-CALENDAR.md`) |
| `departments` | `--departments` | Off unless asked for, and refused without `goods`. Each style is a boot, a running shoe, a dress shoe and so on. Some are wanted more before school begins, and a place with mild winters has fewer goods for the cold and minds the weather less. All of it is hidden: no table says yet what the clerk typed. Every number is our assumption (`docs/world/DEPARTMENTS.md`) |
| `size_runs` | `--size-runs` | Off unless asked for. Men's, women's and children's sizes with half sizes and wide fits, and each style in the sizes of its own run. A shoe shop takes about half as long again to make (`docs/world/SIZE-RUNS.md`) |
| `cuts_hours` | `--cuts-hours` | Off unless asked for, and refused without `fixed_costs`. Seven owners in ten look at the store's own books every 4 to 13 weeks. They lay what was sold less refunds and less what the goods had cost beside the rent, the wages and the other bills that fell due since the last look. After a loss they pay for fewer hours of their staff, down to the least that keeps the door open. The hours come back in steps, once the store would have earned enough to pay for them. The owner goes by what was keyed in, so a sale that is entered late counts when it is entered. The smaller wage bills are ordinary lines in `postings` from the next day on, as before. The shop is open as long as without it. Without `busy_floor` nobody is served differently, so it is a cost and nothing else. With it, fewer people serve the same shoppers, and some leave when the floor is full. It leaves the owner more money to order with, and fewer stores lose money or close: **every count of stores that lose money has to say whether this was on.** What the owner drew is in the manifest under `resolved`. **It is hidden truth and must never be a feature of a model.** Every number is an assumption, and none comes from a real store. Two buying rules no longer pay the same wages, so the table that compares buying rules has a line with them. Its gross margin is before wages. Off, a store owes the same wages for ever, whatever it earns. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/CUTS-HOURS.md` |
| `fair_beliefs` | `--fair-beliefs` | Off unless asked for, and refused without `catalog_habits`. A mend, and no new habit. An owner who believes in a new shoe buys more of it. The belief counts from the middle shoe of the range, and the buy it is multiplied with goes by what the store sells of a size, which is an average that a few hits lift above the middle. So hits counted twice. With the setting the belief is told against the average over the range the store opened with, for a first buy that goes by sales and for a seasonal shoe whose last season nobody remembers. A shoe that comes back was put right already, a buy of the usual packs stays as it is, and so does the opening stock. No number is drawn or assumed. It changes little: in one trial of 32 stores the owners ordered 6% fewer units for a season (`ml/docs/world/FAIR-BELIEFS.md`, computed once) |
| `rescues` | `--rescues` | Off unless asked for, and refused without `fixed_costs`. Owners whose shop runs out of money try to save it. Each looks at the store's own bank balance and books every 7 to 91 days, by the kind of owner they are: 8 in 100 are paranoid and act without need, 20 act early, 57 when they must and 15 only when something is late already (each run draws its own shares around these). They have a list of their own, 1 or 2 quick efforts and then 1 to 3 hard ones, and begin the next one while it stays bad. **What each does in the data:** a `loan` is money from a bank that can say no, a line of the kind `loan` in the books and never a sale, and then a bill each month for 1 to 3 years. A `sale` is 15% to 35% off everything for 3 to 14 days. With `freeze` nothing new is bought, and only what sold lately is refilled (with `cartons` a carton can still bring the other sizes of it). With `clear` quiet shoes are marked down by 30% to 70%. `narrow` drops the slowest 10% to 30% of the range in one evening, and those drops are in `range_drops` like any other. Nothing goes that has been on the records for less than eight weeks, so in the first eight weeks of a run nobody begins it. With `light season` less is bought for a season, and what sells fast is refilled. One owner in five closes on purpose when nothing helped, after 4 to 8 weeks of a last sale. They say so half a year after they began the first effort at the earliest, and only while money is short, so a run of less than 30 weeks has no such store. With `ask for time` the owner asks the landlord, and every supplier whose bill is due and not paid, for more time. A yes moves the bills that are not paid yet by 7 days up to 60, and for a landlord who is owed nothing the next rent. The bill in `postings` keeps its day, and only the payment comes later. An owner who paid a rent late in the last year also asks the landlord for a lower one, on the same evening or at a later look until the trouble is over. Who has said that they will close does not ask, and nobody asks twice in a year. The landlord agrees 0 to 12 times in 100 for each late rent and never more often than every second time. Then the rent bills are 10% to 50% lower from the next day on, for 60 to 270 days, or for good one time in five. That is rare: in one look at 900 stores over a year with `other_costs` and `owner_pay` too, 14 owners asked and nobody heard yes (computed once). How soon a landlord gives way is in the manifest under `resolved.lower_rent`, and hidden. No table says why a rent bill is lower. With `win back` the store pays for messages and small events every 30 days, and nobody or at most a tenth more people come for it (hidden table `won_back`). Those people have dice of their own, so the other shoppers stay the same. An owner passes over an effort that would change nothing that evening and can come back to it at a later look: `narrow` when nothing would go, a `sale` without `campaigns`, `clear` without `markdowns`, and `ask for time` when the store pays no rent and no supplier waits for money. With `own pay` an owner pays themselves 0% to 70% of what they did. It needs `owner_pay`, and who has no pay passes over it. Without `campaigns` a store that closes on purpose has no last sale. The store's records show the loan, the bills and the prices, and never why. The hidden table `rescue_steps` has what each owner began and stopped, and what the owner drew is in the manifest under `resolved`. **Both are hidden truth and must never be a feature of a model.** Every number is an assumption, and none comes from a real store. Two buying rules no longer have the same sales on everything. Off, an owner goes on as before until the landlord or the staff have waited too long. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/RESCUES.md` |
| `owner_pay` | `--owner-pay` | Off unless asked for, and refused without `fixed_costs`. Owners live on their shop. **The pay:** nine in ten have one, 1,000 to 15,000 dollars a month in the shop's own currency, half as much as likely as twice as much, and never more than a month leaves by the owner's own plan. It comes last, so in a shop that is short of money it falls to nothing, and no store closes over it. **Three kinds of owner:** 60 in 100 are `steady` and pay themselves on one day a month from what is not owed and not needed for a month of rent, wages and loans. 20 put what is over `into stock` and buy 1.1 to 1.6 times as deep for a season while there is some. 20 take it `as it comes`, on any day, and forget the bills that are not late yet. The first and the last kind also take home what is over their cushion once or twice a year, in January or February, in April or May, or in both. **In a loss:** three in four of the first two kinds take neither a pay nor what is over while the last 91 days left less than nothing by the store's own books (what was sold less what it had cost, less rent, wages and the other bills). Nobody judges a shop before its 56th day, and whoever takes money `as it comes` looks at no books. They take both again once the books are right. A store shows it only as months without an `owner` line. Nobody but those who take it `as it comes` calls the money over that their shelves still need: 20 weeks of what the goods cost that they sell, less what is there by the records and on order. **The first day:** the bank holds this owner's cushion (1 to 16 weeks of all that the shop pays, and 1.7 times that from 26 December to 15 February) and the money for shelves with less than 20 weeks of goods. That takes the place of every other rule about the opening cash, of the money for the shelves of `level_shelves`, and of that for rent and wages. Suppliers still make up their packs by the older sum, so `start_money_cents`, `opening_cash_floor_cents` and `opening_pack_limit` in the manifest are as they are without it. **In the books** what an owner takes is a line of the kind `owner`. It is no invoice and no payment, and **no cost of the shop**: the owner's own looks (`cuts_hours`, `rescues`) leave it out, the run report has a line on it, and the policy table never takes it off a margin. With `rescues` an owner can cut their pay (`own pay`), and nobody who tries to save the shop takes home what is over. The records show the lines and never why. What the owner drew is in the manifest under `resolved`, **is hidden truth and must never be a feature of a model.** Every number is an assumption, and none comes from a real store. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/OWNER-PAY.md` |
| `credit_line` | `--credit-line` | Off unless asked for, and refused without `owner_pay` and `fixed_costs`. Most shops have a card or a credit line for when they are short: 70 of 100, and 50 of 100 new openings (`new_openings`). **When it is used:** a bill is due and the bank does not cover it. Then the line pays what is missing that evening, all of it or nothing, the oldest bill first, with the rent, the wages and what the bank wants before the suppliers. It comes before the owner's own savings, and long before the loan of `rescues`. **The limit** is a quarter to one and a half months of all that the owner plans to pay, and half of that for a new opening. **What it costs:** 10% to 30% a year on what is open, billed once a month on a day of its own as a bill that comes first. Who has paid all of it back by then pays none. The line can pay that bill as well, and when nothing can, it is late like any other, and a shop can close over it. **Paying it back:** what the bank has over the late bills and one to two weeks of what the shop pays goes back every evening. After 30 to 60 days in debt the owner takes no more until all of it is paid back. **Orders:** 40 of 100 owners never count on it. The others count on 30% to all of it when they order, and for everybody what is open comes off the money for stock. For the owner's pay and for what goes home it is owed like a bill. **In the records** a store shows what its bank would: one line of the kind `loan` for each evening on which it was used, with all that the bills of that evening needed (`bank/line-taken/`), an invoice and a payment for the interest (`bank/line/`), and an invoice and a payment on the same evening for what went back (`bank/line-back/`). What went back is no cost of the shop, because the bill that was paid with it is one already, so whoever adds up costs leaves `bank/line-back/` out. Whether a shop has a line, its limit and how its owner uses it are in the manifest under `resolved` (`credit_line`) and in no record of the store. A shop that has one and never needs it for a bill shows nothing. A shop that closes still owes what is open. Every number is an assumption, and none comes from a real store. More in `ml/docs/world/CREDIT-LINE.md` |
| `nearest_box` | `--nearest-box` | Off unless asked for. An owner buys the number of boxes that comes nearest to what they expect to sell, and at least one: 14 pairs expected and 12 in the box are one box and not two. For an everyday shoe they now and then still take the box more, and each owner has a share of their own for that, 0 to 20 of 100 such shoes. A shoe that comes back for its next season goes to the nearest box too, and with some left a small rest is let go. **Both founders said one box, and the share is an assumption.** It is about first buys and what is bought for a season, and only where those follow what the store sells (`first_buys_by_sales`, or `level_shelves`), so without either it changes nothing. A refill still goes up to a whole box. The share is in the manifest under `resolved` (`nearest_box`) and in no record of the store. Off, every buy goes up to the next box. More in `ml/docs/world/NEAREST-BOX.md` |
| `order_days` | `--order-days` | Off unless asked for. Most owners order everything from a brand at once. Without it each size of each shoe has an evening of its own on which its owner looks at it, so a brand gets its order one line at a time. **Three kinds of owner:** 45 in 100 have one evening for all brands, 40 have an evening for each brand, and 15 order whenever they notice something, as every owner does without the setting. How often goes by how many days this owner lets pass between two looks (`review_days`, in the manifest with `owner_habits`), in the nearest number of whole weeks, and never less than one: 7, 14 or 21 days. What sells fast is looked at every week by everybody, on the same day of the week. An order has to last until the next one, so whoever looked every day now orders for a week as well. A new shoe goes on the brand's next order when it still comes in time for its first day, and otherwise it is ordered at once. The same holds for a shoe that comes back for its season, and for a first buy that never came. **So orders are fewer and larger, and shelves stay empty a little longer.** The days of campaigns, of markdowns and of the look at the range stay as they are. A simple `buying_rule` refills on days of its own, and only the first buys wait for the evening. The kind and the number of days are in the manifest under `resolved` (`order_days`), and in no record of the store. Every number is an assumption, and none comes from a real store. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/ORDER-DAYS.md` |
| `smallest_order` | `--smallest-order` | Off unless asked for. Most brands send nothing below a certain sum, and some no new style below so many pairs of it. Without it a brand sends one pair of one size, and one order in three is smaller than the brand would take. **What a brand wants** is the same for all its stores and for the whole run: 80 in 100 want 100 to 1,000 dollars an order, in the store's own currency, and half want 6 to 12 pairs of a new style, or 24 to 36 at one brand in five of those. For clothes it is 5 to 24 pieces. A refill needs no number of pairs. **An owner who needs less than the sum fills the order up,** each time with what will run out first: what sells of that brand, is still bought, is not marked down and is not out of season. With `core_styles` a seasonal shoe is mostly bought once, and it fills no order unless it is one of the hits that this owner refills. They add no more than the store sells of the brand in 4 to 26 weeks, or 0% to 100% of what they need, whichever is more, and never more than the free money. All of it goes by the store's own records and open orders. **If that is not enough, the whole order waits.** It is in no book, and on another evening the owner wants it again, when more is needed. A new style with too few pairs waits alone and the rest of the order goes. In a small shop such a style may never come. Once a size of a style was ordered it is no new style any more, and its other sizes go like a refill, unless the supplier cancelled all of what was ordered. What waits is in the hidden table `orders_too_small`, and what the money did not cover stays in `deferred_orders`. What was filled up has no mark on it. **Every buying rule has to go by it.** Orders are fewer and larger, and it does most with `order_days`, because only what is ordered on one evening is one order. A brand asks no fee, wants no more of a new customer, and an order that is swapped for a carton afterwards (`cartons`) is not looked at again. What each brand wants is on its price list, so the owner knows it, and how much more an owner takes is hidden. Both are in the manifest under `resolved` (`smallest_order`) and in no record of the store. The founders named the sums and the pairs. Every other number is an assumption, and none comes from a real store. It needs no other setting. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/SMALLEST-ORDER.md` |
| `price_rises` | `--price-rises` | Off unless asked for. Brands raise their prices with a new season's list. Without it a style costs the store and its shoppers the same on every day of a run. **How often:** a brand sends one or two lists a year, half of them two, always on the same days: one in January or February, one in July or August. All its stores get them on the same day. **What goes up:** some styles, by 3 to 7%, what the store pays and what its tag says together. Mostly styles that are new on the list. One that the store has had on sale goes up a quarter as often. One year in five is a year of tariffs, for every brand at once, with two to three times as many. Nothing gets cheaper again. The tag goes up in the store's own steps, so a price keeps its ending. **What the store knows:** nothing before the morning on which the list is good. From then on `price_list_changes` has the new amounts, and what the store orders costs more. What is on its way keeps its old cost, and a refund is what the shopper paid. **The tag** of a shoe at its full price has the new price that same morning. A shoe that is sold at less, for a markdown or an offer of a few days, keeps its tag, and its discount is a share of the old price, also when more comes off later. It has the new price on the morning it is back at the full price. A shoe that was dropped keeps its old tag for good. **Shoppers do not mind:** how wanted a shoe is still goes by its price of the first day, so only a markdown moves anybody. **What a sold pair cost** is what the shoe costs on the list of the day of the sale, in the owner's books and in the table that compares buying policies, and a pair that comes back gives the same amount back. So a pair that was bought before a rise and sold after it counts as 3 to 7% dearer than it was, and the margin comes out slightly low for such pairs. What a carton of many was cheaper by is left out in the same way. **How much and how often is from both founders, and so is that a shoe on sale keeps its tag. The rest is an assumption.** Every rise is in the manifest under `resolved` (`price_rises`), by style with its day and by how much, also those still to come: a model must never read it. It needs no other setting. Without an owner (`--no-buying`) nobody writes a tag, and it does nothing. Off, no price moves but by a markdown or an offer |
| `season_orders` | `--season-orders` | Off unless asked for, and refused without `core_styles`, which says which shoe has a season. Orders for a season go out 4 to 8 months ahead. Without it they go out a few weeks before, when the supplier's box needs it. **Each brand closes its book** 120 to 240 days before a season, for all its shops, and one in five takes orders at any time, as without the setting. **The owner sends the order in** on the last 0 to 14 evenings before that, with what they know then: what the size sells, what they think of the shoe, and the last season that they have seen whole. While a season is on, nothing that is there or on its way counts for the next one. They wait for no evening of `order_days`, and an order ahead is never swapped for a carton. With `smallest_order` it has to reach the brand's least sum and its pairs of a new style by itself: an owner who is a little short takes more of the same sizes, and what is still too small is not sent ahead and is bought near the season, if at all. The box is promised for 14 days before the season, and is late, comes in parts or is called off like any other. With `supplier_stock` it is made for the season, so it is refused only when the shoe is not made any more, and an owner who waits for the next lot of a size still orders it ahead. **New styles are shown** 14 to 45 days before the book closes, so with `collections` they are in the store's catalog that much earlier, and a run lists more of them. **The money:** the bill comes with the box. From 14 to 60 days before the promised day the owner counts the order against the money for stock, and before that it is not there for them, neither as spent nor as on its way when this season's sizes are refilled. What an owner takes home still leaves room for all of it. **Nobody dares more** than what the shop sells in 4 to 26 weeks, at cost, and what they expect to sell most of goes first. What is left out, or missed the day, is bought near the season as without the setting. If all of an order is called off, the season is open again. If a part is, the owner lets it be. On the first evening of a run the owner writes down every such order that would be out already, so that evening has many orders. The wait for such a box says nothing about how long a supplier takes, and nobody drops a shoe that they have bought for its next season. **An order ahead is an order like any other in the records:** its day and its promised day are there, and nothing says why it is so early. When each brand closes its book and how this owner goes about it are in the manifest under `resolved` (`season_orders`) and in no record of the store. The 4 to 8 months are from the founders. Every other number is an assumption, and none comes from a real store. An owner with a simple `buying_rule` knows no season and orders nothing ahead, and the brands still show their new styles early. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/SEASON-ORDERS.md` |
| `hits_again` | `--hits-again` | Off unless asked for, and refused without `core_styles`, which says which shoe has a season. Whether an owner orders a seasonal shoe again in its season goes by how large the hit is. Without it one throw for each shoe decides, and a shoe that is gone after four weeks is left alone as often as one that sells a little faster than planned. **The owner compares the shoe with their own plan,** and has only the store's own records for it: the part of the pairs that is sold, over the part of the time that is gone. What was on the shelf on the first day counts as bought for the days of the season that were left. An order ahead for another season does not count. At plan or slower nobody orders again. Above it the chance grows with the pace, from the owner's own share of hits. It shrinks when a new box would have less than 8 weeks to sell in. **Yes is yes for the rest of that season,** also when half of the sizes are gone and the shoe no longer sells fast. A careful owner (`careful_refills`) then puts back only what was sold. A shoe that is gone in every size after at least 3 pairs were sold needs no other proof that it sells fast. The three answers behind it are Ishnoor's, and every other number is an assumption. Each yes is in the hidden table `hits_again`, and in no observed table: the store only shows what it then orders. It is a wish, and whether the brand still has the shoe is another thing (`seasonal_sells_out`). It does nothing under a simple buying rule or without an owner (`--no-buying`). More in `ml/docs/world/HITS-AGAIN.md` |
| `seasonal_sells_out` | `--seasonal-sells-out` | Off unless asked for, and refused without `core_styles` and `supplier_stock`. A brand is often out of a seasonal shoe in the middle of its season. Without it nearly every refill of such a shoe comes. **A refill of a seasonal shoe in its season** finds the full run of sizes, some sizes or none. That is one answer for the shoe and the season, however often and however much is ordered. The more wanted the shoe truly is, the less is left, and what is left is mostly the odd sizes. It goes by nothing that the store sells or orders, so two buying rules meet the same gaps. **What the brand makes for the store always comes** as before: a first buy, the buy for a season and an order ahead (`season_orders`). A shoe that is truly seasonal counts, also when its owner takes it for a core one. A core shoe never does. The brand answers as with `supplier_stock`, within 1 to 5 days and as a row in `supplier_answers`, and names the day after the season. The owner orders nothing of that size before then, but for an order ahead. What `supplier_stock` lacks by itself is said first. With `cartons` one size that is gone refuses the whole carton. How wanted a shoe truly is stays hidden, and is in no record of the store. It works with every `buying_rule` and does not need `hits_again`. Without an owner (`--no-buying`) it does nothing. **That a brand is often out of a big hit is a founder's answer. Everything else is our assumption, and none of it comes from a real store.** More in `ml/docs/world/HITS-AGAIN.md` |
| `staff_roster` | `--staff-roster` | Off unless asked for, and refused without `fixed_costs`. The shop gets people. Without it staff are a wage bill and nobody is ever on the floor. **The wages buy hours,** at what an hour costs this shop, and the hours become shifts, more of them when the shop is usually busy, as far as its owner plans by that. The owner works some of the day too, and every hour in which nobody else is there. A shop that pays no wages is run by a family. People are off sick, some leave, and a new one comes weeks later. The owner is away on some days: at a trade show, on holiday or ill. With `cuts_hours` there are fewer shifts when fewer hours are paid. **Alone it sells nothing more or less,** for everybody is still served at once. The schedule is the shop's own record, in the observed table `shifts`. All of it is an assumption and comes from no real store. More in `ml/docs/world/PEOPLE.md` |
| `busy_floor` | `--busy-floor` | Off unless asked for, and refused without `staff_roster`. Each person on the floor helps one shopper at a time. Without it everybody who asks is served the moment they walk in. **Whoever finds nobody free waits,** and leaves without a word when their patience is over. The till and the shop know nothing of them. They are in the hidden table `not_served`, and the answer key counts them as demand that was not met. When others are waiting, whoever is helped hears less often what else would do, or of a second thing. So fewer hours can cost sales, and do so when the shop is full. All of it is an assumption and comes from no real store. More in `ml/docs/world/BUSY-FLOOR.md` |
| `able_staff` | `--able-staff` | Off unless asked for, and refused without `busy_floor`. Some sell better than others, and whoever is new begins below what they can do and learns. Without it all staff are alike. A better seller wins more of the same shoppers and speaks more often of what else there is. **More people come in who could be won than without it,** so that a usual seller sells to about as many. Whom nobody won wanted nothing after all: they are in `not_served` as `not won over`, and no demand. How good somebody is stands in the hidden table `employees`, and no shop has that number. All of it is an assumption and comes from no real store. More in `ml/docs/world/ABLE-STAFF.md` |
| `thin_floor` | `--thin-floor` | Off unless asked for, and refused without `able_staff`. A day with fewer hours on the floor than the shop usually has wins fewer of the same shoppers, also when nobody has to wait, and one with more wins somewhat more. How much differs from shop to shop. A usual day sells what it sold. See `docs/world/THIN-FLOOR.md` |
| `paid_cover` | `--paid-cover` | Off unless asked for, and refused without `staff_roster`. The hours that the owner cannot work, and those of whoever stands in while they are away, are paid, on a bill `staff/cover` on paydays. What a usual year has of them is in the wages already. See `docs/world/THIN-FLOOR.md` |
| `stretched_mistakes` | `--stretched-mistakes` | Off unless asked for, and refused without `busy_floor`. A wrong ring, a pair in the wrong box, a delivery that is typed in wrong and sales that are keyed in late are likelier when there is much to do for each person on the floor. The first two are also likelier with somebody new, with `able_staff`. Without it a mistake is as likely on the fullest day as on the quietest. **It changes when mistakes happen and not how many:** each shop's own chance holds for a usual year at its usual hours. Which kinds there are is for the setting of each. All of it is an assumption and comes from no real store. More in `ml/docs/world/STRETCHED.md` |
| `boxes_wait` | `--boxes-wait` | Off unless asked for, and refused without `busy_floor`. A box is unpacked in the time that shoppers leave free. Without it a delivery is on the shelf before the first shopper of the day. **Until then its units are in the building and not for sale.** They are in no physical stock: the hidden table `waiting_boxes` has them. One shop in three books a box in when it lands, and its record then has units that nobody can buy yet. The others book it in when they unpack it, so there the day of a row in `receipts` is the day it was unpacked. All of it is an assumption and comes from no real store. More in `ml/docs/world/BOXES-WAIT.md` |
| `owner_evenings` | `--owner-evenings` | Off unless asked for, and refused without `staff_roster`. The owner has only so many minutes in an evening, fewer after a long day on the floor and none on a day away. Without it the owner looks at every size of every shoe every evening and pays every bill on its day. **Looking at a shoe, ordering from a brand, checking and paying a bill, changing tags and counting odd sizes each take some minutes,** and what does not fit waits. Some owners do the bills first and others the stock. So a bill can be late that there was money for. Rent, wages and the bank are paid by themselves. What there was time for is in the hidden table `owner_evenings`. All of it is an assumption and comes from no real store. More in `ml/docs/world/OWNER-EVENINGS.md` |
| `quiet_hours` | `--quiet-hours` | Off unless asked for, and refused without `owner_evenings` and `busy_floor`. An owner on the floor works at the list, the orders and the bills while no shopper needs anybody, for 10 to 50 of 100 quiet minutes. A full day leaves fewer, and so do fewer people. The range is our assumption. More in `ml/docs/world/OWNER-EVENINGS.md` |
| `one_shipment` | `--one-shipment` | Off unless asked for, and it needs `supplier_habits`. What a store orders from a supplier on one evening comes in one box. Without it each size on an order is late, early or cut in two by itself, so ten sizes come on three or four days, and as often on a Sunday as on a Tuesday. **With it the day is drawn once** for a store, a supplier and an evening. What is missing in the first box comes in one later box, and which sizes and how many units those are is still drawn for each size. A bad fortnight holds up the whole box, and whether it costs a size altogether is drawn for each size. **Some suppliers send a part of the sizes apart,** and most bring nothing on a weekend. A box that would come on such a day comes on the nearest day that is allowed, and never on the evening of the order. How often a size is late, cut in two or called off stays with the supplier's habits. But the promise knows no weekends, so more sizes come a day or two after the day that was promised. What is ordered in cartons travels as it did: a whole order together, on any day. It does most with `order_days`, because only what is ordered on one evening can come together. How each supplier sends its goods is in the manifest under `resolved` (`one_shipment`) and in no record of the store. Every number is an assumption, and none comes from a real store. More in `ml/docs/world/SHIPMENTS.md` |
| `supplier_kinds` | `--supplier-kinds` | Off unless asked for, and refused without `supplier_habits` and `one_shipment`. **Each brand is established, small or badly run,** the same in all its stores. Without it each cause of a late box has a range of its own, and all of them together make half of what is ordered late. **With it the whole is drawn first,** by the kind: how many of a brand's boxes are late, how many of those by more than two weeks, and how much never comes. That is shared out to the brand's own lateness and its bad fortnights as its habits have them, so a brand that mostly has bad fortnights still mostly has those. **A box is short as a whole.** One throw says whether anything is missing in it, and only then is there a throw for each size, so `split_probability` in the manifest is then the share of the sizes in a short box. A carton order is a box by itself. A badly run brand stays as every brand is without this. What a brand promises, its packs, its days to pay, its bills and how often it is early stay the same, and so does how a supplier runs out of a size (`supplier_stock`). An owner orders another amount and calls off less, because less is late. The kinds are in the manifest under `resolved` (`supplier_kinds`) and in no record of the store. A store learns what a brand is like from its boxes alone. How many come on time is from a founder. All the rest is an assumption, and none of it comes from a real store. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/SUPPLIER-KINDS.md` |
| `brand_turns` | `--brand-turns` | Off unless asked for, and refused without `supplier_kinds`. Now and then a brand gets worse or better at delivering **for good**, on one day for all its stores. Late, short and never sent go together, for whatever is ordered from that day on. The turns are in the hidden manifest. Every number is our assumption (`docs/world/THREE-SMALL-RULES.md`). Off, a brand delivers on its last day as on its first |
| `brand_taste` | `--brand-taste` | Off unless asked for, and refused without `catalog_habits`. A brand that is liked makes more of the wanted shoes. No shoe is wanted more or less by it, and no price or pair moves, only the name of the brand. A run draws how much of it goes with the brand, and nothing at all is in the range. Every number is our assumption (the same paper). Off, the name of a brand says nothing about how its shoes sell |
| `broken_runs` | `--broken-runs` | Off unless asked for, and refused without `on_the_wall`. Fewer people notice a shoe with few sizes left, also those whose size is there. They do what they would do if it were gone, and have a row in `synthetic_hidden_not_on_the_wall`. In some stores it makes no difference. Every number is our assumption (the same paper). Off, each size that is left sells as it did before |
| `line_sheets` | `--line-sheets` | Off unless asked for, and refused without `catalog_habits` and `demand_habits`. A brand shows two to four shoes for each place in a range and the owner takes the one they believe in most, in the opening range too. What they pass over is in `passed_over`, and another run can take it instead. The number is our assumption (`docs/world/LINE-SHEETS.md`). Off, a shop takes all that it is shown |
| `bad_spells` | `--bad-spells` | Off unless asked for, and refused without `supplier_habits`. **When a brand is in trouble, that begins and ends on days of its own.** Without it trouble lasts for whole fortnights, and they begin on the same days for every brand, which no real trouble does and a model could learn. With it each brand's time is cut into spells of 4 to 35 days, short ones being commoner, 14 on average, and each spell is a bad one with the brand's own chance. So a brand is in trouble as often and for as much of the year as before, and what trouble does to a box is the same. Every number is our assumption. More in `ml/docs/world/BAD-SPELLS.md` |
| `two_sellers` | `--two-sellers` | Off unless asked for, and refused without `supplier_stock`. **Some shoes can be had from a second seller too.** Without it a shoe comes from its brand or not at all. With it about a third of the brands also sell through a wholesaler, who has 20 to 80% of their shoes at 0.85 to 1.3 times the brand's price, mostly above it. It sends what it has in 2 to 10 days, wants the money with the box, and is out of a size for weeks at a time. Four owners in ten buy more of a shoe there when it is cheaper, and three in four once the brand has said that it has none. What is bought for a launch or a season comes from the brand. Such an order is in `purchase_orders` with the wholesaler as its supplier. That a shop has the choice, and the two reasons, are a founder's answer. Every number is an assumption (`ml/docs/world/TWO-SELLERS.md`) |
| `stock_counts` | `--stock-counts` | Off unless asked for. Every owner has a way of their own to keep the stock record right. Without it every size that the buying routine finds odd is counted, and again after some weeks, so a shop counts its slow shelves all year and the record is right on nearly every day. **Three things are counted.** The whole shop: once a year in 50 of 100 shops, twice in 36, four times in 7 and never in 7, shoe by shoe over as many mornings as it takes, 150 to 1,500 sizes each. It begins in January or February for 60 of 100, and on any day for the others. A few odd sizes an evening, the oddest first: 1 to 20 at most, and none for 30 of 100 owners. And what somebody asked for today that was gone, although the record had some: 20% to 100% of those times it is put down to be counted before the shop opens again. That last one is the only thing here that does not come from the records. Whoever served the shopper stood at the empty shelf, so the owner hears which size it was and nothing else. A record below zero is still counted at once by everybody. **So a record that is wrong stays wrong for longer,** and in some shops that is common. A count is in `adjustments` as before, and no row says why it was made. What the owner drew is in the manifest under `resolved` (`stock_counts`) and in no record of the store. Every number is an assumption, and none comes from a real store. Without an owner (`--no-buying`) it does nothing. More in `ml/docs/world/STOCK-COUNTS.md` |
| `counts_are_work` | `--counts-are-work` | Off unless asked for, and refused without `stock_counts` and `staff_roster`. **A count takes hours.** Somebody counts 150 to 600 pairs an hour, and a shop with paid staff owes them for it on payday (`staff/count/` in `postings`). In a shop without staff the owner does it, and nobody is paid. An odd size that is looked up in passing costs nothing. **A count can be wrong.** Of 100 sizes that are counted, 0.5 to 3.5 are written down wrong, mostly by one pair and more often too few than too many. An empty shelf is counted right, and no row says that a count was wrong. **One owner in three has every size of the best-selling fifth of the shoes counted once a week,** on a fixed evening. What was drawn is in the manifest under `resolved` (`counts_are_work`). Every width is an assumption around what a founder said, and none comes from a real store. More in `ml/docs/world/COUNTS-ARE-WORK.md` |
| `writes_off` | `--writes-off` | Off unless asked for, and refused without `shrinkage`. **Somebody who breaks a pair takes it off the stock record at once and types in why.** Three shops in ten never do. The others do it with 30 to 95 of 100 broken pairs, each with a share of its own. The change is in `adjustments` like any other, and the reason in `write_offs`. Without it a broken pair and a stolen one leave the same trace: none, until a count. How many pairs break or are stolen does not change. What the shop drew is in the manifest under `resolved`. Every number is our assumption. More in `ml/docs/world/BROKEN-PAIRS.md` |
| `wrong_rings` | `--wrong-rings` | Off unless asked for. Now and then a pair is rung up as another size or colour of the same shoe, because somebody scanned the wrong box or touched the wrong line. Without it the till always knows what went out of the door. **The books then have what was rung up:** the row in `sales`, its price and its markdown, which the shopper pays, and the stock record goes down for that one. The shelf goes down for what was really bought. So one mistake makes two records wrong, one unit too many and one too few, until somebody counts. The till may say that there was none left, and then the record goes below zero. **If the item comes back,** the return has the variant and the money of the sale, the record of that one goes up again, and the shelf gets what was really bought. Who asks for another size (`exchanges`) goes by what they have at home. A sale that is keyed in late can be wrong as well: they paid the price of the day they bought it, and the record of the wrong one goes down on the day of the entry. In 25 of 100 stores it never happens. No row of the store says for which sales it did: that is in the hidden table `wrong_rings`, and the share of the store's sales is in the manifest under `resolved` (`wrong_rings`). Nobody rings up another style or a shoe that is not on sale yet, and nobody notices while the shopper is still there. Every number is an assumption, and none comes from a real store. More in `ml/docs/world/WRONG-RINGS.md` |
| `wrong_boxes` | `--wrong-boxes` | Off unless asked for, and refused without `stock_counts` and `costs_of_sales`. Now and then a pair goes back into the box of the size beside it. By its boxes the shop then has one pair less of the one size and one more of the other. Nobody writes that down, and the record knows of neither until somebody counts. No unit is lost by it. It can happen after everybody who asked for something and got an answer, also when they come back for another size or for a markdown, and not after those who only try something on or leave without asking. In 10 of 100 stores it never happens, and with clothes it is less than a third as often. **The first day:** a shop that exists already has done this since it last counted everything, and has lost a unit now and then, so what its record says on the first day is wrong for some sizes. What is really there stays as it was drawn. A new opening begins with a record that is right. When a shop counted last is the owner's habit of `stock_counts`, and which shops are new is drawn by `costs_of_sales`, so it needs both. Without shrinkage (`--no-shrinkage`, or a store where `store_operation_rules` says so) nothing has vanished before the first day either. **The money:** with `owner_pay` the bank holds money for shelves with less than 20 weeks of goods, and that goes by the record, which is all an owner knows. Whose record says too much opens with less in the bank. **No row of the store says any of it:** `opening_stock` has what the record says and `opening_balances`, which is hidden, what is there. Which pair went into which box is in the hidden table `wrong_boxes`, and the store's share is in the manifest under `resolved` (`wrong_boxes`). Nobody gets the wrong size home, and no box is put on the wrong shelf. Every number is an assumption, and none comes from a real store. More in `ml/docs/world/WRONG-BOXES.md` |
| `costs_of_sales` | `--costs-of-sales` | Off unless asked for, and refused without `fixed_costs`. Without it rent and wages are shares of what the owner hopes to keep, and the middle shop paid about a quarter of all it sold for rent, which no shop can. With it both are shares of what a shop sells: rent mostly 5 to 12 of 100 dollars and staff mostly 15 to 25, with one shop in twenty drawn outside. **Both founders named the two ranges.** A shop that exists already pays a rent that fits what a shop like it sells, because its lease was signed long ago. The owner of a new opening signed for what they hope to sell, which can be far too much, and each run draws how many shops are new openings, 1 to 3 in 10 (the founders said mostly existing shops; the share is an assumption). Staff fits what a shop like it sells in both. One owner in ten owns the building, and in one shop in ten only the family works. Only the rent and the wages change, and everything that goes by them takes the new ones: the money kept back in the bank, the owner's pay (`owner_pay`) and what an owner in trouble tries (`rescues`). The loan of `other_costs` still goes by what the owner hopes to keep. A finished shop can still be outside the ranges, because one sells more of what it is asked for than the usual shop and another less. **A store shows its rent and wages in its books as before. Which shops are new openings is hidden** (the manifest). The rent of a shop that exists already now follows its true number of visits, so it says more about how busy the shop is than before, and it is in no feature a model is given. A new opening differs from the others only by its rent, but for a run with `new_openings` |
| `new_openings` | `--new-openings` | Off unless asked for, and refused without `costs_of_sales`, which draws the shops that are new. Without it all else is the same for both kinds: a new shop is known to everybody on its first day, and its owner knows as much of its sales as any other. **A new opening:** 30 to 100 of 100 people come on the first day, of those who will come once the shop is known, and a few more each day until all do after 90 to 540 days. Its owner buys the opening stock with half the eye for what sells (`eye`). With `owner_pay` the bank holds their cushion and nothing for the shelves, without the 1.7 times of the weeks after the holidays. Three in ten take a pay from the first month and the others wait for 60 to 365 days, and nobody takes home what is over in the first 365. **A shop that exists already:** its owner has seen how many come, so of a guess of twice as many 1.27 times is left (`traffic_guess`). As many come to it as without the setting. Everything that goes by what the owner knows takes the new habits: the opening stock, the rent and the wages, the opening cash and the later buys. Without `catalog_habits` no owner has a guess or an eye of their own and only the rest happens, and without `owner_pay` (or with `--no-buying`) nothing of the money. **With `smallest_shop` or `largest_shop`** what a shop is made to sell counts once it is known, so a new one can sell less than the line in its first year. With `shop_sizes` every place of a run keeps the shop it has without the setting. Without `shop_sizes` the number of styles goes by the owner's guess and the average price with it, so a shop close to a line can fall on the other side of it, and its place gets another shop (2 of the first 128 places of seed 42). **What a store shows and what is hidden:** its records show sales that grow in the first months, the money in the bank and months without an `owner` line, as those of a real new shop would, and no column, line or name says that it is new. Which shops are, how many know them on a day, and what the owner drew are in the manifest under `resolved`, **are hidden truth and must never be a feature of a model.** Every number is an assumption (Ishnoor's world lane), and none comes from a real store. More in `ml/docs/world/NEW-OPENINGS.md` |
| `smallest_shop` | `--smallest-shop` | Off unless asked for. Without it a third of the stores are made to sell less than a real storefront needs. With it a shop that is made to sell less than about 120,000 US dollars a year is drawn again as another shop, until one is large enough. It is not lifted to the line. Each run draws its own line between 100,000 and 140,000 dollars. **Both founders named the 120,000, and the range around it is an assumption.** What counts is what a shop is made to sell before its first day: its visits, how many of them ask for something and the average list price of the range it opens with, times 0.7, because about that much of what is asked for is sold. With `fits_its_sales` it is times 0.5, which is what shops with the rebuilt settings really sell. A shop that later sells less, or closes, stays in. **A shop that was drawn again has a number of its own:** the one in place 7 of the run becomes `store-1000007`, or `store-2000007` if that one is too small as well. That number is in every table and is `index` in the manifest. The place and the lines are there under `resolved` (`shop_limits`), and no record of the store has them. A shop within the lines is, to the row, the one it is without the setting. It does not go by the length of the run, but it does go by the first day and the settings of the range. The middle shop becomes about twice as large, so a run takes longer. More in `ml/docs/world/SHOP-LIMITS.md` |
| `largest_shop` | `--largest-shop` | Off unless asked for. The same at the other end: a shop that is made to sell more than 3 to 5 million US dollars a year is drawn again. Each run draws its own line between the two. **Both founders named the two.** It works with or without `smallest_shop` |
| `stock_multiplier` | Only in code | Multiplies the opening stock, to ask how the same shoppers would have met another shelf |
| `stock_is_bought` | `--stock-is-bought` | With `stock_multiplier`: the shop paid for the stock it has. What is more than the stock as drawn comes out of the opening cash at cost, and what is less stays in the bank, so two runs of one shop begin with the same wealth. The bank can begin below nothing: that shop could not have bought so much. Off, more stock is a gift. The manifest has the amount under `resolved` (`stock_is_bought_cents`) |
| `carry_over` | `--carry-over` | Off unless asked for, and refused without `core_styles`, which says which shoe has a season. A seasonal shoe is last year's model when its season comes back: it is wanted a part of what it was the season before, and less again the year after. Without it every season is like the first. Each item draws its part: 0.75 to 1 for a classic, 0.1 to 0.6 for any other, and 10 to 70 in 100 seasonal items of a shop are classics. Core shoes lose nothing, and a fad fades by the day as without it. How many people want something stays the same: they ask for other shoes. With `goods` an item has the larger of the two losses by age and never both, and fewer people ask at all. The owner reckons with 40 to 100% of the season before for every shoe that comes back, and does not know which are classics. Nobody has measured it for shoes, and every number is our assumption (`docs/world/CARRY-OVER.md`) |
| `next_versions` | `--next-versions` | Off unless asked for, and refused without `core_styles` and `collections`. Some core shoes that a collection brings (0 to 60 in 100, one share per shop) are the next version of a core shoe that the shop has from the same brand. The old one is wanted 0.25 to 0.75 as much from that day on, for good. The owner is not told and sees it in the sales. Every number is our assumption (`docs/world/CARRY-OVER.md`) |
| `buying` | `--no-buying` | The owner at work. Without it nothing is ordered, delivered, counted or discounted |
| `buying_rule` | `--buying-rule last_month` or `weeks_of_stock` | Who decides how much to reorder of what already sells. `owner` unless asked otherwise: the rules under [The owner](#the-owner). The other two are simple rules to compare it with. First buys of a launch, counts and markdowns are the owner's under all three |
| `markdowns` | `--no-markdowns` | Lower prices for stock that does not sell |
| `campaigns` | `--no-campaigns` | Offers that last a few days |
| `stock_aware_buying` | `--no-stock-aware-buying` | The owner works out how fast something sells from the days it was in stock, and not from all 28 days |
| `adaptive_buying` | `--no-adaptive-buying` | The owner keeps more of what sells: a longer wait to plan for, a few units extra, and a review at least once a week for the fastest items. Off, the older and leaner rule is used for everything |
| `seen_wait_buying` | `--no-seen-wait-buying` | The owner plans for the wait it has seen from a supplier so far, and not for 1.3 times the promised wait. It only matters while `adaptive_buying` is on, because the older rule never looks at it |
| `wait_floor` | `--no-wait-floor` | The owner never plans for a wait shorter than 1.3 times the promise, also when the boxes so far came on time. Off, the promise itself is the least. It only matters while `adaptive_buying` and `seen_wait_buying` are on |
| `flexible_launch` | `--flexible-launch` | Off unless asked for. The first buy of a launch starts with the least the supplier sells of each size. More packs follow with the money that is left. Off, each size is bought in full or not at all, so an owner with too little money for the full amount never starts. This is an assumption about owners. Without an owner (`--no-buying`) it does nothing |
| `partial_refills` | `--partial-refills` | Off unless asked for. When the free money does not cover a whole refill, the owner orders as many whole packs as it does cover, if the supplier sells that few. The item is still on the hidden list of orders put off, because not all of it was bought. Off, nothing of that refill is ordered. This is an assumption about owners. The two simple rules of `buying_rule` do not use it for their refills. Without an owner (`--no-buying`) it does nothing |
| `sold_is_established` | `--sold-is-established` | Off unless asked for. An item with a recorded sale counts as one that sells. This is a correction. Off, an item launched during the run whose last sale was on its launch day counts as never sold, and once that sale is 28 days old it is not ordered again. Without an owner (`--no-buying`) it does nothing |
| `split_packs` | `--no-split-packs` | Suppliers split their packs for a small shop, so that one pack is never more than suits its opening stock and its cash. Off, a pack is 1, 6 or 12 for every store |
| `cartons` | `--cartons` | Off unless asked for. A supplier also sells each style and colour in cartons that hold all its sizes in a fixed mix. When the owner is about to order two or more of those sizes, they take the cheapest carton quote they can afford that covers the units, but only when it costs no more than the orders it replaces. That is rare: 15 times in a year over the 32 stores of seed 42, against 35,974 order lines, in a run with only this setting on. With the thirteen settings proposed for training, the four seeds have at least 14 to 19 cartons each (seed 42 has 37,146 order lines). Without an owner (`--no-buying`) it does nothing |
| `supplier_bills` | `--supplier-bills` | Off unless asked for. Each delivery comes with a bill of its supplier's own, and now and then that bill is too high: a unit too many or a price too high. The owner pays only the part that is right. The rest stays owed until the supplier gives a credit, which may never come. With `supplier_habits` a bill can also be too low, and a credit can be for a part of the mistake. Off, every bill is for what came at the price agreed. Without an owner (`--no-buying`) it does nothing |
| `pays_by_record` | `--pays-by-record` | Off unless asked for, and it needs `supplier_bills`: without it there is no bill to compare and nothing changes. The owner pays by the bill and by the units that someone typed in, and no longer by what really came, which nobody in the store knows. What a bill asks above the record is held back. If the supplier was right, the rest is paid later and the item is counted, which puts the record right. A bill for less than the record is paid as it is. Off, the owner always pays for exactly what came, also when the record keeps another number |
| `returns` | `--no-returns` | Shoppers bring items back and get their money back |
| `shrinkage` | `--no-shrinkage` | Units vanish from the shelf without a record: theft and damage |
| `receipt_errors` | `--no-receipt-errors` | Now and then a delivery is typed into the stock system wrong |
| `late_entries` | `--no-late-entries` | Now and then the last sales of a day are keyed into the records on the next open day |
| `store_operation_rules` | `--store-operation-rules` | Off unless asked for. Not every store has all of the four rows above: each store gets a rule of its own for each of them. An effect that is switched off for the run is off in every store, whatever its own rule says |

## The two layers

Every run has two layers, in two folders that never share a file:

- **observed**: what the store's own systems would show. A forecast may read this folder and nothing else.
- **hidden**: the truth, which only the simulator knows. It is for checking the simulator and for scoring. Whether a model may be trained to predict hidden numbers is a decision the founders have not made yet.

`weekly.py` turns the observed layer into daily and weekly sales tables. `truth.py` turns the hidden layer into the answer key. `export.py` copies out what a model may be given. All three are in `ml/src/jambo_ml/simulate/`.

The baselines can be scored against the answer key as well as against sales: add `--score-against-demand` to `python -m jambo_ml.experiments.synthetic_baselines`. The hidden layer is read only after the last forecast is saved, and the scores go to `demand_scores.csv` next to the leaderboard. Both scores of a method use the scale and the weights of the sales before the cut-off, so the gap between them is the demand the sales do not show.

- **There is a second bar against demand.** Shelves are often empty, so sales are lower than what shoppers wanted, and a method can score better against demand by just forecasting more of everything. So `demand_scores.csv` also has the score of each method after all its forecasts are multiplied by one number, the one that makes their total equal the total wanted (`scale_to_total` and `wrmsse_scaled_to_total`, where lower is better). The lowest scaled score of any baseline is the number a model has to beat. A model that does not beat it has not shown that it knows where the unseen demand is, and not only how much there is. The number comes from the answer key, so no method may ever use it. A `demand_scores.csv` made before these columns existed is not added to: use a new folder with `--results-dir`.
- <a id="what-counting-persons-does-to-a-score"></a>**With `comes_again` a sale can come later than its demand.** The answer key counts persons. Somebody asks on day 3, comes again on day 20 and buys: the answer key has 1 on day 3 and 0 on day 20, and the sales have 0 and 1. So on day 20 there is a sale without a demand of its own day, and a daily score marks a forecast that rightly expects it as too high. A four-week score is touched only when the edge of its window falls between the two days. Who left a name comes 1 to 4 days after a box, so their sales gather right after a restock. It also means that units sold are not those who got their first choice and those who took something else. They are the requests, less those who left with nothing, plus those who then bought. Nobody has measured what this does to a score. In the world session's own trial 2,544 of 447,981 units went to people who came again.
- **They run on an export too, and should.** Give `--run` the export's folder. The forecasts are the ones its run gives, byte for byte. An export has no answer key, so to score against demand, add `--answer-key <the run it was made from>`. That run is not opened until the last forecast is saved. It is refused if its seed or its stores differ, or if a row of the export's catalog or sales is not in it.
- **A method sees each test date as it was.** Its history is what the systems had shown when the first store opened that morning, so a sale of the day before that is still to be keyed in is missing from it. The sales a forecast is scored against are complete. On an export of one moment they are what was keyed in by then.
- **The leaderboard does not say how to make a run again.** It has a fingerprint of the run or the export, and a short code for the seed. That is the same code as `made_from` in an export, so rows about runs and rows about exports of one seed can be recognised. An export made before there was a code gets "not known". The seed and the run's name are never in it. A small seed can still be found from the code by trying numbers.

### The export: what a model is given

**Give a model an export, and never the folder of a run.** In a run's folder the hidden layer, the seed and the run report lie right next to the observed tables. An export is another folder, with only what the stores' own systems had shown at one moment:

```bash
uv run python -m jambo_ml.simulate.export --run synthetic-v1-seed42-2stores-90days-20260105 --as-of 2026-03-01T00:00:00Z --out <a new folder>
```

- **What is in it:** all 13 observed tables, with the rows whose `available_at` is strictly before the moment. Without `--as-of` it is every row of the run, also sales that were keyed in after its last day. The columns are the ones named in `EXPORTED` in `export.py`. A new column stays out until someone adds it there on purpose. The table `price_list_changes` is in it too, but only when it had a row by that moment. Before that the export has no file for it and `export.json` does not name it, because an empty file would say that prices are going to rise. The same goes for `supplier_answers`, what a brand says of an order it cannot fill, `write_offs`, what a shop wrote off when it broke, `request_notes`, the notebook that some shops keep, and `advice_given`, the log of an adviser.
- **What is not in it:** the table `shifts` with all its columns (`store_id`, `event_id`, `sequence`, `at`, `available_at`, `day`, `person_id`, `starts_at` and `ends_at`), the table `supplier_offers` with all its columns (`store_id`, `event_id`, `sequence`, `at`, `available_at`, `day`, `offer_id`, `supplier_id`, `variant_id`, `units_left`, `unit_cost_cents`, `until_day` and `ordered`), the table `brand_deals` with all its columns (`store_id`, `event_id`, `sequence`, `at`, `available_at`, `day`, `supplier_id`, `kind`, `variant_id`, `units`, `credit_cents` and `agreed`), the table `passed_over` with all its columns (`store_id`, `event_id`, `sequence`, `at`, `available_at`, `day`, `instead_of`, `style_id`, `color`, `supplier_id`, `sizes`, `launch_day`, `cost_cents` and `list_price_cents`), the hidden layer, `manifest.json`, the run report, the seed, the settings and the code version. The column `run_id` is left out too, because the usual run id has the seed in it. The command prints which run the export came from, and the export does not say. A path that gives the run away is refused, because a model can see the whole path of what it is given. The run's name, its id, the first 8 characters of its fingerprint and a seed of 8 digits or more may not be in the export's folder name or in any folder above it. Neither may `seed42` when 42 is the seed. A short seed by itself and the word "seed" are only refused in the last folder, because higher up they can be there by accident.
- **What is refused:** a run in which any store had `adviser="all-requests"`. That adviser is told of every request that was not met, and the size of the store's orders gives it away. The run's manifest says so under `diagnostic`, and a run of older code is known by the settings of its stores.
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

One line on the till. It says what was sold, never what was first asked for. With `wrong_rings` it now and then says another size or colour than the one that was sold, and no column says so. A sale that was keyed in late has the day and time it was made, and a later `available_at`. It takes its number at that later moment and not before, so the rows are in the order they reached the records, and at no moment do the numbers skip a sale that still has to be keyed in.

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

A change someone made to the stock record, for example after counting the shelf. With `level_shelves` also the row that sets an item to 0 when its leftovers leave the store. The books have a line of the kind `clearing` for the same item and day, when it brought money.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The date on the store's own calendar | To find rows |
| `variant_id` | The variant | To find rows |
| `delta_units` | Units added to the record, or taken off. 0 means the count agreed with the record | Yes |

#### `catalog`

One row per variant the store carries, written at the first opening. Launches still to come are listed too, because a store knows what it has planned. With `collections`, a style the store hears of during the run gets its rows at the opening of that day (or at the next opening, when the store is closed on it), so `at` and `available_at` are later for those.

**Its cost and its price are those of the day the row was written.** With `price_rises` a style can be dearer later, and the catalog row then stays as it is. Whoever needs the cost or the list price of another day asks `on_the_list` in `weekly.py`, or reads `price_list_changes`. No feature of a forecast goes by a price from here, and a test sees to that.

| Column | What it means | May a model see it? |
|---|---|---|
| `variant_id` | One style in one colour and one size | To find rows |
| `style_id` | The style. The same id in two stores is not the same product: `style-7` in one store has nothing to do with `style-7` in another, so never use it as a feature across stores. (Until Ishnoor's `e9d8ea3` the generator gave one style number the same trend in every store. Runs made before it still have that) | To find rows |
| `color` | The colour | To find rows |
| `size` | The label on the box, for example 8 or M | Not on the list |
| `size_index` | The size's place in the size run, smallest first. Sort by this, because labels do not sort: "10" comes before "8" | Not on the list |
| `supplier_id` | Who the store buys it from | Not on the list |
| `launch_day` | The first day it could be sold | Not on the list |
| `cost_cents` | What the store pays for one unit on the day of the row | Not on the list |
| `list_price_cents` | The price before any discount on the day of the row | Not on the list |

#### `opening_stock`

What the record said when the store first opened in the run. Each row shares its `event_id` with the same variant's catalog row. A variant that is listed later (`collections`) has no row here. It starts with nothing. With `wrong_boxes` the record of a shop that exists already is wrong here for some sizes, and no column says so.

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
| `received_units` | Units that were typed into the stock system for this delivery. Usually what arrived, now and then one or two off, or up to six with `record_habits` (the true number is hidden). It can be 0 when the supplier only cancels, and also when one unit came and 0 was typed in (61 to 199 deliveries in a run of 32 stores) | Not on the list |
| `cancelled_units` | Units of the order that will never come | Not on the list |

#### `price_changes`

A new price at the till, from that morning until the next change. A variant without a row sells at the list price of its first day on sale. **The tag of a shoe on sale is only here.** With `price_rises` it can stay behind the list in `price_list_changes`: a shoe that is sold at less keeps its old full price until the discount ends, and a dropped one for good. `discount_bps` is then a share of the old full price.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The first day of the new price | To find rows |
| `variant_id` | The variant | To find rows |
| `price_cents` | The new price, discount included | Not on the list |
| `discount_bps` | The discount in it, in hundredths of a percent. 0 means back to the full price | Not on the list |

#### `postings`

One line in the store's books.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day it was booked | To find rows |
| `kind` | A sale, invoice, payment, credit, refund, clearing, loan or owner. A clearing is money for leftovers that somebody bought in bulk, only with `level_shelves`, and never a sale to a shopper. A loan is money from a bank, only with `rescues` or `credit_line`, and what the store pays back are invoices and payments. Not all of those invoices are a cost, so whoever adds up what a shop costs has to look at `reference`: with `credit_line` an invoice with `bank/line-back/` is only money that goes back, and with `rescues` most of an invoice with `bank/new-loan/` is. What all invoices for such a loan come to over the loan itself is its interest. An owner line is money that the owner took out of the shop, only with `owner_pay`. It leaves the bank, and it is no cost of the shop and no payment of a bill. A refund is posted on the evening an item comes back. A credit takes a mistake off a supplier's bill and only happens with `supplier_bills`. An invoice is what the bill says, which with that setting can be more than what came, and with `supplier_habits` also less. With `rescues`, an owner who tries to win shoppers back gets an invoice for it every 30 days, with `events/win-back` in `reference` | Not on the list |
| `reference` | The sale, the invoice, the clearing or the loan it is about. For an owner line `owner/pay/` or `owner/home/` with the day: their pay, or what was over | Never |
| `cents` | The amount | Not on the list |
| `due_day` | The last day to pay. Only an invoice has one. It is the day on the bill and never changes: when a landlord or a supplier gives the owner more time (`ask for time`, with `rescues`), the payment comes later and no row says why | Not on the list |

#### `cash`

The store's money at the end of each day.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The date on the store's own calendar | To find rows |
| `cash_cents` | Money in the bank | Not on the list |
| `payable_cents` | All unpaid bills together, due or not. With `supplier_bills` this includes the part of a bill the owner disputes | Not on the list |

#### `returns`

One item a shopper brought back.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day it came back | To find rows |
| `sale_id` | The sale it undoes: the `event_id` of a row in the sales table | Never |
| `variant_id` | What came back, which is the variant on the row of the sale | To find rows |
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

#### `supplier_answers`

What a supplier said when it refused an order: from which day there is more, or that there never will be. One row per refused order, on the morning that the owner is told. Only with `supplier_stock`: a run without such a row has no file for this table. The owner acts on these rows and knows nothing else about what a supplier has.

A row has the `event_id` and the `sequence` of the row in `receipts` that takes the order off. The two are one piece of news, and without this table no number is missing. **It is in the export since 2 January 2027,** when Shaurya decided that Jambo may see what a brand answers. In life it is usually an email and in no till system, so a real shop has to pass it on. It is on no list of features yet.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day of the answer | Not on the list |
| `order_id` | The order that was refused | Never |
| `variant_id` | What was ordered | Not on the list |
| `more_from_day` | The first day on which the supplier has more of it. Empty when the shoe is not made any more, in any size. The day of the order itself when the supplier has this size and refused the carton because of another one. With `seasonal_sells_out` it can be the day after the shoe's season | Not on the list |

#### `price_list_changes`

A line of a brand's new price list: what a variant costs the store from this day on, and its new full price. One row per variant, at the opening of the day on which the new list is good, also when the store is closed that day. Only with `price_rises`: a run without such a row has no file for this table. Nothing says beforehand that a new list is coming.

A variant that is listed on that day or later has the new amounts in its `catalog` row and no row here. **It is the brand's list and not the tag.** What a shoe on sale really costs a shopper is in `price_changes`, which has a row on the day its tag moves. That can be later, or never.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The first day of the new amounts | To find rows |
| `variant_id` | The variant | To find rows |
| `cost_cents` | What the store pays for one unit that it orders from this day on. It is there also when only the price is new | Not on the list |
| `list_price_cents` | The full price on the new list. It is there also when only the cost is new | Not on the list |

#### `write_offs`

Units that somebody took off the stock record when they broke, and the reason they typed in. Only with `writes_off`, and only in the shops that do it. **No row does not mean that nothing broke,** and a pair that is missing without a row was not always stolen. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day on which it broke and was typed in | Not on the list |
| `adjustment_id` | The `event_id` of the change in `adjustments` | To find rows |
| `variant_id` | The variant | To find rows |
| `units` | How many were taken off. Never more than the record had | Not on the list |
| `reason` | `damage` | Not on the list |

#### `request_notes`

A line in the shop's notebook: somebody asked for this and did not get it. Only with `owner_hears`, and only in the shops that keep a notebook, about one in four. It has a part of those who asked, a smaller part on busy days, and now and then the size beside the right one. **No note does not mean that nobody asked.** `event_id` only counts the notes and leads to no shopper. A line is there from closing time on.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day on which they asked | Not on the list |
| `variant_id` | What was written down. Not always what was wanted | Not on the list |

#### `advice_given`

The adviser's own log, with the setting `adviser`: one suggestion on one evening, and what the owner did with it. It is in no till system. What the owner orders without it is in `purchase_orders`. **A skipped suggestion says nothing about whether it was good.**

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The evening | Not on the list |
| `variant_id` | What it is about | Not on the list |
| `units` | How many it suggests. 0: do not buy this | Not on the list |
| `why` | `will run out` or `enough for months` | Not on the list |
| `answer` | `approve`, `edit`, `put off` or `skip` | Not on the list |
| `ordered` | What the owner then wanted to order. A brand or the bank can still stop it | Not on the list |

#### `shifts`

Some hours that somebody was on the floor, from the shop's own schedule. It says who was there and not who was planned, so somebody who was ill has no row. Somebody who left for some hours has two rows for the day. Only with `staff_roster`: a run without it has no file for this table. No export has it, because nobody has decided whether Jambo would be told.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day | To find rows |
| `person_id` | `owner`, a number for each employee, or `stand-in` for somebody who opens the door when the owner is away and nobody else is there | Not on the list |
| `starts_at` | When they began, in UTC | Not on the list |
| `ends_at` | When they were done, in UTC | Not on the list |

#### `supplier_offers`

One size of a closeout as a shop was offered it, once, at closing time of the day it first saw it. Only with `closeouts`: a run without such a row has no file for this table. **The whole table is left out of an export,** because an offer is an email or a call and in no till system. What was taken is in `purchase_orders` as well.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day the owner saw it and decided | Not on the list |
| `offer_id` | The offer. Its sizes share it | Never |
| `supplier_id` | The brand | Not on the list |
| `variant_id` | The shoe and size | Not on the list |
| `units_left` | How many pairs of it this shop could have | Not on the list |
| `unit_cost_cents` | What one costs in the offer | Not on the list |
| `until_day` | The last day of the offer | Not on the list |
| `ordered` | How many the owner took, 0 for a refusal | Not on the list |

#### `brand_deals`

One size of a shoe that the owner asked a brand to take back, at closing time of the evening they asked, with the answer. Only with `brand_swaps`: a run without such a row has no file for this table. **The whole table is left out of an export,** because it is an email or a call and in no till system. What went back is a row in `adjustments` the next morning, and what came off a later bill is a credit in `postings`.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The evening the owner asked | Not on the list |
| `supplier_id` | The brand | Not on the list |
| `kind` | `swap`, for a credit on new orders, or `return`, for a credit less a fee | Not on the list |
| `variant_id` | The shoe and size | Not on the list |
| `units` | Pairs on the record that evening. What really went back can be fewer or more | Not on the list |
| `credit_cents` | What the brand gives for each pair | Not on the list |
| `agreed` | Whether the brand takes it | Not on the list |

#### `passed_over`

One shoe in one colour that a brand showed for a later season and that the owner did not take, written down on the day on which they list what they did take. It never comes to the shop. Only with `line_sheets`: a run without such a row has no file for this table. **The whole table is left out of an export,** because what a rep shows is on paper

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day the owner saw it | Not on the list |
| `instead_of` | The style that was taken for the same place in the range | Not on the list |
| `style_id` | The style | Never |
| `color` | The colour | Not on the list |
| `supplier_id` | The brand | Not on the list |
| `sizes` | How many sizes it comes in | Not on the list |
| `launch_day` | The first day it could have been sold | Not on the list |
| `cost_cents` | What a pair costs | Not on the list |
| `list_price_cents` | What the shop would have asked for it | Not on the list |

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

What one shopper asked for and how it ended. Every request has exactly one row. With `on_the_wall` it is not always what they came for: see `not_on_the_wall`. With `comes_again` a shopper can be here more than once: an `event_id` that ends in `/again-1`, `/again-2` or `/again-3` is somebody who asks again for what was gone. With `baskets` an `event_id` that ends in `/2` is the second thing that the same person asked for on the same visit. With `on_the_wall` it can be the only thing they asked for. Leave the first kind of rows out to count what was wanted, and both kinds to count people by their first wish. With `exchanges` an `event_id` that ends in `/exchange` is somebody who brought something back and asks for another size of it. Leave those out as well, but for the demand of a size on a day. When a row that asks again ends in a sale, that sale is on a later day than the demand it belongs to.

| Column | What it means | May a model see it? |
|---|---|---|
| `first_choice` | The variant the shopper asked for first. With `runs_small` it can be the size beside their own, because that is the one that fits | Never |
| `alternatives` | What else the shopper would have taken, best first | Never |
| `fulfilled_variant` | What the shopper took home. Empty if they left with nothing. With `wrong_rings` the line on the till can say another one | Never |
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
| `cause` | The true reason: a recount, `cleared` for leftovers that left the store, or `written off` for a pair that broke | Never |

#### `traffic`

How many people came in. Most real stores have no door counter, so this is hidden.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The date on the store's own calendar | Never |
| `visits` | Everyone who came in | Never |
| `requests` | Those who asked for something | Never |

#### `opening_balances`

What was really on the shelf before the first shopper. It has the same variants as `opening_stock`. The numbers are the same too, except with `wrong_boxes`: there they can differ in a shop that exists already.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The run's first day | Never |
| `variant_id` | The variant | Never |
| `physical_units` | Units really there | Never |

#### `delivery_plans`

What a supplier will really do about an order. It is written when the order is placed, so it is about the future. Some rows are about days after the run ended. With `late_patience` it is what will really happen, so an order the owner cancels ends there (`owner_cancellations`).

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day the order was placed | Never |
| `order_id` | The order | Never |
| `delivery_id` | The delivery to come | Never |
| `arrives_day` | When it will really come | Never |
| `units_to_receive` | Units that will come | Never |
| `units_to_cancel` | Units that never will | Never |

#### `deferred_orders`

One variant the owner wanted to order on an evening and put off, because the store's free money did not cover it. Money is the only reason here: what was too small an order for the brand (`smallest_order`) is in `orders_too_small`. If the owner still wants it the next evening and still cannot pay, there is another row. The store's own records only show orders that were placed. A refill that costs more than all the money in the bank is not in here: the buying rule drops it without a word.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day after whose close the owner put it off | Never |
| `variant_id` | The variant the owner wanted to order | Never |

#### `return_reasons`

Why a returned item could or could not be sold again.

| Column | What it means | May a model see it? |
|---|---|---|
| `variant_id` | What really came back, also when it was rung up as something else (`wrong_rings`) | Never |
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
| `variant_id` | What was really sold, also when it was rung up as something else (`wrong_rings`) | Never |
| `observed_event_id` | The row of the sales table this explains | Never |
| `cause` | Connection down or written on paper | Never |

#### `range_drops`

Which item the owner dropped from the range on which evening, with the setting `range_drops`, or with `rescues` when an owner in trouble makes the range smaller. From that evening on it is never ordered again. An item is dropped once at most. This table has a file only in a run with at least one such row, so that a run without the setting keeps the files and the fingerprint it always had. The run's `manifest.json` lists the files it has.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day after whose close the owner dropped it, on the store's own calendar | Never |
| `style_id` | The style | Never |
| `color` | The colour of it that was dropped, in all its sizes | Never |

#### `owner_cancellations`

An order that the owner, and not the supplier, ends because it is too late, with the setting `late_patience`. The row is written on the evening of the order, like the row of `delivery_plans` that it cuts short, so it is about the future. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day of the order | Never |
| `order_id` | The order | Never |
| `delivery_id` | The row of `receipts` with the cancelled units | Never |
| `cancels_day` | The last day the owner waits | Never |
| `units` | The units cancelled | Never |
| `supplier_units` | How many of those the supplier would still have sent | Never |
| `supplier_day` | The day of the supplier's last word on the order, if the owner had waited | Never |

#### `clearances`

What was left of one variant of a dropped item and left the store in one go, with the setting `level_shelves`. It happens at the opening, before the first shopper. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day it left, on the store's own calendar | Never |
| `variant_id` | The variant | Never |
| `units` | What was really there. The change in `adjustments` is what the record said, which can be another number | Never |
| `observed_event_id` | That row of `adjustments`. Empty when the record said 0 already | Never |

#### `closings`

Which store closed for good and when, with the setting `fixed_costs`: its rent or wages had stayed unpaid for as long as the landlord or the staff would wait. With `rescues` it can also be on purpose, and `rescue_steps` says so. It is the store's last evening in every table. Only a late sale of that day can still be keyed in after it, as at the end of any run. What was on its way never comes, and what the store owes stays owed. This table has a file only in a run with at least one such store.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The last day the store had, on its own calendar | Never |

#### `rescue_steps`

What an owner began or stopped on an evening to save a shop that runs out of money, with the setting `rescues`. An effort that ends by itself or is done in one evening (`loan`, `sale`, `narrow`) has no row for its end, and nor has one that the owner still goes on with. A loan that the bank refused has its row too, and then the books have no line of the kind `loan`. `ask for time` and `win back` have no rows, because nobody can begin them yet, and `own pay` has some only with `owner_pay`. **A store that closed on purpose** has `close` twice: it `begins` with the last sale and `ends` on the day that is also in `closings`. A store in `closings` without that second row closed because its bills stayed unpaid. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day after whose close the owner decided it, on the store's own calendar. It holds from the next morning on | Never |
| `effort` | What they tried: `own pay`, `loan`, `sale`, `freeze`, `clear`, `narrow`, `light season`, `ask for time`, `win back` or `close`. With `owner_leaves` also `retires` and `illness`, when the shop closes and money is not the reason | Never |
| `step` | `begins` or `ends`. A loan that the bank refused begins too: the books have no line of the kind `loan` that evening | Never |

#### `shopper_kinds`

What kind of shopper made each request, with the setting `shopper_types`: `usual`, `bargain`, `exact`, `easy` or `returner`. One row for every request, with the same `event_id` as in `outcomes`. This table has a file only in a run with the setting.

| Column | What it means | May a model see it? |
|---|---|---|
| `kind` | The kind | Never |

#### `tried_on`

A visitor who only tried something on and left, with the setting `shopper_types`. It is no request, whether or not the item was on the shelf, and `traffic` counts them among the visits. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day, on the store's own calendar | Never |
| `visit_id` | The visit | Never |
| `tried_at` | When they came in, in UTC. `at` is the closing time, when the day is counted | Never |
| `variant_id` | What they tried on. It is on offer, and may be out of stock | Never |

#### `stayed_home`

Who did not come on a day because the store had let shoppers down lately, with the setting `lost_shoppers`. One row for every day of every store, also with zeros. These people are in no other table: `traffic` counts those who came, and `outcomes` those of them who asked. This table has a file only in a run with the setting.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day, on the store's own calendar | Never |
| `visits` | Everyone who stayed at home, also those who would only have looked | Never |
| `requests` | Those of them who would have asked for something | Never |

#### `won_back`

How many people came to a store on a day only because its owner had tried to win shoppers back, with messages and small events (`win back`, with the setting `rescues`). One row for each day on which at least one such person came. They shop like everybody else, so `traffic` and `outcomes` have them too, and their visits have `won` in the name. Whoever compares two buying rules takes them off again. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day, on the store's own calendar | Never |
| `visits` | Everyone who came for it, also those who only looked | Never |
| `requests` | Those of them who asked for something | Never |

#### `lasting_losses`

The day from which fewer people come to a store, with the setting `lasting_loss`: how many of them stay away once it is complete (`share_lost`), how many days it takes to get there (`sets_in_days`) and when they start to come back (`ends_day`, empty for never). One row at most for each store, and a file only when a run has one. A loss that begins after the run is not in it, but in the manifest.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day it begins, on the store's own calendar | Never |
| `share_lost` | The share of the usual visitors who stay away once it is complete | Never |
| `sets_in_days` | How many days that takes. 0: all of it on the first day | Never |
| `ends_day` | When they start to come back. Empty: never | Never |

#### `waiting_shoppers`

Somebody who would have asked for something at the full price and went home to wait for a markdown, with the setting `patient_shoppers`. It is no request and no missed demand. On that day `traffic` does not count them and `outcomes` does not have them. Whoever comes back is in both on the day they come, and the `event_id` of that request is the day, `waited` and the visit they waited since. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day they went home, on the store's own calendar. `at` is the closing time, when the day is counted | Never |
| `visit_id` | The visit it would have been. With `on_the_wall` it can be in `not_on_the_wall` too | Never |
| `variant_id` | What they want. It was on sale at the full price, and may have been out of stock | Never |
| `came_back_day` | The day they came back for it. Empty: they did not while the run lasted. A longer run can have a day here where a shorter one has none | Never |

#### `unspoken_wishes`

A second thing that a shopper would have asked for, had they got the first, with the setting `baskets`. They left, so nobody asked. It is in no row of `outcomes` and in no count of demand. It is what an empty shelf cost on top of the first sale. With `on_the_wall` it is what they wanted, there or not, and it can also be a thing that is in what they asked for instead of the first. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `first_choice` | What they would have asked for | Never |
| `alternatives` | What they would also have taken, best first | Never |

#### `not_on_the_wall`

A wish for a shoe that was there in no size at the opening, and that was not asked for, with the setting `on_the_wall`. `event_id` is the id of the request, or the one it would have had. An `event_id` that ends in `/2` is a second wish (`baskets`), and it is here only when its turn came. Who asked for the missing shoe by its name has no row, and nor has anybody who came back that day. The answer key counts every wish here for what was wanted, but for one kind: who saw another shoe and went home to wait for a markdown of it is in `waiting_shoppers` and no demand of that day. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `wanted` | The variant they would have asked for | Never |
| `asked_for` | The variant they asked for instead. Empty: they left without a word of it | Never |

#### `walked_out`

Somebody who wanted something and left, and not because it was gone. It was in the building and nobody found it (`stock_costs`). Who left because nobody on the floor had time is in `not_served`. They have no row in the outcomes. **It is never a loss for want of stock**: more stock would not have helped.

| Column | What it means | May a model see it? |
|---|---|---|
| `wanted` | The variant they would have asked for | Never |
| `was_there` | Whether the store had one that morning | Never |
| `why` | `not found` | Never |

#### `wrong_rings`

A sale that was rung up as another size or colour of the shoe, with the setting `wrong_rings`. `event_id` is the id of the request, and `at` is when the sale was made, also when it was keyed in later. Whoever compares sales with what shoppers asked for or took home has to go by this table: without it a sale of this kind looks like a second choice. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `bought` | The variant that left the shelf | Never |
| `rung_up` | The variant on the line of the till | Never |
| `observed_event_id` | The row of the sales table this explains | Never |

#### `wrong_boxes`

A pair that went into the box of another size when somebody had tried it on, with the setting `wrong_boxes`. `event_id` is the id of the request, and `at` is when it was made. From then on the shelf has one unit less of `pair` and one more of `box`, by the boxes, which is how a shop and this simulator count. What went wrong before the first day has no row: it is the difference between `opening_stock` and `opening_balances`. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `pair` | The variant that was put away | Never |
| `box` | The variant whose box it went into | Never |

#### `orders_too_small`

One variant the owner wanted on an evening and had the money for, and that waits because the brand sends nothing so small, with the setting `smallest_order`. If it is still too little the next evening, there is another row. The money comes first: what it did not cover, all of it or a part, is in `deferred_orders` for that evening and not here, also when the brand would not have sent the rest. So no variant is in both on one evening. An order ahead for a season (`season_orders`) that was too small has no row here. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day after whose close the owner put it off | Never |
| `variant_id` | The variant the owner wanted to order | Never |
| `too_small` | `sum`: all that the brand would have got that evening came to too little. `pairs`: there were too few pairs of this new style, whatever else was on the order | Never |

#### `hits_again`

One evening on which the owner decided to order a seasonal item again in the season that is on, with the setting `hits_again`. It holds for the rest of that season, so an item has one row a season at most. It is the wish and not what came of it: the owner may lack the money, wait for their ordering day or want none of some size. What was ordered and what came is in `purchase_orders` and `receipts`, and nothing there says that it was for a hit. An owner who refills every hit because they bought less for the season (`rescues`) decides nothing here. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day after whose close the owner decided it | Never |
| `style_id` | The style | Never |
| `color` | The colour of it | Never |
| `pace` | How fast it sold against the owner's own plan. 1 is by plan. The first evening that was yes, so later it can be higher. Early in a season a few pairs are enough for a high one, and the next column shows it | Never |
| `sold` | The pairs of it, all sizes together, that were sold up to that evening and that the pace goes by. They count from the first day of the season, of the run or of the style, whichever is latest | Never |
| `season_began` | The first day of the season that was on, as the owner has it. It can be before the run began | Never |

#### `not_served`

Somebody who came for something and left without asking for it, because of the staff. They are among the visits of `traffic` and not among its requests, and have no row in `outcomes`. `event_id` is the id their request would have had. Only a run with `busy_floor` can have a row.

| Column | What it means | May a model see it? |
|---|---|---|
| `wanted` | The variant they wanted first | Never |
| `why` | `nobody free`: they waited until their patience was over. The answer key counts them as demand. `not won over`: somebody helped them and they did not want it after all (`able_staff`). It does not count them | Never |
| `waited_minutes` | How long they waited | Never |
| `person_id` | Who helped them. Empty when nobody did | Never |

#### `helped`

Who helped each visitor that asked for something. `event_id` is the id of the request. Only a run with `busy_floor` has it.

| Column | What it means | May a model see it? |
|---|---|---|
| `person_id` | Who helped them | Never |
| `waited_minutes` | How long they waited first | Never |
| `rush` | How many were waiting before them, for each person on the floor. 0: nobody. 1 is the most it says | Never |
| `offered` | Whether anybody spoke of another size or style, or of a second thing. If not, they asked only for what they came for | Never |

#### `employees`

Somebody who worked in the shop. One row for each, on the first day of the run on which they are there. The shop knows who they are and when they began, and has no number for how good they are. Only a run with `staff_roster` has it.

| Column | What it means | May a model see it? |
|---|---|---|
| `person_id` | As in `shifts` | Never |
| `began` | The day they began, often long before the run. Empty for the owner and for a stand-in | Never |
| `ability` | What they can do once they know the shop: 1 is the usual seller. Empty without `able_staff` | Never |

#### `waiting_boxes`

A delivery that had to be unpacked before anybody could buy from it. `at` is when it landed and `event_id` the id of the delivery. Only a run with `boxes_wait` can have a row.

| Column | What it means | May a model see it? |
|---|---|---|
| `variant_id` | What is in it | Never |
| `units` | How many | Never |
| `booked_at_the_door` | Whether the record had them from the moment they landed. If not, from the moment below | Never |
| `on_shelf_at` | When they were on the shelf. Empty when nobody got to it before the run ended or the store closed | Never |

#### `owner_evenings`

What the owner had time for on one evening. Only a run with `owner_evenings` has it.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The day | Never |
| `away` | Why the owner was not there: `a trade show`, `a holiday` or `ill`. Empty when they were | Never |
| `minutes` | The minutes there were | Never |
| `minutes_used` | The minutes that were used. Less than there were when there was nothing left to do, or nothing that fitted | Never |
| `shoes_due` | Shoes the owner would have liked to look at | Never |
| `shoes_seen` | Shoes they did look at | Never |
| `orders_left` | Brands of which they looked at no shoe though one was due | Never |
| `tags_left` | Shoes whose price they had decided on and whose tags they did not get to | Never |
| `checks_left` | Bills that nobody laid beside what came | Never |
| `bills_left` | Bills of suppliers that were due and that nobody got to | Never |
| `counts_left` | Odd sizes that they would have had counted | Never |

#### `supplier_endings`

A supplier that has waited long enough for its money, on the evening it ends it with the shop, with the setting `supplier_ends_it`. This table has a file only in a run with at least one such row.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The evening on which it had enough, on the store's own calendar | Never |
| `supplier_id` | Which supplier | Never |
| `does` | `lets go`, `collector` or `court` | Never |
| `late_cents` | What the store owed it past its day that evening, in cents | Never |
| `court_day` | The day on which the court takes the money. Empty when it does not sue. A store that closes on that day closed because of it | Never |

#### `markdown_coins`

A shoe whose first markdown a coin decided. Only a run with `markdown_coin` has it. Each shoe has at most one row. To learn what a markdown does, compare these shoes by `cut`, and take it for how the experiment was made and never for something a shop could know.

| Column | What it means | May a model see it? |
|---|---|---|
| `day` | The evening of the coin. A new price holds from the next morning | Never |
| `style_id` | The style | Never |
| `color` | Its colour | Never |
| `markdown_bps` | The largest markdown the owner had in mind for one of its sizes, in hundredths of a percent | Never |
| `cut` | Whether the coin said to cut it. Not whether it was ever cut | Never |
| `free_on` | The day from which a shoe that kept its price may be cut. Empty for one that was cut | Never |

## Where every number comes from

**Every row here is an assumption.** No measurement of a real store is behind any range. "Assumption (world)" means Ishnoor chose it: his register is in `ml/docs/world/README.md` and the code in `ml/src/jambo_ml/simulate/world/`. "Assumption (runtime)" means it was chosen in the rest of the simulator. "Interim" means it is a stand-in until `world/` has its own version.

"One of" means each is equally likely. A range means any value in it is equally likely.

### The store

| What | Range | Source |
|---|---|---|
| Kind of store | One of clothing (XS to XL) or footwear (6 to 12) | Assumption (world), `business.py` |
| Currency and place | One of USD in New York or Los Angeles, CAD in Toronto or Vancouver | Assumption (world), `business.py` |
| Opening hours | Opens at 8 to 11, closes at 17 to 21, every day the same | Assumption (world), `business.py` |
| Expected visits per week | One of three bands: 30 to 149, 150 to 599, 600 to 2,400. Then raised where needed, so that a usual week has at least 30 to 40 requests (a number drawn per store, see `traffic_floor`) | Assumption (world), `business.py` |
| The floor under the requests, with `low_traffic_floor` | 4 to 6 requests in a usual week instead of 30 to 40, drawn per store | Assumption (runtime), `assembly.py` |
| The least a store opens with, with `cash_for_range` | The cost of 2 units of every size in its catalog (one for the shelf, one on the way). The manifest has it under `resolved` as `opening_cash_floor_cents` | Assumption (runtime, INTERIM until the world sets opening cash from the range), `assembly.py` |
| A weekend day compared with a weekday | One of the same, 0.4 to 0.95 times, or 1.1 to 3 times as busy | Assumption (world), `business.py` |
| Which sizes people want | One of flat, one peak, or two mirrored peaks. Width 0.65 to 2.2 places | Assumption (world), `business.py` |

### The products

| What | Range | Source |
|---|---|---|
| Styles and colours | 24 styles for a store that expects 200 requests a week or more, fewer for a quieter one, never under 6. 1 to 3 colours each. `--styles` sets one number for every store | Assumption (world), `catalog.py` |
| Styles, with `store_range` | 1.2 times the square root of the requests a week the store expects, times the factor of the next row, rounded. Before that factor it is 5 styles at 20 requests, 12 at 100 and 29 at 600 | Assumption (world), `catalog.py` |
| How broad a store is for its traffic, with `store_range` | A lognormal draw per store around 1 with a spread of 0.4, so about 0.45 to 2.2 for most stores | Assumption (world), `catalog.py` |
| Fewest styles, with `store_range` | 2. A guard rail that few stores should touch | Assumption (world), `catalog.py` |
| Most styles, with `store_range` | 120. A guard rail that few stores should touch | Assumption (world), `catalog.py` |
| Cost of a unit | 5 to 120 dollars | Assumption (world), `catalog.py` |
| List price | 1.35 to 3.5 times the cost | Assumption (world), `catalog.py` |
| Launch day | One of the run's first day, 1 to 180 days before it, or 1 to 60 days after it. With `steady_start` the first day in place of a day after it. The first style is always there on day one | Assumption (world), `catalog.py` |
| Collections a year, with `collections` | 0 (20% of stores), 1 (20%), 2 (25%), 4 (20%) or 6 (15%), at even steps through the year from a day drawn per store. None in the first 60 days of a run, but with `steady_start` | Assumption (world), `collections.py` |
| Styles added in a year, with `collections` | 10% to 80% of the opening number of styles, drawn per store and spread evenly over its collections | Assumption (world), `collections.py` |
| How long before a collection the store hears of it, with `collections` | 30 to 120 days, drawn per store | Assumption (world), `collections.py` |
| Sizes left out | One of 0%, 15% or 40% of the sizes. One size is always kept | Assumption (world), `catalog.py` |
| Opening units | Enough for 6 to 10 weeks of the requests the store expects, drawn per store and spread over its styles and colours. Each style and colour gets 0.4, 0.8, 1.2 or 1.6 times the usual amount. That is split by the buyer's own guess of the sizes, times 0.3 to 1.7, and rounded up or down by chance. 12% of launched variants are then set to 0. Launches still to come start at 0 | Assumption (world), `catalog.py` |
| Which styles get the opening units | In each size, half of every item's units (rounded up) stay where they are. The rest is shared out again by how wanted each style and colour is, so the opening stock tells a model something about later demand. No size gets more or fewer units, and an item with none still has none. With `--styles` this step is left out | Assumption (world), `catalog.py` |
| Supplier | One of four | Assumption (world), `catalog.py` |

### Who walks in

| What | Range | Source |
|---|---|---|
| Moments of arrival | A Poisson process: each person comes on their own, around the expected number of visits for that hour | The method is a choice of the runtime, `demand/arrivals.py`. The expected numbers are an assumption (world) |
| Time of the year | One of no effect, or a yearly wave of 10% to 65% up and down | Assumption (world), `environment.py` |
| Time of the day | No effect with 15% chance. Otherwise one peak, 10% to 90% through the day, its width 8% to 32% of the day. Drawn per weekday | Assumption (world), `environment.py` |
| The year, with `store_traffic_rules` | Instead of the row above. One of no wave, a wave that adds the same number of visits to every day, or one that multiplies each day's own number. 10% to 65% up and down, its top on any day of the year. Never below 0 | Assumption (world), `traffic.py` |
| Weekends and hours, with `store_traffic_rules` | 80% of stores keep their weekends as they are, and the rest have seven equal days. Apart from that, 80% keep their hours, and in the rest all hours are equal | Assumption (world), `traffic.py` |
| Uneven days, with `store_traffic_rules` | One of three. Plain chance. Every day busier or quieter by one draw for the whole day, around 1, with a spread of 100%, 50% or 25% (one value per store). Or now and then an open day without a single visitor, 2% to 20% of days, with the other days that much busier | Assumption (world), `traffic.py` |
| Weather | An index from -1 to 1, shared by a region for 3 days. It moves a store's visits by one of -35%, 0%, 50% or 90% of that index | Assumption (world), `scenarios.py` |
| Holidays | January 1, December 25 and 26, and July 1 (Canada) or July 4 (US). A store then has one of 0.55, 1, 1.8 or 3.5 times its visits | Assumption (world), `scenarios.py` |
| A closed day | 0.8% of days | Assumption (world), `scenarios.py` |
| A sudden shock | 2.5% of days, with one of 0.1, 2 or 6 times the visits | Assumption (world), `scenarios.py` |
| How much shoppers mind an empty shelf, with `lost_shoppers` | Not at all in one store of three. In the others 0% to 100% of those who lately left with nothing stay at home, evenly, one value per store | Assumption (world), `lost_shoppers.py` |
| How long that lasts, with `lost_shoppers` | Half of it is forgotten after 14 to 90 days, evenly, one value per store | Assumption (world), `lost_shoppers.py` |
| Who waits for a markdown, with `patient_shoppers` | Nobody in one store of three. In the others 0% to 50% of those who would pay the full price, evenly, if everything was marked down lately, and with a part of the store marked down that part of it. One value per store, as for the four rows below | Assumption (world), `patient_shoppers.py` |
| How long shoppers remember how much was marked down, with `patient_shoppers` | Half of it is forgotten after 14 to 90 days, evenly | Assumption (world), `patient_shoppers.py` |
| The longest that anybody waits, with `patient_shoppers` | 14 to 120 days, evenly. Each shopper waits for any number of days up to it | Assumption (world), `patient_shoppers.py` |
| The least that has to be off before they come, with `patient_shoppers` | 5% to 30%, evenly | Assumption (world), `patient_shoppers.py` |
| Who notices a markdown on any one day of it, with `patient_shoppers` | 5% to 50% of those who wait for that item, evenly | Assumption (world), `patient_shoppers.py` |
| Who comes again for a size that was gone, with `comes_again` | Nobody in one store of three. In the others 0% to 60% of those who left with nothing, evenly. One value per store, as for the four rows below | Assumption (world), `comes_again.py` |
| Who of them leaves a name and is called, with `comes_again` | Nobody in half of the stores. In the others 0% to 80%, evenly. Who is called comes 1 to 4 days later | Assumption (world), `comes_again.py` |
| The longest until somebody looks in again by themselves, with `comes_again` | 3 to 21 days, evenly. Each takes any number of days up to it | Assumption (world), `comes_again.py` |
| The longest that anybody still wants it, with `comes_again` | 7 to 60 days, evenly. Each shopper wants it for any number of days up to it | Assumption (world), `comes_again.py` |
| How often somebody asks again at most, with `comes_again` | 1 to 3 times, evenly | Assumption (world), `comes_again.py` |

### What shoppers want

| What | Range | Source |
|---|---|---|
| Visitors who ask for something | 5% to 65%, fixed per store | Assumption (world), `shopper.py` |
| Extra pull of a discount | One of none, or 0.2 to 4 times the discount. At 2, a 25% discount makes a product 50% more wanted | Assumption (world), `shopper.py` and `choice.py` |
| Shoppers who would take something else | One of none, or 10% to 95% per store. They accept up to three others in the same size | Assumption (world), `shopper.py` and `choice.py` |
| Shoppers who plan to return | 0% to 40% per store, after 1 to 30 days | Assumption (world), `shopper.py` |
| Which item a visitor asks for | One draw per visitor over all items in their size, each as likely as it is wanted. With `price_replay`, one draw per visitor and item instead, and the best one wins. The chances of a first choice are the same, and up to three others follow in the order of the draws | Assumption (world), `choice.py` and `docs/world/PRICE.md` |
| How wanted a style and colour is | A lognormal draw (most are ordinary, a few are far more wanted), kept between 0.05 and 15 | Assumption (world), `lifecycle.py` |
| How that changes over time | One of steady, a fad that halves every 7 to 90 days, slow growth over 7 to 90 days, or a yearly wave of 88% | Assumption (world), `lifecycle.py` |
| Trends | Every 14 days one of eight groups of styles gets a factor from 1, 1, 1, 0.2, 5 or 5, shared by a region | Assumption (world), `lifecycle.py` |
| Feeling for price | Every 91 days a region leans to cheap or dear products, from 0, 0, -0.5, 0.6 or 1 | Assumption (world), `lifecycle.py` |
| Trends, with `store_product_rules` | Half of the stores can have the trends above, and the other half never has one | Assumption (world), `product.py` |
| How styles change over time, with `store_product_rules` | One of five per store: the four kinds above equally likely, or 70% of one kind and 10% of each other | Assumption (world), `product.py` |
| Extra pull of a discount, with `store_product_rules` | One of four per store. None. The pull above. The pull above divided by 1 plus 4 times the discount, so half of it at 25% off. Or nothing below a discount of 10%, 20% or 30% and the pull above from there on. Shoppers who did not care about discounts still do not | Assumption (world), `product.py` |

### The owner

These are the numbers without `owner_habits`. With it each owner draws their own from the ranges in `ml/docs/world/OWNER-HABITS.md`: the days between reviews, the reviews skipped, the packs in a first buy, the cash kept back, the days looked back on (28 below), the wait planned for (1.3 times the promise below), the safety units (1.3 times the square root below), and everything about counts, markdowns and the depth and rhythm of campaigns. The first campaign decision then falls on day 1 to the owner's own number of days between two.

| What | Range | Source |
|---|---|---|
| Days between reviews | One of 1, 3, 7 or 14 | Assumption (world), `buying.py` |
| Reviews that are skipped | One of 0%, 10% or 35% | Assumption (world), `buying.py` |
| How much to order | Enough for the delivery time and the days between two reviews, at the pace of the last 28 days, less what is there or on order. For an item with fewer than 3 sales in 28 days the delivery time is the promised one, and nothing extra is kept. With 3 sales or more it is the wait the owner has seen from that supplier: the mean days from an order to its first box, rounded up, and never less than 1.3 times the promise (or than the promise itself, with `--no-wait-floor`). Until a first box has come it is 1.3 times the promise, rounded up. Those items also get safety units: 1.3 times the square root of the units planned so far, rounded up. An item with at least 7 sales in 28 days, and at least one for every two days in stock, is reviewed at least once a week, and at most 10% of its reviews are skipped | Assumption (world), `merchant.py`. The runtime works out the wait seen, in `assembly_back_office.py` |
| Refills with `last_month` | On every 28th evening of the run: the units sold in the last 28 days, whatever is there or on order. An item that sold nothing gets one unit then, if the record is empty and nothing is on order. Nothing on other evenings. Whole packs, at least the smallest order. Best sellers first, from the money that is free after bills, open orders and the cash kept back | A simple rule for comparison (runtime), `assembly_buying_rules.py` |
| Refills with `weeks_of_stock` | Every evening: 1.5 times the units sold in the last 28 days, rounded up and at least one unit, less what is on the record and on order. A record below zero counts as zero. Packs and money as above | The six weeks are an assumption (runtime), `assembly_buying_rules.py` |
| The pace when a variant was out of stock | The sales of the last 28 days divided by the days it was in stock, and by 7 if there were fewer. So the pace is never more than 4 times what 28 days would give. In stock means the record was above zero at the close. In the first 27 days of a run the owner counts the evenings it has seen so far (since round 14 of Dec 27; before that the pace was over 28 days, which made every item look slow in a run's first month) | Assumption (world), a stress assumption: see `docs/world/BUYING.md`. The runtime counts the days, in `assembly_back_office.py` |
| First buy of a launch | One of 1, 2 or 4 packs. With `first_buys_by_sales` it follows what the store sells of the size, and this is only for when the owner cannot tell yet. With `catalog_habits` the owner buys more or less of a shoe by what they believe of it, at most 6 times as much, and with `fair_beliefs` that is told against the average shoe and not the middle one. It goes up to a whole box, and with `nearest_box` to the nearest one. The owner may order from 14 days before the last day on which the promised delivery time still fits | Assumption (world), `buying.py` |
| Cash kept back | One of 0%, 10% or 30% | Assumption (world), `buying.py` |
| Counting the shelf | When stock has not sold for 28 days, when the record is below zero, or when an item that was selling goes quiet. Quiet means at least 3 sold in the last 28 days, now at least 3 days without a sale, and that is twice the usual time between two sales | Assumption (world), `merchant.py` |
| Rest between two counts | 28 days, unless the record is below zero | Interim assumption (runtime), `assembly_back_office.py` |
| How an owner counts, with `stock_counts` | The whole shop 0, 1, 2 or 4 times a year (7%, 50%, 36%, 7%), begun from 2 January to 28 February for 60%, 150 to 1,500 sizes a morning. Of the odd sizes, at most 1 to 20 an evening, and none for 30% of owners. Of the sizes that somebody asked for and were gone while the record had some, 20% to 100% | That most count everything once or twice a year: both founders (Dec 29). The rest: assumption (world), `stock_counts.py` |
| What a count takes, with `counts_are_work` | 150 to 600 pairs an hour. 0.5% to 3.5% of the sizes that are counted are written down wrong, 85% of those by one pair and the others by two, 60% of them too few. 35% of owners have the best-selling fifth counted once a week | Wrong 1 to 3 times in 100, and a weekly look at the best fifth: Ishnoor (Jan 1, 2027). The rest: assumption (world), `counts_are_work.py` |
| Sales rung up as another size or colour, with `wrong_rings` | None in 25% of stores. In the others 0.1% to 4% of sales, few of them near the most (even by ratio), one value per store. 70% of the mistakes are in the size and the others in the colour. 80% of the wrong sizes are one up or down, the others any size of the shoe | Assumption (world), `wrong_rings.py` |
| Pairs in the box of another size, with `wrong_boxes` | None in 10% of stores. In the others after 1% to 15% of the people who ask, half of the stores under 4%, one value per store. With clothes 0.3 times as often. Before the first day: since the last count of everything, and 156 weeks for who never counts everything, with the loss of a unit now and then by the store's own chance. The runtime takes that chance from `record_habits`, or from its own losses without it | Assumption (world), `wrong_boxes.py`. Which chance: assumption (runtime) |
| Markdowns | After 60 days without a sale: one of 0%, 15%, 25% or 40% off | Assumption (world), `merchant.py` |
| When a markdown ends | The owner accepts every one, and it lasts until the record says 0 units. With `markdown_steps` some owners also end it when a delivery is typed in | Interim assumption (runtime), `assembly_back_office.py` |
| Sizes that have to be stuck before a shoe is marked down, with `style_markdowns` | 30% to 100% of the sizes in stock, evenly, one value per store. A size that is out of stock has no say | Assumption (world), `style_markdowns.py` |
| Shoes reduced in every size, with `style_markdowns` | 50% to 100% of a store's shoes, evenly, one value per store. In the others only the stuck sizes are reduced, all by the same | Assumption (world), `style_markdowns.py` |
| Who asks when the shoe last sold and not each size, with `markdown_steps` | 8 owners in 10 | Assumption (world), `markdown_steps.py` |
| Taking more off, with `markdown_steps` | One owner in four never does. The others after 14 to 60 days without a sale at the price it has, 10% to 30% of the full price each time, and never more than 40% to 80% in all. A first markdown can be deeper than that, and then stays. One value of each per store, evenly | Assumption (world), `markdown_steps.py` |
| Refills of a shoe on sale, with `markdown_steps` | 50% of owners order no more of it, 30% refill it at the lower price, and 20% refill it and put it back to the full price when a delivery of at least half of the sizes that are there is typed in | Assumption (world), `markdown_steps.py` |
| Days between campaign decisions | 28, the first one 1 to 28 days into the run, drawn per store | Interim assumption (runtime), `assembly_back_office.py` |
| Campaigns | One of nothing, the whole store, a style, or a style and colour. 15%, 25% or 40% off for 1, 3, 7 or 14 days. The highest discount wins | Assumption (world), `promotions.py` |
| Items dropped for each one a collection brings, with `range_drops` | One of 0, a half or 1 per store. The owner looks on the evening the collection goes on sale | Assumption (world), `range_drops.py` |
| Items dropped without collections, with `range_drops` | 0, 2.5% or 5% of the range at each look, every 13 weeks, on days of the store's own | Assumption (world), `range_drops.py` |
| Which items go, with `range_drops` | Those that sold least a day in the last 13 weeks, times the owner's liking of the item, which can count for up to 2.7 times. Nothing in its first eight weeks, nothing from the better half of the range, and never the last 6 | Assumption (world), `range_drops.py` |
| Items dropped for each one that arrives, with `level_shelves` | None in 10% of stores, a half in 30%, one in 60%, instead of the row above. A store without collections drops up to a twentieth of its range every 13 weeks by the same number | Assumption (world), `level_shelves.py` |
| When leftovers leave, with `level_shelves` | 28 to 182 days after the drop, half as long as likely as twice as long, one value per store. Never in 10% of stores. They leave the morning after the owner decides, which is the runtime's choice | Assumption (world), `level_shelves.py`. The morning: assumption (runtime) |
| What leftovers bring, with `level_shelves` | 5% to 50% of what they cost, evenly, one value per store | Assumption (world), `level_shelves.py` |
| A first buy while nothing tells what sells, with `level_shelves` | As many of a size as the store opened with, on average, of what was on sale on the first day | Assumption (world), `level_shelves.py` |
| Who buys one back after a single sale, with `one_back` | Half of the stores | Assumption (world), `level_shelves.py` |
| How careful an owner is, with `owner_types` | One number per store from a bell curve, 0 for the average owner and two in three between -1 and 1. A habit that leans goes with it with a correlation of about 0.5 | Assumption (world), `owner_types.py` |
| How long an owner waits for a late order, with `late_patience` | One owner in three never cancels. The others wait 7 to 90 days after the promised day, half as long as likely as twice as long, one value per store | Assumption (world), `late_orders.py` |
| How long a shoe has to sell fast before an owner orders more, with `careful_refills` | 7 to 42 days, 14 the likeliest, one value per store. One owner in ten is never careful | The 2 weeks: one founder's answer. The rest: assumption, `careful_refills.py` |
| How fast that is, with `careful_refills` | 0.5 to 4 units of a style in a colour a week, half as many as likely as twice as many, or 1 to 2.5 times the store's average item if that is less. One value of each per store | Assumption, `careful_refills.py` |
| Styles that are core, with `core_styles` | 10 to 80% of the opening range, 35% the likeliest, one value per store. A style that sells steadily has 4 times the odds of another. At first the owner is wrong about 0 to 20% of them, and finds out about some later. Out of season a seasonal style is wanted 3 to 30% as much as in it | About 40%: one founder's answer. The rest: assumption, `core_styles.py` |
| A season and its buy, with `core_styles` | 90 to 210 days, and 50 to 110% of what the owner thinks it will take. 5 to 75% of the seasonal items that sell fast are refilled after all, 30% the likeliest. How the owner remembers the last season of an item they had before goes with how wanted it is at 0.7 to 0.97. One value of each per store | One buy, and 30 to 40% of the fast ones refilled: one founder's answers. The rest: assumption, `core_styles.py` |
| What is left of the wish for a seasonal shoe each time its season comes back, with `carry_over` | 10 to 70% of a shop's seasonal items are classics, 35% the likeliest, one value per store. A classic keeps 0.75 to 1, any other 0.1 to 0.6, one value per item. A fad keeps its own daily decline and nothing on top. The owner reckons with 0.4 to 1 for every shoe, one value per store | Assumption, `carry_over.py`. Nobody has measured it for shoes |
| A core shoe whose next version comes, with `next_versions` | 0 to 60% of the core styles that collections bring are one, one value per store. The old style is of the same brand, has been out for 300 days or more, and is wanted 0.25 to 0.75 as much from that day on | Assumption, `carry_over.py`. The 300 days and the 0.25 to 0.75 lean on an unchecked anecdote about running shoes |
| Kinds of shoppers, with `shopper_types` | 15% of stores have the usual kind only. In the others it is 20 to 90% of the shoppers, evenly, and the other four kinds share the rest in any split. A shopper who comes for the price buys 10 to 60% as often at the full price, and a discount pulls them with a strength of 2 to 4. 60 to 100% of them and of those who take something else easily take another item. Who brings a lot back does so with 30 to 80% of what they buy | Assumption (world), `shopper_types.py` |
| Shoppers with a second wish, with `baskets` | 0 to 30% in a shoe store, 10% the likeliest, and 5 to 50% in a clothing store, 20% the likeliest, one value per store. In a clothing store 0 to 30% of these want the same item again. 0 to 50% stand by themselves and are asked also when the first was not met | Assumption (world), `baskets.py` |
| Who would take the next size of the same shoe, with `next_size` | 0 to 25% of the shoppers of a shoe store and 0 to 50% of those of a clothing store, evenly, one value per store. 50 to 95% of them go a size up and the others down, evenly, one value per store | Assumption (world), `next_size.py` |
| Who asks by name for a shoe that went yesterday, with `on_the_wall` | 5% to 100%, evenly, one value per store. Half of them no longer think of it after 7 to 365 days, evenly by ratio, one value per store | Assumption (world), `on_the_wall.py` |
| Who finds something else, of those who do not ask by name and had no second choice that is there, with `on_the_wall` | 30% to 100%, evenly, one value per store. The others leave without a word | Assumption (world), `on_the_wall.py` |
| What comes back unworn because of the size, with `exchanges` | 20 to 80% of it in a shoe store and 10 to 60% in a clothing store, evenly, one value per store. 50 to 90% of that was too small and the rest too large, and 30 to 100% of those people ask for another size, both evenly and one value per store | Assumption (world), `exchanges.py` |
| Styles that are not true to size, with `runs_small` | 25% of the styles of a shoe store and 35% of those of a clothing store. 70% of them run small and the others large. Of the people who want such a style 30 to 90% need the size beside their own, evenly, one value per style | Assumption (world), `runs_small.py` |
| Who finds out, and who comes back, with `runs_small` | 50 to 95% of those find out before they pay, and 50 to 100% of the others come back after 1 to 14 days, all evenly. One value of each share per store | Assumption (world), `runs_small.py` |
| Who only tries on, with `shopper_types` | 5 to 60% of the visitors who ask for nothing, evenly, one value per store. Nobody in 25% of stores | Assumption (world), `shopper_types.py` |

### Staff and the owner's time

Only with the six settings named here, which are off unless asked for. None was measured in a store like these. Where a row says evidence, the range was moved to what `ml/docs/realism-rebuild/evidence/` found, mostly about chains, and the paper in `ml/docs/world/` names the claim. All else is our own assumption.

| What | Range | Source |
|---|---|---|
| Hours worked in a week, with `staff_roster` | The wages of the store over the cost of an hour, $15 to $28, one value per store. A store without wages is run by 1 to 4 relatives with up to 40 hours each | Assumption (world), `people.py` |
| Shifts, with `staff_roster` | 4 to 8 hours long, 16 to 38 hours a week for each person. From as many people at every hour to as many as usually shoppers come, evenly. The plan goes by the year before the run | Assumption (world), `people.py`. A store that has just opened plans half as well: assumption (runtime) |
| The owner on the floor, with `staff_roster` | 40% to 95% of the open hours of a day, 0 to 2 days off a week, and every hour that nobody else has | The first from evidence, else assumption (world), `people.py` |
| The owner away, with `staff_roster` | Trade shows 0 to 2 times a year for 2 to 4 days, holidays 0 to 2 times for 3 to 10, ill 0 to 2 times for 1 to 5 | Held against evidence for the days in all, else assumption (world), `people.py` |
| People who are missing or leave, with `staff_roster` | 1.5% to 8% of shifts, of which a colleague takes 30% to 95%. A place becomes free 0.1 to 0.8 times a year and is empty for 14 to 56 days | Evidence, but for the colleague: assumption (world), `people.py` |
| Minutes with one shopper, with `busy_floor` | 7 to 18 in a shoe store and 4 to 12 in a clothes store, few near the most. 0 to 20% and 20% to 70% need only the till, and more of them where help for all would take more than 25% to 70% of the hours of a usual week | Assumption (world), `busy_floor.py` |
| How long a shopper waits, with `busy_floor` | 10 to 60 minutes on average, one value per store, and each shopper's own around it | Assumption (world), `busy_floor.py` |
| Help while others wait, with `busy_floor` | Up to 40% shorter, and 20% to 90% of the shoppers hear of nothing but what they asked for | Assumption (world), `busy_floor.py` |
| How good the staff are, with `able_staff` | People of one store are 15% to 30% apart, as the spread of a bell curve on a log scale. On the first day 40% to 80% of what they can do, and half of the rest is learned in 20 to 90 days. All of it is held against the usual team of the store | Evidence, `able_staff.py` |
| People who could be won, with `able_staff` | 1.25 for each one that the usual team wins, and as many more who would hear of something else | Assumption (world), `able_staff.py` |
| Mistakes on a full floor, with `stretched_mistakes` | 1.5 to 3 times as likely with as much to do as there are hands as on an empty floor, and 1.2 to 2 times on somebody's first day. Divided by what that is in a usual year of the store | Assumption (world), `stretched.py` |
| Unpacking, with `boxes_wait` | 0.5 to 3 minutes for a size and 0.4 to 2 for a unit, in 20% to 80% of the time that no shopper needs, and after 5 to 21 days whatever happens. 35% of stores book a box in when it lands | Assumption (world), `boxes_wait.py` |
| The owner's evening, with `owner_evenings` | 20 to 150 minutes. A day of ten hours on the floor takes 20% to 80% of them, and the busiest day up to half of the rest | Assumption (world), `owner_evenings.py` |
| What things take the owner, with `owner_evenings` | A look at a shoe 0.15 to 1 minute, an order to a brand 4 to 20, a price tag 0.5 to 3, the bills of one supplier 1 to 6 to check and 1 to 5 to pay, asking for a count 0.5 to 3 | Assumption (world), `owner_evenings.py` |
| What the owner does first, with `owner_evenings` | The bills 35%, the stock 40%, whatever is on top 25%. One job takes at most 50% to 90% of what is left while another waits. A supplier calls about a late bill after 3 to 21 days | Assumption (world), `owner_evenings.py` |

### Suppliers and money

These are the numbers without `supplier_habits`. With it each supplier draws its own from the ranges in `ml/docs/world/SUPPLIER-HABITS.md`, for the promised delivery time, the pack, the time to pay, how a bill goes wrong and what is credited, and late, early, split and cancelled orders. A store's pack limit, its opening cash and the terms of cartons are drawn as below either way.

| What | Range | Source |
|---|---|---|
| Promised delivery time | One of 7, 14 or 28 days per supplier | Assumption (world), `suppliers.py` |
| Pack size | One of 1, 6 or 12 per supplier. The smallest order of a size is one pack, and for the whole order see `smallest_order`. Each store has a limit: its opening units per item on offer, or the number of times its opening cash buys one of everything on offer, whichever is less, and at least 1. A supplier whose pack is larger splits it into equal parts that fit | Assumption (world), `suppliers.py` |
| Time to pay a bill | 30 days. It is paid in full from the due day on, once there is cash, oldest first | Interim assumption (runtime), `assembly_back_office.py` |
| Opening cash | Half the cost of the opening stock, plus four weeks of sales if that stock sold at list price in 13 weeks | Assumption (world), `suppliers.py` |
| Opening cash, with `level_shelves` | Stock and money together last 20 to 45 weeks of the sales the owner expects, at cost, half as many as likely as twice as many, or the row above if that is more. `cash_for_range` can still raise it, and the money for rent and wages comes on top | Assumption (world), `level_shelves.py` |
| Rent, with `fixed_costs` | None in 10% of stores. In the others 5% to 45% of the gross margin the owner expects, due on the 1st in 70% of them and on the 2nd to the 28th in the rest | Assumption (world), `fixed_costs.py` |
| Wages, with `fixed_costs` | None in 25% of stores. In the others 5% to 55% of the same margin, every 7 or 14 days, and each payday up to 10% more or less. They stay the same for the whole run, but for owners who cut the hours with `cuts_hours` (next row) | Assumption (world), `fixed_costs.py` |
| Rent and wages, with `costs_of_sales` | In the place of the two rows above. Rent: none in 10% of stores, in the others 5% to 12% of what a shop like this one sells in a year, with 95 of 100 draws inside and as many below as above, to whole tens of dollars a month. For a new opening the same share of what its owner hopes to sell with nobody sent away. Wages: none in 10% of stores (25% without the setting), in the others 15% to 25% of what a shop like it sells. A usual shop sells 62 of 100 of what it is asked for. New openings: 10% to 30% of the stores, one value per run. The days of the rent and of the pay, the owner's own money and the patience of those who wait are as `fixed_costs` drew them | The two ranges: both founders (Dec 29). The rest: assumption (world), `costs_of_sales.py` |
| Fewer paid hours after a loss, with `cuts_hours` | 30% of owners never look at the books. The others do every 28 to 91 days. One step is 5% to 30% of the usual hours, and the least is 30% to 90% of them. One value of each per store, evenly | Assumption (world), `cuts_hours.py` |
| Owners who try to save the shop, with `rescues` | Who looks when, and what is bad enough, by four kinds of owner. A loan is 1 to 4 months of rent and wages, paid back in 12 to 36 months with 5% to 20% a year on all of it, and a bank says yes to 55% of those who ask, or 20% with a late bill. Every other range is in the row of the setting. A loan is billed on the day of the month on which the money came, or on the 28th. An owner whose rent was lowered pays less, but still reckons with the old rent when they look at the bank, keep money back or borrow | Assumption (world), `rescues.py`. The day of the bill, what is paid with the money first, who still reckons with the old rent, and until when an owner may ask for a lower one: interim assumption (runtime), `assembly_back_office.py` |
| How a new shop begins and what an owner knows, with `new_openings` | For a new opening: 30% to 100% of the people on the first day, all of them after 90 to 540 days in a straight line, half of the eye that its owner drew, a pay from the first month for 30% and after 60 to 365 days for the others, and nothing home for 365 days, all drawn evenly. For a shop that exists already: the owner's guess of the traffic to the power of 0.35. Which shops are new is in the row of `costs_of_sales` | Assumption (world), `new_openings.py` |
| The smallest and the largest shop, with `smallest_shop` and `largest_shop` | 100,000 to 140,000 and 3 to 5 million US dollars of sales a year, one value of each per run, evenly. 1.40 Canadian dollars count as one | The middle of the first and the ends of the second: both founders. The rest: assumption (world), `shop_limits.py` |
| What an owner takes out, and the opening cash, with `owner_pay` | A pay for 90% of owners, the kinds, the days, the cushion, the money of the first day and the three in four who take nothing in a loss: every range is in the row of the setting. The runtime takes the owner's plan from the opening range, as for the wages, and what is owed without the part of a bill that is held back. What the shelves need goes by the till, so what was brought back later still counts as sold. On the first day it goes by the record, which with `wrong_boxes` is not what is there | Assumption (world), `owner_pay.py` |
| A card or a credit line, with `credit_line` | 70% of shops, 50% of new openings. A limit of 0.25 to 1.5 months of all that the owner plans to pay, half as much as likely as twice as much, and half of it for a new opening. 30 to 60 days in debt, 10% to 30% a year, 1 to 2 weeks kept in the bank, billed on day 1 to 28. 40% of owners order with none of it, the others with 30% to 100%. One value of each per store, evenly. The runtime takes the owner's plan of the first day for a month and for a week | One to two months: a founder (Dec 30). The rest: assumption (world), `credit_line.py` |
| On which evening an owner orders, with `order_days` | One evening for all brands 45%, one for each brand 40%, whenever they notice something 15%. Every 7, 14 or 21 days, from the owner's `review_days` | Assumption (world), `order_days.py` |
| What a brand sends at least, with `smallest_order` | No sum at 20% of brands, else 100 to 1,000 dollars, half as much as likely as twice as much, in whole tens. No number of a new style at 50%, else 6 to 12 pairs, or 24 to 36 at a fifth of them, and 5 to 24 pieces of clothes. One value per brand and run | The sums and the numbers: both founders. How many brands want which: assumption (world), `smallest_order.py` |
| How much an owner adds to an order, with `smallest_order` | At most 4 to 26 weeks of what the store sells of the brand, or 0% to 100% of what they need, whichever is more. One value of each per store, evenly | Assumption (world), `smallest_order.py` |
| Brands that raise their prices, with `price_rises` | One list a year or two, half of the brands each. On one day from January 1 to February 28 and one from July 1 to August 31, one value of each per brand. New styles that go up in a year: 20% to 40%, or 60% to 80% in a year of tariffs, one place in both per brand. A style that the store has on sale: a quarter of that. By 3% to 7%, evenly. One year in five has tariffs | How often, how much, that what carries on moves far less and that a shoe on sale keeps its tag: both founders (Dec 29). The rest: assumption (world), `price_rises.py` |
| When a brand takes orders for a season, with `season_orders` | Until 120 to 240 days before it, evenly, and at any time at 20% of brands. New styles are shown 14 to 45 days before that. One value of each per brand and run | The 4 to 8 months: the founders (Dec 29). The rest: assumption (world), `season_orders.py` |
| How an owner orders for a season, with `season_orders` | 0 to 14 days before the book closes. Counted as spent from 14 to 60 days before the promised day. At most 4 to 26 weeks of sales out ahead, at cost. One value of each per store, evenly | Assumption (world), `season_orders.py` |
| Who orders a seasonal hit again, with `hits_again` | At 1.25 times the owner's plan, the store's own share of hits that are refilled (5 to 75%, with `core_styles` above). When the pace doubles, the odds are 8 times as high. Nobody at plan or slower. With fewer than 56 days left to sell the box in, fewer in proportion. Gone in every size counts from 3 pairs sold | 9 to 10 of 10 for a shoe that is gone in 4 of 24 weeks, 2 to 4 of 10 at 10 to 25% over the plan, 3 to 4 of 10 over all hits: one founder's answers (Dec 30). The rest: assumption (world), `hits_again.py` |
| Money for them, with `fixed_costs` | In the bank on the first day: 0 to 6 months of both, on top of the opening cash above. Kept out of the money for stock: 0 to all of the next rent and payday. The owner's own: none in half of the stores, else 1 to 12 months of both | Assumption (world), `fixed_costs.py` |
| When a store closes, with `fixed_costs` | When the oldest unpaid rent or wages are 30 to 90 days late, one value per store. It orders nothing on that evening | Assumption (world), `fixed_costs.py`. That it orders nothing is the runtime's, `assembly_back_office.py` |
| Buying on credit, with `supplier_credit` | None in 20% of stores. In the others 1 to 8 weeks of coming sales, up to 4 to 16 weeks of expected buying per supplier. Cash on delivery once a bill is 5 to 45 days late, no more orders 10 to 60 days after that, and credit again after 30 to 180 days without a bill that late | Assumption (Ishnoor's checks lane), `supplier_credit.py` |
| Whom an owner pays first, with `pays_first` | The oldest bill for 20% of owners. The others keep 1 or 2 brands paid on their day, look 7 to 21 days ahead and let a small supplier wait 10 to 30 days. An established brand wants cash and keeps its boxes 3 to 20 days late and takes no orders 5 to 30 days after that, a small one 10 to 45 and 10 to 60 | The order, and that small ones wait 15 to 30 days: a founder (Ishnoor, Jan 1). The widths and the rest: assumption (world), `pays_first.py` |
| What a supplier does in the end, with `supplier_ends_it` | 60 to 120 days late for an established brand, 90 to 240 for any other. Of 100 established brands 20 let it go, 50 send a collector and 30 sue, of 100 others 60, 30 and 10. Nobody sues for less than 500 to 5,000 dollars, by ratio. The court takes the money 45 to 180 days later | Assumption (world), `ends_it.py`. Nobody has told us yet |
| A lasting loss of customers, with `lasting_loss` | None in 70% of stores. In the others 15% to 60% fewer people from a day 60 to 730 days into the run. Half of these are complete on the first day, and the others after 14 to 120. Half last for good, and in the others people come back from 60 to 365 days after it began | Assumption (Ishnoor's checks lane), `lasting_loss.py` |
| Money that leaks away, with `other_costs` | Card fees of 1% to 3.5% of sales. Freight of 1% to 8% of what the goods cost, none in 30% of stores. A loan in 40% of stores: 3% to 20% of the margin the owner expects, a month, for 6 to 60 more months. A rent that goes up by 1% to 10% a year, and stays in 20% of stores | Assumption (Ishnoor's checks lane), `other_costs.py` |
| Smallest carton order, with `cartons` | One of 1, 2 or 3 cartons per supplier and store | Assumption (world), `cartons.py` |
| What is in a carton, with `cartons` | Every size the store carries of one style and colour. Of each size 1 unit (half of the time), 2 or 3 (a quarter each) | Assumption (world), `cartons.py` |
| Price breaks for cartons, with `cartons` | One of three per supplier and store: none, 5% off from 4 cartons and 10% from 8, or 10% off from 6 and 15% from 12. Every unit of the order gets the lower price, rounded to a cent | Assumption (world), `cartons.py` |
| Time to pay for cartons, with `cartons` | One of 0, 15, 30 or 60 days per supplier and store, in place of the 30 days above | Assumption (world), `cartons.py` |
| When an owner takes a carton quote, with `cartons` | The cheapest affordable quote, when two or more sizes of the style and colour would be ordered and the quote costs no more than those orders. Only the price is compared, not the days to pay or the sizes nobody asked for | Interim assumption (runtime), `assembly_buying_rules.py` |
| How a supplier's bills go wrong, with `supplier_bills` | One of four per supplier: never, the price is 5% too high, one unit too many, or either of the last two. The same in all its stores. A bill is never too low, except with `supplier_habits` | Assumption (world), `billing.py` |
| How often a bill is wrong, with `supplier_bills` | One of 1%, 5% or 10% of deliveries per supplier, for the suppliers whose bills can go wrong | Assumption (world), `billing.py` |
| Credit for a wrong bill, with `supplier_bills` | The supplier gives one for 50%, 90% or 100% of its mistakes, for the whole mistake, 0, 7, 14 or 30 days after the bill. Both are per supplier | Assumption (world), `billing.py` |
| Paying a wrong bill, with `supplier_bills` | The owner sees every mistake on the day the bill comes. The part that is right is paid like any other bill, and the rest is never paid. It counts as owed until the credit comes, so the owner keeps that money free | Interim assumption (runtime), `assembly_back_office.py` |
| A bill that is too low, with `supplier_bills` and `supplier_habits` | The owner pays what the bill says when it is due and says nothing. The supplier never comes back for the difference | Interim assumption (runtime), `assembly_back_office.py` |
| Paying when the record is wrong, with `pays_by_record` | The three rows above, with the units on the record in the place of the units that came. A supplier whose bill was right says so after the days it usually takes for a credit, and is always believed. The rest is then paid from the due day on, and the item is counted on the next morning. A mistake on the bill that the record repeats is paid and never comes back. A supplier never credits more than the owner held back | Interim assumption (runtime), `assembly_back_office.py` |
| A credit for a part, with `supplier_bills` and `supplier_habits` | It takes off what it covers. The rest of the mistake stays owed for good and is never paid | Interim assumption (runtime), `assembly_back_office.py` |
| Late, split and cancelled cartons, with `cartons` | The chances below, drawn once for the whole order. All sizes come together, in whole cartons | Assumption (world), `cartons.py` |
| Late deliveries | 25% of orders, by 1 to 28 days | Assumption (world), `supply.py` |
| Orders in two parts | 20% of orders of more than one unit, the rest 1 to 14 days later | Assumption (world), `supply.py` |
| How a supplier sends an order, with `one_shipment` | All that is ordered on one evening in one box for 40% of suppliers. The others send 2% to 40% of the sizes apart, one value per supplier. 60% bring no box on a weekend, 30% none on a Sunday and 10% bring one on any day | Assumption (world), `shipments.py` |
| What kind a brand is, with `supplier_kinds` | 55 of 100 are established, 40 small and 5 badly run. One value per brand | Assumption (world), `supplier_kinds.py` |
| How many boxes come late, with `supplier_kinds` | 5 to 26 of 100 from an established brand and 14 to 44 from a small one, evenly, all causes together. Of those, 12% to 40% and 22% to 50% by more than two weeks. Never: 0 to 4 and 0 to 9 of 100 orders. A badly run brand is as without the setting | The middle: a founder (Dec 30). The width: assumption (world), `supplier_kinds.py` |
| Boxes in which something is missing, with `supplier_kinds` | 5 to 20 of 100 from an established brand and 10 to 35 from a small one, and then 10% to 50% of the sizes in it | Established brands: a founder (Dec 30). The rest: assumption (world), `supplier_kinds.py` |
| Brands that change, with `brand_turns` | 20 of 100 in a year, and 60 of 100 of the turns for the worse. The odds of a late, a short and a lost box go up 1.5 to 4 times, or down as far | Assumption (world), `brand_turns.py` |
| How much goes with the brand, with `brand_taste` | 0 to 40 of 100 of the difference between styles, one value per run. 70 of 100 of a brand's standing is the same in every store | Assumption (world), `brand_taste.py` |
| Shoes with few sizes left, with `broken_runs` | No difference in 20% of stores. In the others fewer notice it below 25% to 60% of its sizes, down to 30% to 90% of the people when next to none is left | Assumption (world), `broken_runs.py` |
| Shoes to choose from, with `line_sheets` | 2 to 4 for each place in a range, one value per store | Assumption (world), `line_sheets.py` |
| Cancelled for good | 5% of last parts | Assumption (world), `supply.py` |
| Trouble at a supplier | One of 0%, 8% or 25% chance per supplier and 14 days. It adds 3 to 35 days, and in 15% of cases the whole order is cancelled | Assumption (world), `network.py` |
| A size that is sold out at the supplier, with `supplier_stock` | Each size is made again every 42 to 182 days. 0 to 60% of the runs are sold out before the next one, for 5% to 50% of that time. The share of runs is one value per supplier. Everything else goes by the size, and each store's sizes have gaps of their own | Assumption (world), `supplier_stock.py` |
| A shoe that is not made any more, with `supplier_stock` | 0 to 40% of a supplier's shoes a year, one value per supplier. Half as many people want it after 60 to 365 days | Assumption (world), `supplier_stock.py` |
| The supplier's answer, with `supplier_stock` | 1 to 5 days after the order. One answer for a whole carton | Assumption (world), `supplier_stock.py`. One for a carton is the runtime's, `assembly_back_office.py` |
| What a brand still has of a seasonal shoe in its season, with `seasonal_sells_out` | The full run for 60 in 100 usual shoes. Twice as wanted: 0.57 times the odds, so 46 to 33 in 100 for a shoe that is wanted 2 to 4 times as much. Of the rest, 40 in 100 are gone in every size. Of the others a core size (the middle half of the sizes in which the shoe comes) is left in 25 in 100, and one at the ends in 75 in 100 | That 2 to 5 in 10 get a full run of a big hit, and that core sizes run out first: one founder's answers (Dec 30). Every number: assumption (world), `hits_again.py` |

### What goes wrong

The rows about units that vanish, deliveries and late sales are the numbers without `record_habits`. With it each store draws its own from the second table.

| What | Range | Source |
|---|---|---|
| Returned items that can be sold again | 9 in 10. The others are worn or damaged, each as likely | Interim assumption (runtime), `troubles.py` |
| Units that vanish | Each unit on the shelf has a chance per day of 0.005%, 0.01% or 0.02%, one value per store. 70% theft, 30% damage. At most one unit of a variant a day | Interim assumption (runtime), `troubles.py` |
| Deliveries typed in wrong | 3% of deliveries that bring goods, off by 1 or 2 units either way, never below 0 | Interim assumption (runtime), `troubles.py` |
| Days with late sales | A chance per day of 0%, 1% or 3%, one value per store. From any moment of the opening hours until the close, every sale is late. The connection was down or the sales were written on paper, each as likely | Interim assumption (runtime), `troubles.py` |
| When a late sale is keyed in | On the next open day, 0 to 120 minutes after opening, all at one time. If the buyer brings the item back before that, at that moment. The stock record goes down then, after the deliveries, new prices and counts of the opening | Interim assumption (runtime), `troubles.py` |
| A return planned for a closed day | Made on the next open day, or never if the run is over by then | Interim assumption (runtime), `core/store_run.py` |
| Which of the four a store has, with `store_operation_rules` | Returns, units that vanish, deliveries typed in wrong and late sales: each is on in 80% of stores, apart from the other three. A store that has one has it as often as the rows above say, or with `record_habits` as often as its own habits do. In a run with `exchanges` returns are on in 60 to 80% of stores, a share that each run draws evenly, after a founder who knows shoe shops said that about three in ten are final sale; it is an assumption all the same, and no count from a store | Assumption (world), `operations.py` |

With `record_habits`, in `record_habits.py`. Every range is an interim assumption (runtime): it holds today's numbers, comes from no dataset, and no founder has judged its ends yet. "By ratio" means that half as much is as likely as twice as much.

| What a store draws | Today | Lowest | Highest | How | A careful shop and a careless one |
|---|---|---|---|---|---|
| The chance that a delivery is typed in wrong (`receipt_error_chance`) | 3% | 0.5% | 12% | By ratio | Counted against the packing slip, or typed in from memory between two customers |
| Its largest mistake, in units (`most_units_wrong`). Each size up to it is as likely | 2 | 1 | 6 | By ratio | Only ever one off, or half a dozen: a pack missed or typed in twice |
| The share of mistakes that are too many (`typed_too_many_share`). The others are too few | 50% | 10% | 90% | Evenly | Overlooks what is at the bottom of the box, or types in what was ordered. This is a lean and not a matter of care |
| The chance of a day with late sales (`late_day_chance`). One store in three never has one, as today | 1% or 3% | 0.3% | 6% | By ratio | About once a year, or about 20 days a year |
| The most minutes after the next opening that late sales are keyed in (`most_minutes_after_opening`). Each whole minute up to it is as likely | 120 | 15 | 300 | By ratio | As the shop opens, or five hours later. It has to be shorter than the shortest day a store is open, which is six hours |
| The share of late days with the connection down (`connection_down_share`). On the others sales were written on paper | 50% | 10% | 90% | Evenly | Not a matter of care |
| The chance per day that a unit on the shelf vanishes (`daily_loss_chance`) | 0.005%, 0.01% or 0.02% | 0.0025% | 0.04% | By ratio | The owner always on the floor, or stock by the door and nobody watching. A quarter and four times today's middle value |
| The share of those that are stolen (`theft_share`). The others are damaged | 70% | 30% | 95% | Evenly | Not a matter of care |

The manifest has a store's draws under `resolved.record_habits`, with nothing for a habit that can do nothing in that store, and under `interim` where today's numbers are.

### How chance works

Everything random starts from the seed. Each use of chance has its own stream of numbers, named after what it is for. The arrivals have one stream per store and day. So adding a store or a day does not change what happens anywhere else.

## What it cannot do yet

- **One shopper asks for one unit.** With `baskets` some ask for two things, one after the other, and never for three. Nobody buys two sizes to try at home.
- **Returns are simple.** A buyer who planned to return comes back once, on the planned day or the next open one, with the one item, and gets back exactly what they paid. Nobody returns late or returns to another store. Without `exchanges` nobody wants another size instead. With it nobody takes another shoe instead, and only with `runs_small` does whoever left with their own size of a shoe that does not fit bring it back more often than others.
- **The record drifts from the shelf in three ways only, in a fourth with `wrong_rings` and in a fifth with `wrong_boxes`:** a unit vanishes (theft or damage), a delivery is typed in one or two units off (up to six with `record_habits`), a sale is keyed in late, a sale is rung up as another size or colour, or a pair is put into the box of another size. Without `wrong_boxes` every record is right on the first day. A count puts it right, except when it is made while a late sale still waits, on a closed day or at the opening of the day it is keyed in. The count then takes that unit off, the entry takes it off again, and the record is one too low until the next count. The rates are placeholders, not measured in any store. Without `supplier_bills`, a wrong delivery can be found from the observed layer alone, because the supplier's bill is for what really came. With `supplier_bills`, which is one of the settings proposed for training, a bill can be wrong too: it differed from what was typed in for 1,725 to 5,195 deliveries a run, and only 22% to 52% of those were typing mistakes (audit lane, four seeds of 32 stores). For an order that came in one box, the units ordered less the units cancelled still give the true number (third leak audit).
- **Only sales can be late.** Returns, deliveries, counts and price changes are in the records at once. No sale is forgotten for good or keyed in twice.
- **The evening of a late day looks finished and is not.** The closing stock is in, so `weekly.py` treats the day as over, with too few sales. A table made after the entry has them all. A real store's export looks the same, so this is left as it is.
- **Stock never moves between stores**, and no store has a stockroom or a website.
- **Holidays only change how many people come.** Without `store_calendar` they never close a store. The 0.8% of closed days fall at random. `store_days` says which days those were.
- **Boxes still arrive on closed days**, and the owner still counts, orders and pays. Only the shoppers stay away.
- **A shopper whose size the store does not carry looks like someone who only came to browse.** They are in the visits and not in the requests, so the hidden demand is too low for sizes left out of the range.
- **Shoppers have no memory** without `lost_shoppers`, `patient_shoppers` and `comes_again`. Someone who finds an empty shelf comes back no less often, and nobody tells a friend. With it a store that lets many down loses some of its crowd for a while. No single person remembers anything, all sizes count alike, and a store that never lets anybody down gains nobody. With `patient_shoppers` they remember how much was marked down, and some wait for one item. Nobody waits for a date, such as the sale before Christmas. With `comes_again` some want the size that was gone for a while. The owner orders nothing for them and puts nothing aside, and the store's list of names is in no table.
- **Without `next_size` a shopper who switches only switches within the same size.** Nobody takes a size up or down. With it some take the next size of the same shoe, one step and no more. There are no half sizes, and whoever left with the size beside theirs brings it back no more often than anybody else.
- **Without `runs_small` every shoe is true to size.** With it some styles run small or large, and nobody learns it: not the owner, not the staff, and no shopper tells another. No brand runs small as a whole. Nobody walks out because they do not trust the size. Who takes something else after all still comes back on the day they would have come back with their own size.
- **Without `range_drops` no product is ever retired, and without `collections` none launches after day 60.** In a run of a year the range gets old. With `collections` alone the range only grows. With `range_drops` shoppers go on asking for what was dropped, also after `level_shelves` cleared it out, unless `on_the_wall` is on. Without `supplier_stock` no supplier ever stops making a style. With it no new version takes over from a shoe that is stopped (`next_versions` has new versions, and there the old shoe can still be ordered), nobody hears of it beforehand, and the day a supplier names is always right.
- **Leftovers leave in one morning**, with `level_shelves`. There is no closing sale for them, nobody hears of it beforehand, and no owner learns to buy less from it.
- **Costs and list prices never change**, and there is no tax. Without `fixed_costs` only bills for stock and refunds to shoppers ever leave the bank account. With it rent and wages do too. The rent goes up only with `other_costs`. The wages never rise above the usual ones, and without `cuts_hours` they never fall either, so nobody is sent home. No owner takes anything out without `owner_pay`. A shopper who brings something back is always paid, so a store that is nearly out of money can end a day a little below zero. In four runs of 32 stores over 480 days that happened on three evenings, by 82.70 Canadian dollars at most.
- **A store that closes just stops**, with `fixed_costs`. There is no sale of the last stock and no news of it beforehand. A table of days must not fill the time after it with zeros: the store is gone, and that is not a day without demand. The baselines forecast a store only in the windows of 28 days that it saw to the end, so its last weeks are in no score.
- **The weather, holidays and shocks are not in the observed layer.** A real store could look those up.
- **Buying in cartons is hardly in the data.** With `cartons` an owner took a carton about 15 times in a year over 32 stores. No table has a column that says which orders came in one, but most can be recognised: the price is under the catalog's cost, or the bill is not due after 30 days (13 of 15 in one run, audit lane). A model cannot learn carton buying from this.
- **A bill past due does not mean a store short of money.** With `supplier_bills` an owner does not pay the wrong part of a bill, and some suppliers never give a credit. On the last day of a run of 1,000 stores, 866 to 992 stores had such a bill past due (checks lane, `ml/docs/realism/GATE.md`).
- **In about six stores in ten a markdown sells nothing more.** With `store_product_rules`, shoppers never react to a discount in about half of the stores, and the store's own rule says no reaction in more: 596 to 663 of 1,000 stores together (`ml/docs/realism/FORMS.md`). A model trained on this may learn that markdowns do not work. Whether that share is right is the founders' to say.
- **Without `catalog_habits` a run has four suppliers, whatever its number of stores.** With it there are 40, and a store buys from 1 to 6 of them. Each has one lead time, one billing habit and one risk of bad spells.
- **An order comes in two boxes at most.** After a first box there is exactly one more word from the supplier: the rest came, or it never will. No order comes in three.
- **An owner's beat is their own, but exact.** With `owner_habits` a store that thinks about an offer every 37 days does so every 37 days to the day. No holiday or busy week moves it.
- **Habits never change during a run, and none goes with another.** An owner does not learn, and one who counts often is no more careful with orders. A supplier that is often late sends no more wrong bills than others.
- **All suppliers have their bad fortnights on the same calendar.** With `supplier_habits` too, a fortnight starts on the same day for every one of them.

## The newest runs in numbers

### With the settings proposed for training data (code `4a1cfc9`)

Four runs of 32 stores and 365 days from 2026-01-05, made on Dec 28, 2026 with the thirteen settings above. Only the seed differs. Seeds 42, 7, 11 and 23 are development seeds, so none of them may ever be a test seed. Every row of both tables was worked out twice from the Parquet files, here and by a separate agent with its own code. The fingerprints and the last four rows of the first table are read from each run's own report.

| Number | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| Visits | 1,242,939 | 1,295,247 | 712,808 | 986,874 |
| Requests (shoppers who asked for something) | 444,952 | 598,297 | 262,184 | 352,652 |
| Units sold | 394,880 | 530,967 | 240,950 | 326,105 |
| **First choice not met**, share of requests | **16.9%** | **16.9%** | **11.5%** | **11.8%** |
| Took something else, share of requests | 5.6% | 5.7% | 3.4% | 4.3% |
| Left with nothing, share of requests | 11.3% | 11.3% | 8.1% | 7.5% |
| First choice not met in a run's first 90 days | 32.7% | 27.8% | 22.9% | 19.5% |
| First choice not met after them | 11.6% | 13.2% | 8.1% | 9.4% |
| First choice not met, July to December 2026 | 10.2% | 12.1% | 7.2% | 10.3% |
| Empty shelf at closing, share of variant-days | 7.8% | 8.0% | 6.3% | 4.5% |
| Days without a sale, share of variant-days | 88.3% | 86.0% | 90.8% | 89.2% |
| Weeks without a sale, per style and colour | 26.1% | 25.7% | 33.0% | 28.4% |
| Sold at a discount, share of units | 12.0% | 9.6% | 16.7% | 12.5% |
| Sales that came back | 12.8% | 15.4% | 10.5% | 16.1% |
| Stores where over 30% of first choices are not met | 0 | 0 | 0 | 0 |
| The worst store | 26.9% | 26.8% | 19.1% | 22.1% |
| Requests in the year, quietest store | 295 | 773 | 262 | 517 |
| Requests in the year, busiest store | 46,371 | 79,958 | 39,393 | 44,507 |
| Fingerprint, first eight characters | `5ac9bc26` | `77a48891` | `20bf091d` | `8c66efe7` |
| Rows, in millions | 5.9 | 6.5 | 4.6 | 5.0 |
| Time to make, in seconds, six stores at a time | 21 | 29 | 16 | 24 |
| Most memory used, in MB | 1,175 | 1,279 | 1,238 | 1,157 |
| Space on disk, in MB | 82 | 99 | 60 | 71 |

First choices not met, month by month, as a share of that month's requests:

| Month | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| 2026-01 (27 of 31 days) | 37.3% | 31.9% | 35.1% | 29.9% |
| 2026-02 | 38.9% | 30.6% | 25.9% | 19.4% |
| 2026-03 | 24.9% | 22.4% | 12.2% | 11.0% |
| 2026-04 | 13.3% | 23.4% | 9.6% | 7.8% |
| 2026-05 | 18.0% | 12.2% | 11.7% | 7.2% |
| 2026-06 | 12.0% | 12.5% | 8.1% | 5.4% |
| 2026-07 | 9.7% | 14.8% | 7.6% | 10.2% |
| 2026-08 | 15.4% | 9.3% | 8.3% | 8.8% |
| 2026-09 | 9.2% | 7.5% | 5.6% | 5.6% |
| 2026-10 | 7.6% | 8.8% | 6.1% | 13.7% |
| 2026-11 | 12.0% | 17.3% | 6.3% | 13.2% |
| 2026-12 | 7.2% | 13.8% | 8.9% | 9.8% |
| 2027-01 (4 of 31 days) | 10.5% | 9.5% | 9.7% | 13.9% |

- **Against round 14 below:** over the year 16.9%, 16.9%, 11.5% and 11.8% of first choices are not met, where it was 21.0%, 21.5%, 18.4% and 14.3%. No store of the 128 misses over 30%, where six missed over half. The quietest store of a run has 262 to 773 requests in the year, where it had 1,589 to 1,909, because the floor under a store's traffic is lower.
- **Best sellers still run out more than slow items.** Items asked for 40 times or more in 28 days miss 22.0%, 20.5%, 16.0% and 16.9% of first choices. Items asked for less than once miss 9.3%, 8.6%, 8.4% and 5.6%.
- **The first two months are still much worse than the rest:** 38.2%, 31.2%, 30.1% and 24.8% in January and February 2026 together, and 13.0%, 14.4%, 8.5% and 9.5% from March to December.
- **Weekends like weekdays:** 13, 9, 12 and 13 of the 32 stores, so 47 of 128. That is more than 27%, because in these 128 stores the traffic rules happen to switch the weekly pattern off in 37 where 26 would be expected. In the first 1,000 stores of each seed it is 280, 290, 266 and 285.
- **Three buying rules in the same worlds, in dollars,** and the proof that a replay is exact, are in `ml/docs/handoff-for-ishnoor.md` (Dec 28, 2026).
- **Everything from here to the end of the card describes round 14,** an older code, unless it says otherwise.

### Round 14, an older code (`f6dfe68`)

These are four runs of 32 stores and 365 days from 2026-01-05, with every effect that existed then on, made with the code at commit `f6dfe68` (round 14). Only the seed differs. A small run of the same code (seed 42, 2 stores, 90 days) was made twice and came out identical. The large run of seed 42 was made a second time in a separate process, into a scratch folder, and has the same fingerprint (`b433ec15`). The other three large runs were made once. All four were then made again from `d80c650`, which adds the hidden table `deferred_orders`: on each seed the 23 older tables are equal row for row, and only the fingerprints differ, because a fingerprint covers every table (seed 42 `55fb2c1d`, seed 7 `73937c6b`, seed 11 `c74aeec5`, seed 23 `99f091dd`).

**These numbers are older than five of today's defaults.** Every run in this section and the next was made before `informed_opening`, `wait_floor`, `split_packs` and a number of styles that follows the traffic existed, and when a trend could be 12 times. Nothing here has been measured again with them. `--styles 24 --no-wait-floor --no-split-packs` sets them back to what they were, apart from the trends of 12 times.

**One seed is not the data.** The same code gives quite different stores from another seed, so a statement about "the data" needs all four. Seeds 42, 7, 11 and 23 are development seeds. We look at their hidden numbers while we build and tune the generator, so none of them may ever be used as a test seed.

| Number | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| Visits | 1,278,127 | 1,329,886 | 756,677 | 1,010,559 |
| Requests (shoppers who asked for something) | 455,172 | 612,207 | 274,503 | 359,545 |
| Units sold | 390,654 | 522,688 | 237,339 | 325,180 |
| **First choice not met**, share of requests | **21.0%** | **21.5%** | **18.4%** | **14.3%** |
| of which took something else | 6.9% | 6.9% | 4.8% | 4.7% |
| of which left with nothing | 14.2% | 14.6% | 13.5% | 9.6% |
| First choice not met, July to December 2026 | 12.3% | 16.0% | 12.5% | 10.7% |
| Empty shelf at closing, share of variant-days | 15.7% | 11.0% | 17.1% | 11.9% |
| Days a shelf stays empty, the middle case | 14 | 9 | 14 | 9 |
| Days a shelf stays empty, the average | 35.8 | 18.7 | 48.2 | 29.3 |
| Days without a sale, share of variant-days | 91.9% | 90.5% | 93.9% | 92.6% |
| Weeks without a sale, per style and colour | 42.4% | 42.4% | 49.5% | 44.9% |
| Rows, in millions | 7.8 | 8.4 | 6.8 | 7.1 |
| Time to make, in seconds | 117 | 128 | 102 | 110 |
| Most memory used, in MB | 973 | 1,122 | 904 | 964 |
| Space on disk, in MB | 97 | 114 | 76 | 87 |

A variant-day is one variant on one day it was on offer. The middle case is the median: half of the empty spells are shorter and half are longer.

First choices not met, month by month, as a share of that month's requests:

| Month | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
|---|---:|---:|---:|---:|
| 2026-01 (27 of 31 days) | 49.5% | 40.9% | 51.1% | 34.9% |
| 2026-02 | 44.4% | 39.0% | 35.1% | 22.1% |
| 2026-03 | 27.3% | 27.2% | 21.8% | 15.0% |
| 2026-04 | 22.8% | 25.0% | 14.3% | 11.9% |
| 2026-05 | 24.0% | 16.7% | 18.2% | 11.8% |
| 2026-06 | 15.5% | 16.1% | 14.6% | 13.2% |
| 2026-07 | 17.3% | 26.8% | 17.3% | 11.8% |
| 2026-08 | 15.0% | 14.1% | 16.3% | 8.6% |
| 2026-09 | 9.7% | 12.3% | 11.8% | 9.0% |
| 2026-10 | 8.3% | 10.9% | 7.4% | 10.8% |
| 2026-11 | 9.8% | 15.6% | 10.2% | 9.8% |
| 2026-12 | 12.1% | 16.5% | 11.4% | 13.8% |
| 2027-01 (4 of 31 days) | 20.1% | 19.4% | 9.0% | 18.8% |

- **What changed since round 10** (code `6378d09`, the same four seeds). There 32.9%, 37.8%, 28.0% and 26.2% of first choices were not met. Three things are new, one each in rounds 12, 13 and 14:
  - **Round 12** (code `c80a602`): the owner keeps more of what sells (`adaptive_buying`). It was then 21.7%, 23.9%, 17.9% and 15.0%.
  - **Round 13** (code `378d022`): the owner also plans for the wait it has seen from a supplier (`seen_wait_buying`). It was then 21.7%, 22.2%, 19.0% and 15.2%. That was not a gain everywhere: seed 7 got better, seed 11 got worse, and the other two moved by 0.2 points or less. Item by item, 159 of the 259 best sellers of seed 7 missed less than in round 12 and 89 missed more. On seed 11, 37 of the 44 missed more.
  - **Round 14** (code `f6dfe68`, the numbers above): in a run's first 27 days the owner divides an item's sales by the evenings it has seen so far, and no longer by 28 days. So a run's first weeks order more: 31%, 45%, 22% and 18% more units in January 2026 than in round 13. Over the year it is now 21.0%, 21.5%, 18.4% and 14.3%. In January and February 2026 together it went from 49.8%, 44.2%, 46.4% and 34.3% in round 13 to 46.8%, 39.9%, 42.7% and 28.3%. Nearly all of the gain is in the first three months. From July to December no seed moved by more than 0.2 points, and seed 23 got slightly worse (10.6% to 10.7%). Not every store gained: 93 of the 128 miss less than in round 13 and 33 miss more. The worst store of seeds 42, 11 and 23 misses more than the worst store did in round 13.
  - The stores now hold 19% to 35% more units per variant than in round 10.
- **Two years on the newest code** (728 days from 2026-01-05, all four seeds, code `d80c650`). In the calendar year 2027, 11.3%, 13.6%, 9.2% and 9.4% of first choices are not met, against 21.0%, 21.5%, 18.5% and 14.2% in 2026. From March to December it is 11.1%, 13.7%, 9.1% and 9.7% in 2027 against 16.5%, 18.1%, 14.4% and 11.6% in 2026, and from July to December 13.5%, 14.0%, 9.3% and 9.7% against 12.3%, 16.0%, 12.5% and 10.7%. So a second year is better mostly in its first half: from July to December three seeds still improve by 1 to 3 points and seed 42 is worse by 1. Of the 30 stores short of money on nine evenings in ten in 2026, 14 still are in 2027 and none joins them; those 30 miss 21%, 7%, 17% and 8% of first choices in 2027, where they missed 40%, 33%, 39% and 27%. Most of that is the 16 stores that got out; the 14 still short miss 23% together, where they missed 42%. No product is launched after day 60 of a run, so a second year sells an ageing range.
- **Two years, earlier** (728 days, seeds 42 and 7) were made with the round 13 code (`378d022`), one code change before round 14. In the calendar year 2027, 11.2% and 13.6% of first choices were not met, against 21.7% and 22.3% in 2026. That is not only because 2026 has the bad first months: from March to December it was 11.0% and 13.8% in 2027, against 16.8% and 18.2% in 2026. So with that code the stores did not fall apart in a second year. With the older buying rule (code `0d1ead5`, the same two seeds) it was 26.1% and 34.3% in 2027, against 32.9% and 37.9% in 2026.
- **What the simple forecasting methods score** (round 14, all four seeds, each on an export, five test windows of 28 days, the first from August 18 and the last from December 8, 2026). In those windows the stores sold 154,664, 224,844, 95,872 and 125,372 units, and shoppers wanted 166,554, 246,100, 104,728 and 134,308. So sales show 91% to 93% of what was wanted. The lowest scaled scores against demand are 1.142 and 1.409 for seeds 42 and 7, both from the method called croston, and 0.875 and 0.984 for seeds 11 and 23, both from auto_ets_7. Those are the numbers a model has to beat, each on its own run. On seeds 42, 11 and 23 the best score without the scaling is a hair lower (1.133, 0.873 and 0.981), so there a model should beat that too. It is a trial on data that is not fit for training, and not a result. **In a second year** (the same four seeds for 728 days, code `d80c650`, five windows from August 16 to December 6, 2027) the lowest scaled scores against demand are 0.862, 0.893, 0.940 and 0.942, all from auto_ets_7, and the stores sold 91% to 93% of what was wanted. "Same week last year", which needs more than a year of history, then scores 1.033, 1.202, 1.056 and 1.059 against sales, worse than a 28-day average on every seed (0.809, 0.782, 0.968 and 0.923). On seed 11 the best score without the scaling (0.938) is a hair below the scaled one, so there a model should beat that too.

## Oddities worth knowing

Where nothing else is said, the counts here come from the four runs of round 14, in the order seed 42, 7, 11 and 23. Other runs differ. `run_report.md` has most of these numbers for the run you are looking at.

- **The largest known problem: best sellers still run out more than slow items do.** Items asked for 40 times or more in 28 days miss 26%, 28%, 29% and 18% of first choices, and their shelf is empty on 12% to 18% of days. Items asked for 1 to 4 times miss 12% to 16% and are empty on 10% to 13% of days. We would expect a careful owner to do the opposite. It is not only that busy stores differ from quiet ones: in all 38 stores that have both kinds, the best sellers miss more. These few items (129, 259, 44 and 98 of them) are 19% to 50% of all first choices not met. More than nine in ten of them are in the eight busiest stores of their run. The reorder rule now plans for the wait the owner has seen and keeps safety units for anything with 3 sales or more in 28 days. Nearly every best seller misses less than in round 10, by 12 to 20 points on average. It is not enough. Of the first choices these items missed, 39% to 44% came while a delivery was late. Another 27% to 46% came while one was on its way and not late, and only 0% to 7% with nothing on its way. For nearly all the rest the record still showed stock the evening before.
- **An owner who corrects for empty shelves is not enough.** The buying rule orders at the pace of recent sales, and an empty shelf has no sales. Since commit `9864826` the owner divides those sales by the days the item was in stock (`stock_aware_buying`). That helped a lot. It was last measured on an older round (code `761deb5`, seed 42), before the owner kept more of what sells. There the best sellers missed 48% of first choices with the switch on and 74% with it off, and all items together 36% and 52%. What it is worth with the present rule is not measured.
- **The slowest items did not get better.** Items asked for less than once in 28 days miss 19%, 15%, 20% and 16% of first choices, and in round 10 it was 19%, 15%, 19% and 15%. The longer wait and the safety units only start at 3 sales in 28 days, and these items reach that on fewer than 2% of the days they are on offer.
- **Shelves are empty too often.** Sales in this data are held down by missing stock, and by a different amount for each seed. There are 29% to 41% fewer empty spells than in round 10. Look at `days_in_stock` in the weekly table before you score anything, and know that a week with stock in some size still misses the shoppers who wanted another.
- **The first two months of a run are much worse than the rest.** In January and February 2026 together, 47%, 40%, 43% and 28% of first choices are not met. From March to December 2026 it is 16%, 18%, 14% and 12%. March is still in between, with 15% to 27%. In 123 of the 128 stores the first two months are the worse ones. Seed 7 had another bad month in July, with 27%, and why was not measured. A store starts with 4 to 14 weeks of stock in the sizes its buyer guessed, and a first box often takes four weeks or more (55%, 35%, 58% and 11% of the order lines that brought anything). Treat the first 90 days of a run as a store finding its feet, and do not test a forecast on them: they miss 23% to 39%, and the days after them 11% to 17%. `run_report.md` has the table by month for every run. (Before Ishnoor's `edf583d` opening stock did not follow how busy a store was, and the bad start lasted half a year. On seed 42 it was 83% in January 2026, 53% in April and 36% in June.)
- **Until Dec 27 a sold-out item was never ordered again.** The rule now aims for at least one unit of everything the store carries, except a launch that never sold. Between 82% and 87% of variants were ordered at least once in the year. Data made before commit `da6b000` has the old behaviour.
- **Between a quarter and a third of order lines come late.** The first box came after the promised day for 34%, 33%, 29% and 25% of the order lines that brought anything, and never before it. A late one was about two weeks late in the middle case (14 to 17 days). Between 8% and 12% of order lines had brought nothing by the end of the run. Between 39% and 53% of those were cancelled whole, and nearly all the others were still on their way.
- **Many variants open with 0 units.** That is 21% to 23% of the variants already launched on the first day. The generator sets 12% to 0 on purpose. Others get there by rounding: a quiet store expects to need less than one unit of many sizes, and chance decides whether it gets one or none.
- **The smallest stores are small, and some do badly.** The quietest store of each run had 1,656, 1,590, 1,589 and 1,909 requests in the year, which is 30 to 37 a week. Before the traffic floor (`traffic_floor`) the quietest store of seed 42 had 248 in the year, for a range of 267 variants, and 89% of its shoppers missed their first choice. Six stores of the 128 still miss more than half of first choices: two of seed 42, none of seed 7, three of seed 11 and one of seed 23. All six have fewer than 45 requests a week. The buying rule that helped the best sellers did not help them: each is within about 4 points of what it missed in round 10. Five of the six miss more than in round 13, by 0.4 to 4.2 points. **Why, measured by tracing the six:** on every evening of the year each of them wanted to order something and had no free money for it, and 98% to 99% of the order lines they wanted were put off. Our interim suppliers sell 1, 6 or 12 units of one size at a time, and a shop with 30 to 45 requests a week that must take 6 or 12 of a size has its money in stock that does not sell (they ordered about twice what they sold). In stores with under 60 requests a week, items from a supplier with packs of 12 miss 35% of first choices, with packs of 6 27% and with single units 24%. In larger stores it is the other way round (14%, 18% and 24%), because there the extra units are a useful margin. A trial with packs of 1, 2 or 3 took the worst store of each seed from 65%, 42%, 65% and 53% to 50%, 38%, 40% and 24%, and all stores together from 21.0%, 21.5%, 18.4% and 14.3% to 22.7%, 22.8%, 20.4% and 15.7%. The packs are an interim value and were not changed. **It is more than six stores.** The hidden table `deferred_orders` (added after the tracing) shows 8, 3, 10 and 9 stores of the four runs, 30 of 128, with an order line they could not pay for on nine evenings in ten or more. They hold 3.6%, 1.0%, 7.7% and 7.2% of the requests and miss 40%, 33%, 39% and 27% of first choices. The 18, 19, 15 and 14 stores that are short on fewer than one evening in ten hold 83% to 94% of the requests and miss 20%, 21%, 17% and 13%. In January 2026 17, 13, 19 and 18 of the 32 stores put a line off at least once, and in December 8, 4, 10 and 11.
- **Stores of one run differ 22 to 51 times over in size.** For seed 42 that is 1,656 requests in the year against 48,458, and for seed 7 it is 1,590 against 80,710. The store that sold the least sold 648, 1,208, 724 and 998 units in the year, so 12 to 23 a week. The worst store misses 65%, 42%, 65% and 53% of first choices, and the best 10%, 6%, 8% and 7%.
- **Launch days are counted from the run's first day.** The same seed with another first day gives the same products with their launches moved along. Without `steady_start` every run has launches of the opening range in its first 60 days, whatever the season, and without `collections` it has no others. The days of collections are dates of the year and do not move with the run.
- **Between one sale in eight and one in five comes back** (14%, 17%, 13% and 18% of sales). The share per store runs from under 1% to 40%. Nine in ten of those go back on the shelf.
- **The record and the shelf disagree on 4% to 5% of variant-days.** On 0.1% to 0.2% the record says there is stock and the shelf is empty. First choices that failed on exactly that were 3,728, 8,033, 1,424 and 2,483, or 3% to 6% of those not met. Before the owner counted items that suddenly go quiet (code `817ba49`) it was 18% to 27%. Such a spell now lasts 3 or 4 days in the middle case. Units lost without a record came to 0.7% to 1.5% of units sold, and 3% of deliveries that brought goods were typed in wrong. Of the 60,808 to 69,528 counts in a run, 6% to 7% found a difference.
- **A wrong record can still last for weeks.** It stays wrong for 12 to 17 days in the middle case, and the longest took 261 to 332 days. An item that sells often is now counted soon after it goes quiet. One that sells rarely is only counted after 28 days without a sale, and nothing is counted twice within 28 days unless the record goes below zero.
- **Cash piles up**, because a store's only cost is its stock. There is no rent and no wage. Over one year the 32 stores together went from 5.3 to 28.5 million in the bank for seed 42, 7.1 to 41.1 for seed 7, 2.9 to 16.2 for seed 11 and 3.5 to 19.4 for seed 23. Over two years it grew about tenfold, measured with the round 13 code (`378d022`): from 5.3 to 55.8 million for seed 42 and from 7.1 to 75.2 for seed 7. (US and Canadian dollars are added as plain numbers, only to show the size.) No store ever went below zero. The lowest any store came to in the four one-year runs was 3,205.
- **Few sales are keyed in late:** fewer than one in a hundred. For seed 42 it was 2,865 of 390,654 in the year.
- **Four suppliers serve every store.** Trouble at one delays the orders of all its stores in the same two weeks. Whether an order line is cancelled is drawn line by line, except in an order of `cartons`, where all sizes share one draw.
- **`weekly.py` does not use the store's time zone yet.** The `stores` table has it. `weekly.py` treats a day as over once its closing stock count is in. Use the `day` column for the store's own date.
- **The first week of a launch is usually short.** `days_on_offer` in the weekly table says how many days it had.
