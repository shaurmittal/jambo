# 18. Source coverage and outstanding unknowns (Agent 1)

This file says exactly what Agent 1 read, ran and checked to write the assumption register (`02-assumption-register/`), what it did not, and what is still unknown. Agent 2 keeps its own coverage file in `agent-2/05-coverage.md`.

## What was audited

| Fact | Value |
| --- | --- |
| Code | `ml/src/jambo_ml/simulate/`: 135 Python files, 33,708 lines |
| Version | Branch `shaurya/simulation`, commit `b289c9c` (30 Dec 2026), in the worktree `jambo-shaurya-sim` |
| Configuration | The list called `EVERYTHING` (`simulate/audit/dice.py`, line 84): 97 options, 68 switched on beyond the defaults, three built rules left off (OFF-001) |
| Shops | 128: starting numbers 42, 7, 11 and 23, 32 shops each, 480 days from Monday 5 January 2026 |
| Changed by this audit | Nothing in the simulator, its tests, its settings or any dataset. Nothing was trained. Nothing was committed. The real datasets were not opened |
| Written by this audit | Only files under `ml/docs/reality-audit/` (the register, the overview, the case studies, this file, `AGENT-1-PROGRESS.md`, and the scripts in `checks/`) |

## The register in numbers

262 entries in nine parts, about 90,000 words.

| Where the number came from ("Basis") | Entries |
| --- | ---: |
| Engineering judgement: the builders chose it | 143 |
| Structural: a consequence of how the program is built | 70 |
| Founder's estimate, for all or part of the entry | 40 |
| A shop owner's own words, passed on by a founder | 1 |
| Placeholder: the code itself calls it interim | 5 |
| Public calendar dates | 2 |
| Measured in this audit (a result, not an input) | 1 |

| Status in the audited world | Entries |
| --- | ---: |
| Active | 185 |
| Active in some shops | 45 |
| Absent | 24 |
| Partial | 4 |
| Built, off | 4 |

| How much it matters to check with real retailers | Entries |
| --- | ---: |
| High | 100 |
| Medium | 98 |
| Low | 64 |

Two things to keep in mind when reading those counts. First, 21 of the "engineering judgement" entries note a founder's answer that the range was checked against; the number was still the builders'. Second, **no number in the simulator was measured from a real shop's data**, and only one entry rests on a shop owner's own words. Every "founder's estimate" is one person's estimate, given as "a guide and no fixed value".

## The five things the brief asks to keep apart

The brief asks to distinguish whether something is implemented, whether the implementation is correct, whether the behaviour is plausible, whether the numbers have evidence, and whether the outputs were independently validated. This audit can speak to them unequally.

| Question | What this audit did | What it did not do |
| --- | --- | --- |
| Is it implemented? | Answered for every entry by reading the code, never from a paper. "Absent" was confirmed by searching the code for the words listed in each entry | |
| Is the implementation correct? | Checked in specific places only: the simulator's own "does the stock add up" check passed on nine full runs (OBS-015); about twenty behaviours were confirmed on built or run shops (see "Checks run" below). Four places were found where the code does something other than its own comment or paper says (see "Disagreements found") | No line-by-line review for bugs. The 114 simulator test files were not read or run by this audit |
| Is the behaviour plausible? | Each entry has a "May be unrealistic" line. These are the auditor's reasoning from general knowledge of shops | Not checked with any retailer. Treat every one as a hypothesis |
| Do the numbers have evidence? | Each entry's "Basis" line says where its numbers came from, cross-checked against `OWNER-ANSWERS.md` and the builders' papers | No outside research. That is Agent 2's assignment |
| Were outputs independently validated? | No. Nothing here compares the simulator's output with real sales data. The real datasets are test-only by the founders' rule and were not opened | |

## Source files: what was read

"Full" means every line was read. "For what it does" means the notes at the top, the constants and the main functions were read, but not every line.

### The world's rules (`simulate/world/`, 77 files, about 11,500 lines)

