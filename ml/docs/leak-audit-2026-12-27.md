# Leak audit of the observed layer, 27 Dec 2026

The simulated data is only useful if a method cannot find the hidden answers through a side door. A model is tested on recovering what shoppers wanted from what a store's own systems show. If the observed rows gave that away some other way, a good score would mean nothing.

On the night of 27 Dec an auditor (an Opus agent with no part in building the simulator) was given one job: using only the `observed/` folder of a run, recover hidden facts better than an honest method could, then score each attempt against the hidden tables. It attacked the runs made at commit `a5a2144`: seed 42, 32 stores over 365 days, and 2 stores over 90 days with its eleven siblings.

**Verdict.** Inside one run, nothing in the rows names a shopper who left with nothing. The numbering, the row order, the timestamps and the ids all held. Three things are real leaks, and three more are habits of the generator that a model could learn and a real store would not have.

## The three real leaks

| # | What leaks | How | How bad | What was done |
| --- | --- | --- | --- | --- |
| 1 | **The seed, and with it everything.** | The run's name is on every observed row as `run_id`, and the name contains the seed. Even without it, trying seeds 0 to 199,999 against the `stores` table took 4 seconds and only 42 matched. With the seed and the code, 51,029 of 51,029 requests of three stores were regenerated exactly. | An ordinary forecasting model cannot run the simulator, so it cannot use this. A coding agent, or a person tuning against a test set, can. | Closed at 04:58 (commit `915813b`): the export drops `run_id`, has no manifest or run report, and refuses a folder name with the run's name or seed in it (the second audit found that check too thin, row 9 below). Tests search an export's bytes, rows and file names for the seed and the run's name. Rule 2 below still matters, because a small seed can be found from the `stores` table alone. |
| 2 | **Two runs made from one seed give each other away.** | A shopper walks in at the same microsecond in every run of a seed. A sale that is in one run and missing in the other names a shopper who left empty-handed. With a second run that had ten times the stock, 248 of 486 lost shoppers in the 90-day run were named with no false alarm. | Serious if two runs of one seed are ever given to the same model, or sit on both sides of a train and test split. Otherwise nothing. The same streams are what make "same shoppers, other stock" comparisons possible, so they stay. | Rule 1 below. |
| 3 | **A gap in the numbering counted sales not yet keyed in.** | A sale keyed in late took its row number at the opening time and became visible up to two hours later. Cut the data in between, and the highest number minus the count of visible rows was exactly the number of sales still waiting (127 of 135 such mornings, no false alarm). Twelve counts were also worked out on a record that already knew about a sale nobody could see yet. | Small: it says nothing about lost shoppers, and a cut at closing time is clean. But it broke the rule that nothing visible depends on a row that is not visible yet. | Fixed the same night (commit `623a084`): a late sale takes its number, and lowers the record, at the moment it is entered. Tests check that no cut just after an opening shows a gap and that no count depends on a sale nobody can see yet. In sweeps of two seeds the gap is gone on every late morning. |

## Rules that follow

1. **One seed belongs to one split.** Never give a model two runs made from the same seed, and never put them on both sides of a train and test split. A run of 90 days is the first 90 days of the same seed's run of 365, row for row, so the longer run holds the shorter one's future.
2. **A seed used for testing is large and random** (128 random bits) and is not written down next to the data a model sees. Small seeds can be found by trying them.
3. **A model is given an export, never a run folder.** `python -m jambo_ml.simulate.export` writes the observed tables as of a moment, without `run_id`, without the manifest and without anything hidden.
4. **Hold out whole seeds, not stores of one run** (see habit A).
5. **`style_id` is never a feature across stores** (see habit A).

## Habits of the generator a model could learn

These are not side doors. They are regularities that real stores do not have, and a model trained here would lean on them.

| | What | Numbers | Whose | Suggested change |
| --- | --- | --- | --- | --- |
| A | **Stores of one run are not independent.** `style-7` follows the same trend in every store, and stores in one time zone share weather. | Other stores' sales of the same style number correlate 0.31 with a store's hidden demand surprise (0.02 for another style number). Other stores' sales in the same time zone correlate 0.23 with a store's hidden visits. | Ishnoor (`world/lifecycle.py`, `_trend_group`, where it is meant; `world/scenarios.py`) | Shared weather is realistic. A shared trend for products that only share a number is not: key the trend on something a store does not print, or on a product id the catalog shares on purpose. |
| B | **Trouble at a supplier is all or nothing for 14 days.** Once two orders of a block were cancelled, every other order of the block is too. | 14 days after the promised day: 73 orders flagged as never coming, 73 right. | Ishnoor (`world/network.py`) | Draw the cancellation per order, or as a high chance instead of a certainty. |
| C | **Opening stock gives away the hidden size curve.** Every store's first buy is the true size weights plus noise. | A fit on the opening stock recovers the weights with a correlation of 0.96 on day one. A year of sales does only a little better. | Ishnoor (`world/catalog.py`) | Give each store its own, somewhat wrong, idea of its sizes. |

