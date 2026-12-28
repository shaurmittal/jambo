# Third leak audit, 28 Dec 2026: the thirteen settings proposed for training

The first audit is `leak-audit-2026-12-27.md`, and it says why a leak audit is needed. This one was run on the night of 28 Dec by an Opus agent that built none of the simulator. It attacked the four runs made with the thirteen settings proposed for training data (code `4a1cfc9`, seeds 42, 7, 11 and 23, 32 stores, 365 days, the owner's buying, offers on).

**How far to trust it.** Every number here was computed once, by that agent, with its own scripts. Nobody has recomputed them. The agent's report is below as it wrote it, except its last paragraph.

**What follows from it** (this part is by Shaurya's session):

- **Nothing blocks on a side door inside one export.** The freeze still needs the two old rules kept: train and test on large random seeds, never on 42, 7, 11 or 23, and never give one model two runs of one seed.
- **The habits are the work list for the world.** Habits A to E and G to L are in `simulate/world/`. This session has those folders until Ishnoor's GPT is back, and they join the piece "numbers that are the same in every store". Habit F is in the runtime and is this session's.
- **Habit A is the one to fix first.** A store's opening stock tells its hidden demand level on its first day, better than a month of sales does. A model could learn to read demand off the first stock count, and a real store's opening stock is not that well informed.

**Verdict.** Inside one export, no attack named a shopper who left with nothing better than an honest method does, and nothing showed the future. The thirteen settings opened no new side door. The two known leaks around an export are still fully open for these runs (the seed is small enough to find in seconds, and two runs of one seed name lost shoppers), and the strongest new-to-measure habit is that opening stock gives away a store's hidden demand level on day one.

Data: seeds 42, 7, 11, 23 (32 stores, 365 days, owner, offers on), all four unless said otherwise. Input is the export made with `export.py`, except leak 2 and the check for the future, which read the observed layer without `run_id`. Hidden tables were used only for scoring.

## REAL LEAKS

| # | What | How | How bad | Input | Fix | Whose |
|---|---|---|---|---|---|---|
| 1 | **The seed, and with it every hidden row** (leak 1 of the first audit, still open while seeds are small) | Try seeds until the time zones in `stores` match. Or start at 0 and check guesses against `made_from` in `export.json` | `stores` alone: exactly one hit among 200,000 seeds, for each of the 4 seeds, in 2.1 to 2.2 s. One catalog row: 1.5 to 1.7 s, 2 to 5 or more candidates (I listed only the first five). `made_from`: 0.02 to 0.10 s, because these seeds are tiny. With the seed, 66,727 of 66,727 requests of 12 stores (3 per seed) were regenerated exactly. No honest method can do this. A forecasting model cannot either. A coding agent or a person tuning can | Export, plus the simulator's code | Train and test on seeds of 128 random bits. Never use 42, 7, 11 or 23 for a test. `made_from` adds no risk for a large seed | Integrating team (how runs are made; `generate.py`, `export.py`) |
| 2 | **Two runs of one seed name each other's lost shoppers** (leak 2 of the first audit, still open; price replay does not weaken it) | A sale at an instant in one run with no sale at that instant in the other | See the next table. Also names the item the shopper wanted, 85.5% to 99.6% right. Honest comparison: of variant-days with an empty evening record, only 12% to 19% had a lost shopper at all | Observed layer of both runs | Keep the rule: one seed, one split, one model. `exports_that_share_a_seed` caught both sibling pairs I gave it among six exports, with no false alarm. The data card says nothing calls it yet: make the training loader call it and refuse | Integrating team |

Leak 2 in numbers, attacking the owner run with offers on:

| Other run of the same seed | Precision (42 / 7 / 11 / 23) | Share of all lost shoppers named |
|---|---|---|
| last_month, offers on | 93.5 / 96.9 / 95.5 / 96.3% | 21 / 28 / 34 / 40% |
| weeks_of_stock, offers on | 98.1 / 98.6 / 97.8 / 96.4% | 31 / 51 / 41 / 64% |
| owner, offers off | 100% on all four | 4 / 3 / 6 / 8% |
| last_month, offers off | 100% on all four | 21 / 28 / 34 / 40% |
| weeks_of_stock, offers off | 100% on all four | 31 / 50 / 41 / 63% |
| All five together | 96.1 / 97.9 / 96.5 / 96.0% | 42 / 57 / 53 / 70% |

`stores`, `catalog`, `opening_stock` and `store_days` were identical in the four runs of each seed I compared (owner, last_month and weeks_of_stock with offers on, owner with offers off), as they should be.

**Leak 3 of the first audit (gaps in the numbering) is closed.** 0 gaps in 128 stores over the whole year. `available_at` never goes down as the number goes up, so no cutoff can show a gap. 20 cut exports, including one minute before, at, and one microsecond after a late entry, had 0 gaps.

## GENERATOR HABITS

Not side doors, but a model could learn them and real stores would not have them. Ordered by how much I think they matter.

| | Habit | Number | Suggested change | Whose |
|---|---|---|---|---|
| A | **Opening stock is the hidden demand level times 6 to 10 weeks, in every store.** One day of the allowed columns is enough: `recorded_units` plus `units_sold` minus `adjustment_units` gave the opening total exactly in 128 of 128 stores | Against the hidden expected requests a week, over 128 stores: r 0.987, median error 15%, on day one. The first 28 days of sales give 0.971 and 24%, and 90 days of sales 0.981 and 17%. (Errors after removing one common factor.) From day-one columns, R2 is 0.96 over 1,400 generated stores. **Limits:** for the requests that really came in days 1 to 90 it is worse than 28 days of sales (21% against 19%), and it did not help to predict the share of demand lost (R2 -0.11 without it, -0.15 with it) | Much wider cover (say 3 to 40 weeks), or a buyer whose own traffic guess is wrong | `world/catalog.py` |
| B | **Opening stock per style follows hidden appeal** | Within a store, r 0.46 with hidden appeal on day one (0.42 to 0.48 by seed). 7 days of sales give 0.61 and 28 days 0.70, so it only helps in the first days | Weaker or per-store link | `world/catalog.py` |
| C | **Every owner follows one exact ordering rule** | With the store's own policy draws (these need the seed) and every number read from the export: 160,379 of 160,387 order lines exact, and the hidden `deferred_orders` 1,174 of 1,174 with no false row. All 8 misses are in the last 30 days, probably because a bill not yet paid leaves the true units unsure (not checked one by one). From the export alone, with the habits guessed: 153,851 lines exact (96%) | Owners who round, guess or overrule | `world/merchant.py`, `world/buying.py` |
| D | **Suppliers' credits keep one exact waiting time** (new with `supplier_bills`) | After a supplier's first credit, the wait of every later one was known to the day: 7,324 of 7,324. So a dispute that passes that day will never be credited | Draw the wait per credit | `world/billing.py` |
| E | **A wrong bill has only two shapes** (new) | Every overcharge was exactly one unit or exactly 5%, never anything else and never too low. Every credit was the whole overcharge (7,337 of 7,337) | A range of sizes, some bills too low, partial credits | `world/billing.py` |
| F | **The owner pays for the true units while the stock record stays wrong** (new) | Payment divided by unit cost was the true delivery in 153,478 of 153,478 paid deliveries, including all 3,785 typed in wrong. Only 94 of the 3,952 variant-days where the export shows a wrong delivery had a count that day | An owner who finds a wrong bill should also fix the record, or should miss some wrong bills | `assembly_back_office.py` (integrating team) |
| G | **Trouble moves a supplier's whole fortnight by one exact number of days, in all stores** | On the promised day, other late boxes gave the exact lateness: 426 of 517, 856 of 1,074, 140 of 168, 146 of 184 (79% to 83%). The commonest lateness is right 6% to 8% of the time. It applies to 0.5% to 2.1% of orders | A small extra delay per order | `world/network.py` |
| H | **Trends change on the same fortnight grid in every run** | A style's share of its store's sales moves threefold in 9.5 / 6.6 / 5.5 / 6.2% of style-weeks at a grid step, against 4.2 / 3.7 / 2.6 / 3.0% in mid-fortnight. 13 to 21 of 32 stores have trends | Random start and length | `world/lifecycle.py` |
| I | **A first box marked `/partial` is always followed by exactly one more** | 25,420 of 25,420, always 1 to 14 days later. No order ever had three boxes. No box ever came early | A longer tail, sometimes a third box or none | `world/supply.py` |
| J | **Offers are decided every 28 days exactly** | The store's hidden campaign day was found from `price_changes` in 128 of 128 stores. Only 15, 25 and 40% off exist | Uneven gaps, more discount sizes | `assembly_back_office.py`, `world/promotions.py` |
| K | **Nobody returns after about 30 days** | Longest gap 31 or 32 days. 0.03% to 0.07% of returns are over 30 | A longer tail | `world/shopper.py` |
| L | **Prices do not look like prices** | Only 0.9% to 3.5% of list prices end in .99, .95 or .00 | Price points | `world/catalog.py` |
| M | **Stores of one run share weather** | Daily sales left over after season and weekday correlate 0.024 (+-0.018) within a run and time zone, and 0.004 or less otherwise. Small and realistic | None. Keep holding out whole seeds | - |
| N | **Cartons are almost absent, and visible when they occur** | 28 to 47 order lines a run cost less than the catalog cost, and 37 to 76 deliveries a run do not have 30 days to pay. No hidden table says which orders were cartons, so this is a count and not a score | None needed for leaks | - |

## Fine as it is: a real store could work it out too

- **True units of a delivery typed in wrong.** For orders that came in one box, units ordered minus units cancelled gave the truth in 125,097 of 125,097, and found all 2,931 typing mistakes on the day itself. The supplier's bill alone is now a poor guide: only 22% to 52% of the mismatches it flags are typing mistakes, because bills can be wrong. Correcting the record this way cuts wrong variant-days from 4.4 / 5.2 / 5.0 / 4.1% to 3.4 / 3.5 / 4.0 / 3.0% and finds 13% to 36% of the days when the record has stock and the shelf has none, with no false alarm. (For orders in two boxes this uses the payment, which comes about 30 days later.)
- **The hidden `deferred_orders` list.** From the export alone, using the published ordering rule: 1,144 of 1,174 rows found (97%), 91% of flags right. By seed, precision is 87 / 93 / 95 / 88% and recall 98 / 100 / 99 / 93%. A simple rule (record empty, nothing coming, nothing ordered) gets 170 right out of 125,282 flags. It is the owner's own wish, so a real owner knows it. It is worked out from visible rows and says nothing more about shoppers. Only 16 of 128 stores have any.
- **Cash and payables.** Every cent on 46,720 store-days is explained by visible postings. Opening cash is a formula of the catalog and the opening stock in 128 of 128 stores.
- **Stores with days when nobody comes** ("zero-inflated"): counting days without a sale gave the right answer in 66 of 76 busy stores. This is learned from behaviour.
- **Dates after the cutoff in an export:** only launch plans, promised days and due days.

## Attacks that failed

- **Ids and text columns:** `obs-` ids equal the row number in every row, and the numbers count visible rows only. No request or visit id in any text column.
- **Classifier for "a shopper left with nothing on this variant-day"**, trained on two seeds and tested on the other two, both ways (45% sample, days from 5 April). Average precision, honest 0.480 and 0.473. With ids, order and clock 0.478 and 0.448. With orders, bills, cash and credits 0.477 and 0.456. With everything 0.477 and 0.445. AUC stays within 0.991 to 0.994. Ids, order and clock without the honest inputs get an AUC of 0.60 and 0.61 (average precision 0.009 and 0.013). That is not zero, because this set includes style numbers and the time of the last sale, but it adds nothing to the honest inputs. A change of random state alone moves average precision by about 0.015. The simple rule (empty record times recent sales) gives 0.400 and 0.384.
- **Second choice or first choice at the till:** honest AUC 0.766 and 0.757, with clock digits, gaps and numbers 0.771 and 0.749, digits alone 0.499 and 0.499.
- **Microseconds against leaving empty-handed:** correlation 0.001, 0.001, 0.001 and 0.004 (chance +-0.003 to 0.004; seed 23 is just over its band of 0.0034, one of four).
- **Rows visible before they happened:** 0 in any table. Only late sales have a later `available_at` (1,723 / 3,780 / 1,013 / 1,150).
- **The future in an export:** 20 exports at five moments equal the whole export filtered by `available_at`, with no reference to a row not yet visible. Two runs made again with 157 days (seeds 7 and 11 only) were identical to the long runs, 0 of 1,638 store-tables different, both mid-day and after the last close.
- **Per-store hidden rules from day-one columns** (1,400 generated stores): trends 0.48, no reaction to markdowns 0.48, kind of style 0.46 and 0.51, yearly wave 0.48, zero-inflated 0.50, uneven days 0.49, hours 0.50, substitution 0.50, the four operation rules 0.46 to 0.51 (AUC, chance +-0.03 to 0.04). Return share, review days and cash buffer: R2 below 0. Flat weekends first looked like 0.55, but on 3,000 fresh stores of ten other seeds it was 0.506 (+-0.024).
- **Late or cancelled deliveries read off the order row:** AUC 0.48 to 0.51, ids and position included.
- **Partial refills and flexible first buys:** they are inside the exact rebuild of habit C, so they carry nothing hidden.
- **Run name, seed name, `run_id` or code revision in the bytes of the four whole exports:** none.
- **Instants shared between stores:** 1 among 1,492,902 sales, about what chance gives.

**The allowlist.** I found no allowed number that is a side door. An empty `recorded_units` is the honest signal itself (12% to 19% of such variant-days had a lost shopper). `units_sold`, `paid_cents` and `adjustment_units` were only tested inside the classifier's honest and side-channel sets, not each alone. `recorded_units` with `units_sold` carries habit A. That is the only allowed input I would act on.

## What I did not get to

- Rebuilding the random generator's state from sale times without the seed. The busiest day has 7,942 visits (seed 7), and no store-day had more than 3,123 sales, so most visits stay unseen. I judged it impractical and did not try it.
- Whether a real forecasting model picks up any of these habits. None was trained.
- Markdown reaction learned from behaviour, the 91-day price-feeling blocks, and the owner's counting rhythm were not measured.
- Runs of two years, the 1,000-store runs (not opened), and siblings with another opening stock.
- The scoreboard and scoring problems of the second audit (rows 4 to 8) were not tested again.

The auditor's eighteen scripts and its exports are in a scratch folder on Shaurya's Mac and are not in the repository. The fourth session (the audit lane, `ml/docs/audit-session-brief.md`) is to make attacks like these repeatable.
