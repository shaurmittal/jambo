# Agent 3 (adversarial realism challenge): progress and handoff

This file is the place to start if another session takes this audit over. It is updated at the end of every stage.

## What is being audited

| Item | Value |
| --- | --- |
| Repository | `jambo`, simulator under `ml/src/jambo_ml/simulate/` |
| Branch and commit audited | `shaurya/simulation` at `b289c9c` (30 Dec 2026, docs-only merge on top of simulator code `a37bec4`) |
| Audit worktree | `/Users/shauryamittal/Desktop/jambo-sim-audit3`, branch `shaurya/reality-audit-3` (created from `b289c9c`, nothing committed, nothing pushed) |
| Configuration | The audit lane's `EVERYTHING` in `ml/src/jambo_ml/simulate/audit/dice.py`. It is the "sixth column" set the founders are judging: every wired setting on, except `one_back`, `credit_line`, `seasonal_sells_out` |
| Run shape | 32 stores per seed, 480 days, first day Monday 5 Jan 2026 |
| Simulator code changed by this audit | None. Only new files under `ml/docs/reality-audit/agent-3/` and git-ignored files under `ml/data/` |

## Rules this audit keeps

- No simulator code, parameter or test is changed. No model is trained.
- The Mendeley real dataset is not read and sets nothing.
- One heavy job at a time on this Mac. Runs use at most 4 processes.
- Other agents' conclusions (`ml/docs/audit/FINDINGS.md`, `ml/docs/realism/WEAKNESSES.md`, `GAP.md`, the leak audits, any other `reality-audit` folder) are NOT read until my own findings are written down. Mechanism descriptions (the `ml/docs/world/*.md` papers) may be read, and every claim in them is checked against code before it is used.

## Where things are

| What | Where |
| --- | --- |
| Deliverables (documents 01 to 18) | `ml/docs/reality-audit/agent-3/` |
| Experiment scripts (kept, git-ignored) | `ml/data/_tools/audit3/` |
| Generated runs (git-ignored, can be deleted and remade) | `ml/data/audit3/` |
| Runner | `uv run python data/_tools/audit3/run_base.py SEED STORES DAYS [JOBS] [NAME] [setting=value ...]` from `ml/` |

## Stages

| Stage | State |
| --- | --- |
| 0. Set up worktree, pin version and configuration | Done |
| 1. Read the engine | Done |
| 2. Read the demand side | Done |
| 3. Read the owner side | Done for what the documents use. `assembly_back_office.py` was read in parts (see document 18 for the lines not read) |
| 4. Baseline run (seed 42, 32 shops, 480 days) | Done. 705 s, 41,332,648 rows, in `ml/data/audit3/base-seed42-32x480/` (343 MB, git-ignored). **Deleted on 30 Dec 2026 once every number was written down**, as the one-heavy-job rule for this Mac asks. Remake it with `run_base.py 42 32 480 4` (about 12 minutes) before rerunning `case_studies.py`, `a1` to `a10` or any baseline measurement |
| 5. Controlled experiments | Done. Demonstrations D1 to D4. Seventeen runs of 12 shops x 365 days: the control `c0` and sixteen with a setting changed (`x1a` to `x18`, some numbers unused), each boiled down to `ml/data/audit3/summaries/<name>_{stores,days}.parquet` and its folder deleted. Compare with `compare_money.py c0 RUN ...` (keeps the two currencies apart) |
| 6. Case studies from the baseline run | Done (`case_studies.py` writes document 13) |
| 7. Write documents 01 to 18 | Done. All eighteen are written |
| 8. Only then: read other lanes' findings and note agreements and disagreements | Done, after documents 02 to 17 were written. Read: `ml/docs/realism/WEAKNESSES.md`, `WHY-SHOPS-STRUGGLE.md`, `OWNER-ANSWERS.md`, a summary of `GAP.md`, the top of `LOST-SALES.md`, `ml/docs/audit/FINDINGS.md`. The comparison is in document 18 |

## Documents