**Ishnoor changed all three within the hour** (his `e9d8ea3`, merged at 05:05). The same three checks were run again on a new 32-store year made from the merged code (`rev-e369a88`):

| | Before (`a5a2144`) | After (`e369a88`) |
| --- | --- | --- |
| A | Other stores' sales of the same style number against a store's hidden demand surprise: 0.31 (0.02 for another style number) | 0.04 (0.06 for another style number): no link left. Shared weather stays, as it should |
| B | 73 orders flagged as never coming, 73 right | At most 2 flagged, at most 1 right: a cancelled order no longer says anything certain about the others of its fortnight |
| C | Opening stock against the hidden size weights: 0.96 | 0.73, while a year of sales gives 0.98. A store's first buy is now a guess. The second audit found that someone who knows how the guess is made can still get 0.91 out of it, about as much as the first 28 days of sales (habit F below) |

Rules 4 and 5 stay. A style number still means nothing across stores, and stores of one run still share weather and regional shocks.

## What a real store could work out too (fine as it is)

- **A delivery typed in wrong** can be found from the supplier's bill, which is for what really came: 997 of 997, the true units exact every time. Correcting the record this way cuts the days on which it disagrees with the shelf from 4.0% to 2.8%. What is left is stock lost without a record.
- **How often items come back:** returns divided by sales matches the hidden return share with a correlation of 0.997.

## Attacks that failed

- **Lost shoppers from ids or gaps.** Over a whole run the numbers have no gap, and "numbers used that day" adds almost nothing to sales (it only counts visible rows).
- **Request or visit ids in observed text.** None in any column.
- **Patterns below the second.** The microseconds are uniform and unrelated to lost shoppers (correlation 0.0004).
- **A row available before it happened.** None in any table. Only the 1,708 late sales have a later `available_at`.
- **The future in rows already visible, at end-of-day cuts.** All 32 stores were run again to a random shorter length: 0 of 416 tables differed from the long run.
- **A return or a posting that points at a row not yet visible.** None.
- **The weekly table with a moving cutoff.** Over 90 cutoffs only cells explained by a late sale changed.
- **File order and Parquet metadata.** File order is the numbering, and the metadata holds nothing else.
- **Arrivals shared between stores.** No sale instant occurs in two stores.
- **Why a sale was late.** The entry time says nothing about the cause.
- **A store's conversion rate.** Visits are never shown, so it cannot be worked out.

## Not checked

- Seeds other than 42. Supplier lead times differ by seed, so habit B needs repeating elsewhere.
- Mid-day cuts by a full second run. They were covered by the numbering and count checks at opening only.
- A trained model that tries to use habits A to C together.

The auditor's scripts are in `ml/data/synthetic_v1/_leak_audit/` on Shaurya's Mac (ignored by git, like all generated data).

## Second audit, 05:36 to 05:54: an export attacked

A second outside agent attacked exports and nothing else, with the hidden folder as its answer key. The data was the 32-store year of seed 42 at commit `9864826`, its twin with `--no-stock-aware-buying`, and a 32-store year of seed 7 it made itself. Its scripts are in `ml/data/synthetic_v1/_leak_audit2/` (on this Mac only).

**Verdict.** Nothing inside one export names a shopper who left with nothing, and nothing in it shows the future beyond what a store would know. The numbering gap from the first audit is gone. The problems are around the export, in how experiments record and read their data.

### What is wrong around the export

