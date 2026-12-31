# Simulator reality audit: Agent 1 progress

Agent 1 owns the **assumption register** (deliverable 02) and the implementation documentation: what the simulator does, read from the source code, with no reliance on anybody's summary of it.

This file is the handover. A new session should read it first and carry on from "Next".

## What is being audited

| Fact | Value |
| --- | --- |
| Worktree | `/Users/shauryamittal/Desktop/jambo-shaurya-sim` |
| Branch and commit | `shaurya/simulation` at `b289c9c` (30 Dec 2026). No simulator code changed since `a37bec4`/`7d45b9e`; later commits are papers only. |
| Code | `ml/src/jambo_ml/simulate/` (about 30,000 lines of Python) |
| Configuration | The audit lane's `EVERYTHING` list in `simulate/audit/dice.py` line 84. This is "the sixth column", the set of 128 shops (4 seeds x 32 shops x 480 days) that the founders were asked to judge. |
| Built but off in that configuration | `one_back`, `credit_line`, `seasonal_sells_out`, and a fixed `markdown_response_share` |

## Rules for this audit

- Read only. No simulator code, parameter, test or dataset is changed. Nothing is trained.
- New files go only in `ml/docs/reality-audit/`. Nothing is committed unless Shaurya asks.
- The real datasets (Mendeley and others) stay test-only and are not opened for this audit.
- One heavy job at a time on this Mac. Small controlled runs only (a few shops).
- Every register entry cites the file and function it was read from. A paper is never taken as proof that something exists.

## Where the output is

