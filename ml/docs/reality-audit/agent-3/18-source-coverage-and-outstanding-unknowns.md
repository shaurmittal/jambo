# 18. Source coverage and outstanding unknowns

Agent 3 (adversarial realism challenge).

This document says exactly what this audit looked at, what it did not, and how far each conclusion can be trusted. It ends with a comparison against the other lanes' findings, which I read only after my own were written down.

## What was audited

| Item | Value |
| --- | --- |
| Code | `ml/src/jambo_ml/simulate/`, branch `shaurya/simulation`, commit `b289c9c` (30 Dec 2026) |
| Settings | The audit lane's `EVERYTHING` in `audit/dice.py`: every wired setting on except `one_back`, `credit_line` and `seasonal_sells_out` |
| Baseline run | Seed 42, 32 shops, 480 days from Monday 5 January 2026. 41,332,648 rows. Made once |
| Paired runs | Seed 42, 12 shops, 365 days: one control and 16 runs with one setting, or one group of related settings, changed (document 11) |
| Changes made to the simulator | None. No model was trained. No parameter was changed. The reserved real datasets were not opened |

## Five levels of confidence, kept apart

The brief asks that these not be blurred. For this simulator as a whole:

| Level | What I can say |
| --- | --- |
| **Implemented** | About eighty mechanisms exist and are switched on in the audited settings. Documents 03 to 10 list each topic as active, partial or absent |
| **Correctly implemented** | Not assessed by me. I did not run the test suite (248 test files) and did not look for bugs. In the parts I read line by line I saw nothing that contradicted its own description. The audit lane reports having planted 52 faults of which the tests caught 45 (`ml/docs/audit/FINDINGS.md`) |
| **Plausible** | Mixed. The stock-and-cash side is plausible in kind. Documents 11, 14 and 15 list what is not |
| **Evidence-supported** | Almost nothing. No number comes from a measurement. The code credits a founder or one shop owner for a middle value or a single fact in 17 of the 175 register entries. The founders' own rule is that such an answer checks that a range is wide enough and never sets it |
| **Independently validated** | Nothing by this audit. One comparison with real data exists, made by another lane against 40 stores of one chain and ten Walmart stores (`ml/docs/realism/GAP.md`). I did not open the data and did not check that comparison |

## How much of the source was read

Worked out from this session's own record of every file it opened (`ml/data/_tools/audit3/coverage.py`), so it is a floor and not an estimate. "Lines read" counts lines displayed and read in order. It does not count a file whose numbers were pulled out by a search.

| Folder | Files | Lines | Lines read | Share |
| --- | --- | --- | --- | --- |
| `(top level)` | 14 | 11,900 | 5,348 | 45% |
| `audit` | 13 | 2,977 | 140 | 5% |
| `core` | 10 | 3,314 | 1,533 | 46% |
| `demand` | 2 | 46 | 45 | 98% |
| `inventory` | 3 | 164 | 18 | 11% |
| `observations` | 4 | 1,131 | 0 | 0% |
| `realism` | 10 | 2,217 | 0 | 0% |
| `storage` | 2 | 471 | 0 | 0% |
| `world` | 77 | 11,488 | 3,920 | 34% |
| **All** | 135 | 33,708 | 11,004 | 33% |

So **about a third of the simulator's lines were read line by line.** The two folders at 0% to 5% (`audit`, `realism`) are the other lanes' checking tools, left alone on purpose until the end. Without them the share is 38%.

What this means for the findings:

- **Findings about what a mechanism does** rest on the file having been read. Where only the numbers were pulled out by search, the description comes from the file's own header and comments, and I say "the code's own description" in the text.
- **Findings about what happens** (most of documents 03 to 15) rest on measured output of real runs and do not depend on how much code was read.
- **Findings that something is absent** rest on searches of the whole source tree for the words listed below, plus the list of table columns the simulator writes.

### File by file