| # | What | How it was shown | How bad | What is being done |
| --- | --- | --- | --- | --- |
| 4 | **The scoreboard writes the seed down, and a large seed breaks it.** | A run with a 128-bit seed went through the baselines command. The leaderboard line held the full seed twice (the `seed` column, and the run's name in `data_version`). Reading the file back then failed, and it stayed broken for every later run into that folder. | None for an ordinary model. High for an agent or a person tuning against a test set: `ml/results/` is tracked by git, and the seed gives all hidden data back. Today rule 2 cannot be followed at all. | Fixed at 06:42 (`817ba49`): the scoreboard holds the run's fingerprint and the one-way code for the seed that an export carries, never the seed or the run's name, and the seed column is read as text. |
| 5 | **The guard against two runs of one seed has blind spots and answers "different" when it cannot tell.** | `made_from_one_seed` caught ten kinds of pair and missed four: one run split by store, stores renamed, an export cut seconds after the first opening, and an empty catalog. Across 3,000 seeds it also gave 13 false alarms. | Serious only if a missed pair is used together. Two exports of one seed cut at 1 October still named 52,657 of each other's lost shoppers, 99.4% right. Nothing calls the guard yet. | Fixed at 06:23 (`88b15d4`): every export carries a one-way "made from" code for its seed, the guard compares codes, and it gives an error instead of "different" when it cannot tell. |
| 6 | **The scores against demand put true demand totals next to the leaderboard.** | `demand_scores.csv` holds the units wanted in the test windows. Scaling each forecast to that total moved its bias against demand from about -0.2 to about 0. | None for a model. Small to medium for anyone tuning. | Open, for the founders (recommendation 13): where scores of a test seed may be written. |
| 7 | **A fold's history held sales that were not keyed in yet.** | The baselines build one sales table without a cutoff and split it by day. 13 units over five folds for seed 42, none for seed 7. | Tiny in size, but it breaks the `available_at` rule. | Fixed at 06:42 (`817ba49`): each fold's history is the sales table as it stood when the first store opened that morning. On the newest year that took 15 late-keyed units out and moved scores in the third decimal only. |
| 8 | **The baselines could not run on an export**, so every experiment read a run folder. | An export was refused for having no manifest. | A broken rule, not an active leak: methods are only handed the table. | Fixed at 06:42 (`817ba49`): the baselines run on an export and give the same forecasts as on its run, byte for byte. `--answer-key` names the run to score against, and it is opened only after the last forecast is saved. |
| 9 | **The export's folder-name check looked at the last part of the path only.** | A folder inside one named after the run was accepted, and so was a name made of the first 12 characters of the fingerprint. | Low. | Fixed at 06:23 (`88b15d4`): the whole path is checked. |

**Can hidden data reach a forecast through the scoring step?** Not within one command: the hidden tables are read after the last forecast is saved, there is no shared cache, and the saved forecasts hold no demand. The routes across commands are rows 4 and 6. Nothing stops a method from opening files itself. There is no sandbox.

### More habits of the generator (all in Ishnoor's half, sent to him at 06:09)

Numbers are for seed 42 and seed 7.

| | Habit | Numbers | Suggested change |
| --- | --- | --- | --- |
| D | **Trends change on the same calendar days in every run.** They move when the day number divides by 14 (Sundays 1, 15 and 29 March 2026 and so on). | A style's share of a store's sales moves threefold in 15.5% and 10.9% of style-weeks on such a day, against 3.7% and 3.1% in mid-fortnight. After a jump up on such a day the share halves again 14 days later in 59% and 49% of cases, against 16% and 17% otherwise. | `world/lifecycle.py`: a random start day and length per region and seed. The price, weather and supplier blocks sit on fixed grids of the same kind (not measured). |
| E | **Trouble moves a supplier's whole fortnight by one exact number of days.** | On the promised day, one late order gives the exact day of the others: 407 of 522 and 710 of 908 right (78%), where the usual guess is exact 6% and 4% of the time. It applies to about one open order in twenty. | `world/network.py`: a small extra delay per order. |
| F | **The buyer's wrong size guess can be undone by someone who knows the recipe.** | Opening stock against the true size weights: 0.73 and 0.54 read plainly, 0.91 and 0.74 fitted with the recipe. The first 28 days of sales give 0.89. | `world/catalog.py`: draw the buyer's confidence from a range, and add an uneven error per size. |
| G | **Every owner uses one exact ordering formula.** | Every order line was rebuilt from the export alone: 34,579 of 34,579, and 51,113 of 51,113 for seed 7. | `world/merchant.py`: owners who round, guess or overrule. This also confirms that orders are worked out from observed things only. |
| H | **A second box follows fixed rules.** | A delivery marked `/partial` was followed by exactly one more message 1 to 14 days later, 5,126 of 5,126 times. | `world/supply.py`: a longer tail, sometimes a third box or none. |
| I | **Nobody brings anything back after 30 days.** | The longest gap is 31 days. | A longer tail. |

Whether a forecasting model would pick any of these up was not tested.

### Attacks on an export that failed

- **Numbering gaps.** No skipped number in five exports, and none at 23,630 awkward moments (one second and 90 minutes after each opening, at and just after each late entry).
- **A hidden event at the instant of an observed row.** Lost shoppers: none in either seed.
- **A trained classifier for "this request was not met"**, with whole stores held out: 0.9735 with honest inputs (sales, stock, price, calendar), 0.9734 with row numbers, clock digits and file positions added, 0.9737 with orders and delivery words added. The side channels add nothing. (The honest number is high because an empty shelf explains most unmet requests.)
- **Telling a second choice from a first at the till:** 0.625 with honest inputs, 0.625 with ids and clock.
- **The future in an export.** The same moment cut from the 90-day and the 365-day run gave identical rows in identical order, 13 of 13 tables, at midnight and at mid-day.
- **Rows that point at rows not yet visible, Parquet metadata, row-group layout, null patterns, the seed or run name in the bytes:** nothing.
- **Finding a large seed.** One catalog row tests a seed in 7.5 microseconds. Seed 42 falls in 1.5 seconds, 32 bits in under an hour on ten cores, 48 bits in about seven years, 128 bits never.

### Not checked this time

Rebuilding the random generator's state from sale times without the seed. The mid-day comparison for more than two stores. The two-year run. Whether a real forecasting model learns habits D to I.
