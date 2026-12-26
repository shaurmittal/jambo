# Leak audit of the observed layer, 27 Dec 2026

The simulated data is only useful if a method cannot find the hidden answers through a side door. A model is tested on recovering what shoppers wanted from what a store's own systems show. If the observed rows gave that away some other way, a good score would mean nothing.

On the night of 27 Dec an auditor (an Opus agent with no part in building the simulator) was given one job: using only the `observed/` folder of a run, recover hidden facts better than an honest method could, then score each attempt against the hidden tables. It attacked the runs made at commit `a5a2144`: seed 42, 32 stores over 365 days, and 2 stores over 90 days with its eleven siblings.

**Verdict.** Inside one run, nothing in the rows names a shopper who left with nothing. The numbering, the row order, the timestamps and the ids all held. Three things are real leaks, and three more are habits of the generator that a model could learn and a real store would not have.

## The three real leaks

| # | What leaks | How | How bad | What was done |
| --- | --- | --- | --- | --- |
| 1 | **The seed, and with it everything.** | The run's name is on every observed row as `run_id`, and the name contains the seed. Even without it, trying seeds 0 to 199,999 against the `stores` table took 4 seconds and only 42 matched. With the seed and the code, 51,029 of 51,029 requests of three stores were regenerated exactly. | An ordinary forecasting model cannot run the simulator, so it cannot use this. A coding agent, or a person tuning against a test set, can. | Closed at 04:58 (commit `915813b`): the export drops `run_id`, has no manifest or run report, and refuses a folder name with the run's name or seed in it. Tests search an export's bytes, rows and file names for the seed and the run's name. Rule 2 below still matters, because a small seed can be found from the `stores` table alone. |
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
| C | Opening stock against the hidden size weights: 0.96 | 0.73, while a year of sales gives 0.98. A store's first buy is now a guess, and sales teach more than it does |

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