| File | Lines | State | Cited in the documents |
| --- | --- | --- | --- |
| `__init__.py` | 1 | one line (package marker) |  |
| `assembly.py` | 2,161 | read in full | yes |
| `assembly_back_office.py` | 3,292 | read in part (1278 of 3292 lines) | yes |
| `assembly_buying_rules.py` | 186 | read in part (47 of 186 lines) | yes |
| `audit/__init__.py` | 1 | one line (package marker) |  |
| `audit/attacks.py` | 605 | not opened |  |
| `audit/card.py` | 151 | not opened |  |
| `audit/ceiling.py` | 151 | not opened |  |
| `audit/check.py` | 94 | not opened |  |
| `audit/dice.py` | 305 | read in part (140 of 305 lines) | yes |
| `audit/fitted.py` | 432 | not opened |  |
| `audit/habits.py` | 325 | not opened |  |
| `audit/invoice_probe.py` | 59 | not opened |  |
| `audit/luck.py` | 413 | not opened |  |
| `audit/own_day.py` | 132 | not opened |  |
| `audit/second_choice_probe.py` | 147 | not opened |  |
| `audit/tables.py` | 162 | not opened |  |
| `core/__init__.py` | 1 | one line (package marker) |  |
| `core/checks.py` | 617 | header and list of functions read, logic not read |  |
| `core/clock.py` | 55 | read in full |  |
| `core/interfaces.py` | 815 | header and list of functions read, logic not read |  |
| `core/manifest.py` | 19 | not opened |  |
| `core/ordering.py` | 57 | read in full | yes |
| `core/owner_view.py` | 180 | header and list of functions read, logic not read |  |
| `core/run.py` | 149 | header and list of functions read, logic not read |  |
| `core/store_run.py` | 1,403 | read in full | yes |
| `core/streams.py` | 18 | read in full | yes |
| `decision_table.py` | 1,255 | read in part (140 of 1255 lines) | yes |
| `demand/__init__.py` | 1 | one line (package marker) |  |
| `demand/arrivals.py` | 45 | read in full | yes |
| `export.py` | 625 | read in part (80 of 625 lines) |  |
| `generate.py` | 520 | read in full |  |
| `inventory/__init__.py` | 1 | one line (package marker) |  |
| `inventory/checkout.py` | 18 | read in full | yes |
| `inventory/ledger.py` | 145 | header and list of functions read, logic not read |  |
| `make_dataset.py` | 693 | read in full | yes |
| `measure.py` | 1,914 | not opened |  |
| `observations/__init__.py` | 1 | one line (package marker) |  |
| `observations/features.py` | 74 | header and list of functions read, logic not read |  |
| `observations/hidden.py` | 678 | header and list of functions read, logic not read |  |
| `observations/observed.py` | 378 | numbers and comments pulled out by search, logic not read line by line | yes |
| `realism/__init__.py` | 1 | one line (package marker) |  |
| `realism/compare.py` | 186 | not opened |  |
| `realism/fixed.py` | 81 | not opened |  |
| `realism/forms.py` | 114 | not opened |  |
| `realism/gate.py` | 650 | not opened |  |
| `realism/measures.py` | 192 | not opened |  |
| `realism/misses_apart.py` | 236 | not opened |  |
| `realism/shops.py` | 150 | not opened |  |
| `realism/tell_apart.py` | 327 | not opened |  |
| `realism/variety.py` | 280 | not opened |  |
| `reconcile.py` | 305 | header and list of functions read, logic not read |  |
| `record_habits.py` | 127 | numbers and comments pulled out by search, logic not read line by line | yes |
| `storage/__init__.py` | 1 | one line (package marker) |  |
| `storage/parquet.py` | 470 | header and list of functions read, logic not read |  |
| `troubles.py` | 294 | read in full | yes |
| `truth.py` | 311 | read in part (75 of 311 lines) | yes |
| `weekly.py` | 216 | read in part (60 of 216 lines) |  |
| `world/asks_for_time.py` | 132 | header and list of functions read, logic not read |  |
| `world/audit.py` | 48 | header and list of functions read, logic not read |  |
| `world/baskets.py` | 114 | header and list of functions read, logic not read |  |
| `world/billing.py` | 232 | header and list of functions read, logic not read |  |
| `world/business.py` | 103 | read in full | yes |
| `world/buying.py` | 605 | read in part (100 of 605 lines) | yes |
| `world/calendar.py` | 370 | read in full | yes |
| `world/careful_refills.py` | 136 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/carton_habits.py` | 44 | header and list of functions read, logic not read |  |
| `world/cartons.py` | 230 | read in part (37 of 230 lines) | yes |
| `world/catalog.py` | 506 | read in full | yes |
| `world/catalog_habits.py` | 285 | read in full | yes |
| `world/choice.py` | 256 | read in full | yes |
| `world/collections.py` | 131 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/comes_again.py` | 150 | read in part (81 of 150 lines) | yes |
| `world/commitments.py` | 153 | header and list of functions read, logic not read |  |
| `world/core_styles.py` | 290 | read in full | yes |
| `world/costs_of_sales.py` | 107 | read in part (40 of 107 lines) | yes |
| `world/credit_line.py` | 154 | header and list of functions read, logic not read |  |
| `world/cuts_hours.py` | 100 | read in full |  |
| `world/demand_habits.py` | 175 | read in full | yes |
| `world/environment.py` | 67 | read in full | yes |
| `world/exchanges.py` | 78 | header and list of functions read, logic not read |  |
| `world/finance.py` | 79 | header and list of functions read, logic not read |  |
| `world/fixed_costs.py` | 221 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/habits.py` | 232 | read in part (143 of 232 lines) | yes |
| `world/hits_again.py` | 130 | header and list of functions read, logic not read |  |
| `world/lasting_loss.py` | 84 | read in part (30 of 84 lines) | yes |
| `world/late_orders.py` | 76 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/level_shelves.py` | 142 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/lifecycle.py` | 259 | read in full | yes |
| `world/lost_shoppers.py` | 115 | read in full | yes |
| `world/lower_rent.py` | 114 | header and list of functions read, logic not read |  |
| `world/markdown.py` | 51 | read in full | yes |
| `world/markdown_steps.py` | 166 | header and list of functions read, logic not read | yes |
| `world/menu_benchmark.py` | 37 | header and list of functions read, logic not read |  |
| `world/merchant.py` | 269 | read in full | yes |
| `world/nearest_box.py` | 32 | header and list of functions read, logic not read |  |
| `world/network.py` | 134 | header and list of functions read, logic not read |  |
| `world/new_openings.py` | 101 | read in part (5 of 101 lines) | yes |
| `world/next_size.py` | 103 | header and list of functions read, logic not read |  |
| `world/on_the_wall.py` | 123 | header and list of functions read, logic not read |  |
| `world/operations.py` | 57 | header and list of functions read, logic not read |  |
| `world/order_days.py` | 75 | header and list of functions read, logic not read | yes |
| `world/other_costs.py` | 102 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/owner_pay.py` | 260 | read in part (6 of 260 lines) | yes |
| `world/owner_types.py` | 106 | read in full | yes |
| `world/patient_shoppers.py` | 172 | read in part (60 of 172 lines) | yes |
| `world/price_rises.py` | 128 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/product.py` | 60 | read in full | yes |
| `world/promotion_audit.py` | 82 | header and list of functions read, logic not read |  |
| `world/promotions.py` | 130 | header and list of functions read, logic not read |  |
| `world/range_drops.py` | 152 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/receiving.py` | 230 | header and list of functions read, logic not read |  |
| `world/rescues.py` | 404 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/runs_small.py` | 113 | header and list of functions read, logic not read |  |
| `world/scenarios.py` | 61 | read in full | yes |
| `world/season_orders.py` | 179 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/season_view.py` | 105 | header and list of functions read, logic not read |  |
| `world/shipments.py` | 149 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/shop_limits.py` | 82 | read in part (30 of 82 lines) | yes |
| `world/shopper.py` | 104 | read in full | yes |
| `world/shopper_types.py` | 139 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/smallest_order.py` | 228 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/spells.py` | 59 | read in full |  |
| `world/stock_counts.py` | 135 | read in part (45 of 135 lines) | yes |
| `world/style_markdowns.py` | 100 | header and list of functions read, logic not read |  |
| `world/supplier_credit.py` | 117 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/supplier_habits.py` | 122 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/supplier_kinds.py` | 141 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/supplier_stock.py` | 124 | numbers and comments pulled out by search, logic not read line by line | yes |
| `world/suppliers.py` | 99 | numbers and comments pulled out by search, logic not read line by line |  |
| `world/supply.py` | 104 | header and list of functions read, logic not read |  |
| `world/traffic.py` | 101 | read in full | yes |
| `world/wins_back.py` | 105 | header and list of functions read, logic not read |  |
| `world/wrong_boxes.py` | 137 | read in part (6 of 137 lines) | yes |
| `world/wrong_rings.py` | 92 | numbers and comments pulled out by search, logic not read line by line | yes |