| Files | Read | Register part |
| --- | --- | --- |
| `business.py`, `traffic.py`, `environment.py`, `scenarios.py`, `spells.py`, `calendar.py`, `demand_habits.py`, `shop_limits.py`, `new_openings.py`, `lasting_loss.py` | Full | 01 |
| `shopper.py`, `choice.py`, `shopper_types.py`, `baskets.py`, `next_size.py`, `on_the_wall.py`, `patient_shoppers.py`, `comes_again.py`, `exchanges.py`, `runs_small.py`, `lost_shoppers.py`, `operations.py` | Full | 02 |
| `product.py`, `markdown.py`, `lifecycle.py`, `core_styles.py` | Full | 03 |
| `catalog.py`, `catalog_habits.py`, `collections.py`, `price_rises.py` | Full | 04 |
| `buying.py`, `merchant.py`, `habits.py`, `owner_types.py`, `careful_refills.py`, `season_view.py`, `season_orders.py`, `hits_again.py`, `order_days.py`, `nearest_box.py`, `late_orders.py`, `level_shelves.py`, `promotions.py`, `markdown_steps.py`, `style_markdowns.py`, `range_drops.py` | Full | 05 |
| `suppliers.py`, `supply.py`, `supplier_habits.py`, `supplier_kinds.py`, `supplier_credit.py`, `supplier_stock.py`, `shipments.py`, `network.py`, `cartons.py`, `carton_habits.py`, `receiving.py`, `billing.py`, `commitments.py`, `smallest_order.py` | Full | 06 |
| `costs_of_sales.py`, `fixed_costs.py`, `other_costs.py`, `owner_pay.py`, `finance.py`, `rescues.py`, `cuts_hours.py`, `asks_for_time.py`, `lower_rent.py`, `wins_back.py` | Full | 07 |
| `credit_line.py` | Lines 1 to 140 of 154 (the rule is switched off) | 07 |
| `stock_counts.py`, `wrong_rings.py`, `wrong_boxes.py` | Full | 08 |
| `audit.py`, `menu_benchmark.py`, `promotion_audit.py` | Top notes only. They are test probes and no part of a shop | none |

### How a shop is put together and run