- `02-assumption-register/00-README.md`: how to read an entry, the ID scheme, the index of parts.
- `02-assumption-register/NN-<area>.md`: the entries, one part per area of the code.
- `00-how-the-simulated-world-works.md`: the plain-English overview of the whole world, every statement pointing at a register entry.
- `13-ten-simulated-store-case-studies.md`: ten shop profiles and ten reconstructions from actual runs (the brief's Part 5).
- `18-source-coverage-and-outstanding-unknowns.md`: what was read, what was not, the checks, the disagreements found.

## Source files read so far (in full unless noted)

- [x] `core/interfaces.py`, `core/run.py`, `core/store_run.py`, `core/clock.py`, `core/ordering.py`, `core/streams.py`, `core/manifest.py`, `core/owner_view.py`
- [x] `inventory/ledger.py`, `inventory/checkout.py`, `demand/arrivals.py`
- [x] `generate.py`, `make_dataset.py`
- [x] `assembly.py` (all)
- [x] `troubles.py`
- [x] `world/business.py`, `traffic.py`, `environment.py`, `scenarios.py`, `spells.py`, `calendar.py`, `demand_habits.py`, `shop_limits.py`, `new_openings.py`, `lasting_loss.py`
- [x] `world/shopper.py`, `choice.py`, `shopper_types.py`, `baskets.py`, `next_size.py`, `on_the_wall.py`, `patient_shoppers.py`, `comes_again.py`, `exchanges.py`, `runs_small.py`, `lost_shoppers.py`, `product.py`, `markdown.py`, `lifecycle.py`, `core_styles.py`, `operations.py`
- [x] `world/catalog.py`, `catalog_habits.py`, `collections.py`, `price_rises.py`
- [x] `world/level_shelves.py`, `promotions.py`, `markdown_steps.py`, `style_markdowns.py`, `range_drops.py` (read; entries NOT yet written: they are the owner's decisions, part 05)
- [x] `world/costs_of_sales.py`, `fixed_costs.py`, `other_costs.py`, `wins_back.py` (read; entries NOT yet written: part 07, money)
- [x] `world/supplier_stock.py` (read; the demand side is DEM-016, the supplier side is NOT yet written: part 06)
- [x] `audit/dice.py` lines 1 to 120 (the settings lists)
- [x] `ml/docs/realism/OWNER-ANSWERS.md` (all: the only record of founder and owner input)
- [x] `world/buying.py`, `merchant.py`, `habits.py`, `owner_types.py`, `careful_refills.py`, `season_view.py`, `season_orders.py`, `hits_again.py`, `order_days.py`, `nearest_box.py`, `late_orders.py`; `assembly_back_office.py` lines 224 to 1530 and 2128 to 3200
- [x] `assembly_back_office.py` lines 1378 to 2127 (the evening and the money); `world/cuts_hours.py`, `rescues.py`, `asks_for_time.py`, `lower_rent.py`
- [x] `world/suppliers.py`, `supply.py`, `supplier_habits.py`, `supplier_kinds.py`, `supplier_credit.py`, `shipments.py`, `network.py`, `cartons.py`, `carton_habits.py`, `receiving.py`, `billing.py`, `commitments.py`, `smallest_order.py`, `supplier_stock.py`; `assembly_buying_rules.py`; `assembly_back_office.py` lines 3100 to 3292
- [x] `world/owner_pay.py`, `finance.py`; `credit_line.py` (first 45 lines: it is off)
- [x] `record_habits.py`, `troubles.py` (again), `world/stock_counts.py`, `wrong_rings.py`, `wrong_boxes.py`, `world/operations.py`, `inventory/ledger.py` and `checkout.py` (again), `observations/observed.py`, `features.py`; `core/store_run.py` lines 596 to 1110 (again)
- [x] Read for what they do, not line by line: `observations/hidden.py` (every table and its note), `export.py` (lines 1 to 330: the rules and column lists), `truth.py` (lines 1 to 116), `reconcile.py` (lines 1 to 70; and run on nine shops), `weekly.py` (lines 1 to 112), `storage/parquet.py` (lines 1 to 60), `core/checks.py` (the list of checks and five of them)
- [ ] `measure.py`, `decision_table.py`, `realism/`, `audit/` (the measuring side, not the world)
- [ ] `ml/docs/world/*.md` (the builders' reasons for each range): not yet cross-checked against the "Basis" lines

## Working files

- `checks/` in this folder: `dump_resolved.py` builds the 128 audited shops in memory (no run, about 80 seconds) and writes what each drew to a JSON file; `sum1.py`, `sum2.py`, `sum3.py` tabulate it; `check_range_pull.py` is the DEM-013 check. Run from `ml/` with `uv run python docs/reality-audit/checks/<script> <args>`.
- The JSON itself is in the session scratchpad (`/private/tmp/claude-501/s/465702349425/scratchpad/resolved_128.json`) and is lost on reboot. Remake it with `dump_resolved.py`.

## Register parts written so far

| Part | File | Entries | Status |
| --- | --- | --- | --- |
| 00 | `02-assumption-register/00-README.md` | how to read, scales, ID scheme, file list | written |
| 01 | `02-assumption-register/01-the-run-the-shop-footfall-and-the-outside-world.md` | RUN-001 to 020, SHOP-001 to 013, TRAF-001 to 006, ENV-001 to 017 | written; "absent" claims checked by searching every file |
| 02 | `02-assumption-register/02-customers.md` | CUST-001 to 030 | written; searches run for every "absent" word |
| 03 | `02-assumption-register/03-what-is-wanted.md` | DEM-001 to 021 | written; DEM-013 checked on 12 built shops |
| 04 | `02-assumption-register/04-the-range-and-its-prices.md` | CAT-001 to 010, PRC-001 to 007 | written |
| 05 | `02-assumption-register/05-the-owner.md` | OWN-001 to 035 | written. Not read in full: `assembly_back_office.py` lines 1546 to 2127 (money: part 07) |
| 06 | `02-assumption-register/06-suppliers.md` | SUP-001 to 031 | written; figures from `sum5.py` (128 shops built) and from nine shops run (`run_few.py`, `sum6.py` to `sum8.py`, `count_cartons.py`) |
| 07 | `02-assumption-register/07-money.md` | FIN-001 to 033 | written; figures from `sum9.py` (128 shops built) and `sum10.py` (nine shops run). The count of shops that close (26 of 128) is the builders' own, from `ml/docs/realism/HANDOFF.md`, not re-run |
| 08 | `02-assumption-register/08-records-and-data.md` | REC-001 to 017, OBS-001 to 016 | written; figures from `sum11.py` and `dump_opening_record.py` (128 shops built) and `sum12.py`, `sum13.py` (nine shops run). The simulator's own stock check (`reconcile`) was run on the nine shops: all add up |
| 09 | `02-assumption-register/09-switched-off-interim-and-the-map.md` | OFF-001 to 006, and the map of the brief's areas A to P | written; the 97 settings were listed with their default and audited values by a one-off script (output in the session only) |

Entries so far: 262. The register itself is complete.

## Things found that the next parts must settle

- SETTLED: RUN-008. A supplier's "no box" rule knows weekdays only. Boxes do arrive on holidays and on the shop's day off (370 delivery lines in eight of nine shops run). RUN-008 and SUP-013 say so.
- CORRECTED: PRC-007 said there is no volume discount at all. Cartons have a price break (SUP-007), though owners took a carton only 6 times in four shops run. PRC-007 now says so.
- FOUND: 561 style-and-colours in 114 of the 128 shops are already "not made any more" on day one, although a comment in `supplier_stock.py` (`stops_on`) says that cannot be (SUP-023).
- FOUND: a quarter of promised days fall on a day the supplier delivers nothing, so 59% of "early" and 48% of "late" lines are the weekend rule and not supplier behaviour (SUP-013).
- FOUND: every owner checks every bill perfectly (SUP-028) and almost no supplier bill is paid late (SUP-030): 153 of 23,973 in nine shops.
- FOUND: staff are only a wage bill. Cutting hours costs nothing in sales (FIN-007, FIN-008). The brief's category C (employees) is absent.
- FOUND: three money settings are still drawn and shown in a shop's settings but no longer affect the bank once `owner_pay` is on: `months_in_bank`, `start_weeks` (start money) and the opening-cash floor. They now only feed the pack limit (FIN-002, SUP-005).
- FOUND: no sales tax, income tax, insurance, utilities or any other overhead (FIN-033); owners of the larger shops sweep out hundreds of thousands of dollars once or twice a year (FIN-018).
- FOUND: wrong records are common and differ a lot by shop (0.7% to 47% of size-days in nine shops run), but they fall short of the founders' own figure. Of 30 shops that last counted about a year before day one, the middle one has 33% of records wrong, against "35 to 65" (11 inside, 16 below, 3 above). The builders' paper says 56; that could not be reproduced on the 128 shops. Agent 2's files quote the 56. At full counts inside the run, one shop of seven was in the band (REC-009, REC-014).
- FOUND: 79 of the 115 shops that count everything start a full count between 2 January and 28 February, so the wrong first-day till is mostly wiped out within the 90 unscored days (REC-010).
- FOUND: a pair in the wrong box is never found. It is sold as the size on the box and costs no sale (REC-008). A record that says "none" never loses a sale either (REC-015).
- FOUND: the observed data assumes a daily stock history, purchase orders, deliveries and the shop's full books from day one, and a perfectly clean product list (OBS-003, OBS-005 to OBS-007). The shop never records an unmet request (OBS-010).
- FOUND: `ml/docs/world/WRONG-BOXES.md`, `STOCK-COUNTS.md` and `WRONG-RINGS.md` still say "not wired yet". All three are wired and on in `EVERYTHING`.
- FOUND (while writing the case studies): the daily stock table has no row for a size before its on-sale day, though a collection's stock is received and billed up to three weeks earlier (`core/store_run.py` · `_close`, the `offered_on` test). 9,579 pairs for up to 16 days in shop 7/12. OBS-003 and deliverable 18 say so.
- FOUND (case studies, not yet register entries of their own): shop 23/5's footfall swings from 17 to 4,271 visitors a day; the same shop took a bank loan with $304,581 in the bank and its owner took home $947,533 three months later; an owner cancels a late order days before it lands and re-orders from the same supplier that night (3,285 of 3,447 cancelled pairs in shop 11/3 were on their way); offers are run on items that are out of stock; shop 7/12 has 42 of 100 pairs returned. All are in Part C of deliverable 13 with the register entries they belong to.
- CUST-005 says a discount never changes footfall. That was checked in `WorldDemand._traffic`. Campaigns (`promotions.py`) only set discounts, so it holds for them too.
- The "Basis" lines say "Engineering judgement" wherever the code says "OUR ASSUMPTION". The builders' reasons are in `ml/docs/world/*.md` and have not been cross-checked.

## Next

Done: the register (parts 01 to 09, 262 entries), deliverable 18 (`18-source-coverage-and-outstanding-unknowns.md`), and the cross-check of "Basis" lines against every founder statement in `ml/docs/world/*.md` (seven lines corrected in parts 01, 02 and 05).

Also done: the plain-English overview (`00-how-the-simulated-world-works.md`) and the brief's Part 5 (`13-ten-simulated-store-case-studies.md`: ten profiles, ten reconstructions, and what they show). A tenth shop, 7/21, was run for the case studies and is in no "nine shops run" figure.

Still worth doing, in this order:

1. Not read at all: `measure.py`, `decision_table.py`, `realism/`, `audit/` apart from `dice.py`, and the tests. Deliverable 18 says so.
2. The findings listed above as "not yet register entries of their own" could be written into the entries named in Part C of deliverable 13 (TRAF-003, FIN-019, OWN-033, OWN-030, CUST-023), each with its measured example.
3. Running all 128 shops (about an hour, one heavy job) would turn the "nine shops run" figures into figures for the whole audited set, and give this audit's own count of how many shops close.

Scratchpad files (lost on reboot): `resolved_128.json`, `owner_128.json`, `opening_record_128.json` (remake with `dump_resolved.py`, `dump_owner.py`, `dump_opening_record.py`) and `runs/*.pkl` (remake with `run_few.py`, about ten minutes for the ten shops: the nine and 7/21). The case-study scripts read those saved runs: `profile.py`, `scan.py`, `day.py`, `period.py`, `style.py`, `supplier.py`, `season.py`; how to call each is in its first lines.