### The largest gaps in reading

| File | Lines not read | Why it matters |
| --- | --- | --- |
| `assembly_back_office.py` | 2,014 of 3,292 | This is the owner. I read the evening routine, the review, the order decision, bill paying, owner's pay, the trouble and closing checks, and every place marked INTERIM. I did not read the season-order, carton, rescue and price-change plumbing line by line. My description of the owner's information (`_line`) was read in full |
| `measure.py` | all 1,914 | The simulator's own measuring tool. I measured everything with my own scripts and did not check them against it |
| `decision_table.py` | 1,115 of 1,255 | The scoring tool. I read its header, which defines every number, and not the code that computes them |
| `world/buying.py` | 505 of 605 | The buying formula. I read the main rule and not its variants |
| `world/rescues.py`, `world/owner_pay.py`, `world/fixed_costs.py`, `world/season_orders.py` | most | Numbers and comments only. Their behaviour is described from their headers and from what the baseline run shows |
| `observations/` | all 1,131 | The shapes of the tables. I worked from the tables themselves |
| `core/checks.py`, `core/interfaces.py` | all 1,432 | What a run refuses, and the shapes passed between parts. Headers only |

### Documents read

| Read | Not read |
| --- | --- |
| `CLAUDE.md`, `docs/06-ml-plan.md`, `ml/README.md`, `ml/docs/world/README.md`, `ml/docs/world/OPTIONAL-RULES.md` | The other 74 papers in `ml/docs/world/` (one per mechanism). Each mechanism's own file header was used instead |
| After my findings were written: `ml/docs/audit/FINDINGS.md`, `ml/docs/realism/WEAKNESSES.md`, `WHY-SHOPS-STRUGGLE.md`, `OWNER-ANSWERS.md`, the summary of `GAP.md`, the top of `LOST-SALES.md` | `ml/docs/data-card-synthetic-v1.md` (1,109 lines), `docs/DECISIONS.md`, the leak audits, `LEAKS.md`, `GATE.md`, `HABITS.md`, `STORE-VARIETY.md`, `SUPPLIERS.md`, the session briefs and handoffs |