| Document | State |
| --- | --- |
| 01 Executive summary | Written (last, 30 Dec 2026) |
| 02 Assumption register | Written by `render_register.py` from `ml/data/_tools/audit3/register/r*.py`: 129 full entries, 46 short. Edit the chunks, not the markdown |
| 03 Owner and employees | Written |
| 04 Customers and demand | Written, complete |
| 05 Daily operations | Written, complete |
| 06 Inventory and purchasing | Written |
| 07 Suppliers | Written |
| 08 Finance and cash flow | Written |
| 09 External environment | Written |
| 10 Data quality | Written |
| 11 Interactions and feedback loops | Written. Holds the full paired-run table |
| 12 Missing real-world behaviours | Written, complete |
| 13 Ten case studies | Written by `case_studies.py` (+ `case_notes.py`, `case_head.md`) |
| 14 Adversarial tests | Written (13 scenarios, each traced or tested) |
| 15 AI training and evaluation risks | Written |
| 16 Roadmap | Written |
| 17 Questions for retailers | Written |
| 18 Source coverage and unknowns | Written. Holds the comparison with the other lanes and the five late corrections |

## Scripts (all in `ml/data/_tools/audit3/`, git-ignored, run from `ml/` with `uv run python ...`)

| Script | What it does |
| --- | --- |
| `run_base.py` | Makes a run with the audited settings, optionally with one setting changed |
| `summarise.py NAME` | Boils a run folder down to two small tables |
| `batch1.sh`, `batch2.sh` | The paired runs, one at a time |
| `compare.py RUN ...`, `compare_money.py CONTROL RUN ...` | Set paired runs side by side. Use `compare_money.py`: it never adds US and Canadian dollars |
| `a8_adversarial.py`, `a9_adversarial2.py` | Traced baseline evidence for the thirteen scenarios of document 14 |
| `a10_loops.py` | Document 11: does good service grow a shop, what piles up over the run |
| `coverage.py TRANSCRIPT.jsonl` | Document 18: which simulator files this audit really opened, from the session's own record |
| `a1_profiles.py` | One row per baseline shop |
| `a2_daily.py` | Busiest hour vs wage bill, ordering rhythm, predictability, errors vs busyness |
| `a3_corr.py` | Do shops move together; each shop's biggest days |
| `a4_economics.py` | Unit economics, shelf depth, the owner's eye |
| `a5_records.py` | How wrong the records are |
| `a6_demand.py` | Baskets, substitutes, discounts, stayed-home |
| `a7_cash.py` | Cash result before and after the owner |
| `demo_demand.py`, `demo_demand_full.py`, `demo_best_worst.py` | Demonstrations D1 to D4 on the demand code |
| `case_studies.py` | Document 13 |
| `render_register.py` | Document 02 |

## Corrections made to my own first findings (keep these: they show what was tested)

- Finding 3 said the content of the range does not change how many ask. Test D4 showed it does: removing the best-selling half of styles cost 14% to 78% of requests. What remains true: fads, trends and seasons add no asker, stock on hand is not counted, and nothing brings a new visitor.
- A note said the second basket item is always the same size. Measured: 68% of multi-item visits are one size (exchanges and next-size tries make up the rest).
- One paired run (the control, `c0`) was lost when my batch script deleted its folder after the summariser failed on a missing table. Fixed in `summarise.py`; `batch2.sh` reruns it.

## Findings noted so far (raw, from code reading; each is to be tested before it goes into a document)

1. **No staff exist in the day loop.** `StoreRun._serve` answers every shopper the instant they arrive. There is no queue, no number of people on the floor, no limit to how many can be served in an hour. Staff appear only as a wage bill. `cuts_hours` says in its own description that "the shop is open as long as before and nobody is served differently".
2. **A delivery is on the shelf and in the record at the opening instant of its day** (`_mornings_events`, `_receive`). Nobody unpacks, tags or shelves it.
3. **Total demand of a store does not depend on what it sells.** In `choice.prepare_kinds` the chance that a visitor asks for something is `conversion x (discounted scores / undiscounted scores) x pull`. Trends, seasons of a style, fads and appeal only move shoppers between styles of the same size. A "viral" shoe brings nobody new into the shop.
4. **List price has no effect on demand.** Only a discount from list does, and only in the stores whose shoppers react at all (`markdown.py`: 37.5% of stores by default with `store_product_rules`). A shop priced at 3.5 times cost converts like one at 1.35 times.
5. **Shoppers have no identity across days.** Every visitor is a fresh draw keyed by store, date and visit number. Memory exists only as store-level aggregates (`lost_shoppers`) and short waiting lists (`comes_again`, `patient_shoppers`).
6. **One size run per store.** Footwear is sizes 6 to 12, whole sizes, no widths, no men's, women's or kids' ranges. One size curve per store applies to every style (bent a little per style by `size_lean`).
7. **Products have no category.** A style has a cost, a price, 1 to 3 colours, a supplier and a hidden lifecycle shape. There are no boots, sandals or sneakers, so weather cannot move product mix. Weather is one number per time zone per three days and only scales traffic.
8. **Style ids are local to a store.** No two stores carry "the same shoe".
9. **Calendar seasons are Christmas, Black Friday, Boxing week, back to school and a quiet winter.** No tax-refund season, Easter, Mother's Day, prom or wedding season, payday cycle.
10. **Return rate is drawn uniformly from 0 to 40% per store** (`shopper.preferences`), and conversion from 5 to 65%.