| Files | Read | Register part |
| --- | --- | --- |
| `assembly.py` (2,161 lines) | Full | all |
| `assembly_back_office.py` (3,292 lines: the owner's morning and evening) | Lines 224 to 3,292, in stages. Lines 1 to 223 are imports and constants, read as needed | 05, 06, 07 |
| `assembly_buying_rules.py` | Full | 06, 09 |
| `troubles.py`, `record_habits.py` | Full | 08 |
| `core/interfaces.py`, `core/run.py`, `core/store_run.py`, `core/clock.py`, `core/ordering.py`, `core/streams.py`, `core/manifest.py`, `core/owner_view.py` | Full | 01 |
| `core/checks.py` (617 lines) | The list of checks, and five of them in full | 08 |
| `inventory/ledger.py`, `inventory/checkout.py`, `demand/arrivals.py` | Full | 01, 08 |
| `generate.py`, `make_dataset.py` | Full | 01, 08 |
| `audit/dice.py` | Lines 1 to 160 (the settings lists) | 09 |

### The data that comes out

| Files | Read | Register part |
| --- | --- | --- |
| `observations/observed.py`, `observations/features.py` | Full | 08 |
| `observations/hidden.py` (678 lines) | Every table and its note. Not the helper functions line by line | 08 |
| `export.py` (625 lines) | Lines 1 to 330: the rules and the column lists | 08 |
| `truth.py` (311 lines) | Lines 1 to 116 | 08 |
| `reconcile.py` (305 lines) | Lines 1 to 70, and it was run on nine shops | 08 |
| `weekly.py` (216 lines) | Lines 1 to 112 | 08 |
| `storage/parquet.py` (470 lines) | Lines 1 to 60 | 08 |

### Not read

| Files | Lines | Why it matters less |
| --- | ---: | --- |
| `measure.py`, `decision_table.py` | 3,169 | They measure and compare finished runs. They make nothing in a shop |
| `audit/` apart from `dice.py` (11 files) | about 2,700 | Ishnoor's audit lane: attacks, probes and tables run on finished runs |
| `realism/` (9 files) | about 2,200 | The realism "gate" and comparisons against measures. Not part of a shop |
| `ml/tests/` (114 simulator test files) | not counted | Tests state what the builders expect. Reading them could reveal intended behaviour that this audit missed |
| Everything outside `simulate/`: `backtest/`, `experiments/`, `models/`, `metrics/` | not counted | The forecasting side. Outside the brief |

About 8,000 of the 33,708 lines were therefore not read at all, and about 1,700 more sit in the six files above that were read only in part. None of them creates or changes anything inside a simulated shop. That statement rests on their top notes and on the fact that a shop is built by one function, `world_store` in `assembly.py`, which was read in full and calls none of them.

## Papers: what was read

| Paper | Read | Used for |
| --- | --- | --- |
| `ml/docs/realism/OWNER-ANSWERS.md` | Full | The only log of what founders and a shop owner said. Every "Founder" basis was checked against it or against a builders' paper that quotes a founder |
| `ml/docs/world/*.md` (76 papers, about 105,000 words) | In full: `WRONG-BOXES.md`, `STOCK-COUNTS.md`, `WRONG-RINGS.md`, and the papers behind parts 06 and 07 as those were written. All 76 were searched for every statement attributed to a founder or shop owner, and those statements were compared with the register's "Basis" lines | "Basis" lines. Seven lines in parts 01, 02 and 05 were corrected as a result |
| `ml/docs/realism/HANDOFF.md`, `ml/docs/world/HANDOFF.md` | Searched, not read through | The builders' count of shops that close; why three rules are off |
| `ml/docs/data-card-synthetic-v1.md`, `ml/docs/leak-audit-*.md` | Not read (cited as where to look) | |
| Agent 2's files | Only its progress file, to learn the division of work. No fact in the register comes from Agent 2 | |

A paper was never taken as proof that something exists. Three papers say "not wired yet" about rules that are wired and switched on (below).

## Checks run for this audit

All scripts are in `checks/`, are read-only, and can be run again from `ml/`. "Built" means the shop was created in memory and its settings read. "Run" means it was played through all 480 days.

| Check | On | What it showed |
| --- | --- | --- |
| `dump_resolved.py`, `sum1.py` to `sum3.py` | 128 shops built | What every shop drew: type, footfall, hours, seasons, customers, range, prices. The figures quoted "in the 128 shops" in parts 01 to 04 |
| `check_range_pull.py` | 12 shops built | DEM-013: a wider range lifts buyers; a dropped style still counts |
| `dump_owner.py`, `sum4.py` | 128 shops built | Owners' habits (part 05) |
| `sum5.py` | 128 shops built | 1,041 distinct suppliers in 1,631 shop-supplier pairs; pack sizes cut to single pairs for 868 pairs (part 06) |
| `run_few.py` | 9 shops run: 42/0, 42/1, 42/6, 7/1, 7/12, 11/3, 11/20, 23/5, 23/17 | All nine ran to the end. One closed for good on day 96 |
| `sum6.py`, `sum7.py`, `sum8.py` | the 9 runs | Of 30,163 order lines, 42% came on the promised day, 25% early, 19% late, 15% never. A quarter of promised days fall on a day the supplier does not deliver. 153 of 23,973 supplier bills were late |
| `count_cartons.py` | 4 shops run again with a counter | Mixed cartons were taken 6 times, against 9,190 single-size order lines |
| `sum9.py`, `sum10.py` | 128 built; the 9 runs | Rent, wages, loans, owner's pay as drawn; what was actually paid; rescue steps; surplus taken home |
| `dump_opening_record.py`, `sum11.py` | 128 shops built | Record-keeping settings; how wrong each till is on day one |
| `sum12.py`, `sum13.py` | the 9 runs | How often the record differs from the shelf (0.7% to 47% of size-days by shop); what full counts found; the stock-adds-up check passed on all nine |
| `run_few.py` again, then `profile.py`, `scan.py`, `day.py`, `period.py`, `style.py`, `supplier.py`, `season.py` | a tenth shop run (7/21), and the ten runs together | The ten shop profiles and ten reconstructions in `13-ten-simulated-store-case-studies.md`. Shop 7/21 is in no "nine shops run" figure |
| Word searches | all 135 files | Behind every "Absent" entry. The words are listed in each entry's "Where" line |

**The limit of these checks.** Figures "in the 128 shops" are complete for what shops *draw*. Figures "in nine shops run" show what *happens*, in nine shops chosen to differ (by type, size and starting number), not at random. They are not a measurement of the 128. All 128 were not run for this audit because of the one-heavy-job rule on this Mac.

## Disagreements found between the code, its comments and the papers

| # | What | Where | Entry |
| --- | --- | --- | --- |
| 1 | A comment says a shoe cannot be "stopped" before day one. 561 style-colours in 114 of the 128 shops are | `world/supplier_stock.py` · `stops_on` | SUP-023 |
| 2 | The builders' paper reports that a shop not counted for a year has 56 of 100 records wrong (founders' figure: 35 to 65). On the 128 audited shops the middle is 33 of 100 for the 30 such shops. Agent 2's files quote the 56 | `ml/docs/world/WRONG-BOXES.md` | REC-009 |
| 3 | Three papers say their rule is "off by default and not wired yet". All three are wired and on | `WRONG-BOXES.md`, `STOCK-COUNTS.md`, `WRONG-RINGS.md` | REC-007, REC-008, REC-010 |
| 4 | Three money settings are still drawn and still shown in a shop's settings, but no longer affect its bank balance | `assembly.py` (`months_in_bank`, `start_weeks`, the opening-cash floor) | FIN-002 |
| 5 | A founder said a shoe never returns to full price at the end of its season. In the simulator it can. The builders counted 92 cases in 32 shops and left it | `ml/docs/world/MARKDOWN-STEPS.md` | OWN-028 |
| 6 | A supplier's "no delivery" rule knows weekends but not holidays or the shop's closed day, so boxes arrive on days the shop is shut (370 delivery lines in eight of nine shops) | `world/shipments.py` | RUN-008, SUP-013 |
| 7 | The founders' answers about stock counts and wrong records are quoted in builders' papers and code comments but are not in `OWNER-ANSWERS.md`, which is meant to be the log | `OWNER-ANSWERS.md` | REC-009, REC-010 |
| 8 | The daily stock table has no row for a size before its on-sale day, even when the stock is already in the shop. A new collection's boxes are received and billed up to three weeks early and show only in the deliveries table: 9,579 pairs for up to 16 days in one shop run. Found while writing the case studies | `core/store_run.py` · `_close` | OBS-003 |