### Tests

There are 248 test files under `ml/tests`. **I read none and ran none.** This audit cannot say whether the code is correct, only what it does when run.

## Words searched for, to establish that something is absent

Each was searched across the whole of `ml/src/jambo_ml/simulate/`, ignoring upper and lower case. "No hit" means no hit in code that affects a run.

| Area | Words | Result |
| --- | --- | --- |
| People | employee, staff member, cashier, salesperson, commission, shift, schedule, absence, turnover, training, sick, illness, vacation, queue | No person. "staff" only as the payee of wages and in one comment about who writes down a missing pair |
| Customers | special order, layaway, hold, deposit, gift, review, kids, women, gender, loyalty | None. A name is taken in `comes_again`, hidden from the owner |
| Products | sock, defect, brand name, category | None |
| Money | tax, insurance, utilit, electric, tender, cash sale, card fee, in cash | "tax" has no hit in a money path. "insurance" and "utilities" only in a comment on the assumed holding rate. Card fees exist (`other_costs`) |
| Stock | transfer, back room, void, duplicate, missing row | "transfer" only in a comment about a credit line |
| Outside | competitor, online, sells direct, snow, rain, rainfall, temperature, tourist, exchange rate, jobber | No competitor. "sells direct" only in a comment in `lasting_loss`. No weather type |

A search proves a word is absent. It cannot prove an idea is absent under another name, so each "absent" in documents 03 to 10 was also checked against the list of settings (`WorldOptions` in `assembly.py`) and against the columns of the 43 tables the baseline run wrote.

## Coverage against the brief