11. **The owner cannot hear a request.** `_line` holds sales and stock, never a count of people who asked. store-19 did not reorder its most-wanted shoe for eleven months while 575 people asked for one size.
12. **Yearly totals are plausible, days are not.** store-27: 54 pairs a day and up to 75 asking shoppers an hour on 42 paid staff-hours a week; wage share of sales 10.5%.
13. **Owner works like software.** Orders on a median of 155 of 480 evenings (about weekly per brand; two shops order from a brand five to seven times a week), a few sizes of stock checked on 75% of shop-days (a record really corrected on 51%), 96.9% of supplier bills paid on the exact due day and none early.
14. **Stock has no body and no cost.** Deepest single size 428 units. Tripling opening stock (free) raised cash and margin with no penalty. 41% of end stock at cost had not sold in 90 days.
15. **Most shops cannot pay their owner.** In 23 of 32 the owner took more than the shop made in cash; 12 paid out more than they took in before the owner; 16 began a rescue effort; 4 closed.
16. **No number is tied to a measurement.** Module headers say "Every number is OUR ASSUMPTION". A few ranges are a founder's estimates.
17. **Product seasons start on random dates.** Baseline: season starts spread evenly over all twelve months.
18. **Records are wrong inside a perfect file.** 12.2% of size-days wrong, but no duplicate codes, no misc key, no unlinked returns, a stock level for every size every day.

19. **Refusing to mark down wins.** Paired run with markdowns and campaigns off: gross margin +18% (CAD shops) and +13% (USD shops), higher in 12 of 12 shops, cash +13% to +14%.
20. **Cutting staff hours is free.** `cuts_hours` on vs off: identical sales; the one shop that cut saved $1,135.
21. **Wrong records are nearly harmless.** All record-error settings off: units +0.3% to +0.5%, margin within 0.2%.
22. **Supplier credit, the rescue ladder and the informed opening order each change a year's outcome by under 1%** in the 12-shop sample (none of those 12 closed, so this says little about distressed shops).
23. **A plain "weeks of stock" rule matches or beats the simulated owner** (fewer misses in 10 of 12 shops).
24. **No upward loop.** Rank correlation between a shop's 2026 fill rate and its growth in visits a year later: 0.01.
25. **Popular sizes are out of stock as often as unpopular ones** (29% of days for the most wanted tenth and for the least wanted half).
26. **Correction to document 04 and register D-21:** `patient_shoppers` is shoppers who wait for a markdown, not for stock. `comes_again` is the one for stock, and in about a third of shops the shop takes a name (hidden from the owner).
27. **Coverage, honestly:** about a third of the simulator's lines were read line by line (see document 18). For 27 files only the numbers and their comments were pulled out by search.
28. **Corrections made late, all in the simulator's favour** (details in document 18): (a) stock is *checked* on 75% of shop-days and a record really corrected on 51%; whole-shop counts are once or twice a year as the founders said. (b) Orders are ordinary when grouped by brand and evening (middle order 4 lines, 24 units, $752); "one order per size" is how the records are kept, not how the owner behaves. (c) Owners do cancel late orders, half of them within 12 days of the promised day. (d) The code credits a founder for 17 register entries, not 5.

## State at handoff (30 Dec 2026)

- All eighteen documents are written. Nothing is committed or pushed. Branch `shaurya/reality-audit-3` holds only new, untracked files under `ml/docs/reality-audit/agent-3/`.
- Nothing under `ml/src/` or `ml/tests/` was changed.
- The small per-run summaries in `ml/data/audit3/summaries/` are kept (they are what `compare_money.py` reads). The big baseline folder is deleted and can be remade.
- Not done, and listed in document 18: the test suite was not run, two thirds of the source lines were not read line by line, and every run used seed 42.
- If the audit is continued, the most useful next step is to repeat the paired runs on a second seed, starting with markdowns off (`x5`), stock times three (`x1a`) and hour-cutting off (`x2`).
- Document 01 also exists as a private page in Shaurya's Claude account, titled "Shop simulator reality audit" (made from the markdown by a small converter; the markdown is the source). If document 01 changes, the page has to be remade.