None of these was changed. They are for the founders and builders to decide.

## Outstanding unknowns

Things this audit could not settle from the code.

| # | Unknown | Why it matters | How to settle it |
| --- | --- | --- | --- |
| 1 | Which list of settings a final dataset will be made from | The register describes `EVERYTHING` at one commit. Another list is another world (OFF-001) | The founders name the list when a dataset is made |
| 2 | How many of the 128 shops close, by this audit's own count | 26 of 128 is the builders' figure | Run all 128 (about an hour, one heavy job) and count |
| 3 | Why item 2 above differs (33 against 56 wrong records) | It decides whether the founders' own target is met | Ask the builder which shops and which version gave 56; or re-run their count at `b289c9c` |
| 4 | The reason for several bare constants: 80% of shops having each "trouble" (REC-001); the three footfall bands (SHOP-005); the 37.5% of shops whose customers respond to discounts (OFF-004) | No reason is written anywhere that was read | Ask the builders, or treat as placeholders |
| 5 | How often the brief's full feedback chain (weather to closing) actually completes | The register shows each link exists and that the middle links are rare in nine runs | Follow shops through real runs. Agent 2 lists this as open too |
| 6 | Whether any test encodes behaviour the register missed | 114 test files unread | Read the test names against the map in part 09 |
| 7 | Whether the simulator's output resembles real shop data in any measured respect | Never checked by this audit, by design | The founders' test-only datasets, when they choose |
| 8 | Whether each "May be unrealistic" line is right | They are the auditor's judgement | The "Ask" question in each entry, put to real retailers |

## What is not finished in Agent 1's own assignment

- The register is complete for the audited configuration: every source file that builds or runs a shop was read and has entries.
- A plain-English overview of the whole world, far shorter than the register, is in `00-how-the-simulated-world-works.md`.
- Ten shop profiles and ten reconstructions from actual runs (the brief's Part 5) are in `13-ten-simulated-store-case-studies.md`.
- The other deliverables in the brief (the summary, the topic documents, the adversarial tests, the roadmap) draw on this register but are not part of it.

`AGENT-1-PROGRESS.md` has the handover for another session.