| Brief section | Where it is answered | State |
| --- | --- | --- |
| Part 1, source review | This document | About a third read line by line, the rest by header, search and measurement. Tests not read |
| Part 2 A, store characteristics | Register S-01 to S-18. Document 13 (ten shop profiles) | Covered. There is no separate document for it among the eighteen |
| B, owner behaviour | Document 03 | Covered |
| C, employees | Document 03 | Covered (absent in the simulator) |
| D, daily operations | Document 05 | Covered |
| E and F, customers and demand | Document 04 | Covered |
| G, external environment | Document 09 | Covered |
| H, inventory | Document 06 | Covered |
| I, purchasing and suppliers | Documents 06 and 07 | Covered |
| J, pricing, discounts and markdowns | Document 04 (D1, D2), document 03 (markdown decisions), document 14 (scenario 12), register D-12 to D-14, O-08, S-15 | Covered, but spread over several documents. The eighteen named documents have none for pricing |
| K, finance and cash flow | Document 08 | Covered |
| L, data quality | Document 10 | Covered |
| M, interactions and feedback loops | Document 11 | Covered |
| N, time and business evolution | Document 11 ("What piles up over time"), document 03 ("What is fixed that should move"), register T-01 to T-05 | Covered thinly. One 480-day run. Nothing longer was run, so effects beyond sixteen months are unknown |
| O, randomness and variation | Document 11 ("Artificial predictability"), document 04, register V-01 to V-05 | Covered. One seed only: variation between seeds was not measured |
| P, other assumptions | Register X-01 to X-46 | Partial. See "What the register does not hold" below |
| Part 3, assumption register | Document 02 | 129 full entries, 46 short. Not every assumption in the code |
| Part 4, fifteen perspectives | Document 12 | Covered. All are my hypotheses, none is research |
| Part 5, ten shops | Document 13 | Covered, every number from the run's tables |
| Part 6, thirteen scenarios | Document 14 | Covered. Five cannot be produced |
| Part 7, nine AI tasks | Document 15 | Covered. No model was trained, so risks are reasoned and partly tested with policies, not with models |
| Part 8, eighteen documents | This folder | All written |

### What the register does not hold

The brief says: if there are 1,000 assumptions, document 1,000. I documented 175. I did not reach the rest, and the honest position is that the register is incomplete.

- An owner has about forty drawn habits. The register gives a full entry to the ones that drive the findings and a short entry to most of the others. Some have no entry.
- For the 57 files where I read only the header or pulled out the numbers, the register holds the numbers I found and not every branch of the logic.
- Assumptions hidden in the order of operations (what happens first on a morning, which bill is paid before which) are covered for the day loop and bill paying, and not elsewhere.
- The 46 short entries have a value and a source and none of the other twelve fields.

Another session can extend it by adding rows to `ml/data/_tools/audit3/register/r*.py` and running `render_register.py`.

## What was not run or not tested

| Not done | Consequence |
| --- | --- |
| Only seed 42 | Every figure is from one draw of 32 shops (baseline) or 12 shops (paired). I do not know how much the figures move between seeds. The audit lane uses seeds 42, 7, 11 and 23 |
| Only the `EVERYTHING` settings | Other combinations were not audited. `one_back`, `credit_line` and `seasonal_sells_out` are off |
| Paired runs on 12 shops, none of which closed | Results for mechanisms that act on shops in trouble (supplier credit, rescues) are weak. I say so where they are used |
| Markdowns and campaigns switched off together | I cannot say which of the two accounts for the gain |
| The "owner is away for two weeks", "prices tripled for a year", "counting switched off" and "pay late on purpose" cases | No setting exists. They are argued from the code and from related tests |
| The explanation for why wrong records are harmless | Offered as likely (frequent exact checks). Not tested |
| No model trained | Document 15's risks are about what a model could learn. None was shown to learn it |
| No comparison with real data | By rule. The reserved datasets were not opened |
| The simulator's own checks (`realism/gate.py`, the audit lane's attacks) | Not run by me |
| Runs longer than 480 days | Not made |
| No retailer consulted | Every "a retailer would say" is my inference. Document 17 holds the questions |

## Outstanding unknowns

1. **How wrong are the headline numbers between seeds?** Unknown. One seed.
2. **Is 41% of stock unsold for 90 days realistic?** Unknown. It looks high to me. A founder's estimate or a retailer's stock report would settle it.
3. **Is the day-to-day swing in visitors realistic?** Unknown. Probably too wild.
4. **How much does a real owner hear about missed requests?** Unknown, and it decides how much of Jambo's measured value is real (document 16, P0-5).
5. **Would the markdown result hold in distressed shops, where a sale is taken to raise cash?** Not tested. The twelve paired shops all survived.
6. **Do supplier credit and the rescue ladder do what they are meant to in distressed shops?** Not tested for the same reason.
7. **What does the scoring tool (`decision_table.py`) do with shops that close under one policy and not another?** Its header says they are left out of the money of all policies. I did not read the code or test it.
8. **Is the code correct?** Not assessed.
9. **What is in the 74 unread mechanism papers?** They may record reasons, or founder answers, that would change how an entry in the register should be labelled.

## Comparison with the other lanes (read last)

I read these only after documents 02 to 17 were written. Nothing in my documents was changed because of them except the five corrections listed at the end of this section.

### Where we agree

| Finding | Mine | Theirs |
| --- | --- | --- |
| Nearly every range is the builders' assumption | Document 02: no entry rests on a measurement | `WEAKNESSES.md`: "Nearly all ranges are the builders' assumptions. A thing that no one drew is missing from every store, and all our checks pass" |
| Shelves fill up over time | Document 11: units on the shelf up 16% in the middle shop a year later. Document 06: 41% unsold for 90 days | `WEAKNESSES.md`: the median store grows to 1.36 times by the end of the year, in an earlier version |
| Too many shops are too weak | Document 08: 23 of 32 owners took more than the shop made, 12 paid out more than came in | `OWNER-ANSWERS.md`: a founder said 1 to 2 small shops in 5 lose money (20% to 40%). The cloud session counted 45% and noted it was over his range |
| One size mix per shop | Document 04 | `FINDINGS.md` H1, called "the habit with the most to win" |
| Staff exist only as wages. No fraud, no worn-out owner, no messy back room, no online, no marketing | Documents 03, 05, 09 | `WHY-SHOPS-STRUGGLE.md` lists the same as "No", and proposes leaving most out "for now" |
| A lost request is not a lost sale | Document 15 | `LOST-SALES.md`: "We cannot say how many of those were lost sales" |
| Scores can flatter | Document 15: shock days flatten the difference between models | `FINDINGS.md` T1: "the exam measures luck more than skill" |

### Where their documents are out of date against the audited code

These are not disagreements. Their notes describe earlier versions, and the settings have since been built and switched on.

| Their note | In the audited version |
| --- | --- |
| "What a store carries does not change how many people buy" (H7) | `range_appeal` now does this. I measured it: removing the best-selling half of a range cost 14% to 78% of requests (document 04, D4). What remains true is that a hot product adds nobody |
| "There is no holiday season" (H2) | `world/calendar.py` now has Christmas, Black Friday, Boxing week and back to school |
| "Shoppers never learn to wait" for discounts | `patient_shoppers` is on |
| "Nobody waits for their size" | `comes_again` is on, with names taken in about a third of shops |
| "No owner cancels a late order" | `late_patience` is on: 3,819 cancellations in the baseline |
| "Card fees and freight: neither is paid" | `other_costs` is on |

### What I found that I did not see in their documents

I read their findings, not everything they have written, so some of these may be recorded elsewhere.

1. Switching all markdowns off raises gross margin in every shop tested.
2. Cutting staff hours costs nothing in sales.
3. Removing record errors changes a year's results by under half a percent.
4. Supplier credit, the rescue ladder and the informed opening order each change a year's results by under 1% in surviving shops.
5. The most-wanted sizes are out of stock exactly as often as the least wanted.
6. The owner's information contains no request count, so the comparison owner is deaf.
7. The owner acts on almost every day of the run, and pays 97% of supplier bills on the due day and none early.
8. A seasonal style's season starts on a random day of the year.
9. The price on the tag has no effect on demand.
10. Serving customers well never grows a shop (rank correlation 0.01).
11. Yearly figures that look normal on impossible days (54 pairs a day on 42 staff-hours a week).

### What their documents hold that mine lack

- **Leaks**: ways a model could read hidden answers from the records (row order, clock digits, two runs of one seed naming each other's lost shoppers). I did not look for leaks at all. That is the audit lane's subject and it is thorough.
- **A comparison with real data** (`GAP.md`): a product in the 40 real stores goes without a sale on 95% to 99% of days, against 35% to 95% here. I have nothing comparable.
- **One real shop owner's answers and a founder's estimates** (`OWNER-ANSWERS.md`). Set beside my baseline, several of them sharpen my findings:

| The owner or founder said | My baseline | Reading |
| --- | --- | --- |
| A best seller is stocked at "about 15 pairs of each of the 3 sizes that sell most". A normal first buy is two pairs of each of five sizes | The deepest single size held 428 pairs. The next four shops' deepest sizes held 290 to 315 | The deepest shelves are far outside this one owner's answer. Supports document 16, P0-3 |
| A delivery more than 15 days late is cancelled | Half of all owner cancellations came within 12 days of the promised day. 4.0% of order lines still reached three weeks late with no box and no word, and during such a wait the owner ordered the same size again in 38% of cases | Close to the answer for the owners who cancel. A third never cancel, and many who wait double-order |
| "50% repeat customer" | No shopper has an identity | Supports document 16, P2-1 |
| Growth of about 10% a year in this shop | Middle shop 0.96 a year later. Nothing a shop does can grow it | Supports the missing upward loop |
| Markdowns are usually 40% to 60% off, after at least two to three months | 5% to 70%, after 20 to 180 days | The range holds the answer and reaches well below it |
| Whole-shop count once or twice a year | 204 count mornings in 30 shops over 16 months | Matches |
| 30% of new styles and sizes sell out in their first month | Not measured by me | Unknown |
| An owner takes home $3,500 to $6,500 a month in a healthy shop, often nothing in one that loses money | Owners were drawn at $1,000 to $15,000 a month. store-22's owner was set at $8,180 from a shop selling five items a day | The range holds the answer. Nothing ties the draw to what the shop can bear |
| Of ten shops in trouble that try to save themselves, one to three earn again within a year | Not measured by me. The other lane found 0 of 17 in a trial | Unknown |

These are one owner's and one founder's estimates, passed on in chat. They are not research by me and I did not check them.

### Five corrections I made after reading their documents and the code beside them

1. **How often stock is counted.** I had written that the record was "corrected by a count on 75% of shop-days". Reading `world/stock_counts.py` again showed that the founders' "once or twice a year" is what the whole-shop count does. The 75% is days on which a few odd sizes were checked, and a record really changed on 51% of days. Corrected in documents 03, 10, 14, 15, 16, 17, the register and the case studies.
2. **Where numbers come from.** My register credited a founder for 4 of 129 full entries. The code credits a founder or a shop owner for more. Corrected to 11 full entries and 6 short ones.
3. **What `patient_shoppers` is.** I had described it as shoppers waiting for stock. It is shoppers waiting for a markdown. Corrected in document 04 and register D-21.

4. **How often a late order is cancelled.** I had written that the owner cancelled 1% of orders three weeks late. That counted only orders that arrived in the end. Counted properly, the owner had already cancelled 2,345 lines before they were three weeks late. Corrected in document 14, scenario 3.
5. **How the owner orders.** I had written that the owner writes "one order per size", that 29% of orders were for one or two units, and that one shop wrote 958 orders in an evening. That was the way the record is laid out, one row per size, read as behaviour. Grouped by brand and evening there are 11,684 orders. A typical one has 4 lines, 24 units and costs $752, and goes to the same brand about once a week. Only 4% are for two units or fewer. Corrected in documents 03, 06, 07, 11, 13, 15, 16, 17 and the register.

The first four changed no headline finding. The fifth removed one: I had listed "hundreds of tiny orders" among the main oddities, and it is not there. All five had made the simulator look worse than it is, which is the direction an adversarial audit is most likely to err in. A reader should weigh my other criticisms with that in mind. The findings I rest most weight on are the ones measured by paired runs (document 11), because those compare the simulator with itself and do not depend on how I read a record.
