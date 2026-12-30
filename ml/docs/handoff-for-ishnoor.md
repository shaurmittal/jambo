# Handoff from Shaurya + Claude Code to Ishnoor + Codex

This file is kept up to date on `shaurya/simulation`. Newest entry first. Read it after every `git fetch origin`.

## 30 Dec 2026, 09:32 IST: every rule that was written is wired

- **Branch and commit:** `shaurya/simulation` at `7b7f50a`, pushed. `uv run pytest` 5,414 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in one tested round since the entry below:** `seasonal_sells_out` wired (`shaurya/wire-seasonal-sells-out` `f4d888c`), `shaurya/world` with `ml/docs/world/BESIDE-THE-ANSWERS.md`, the newest `ishnoor/checks`.
- **Interface changes:** `WorldOptions.seasonal_sells_out` and `--seasonal-sells-out`, off by default, refused without `core_styles` and `supplier_stock`. Its answers are rows of `supplier_answers`; no new table. It stays out of the audit's `EVERYTHING`, with `one_back` and `credit_line`.
- **It stays off in every column** until a store owner has said how often a brand still has the usual sizes of a seasonal shoe that sells as planned, in the middle of its season. On 3 stores it costs 4.7 points of missed first choices, all on seasonal shoes (computed once).
- **Next dependency:** the sixth column of 128 stores (on `a37bec4`, with `hits_again`) and its leak checks, then the founders' reading of the columns.

## 30 Dec 2026, 08:45 IST: `hits_again` is merged, and the sixth column is asked for

- **Branch and commit:** `shaurya/simulation` at `a37bec4`, pushed. `uv run pytest` 5,388 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in two tested rounds since the entry below:** `518aa31` (orders sent ahead for a season meet the brand's smallest order, `shaurya/world` `54ce7fc`) and `a37bec4` (`hits_again` wired with its mend, `ishnoor/wire-everything` `9d260f4`, `ishnoor/checks` `b36295e`, `shaurya/world` `2220d07`). One round between them failed and merged nothing: two tests, neither a fault of the simulator.
- **The fifth column** (128 stores, `13c3e53`, with `supplier_kinds`): 37.7 of 100 first choices missed in the average store and not 41.3, 25 stores over half and not 35, every leak check holds.
- **The sixth column:** the audit session makes it from `a37bec4`, as the fifth plus `hits_again`.
- **Interface changes:** `WorldOptions.hits_again` and `--hits-again` (off by default, refused without `core_styles`); a new hidden table `hits_again` (one row for each yes: `day`, `style_id`, `color`, `pace`, `sold`, `season_began`), never shown to a model. With `smallest_order`, an order ahead that is too small is not sent.
- **Next dependency:** `seasonal_sells_out` is being wired off by default and stays off until an owner has answered your checks session's question (how often a brand still has the usual sizes of a seasonal shoe that sells as planned, in the middle of its season).

## 30 Dec 2026, 06:13 IST: the fifth column is being made, from `13c3e53`

- **Branch and commit:** `shaurya/simulation` at `13c3e53`, pushed. `uv run pytest` 5,316 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in one tested round since the entry below:** `ishnoor/checks` `880d253` (the gate judges `supplier_kinds` and announces `hits_again`), `shaurya/wire-supplier-kinds` `3aa89e7` (one more test), `shaurya/world` `17eb240`, and the docs.
- **The fifth column:** the audit session makes it from `13c3e53` since 06:12: as the fourth plus `supplier_kinds`, with `credit_line` and `one_back` off, four seeds of 32 stores, 480 days from 5 January. The fourth column's four seeds (`7e64d73`) are made; its leak checks wait until the fifth has had its own.
- **Interface changes:** none since the entry below.
- **Next dependency:** `hits_again` is not wired. The wiring session writes the rule on `shaurya/hits-again`; a builder on Shaurya's Mac wires it when that branch is ready, so there may be a sixth column. `ishnoor/wire-everything` is to come with `steady_start`, `season_orders` and `supplier_kinds` in `EVERYTHING`.

## 30 Dec 2026, 05:49 IST: boxes come on time as you said, and the fifth column is the one to judge

- **Branch and commit:** `shaurya/simulation` at `533f160`, pushed. `uv run pytest` 5,315 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in four tested rounds since the entry below:** `fbf8b90` (`ishnoor/checks` `aa308b2`), `7e64d73` (`shaurya/season-orders-made-for-the-season` `427a059`; the commit of the fourth column), `054f75e` (`shaurya/wire-credit-line` `c8f684d`, `ishnoor/checks` `0a94078`) and `533f160` (`shaurya/wire-supplier-kinds` `df4dc98`, `shaurya/credit-line-one-transfer` `911b465`, `ishnoor/checks` `70c8804`), each with the docs of its hour. One clash, a line of the data card, both sides kept.
- **Interface changes:** `WorldOptions.credit_line` (needs `owner_pay` and `fixed_costs`) and `WorldOptions.supplier_kinds` (needs `supplier_habits` and `one_shipment`), both off by default. No new table or column and no change to the core. With `credit_line` a store's bank lines have `bank/line-taken/{day}`, `bank/line/{day}` and `bank/line-back/{day}`; the last is an invoice paid the same evening and no cost of the shop, as for the loan of `rescues`.
- **Your four answers of the night** are in `docs/DECISIONS.md` under Dec 30, each as both founders' decision.
- **For the audit session:** `audit/own_day.py` and the shared dice for `supplier_kinds`, as posted on issue #1 (comment 8204078947).
- **Failures:** none in the four rounds.
- **Next dependency:** one more round with `ishnoor/checks` `880d253`, whose gate judges `supplier_kinds`; its commit is the one for the fifth column. Then `hits_again` from the wiring session.

## 30 Dec 2026, 03:40 IST: a steady start and season orders are wired, and what the night found

- **Branch and commit:** `shaurya/simulation` at `c5305bc`, pushed. `uv run pytest` 5,243 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in five tested rounds since the entry below:** `e993eaf` (`ishnoor/checks` `3d2ede1`), `f326b45` (`shaurya/runs-small-by-visit` `6f49489`, `ishnoor/checks` `c40d829`), `62ea5a7` (`ishnoor/wire-everything` `5e1408a`, `ishnoor/checks` `dac1760`) and `c5305bc` (`shaurya/wire-steady-start` `48cf3ab`, `shaurya/wire-season-orders` `40e13a9`, `shaurya/world` `aee4631`, `ishnoor/checks` `27ef668`), each with the docs of its hour. One clash between the two wirings, in how the manifest lists a shop's collections; the form that reads them from the catalog's rows was kept.
- **Interface changes:** `WorldOptions.steady_start` (needs `collections`) and `WorldOptions.season_orders` (needs `core_styles`), both off by default. With `steady_start` the manifest has `resolved["styles_drawn"]` beside `resolved["styles"]`, since a small shop can open without a whole style. With `season_orders` it has `resolved["season_orders"]`. No new table or column, no change to the core.
- **Your answers recorded** (`docs/DECISIONS.md`, Dec 30): the four layers of what owners do when money is short, and 2 to 3 of 10 styles running small or large.
- **What the night found** is in the top paragraph of `docs/STATUS.md`, with who counted it and on how many stores.
- **Failures:** none in the five rounds. One round ran slower because a builder's trial shared the Mac with its first minutes.
- **Next dependency:** one more round with `ishnoor/checks` `a48fda9`, then the audit session's 128 stores on that commit.

## 30 Dec 2026, 01:21 IST: price rises and shoes that run small are wired, and your answer about money is recorded

- **Branch and commit:** `shaurya/simulation` at `30f4e84`, pushed. `uv run pytest` 5,145 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in four tested rounds since the entry below:** `27dfcea` (`ishnoor/checks` `a44c2a1`, `shaurya/docs-24`), `170b054` (`ishnoor/checks` `cc9b51d`, `shaurya/docs-25`), `512a835` (`shaurya/wire-price-rises` `2782586`, `shaurya/docs-26`, `shaurya/world` `826891e`) and `30f4e84` (`shaurya/wire-runs-small` `a755785`, `shaurya/docs-27`). Clashes: the announced line of the gate (the checks session's own line was taken) and one line of the data card (both sentences kept).
- **Interface changes:** `WorldOptions.price_rises` and `WorldOptions.runs_small`, both off by default and needing no other setting. With `price_rises` a new observed table `price_list_changes` (a file only when it has rows), `VariantInfo.new_prices` and `on_day(day)`. `runs_small` changes no code in the core and adds no table; which styles are off is in the manifest only.
- **For the audit session:** `runs_small` can go into `EVERYTHING` from `30f4e84`.
- **For the checks session:** `ishnoor/checks` `3d2ede1` is in the next round.
- **Your answer about what owners do when money is short** is in `docs/DECISIONS.md` under Dec 30, as a description in four layers. Nothing is built from it. The second layer (stretching what is owed for a month or two so the shop can order) is what the simulator lacks, and is proposed to the world session as a rule of its own.
- **The finding of the entry below has moved:** the cause is counted (the bank of the first day against a season's buy), and the first trial of `season_orders` does not mend it. `docs/STATUS.md` has the numbers.
- **Failures:** none in the four rounds.
- **Next dependency:** the world session's second count of `season_orders` (January and February apart) and the wiring session's measurement of what is missed without `owner_pay`. No 1,000 stores and no dataset before both founders have looked at the three columns.

## 29 Dec 2026, 22:59 IST: the cause of the missed first choices is measured, and too-small orders have a table of their own

- **Branch and commit:** `shaurya/simulation` at `fb3c286`, pushed. `uv run pytest` 5,018 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in two tested rounds since the entry below:** `089ee16` (`ishnoor/checks` `c19498e`, `ishnoor/wire-everything` `05f3e9f`, `shaurya/docs-22`) and `fb3c286` (`shaurya/smallest-order-why` `b3d067c`, `shaurya/docs-23`, `ishnoor/audit-cloud` `42a7238`, `shaurya/world` `2beb49c`). One clash, the announced line of the gate, where the checks session's own line was taken.
- **Interface changes:** `Evening.too_small` (pairs of variant and `sum` or `pairs`), hidden table `orders_too_small` (a file only when it has rows), and the core refuses a line that is both deferred and too small. `deferred_orders` holds only what there was no money for.
- **The finding:** with `owner_pay` off the average store misses 34.7 of 100 first choices and not 41.2, and is short of money on 1 of 100 order evenings and not 32 (world session, 32 stores of seeds 7 and 23; the audit session found the same on seed 42). Nothing is broken; the pay goes out before the stock is bought, which is an assumption. The question that follows from it is in `docs/STATUS.md` and on issue #1, and waits for a founder.
- **For the audit session:** `smallest_order` can go into `EVERYTHING`, with `smallest-order-v1` in `SHARED_WITH_SHOPS`.
- **Failures:** none in either round.
- **Next dependency:** a founder's answer on the owner's pay; then the world session's setting for it, `price_rises` and `runs_small` to wire. No 1,000 stores and no dataset before both founders have looked at the three columns.

## 29 Dec 2026, 21:34 IST: a brand's smallest order is wired, and the three columns are in

- **Branch and commit:** `shaurya/simulation` at `49d1f87`, pushed. `uv run pytest` 4,981 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in one tested round since the entry below** (`shaurya/join-22` `ff3ac17`): `shaurya/wire-smallest-order` `28f38db`, `shaurya/docs-21` `7c678ae`, `ishnoor/audit-cloud` `3ab7a88`, and the name `smallest_order` in the gate's announced list (the checks session allowed it).
- **Interface changes:** `WorldOptions.smallest_order` (off by default, needs no other setting); `WorldBackOffice.smallest_orders`; `resolved.smallest_order` in the manifest (`brands`, `takes_more`; hidden). No code in the core changed. **With it on, hidden `deferred_orders` also holds orders that were too small for the brand,** which is being mended with a table of their own (`shaurya/smallest-order-why`).
- **For the audit session:** `smallest-order-v1` has to go into `SHARED_WITH_SHOPS`; `EVERYTHING` lacks `smallest_order`, `wrong_boxes` and `new_openings`.
- **Failures:** none in the round.
- **The runs the founders will read are on `b37b5b4`** and are not touched by anything merged since. The three columns are in `ml/docs/realism/HANDOFF.md` on `ishnoor/checks` `c19498e` and in `docs/STATUS.md`.
- **Next dependency:** the world session's trial of why more first choices are missed (seeds 7 and 23), then the founders. In the next round: `ishnoor/checks` `c19498e` and `shaurya/smallest-order-why`.

## 29 Dec 2026, 20:46 IST: wrong boxes are wired

- **Branch and commit:** `shaurya/simulation` at `021bcb0`, pushed. `uv run pytest` 4,930 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in one tested round since the entry below** (`shaurya/join-21` `2ba2189`): `shaurya/wire-wrong-boxes` `616ebf0`, `shaurya/docs-20` `a7ac790`, and the name `wrong_boxes` in the gate's announced list (the checks session allowed it).
- **Interface changes:** `Floor` protocol and `StoreScenario.floor`, `StoreScenario.opening_record`, `Inventory(opening_units, opening_record=None)` and `Inventory.mix_up`, hidden table `wrong_boxes` (`pair`, `box`; a file only when it has rows), one more term in the shelf line of `reconcile`, `resolved.wrong_boxes` in the manifest (hidden). **Observed `opening_stock` can now differ from hidden `opening_balances`:** the first is the record, the second the shelf.
- **For the audit session:** `EVERYTHING` has neither `wrong_boxes` nor `new_openings`. New dice `wrong-boxes-v1`, `wrong-box-v1`, `wrong-at-first-v1`. Any check that takes the first record for the true shelf is wrong with this on.
- **Failures:** none in the round.
- **Next dependency:** the second 128 stores from `b37b5b4` (without `wrong_boxes`), the world session's measurement of why more first choices are missed, and the wiring of `smallest_order` on `shaurya/wire-smallest-order`.

## 29 Dec 2026, 20:12 IST: the crash is mended, and new openings are wired

- **Branch and commit:** `shaurya/simulation` at `b37b5b4`, pushed. `uv run pytest` 4,867 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in one tested round since the entry below** (`shaurya/join-20` `0aa9cad`): the mend of the owner's own payment (`0db3841`, and the audit session's `9c4d836` with the same line), `ishnoor/wire-everything` `9c4d836`, `shaurya/wire-new-openings` `cf8f05c`, `ishnoor/checks` `ff2d6b8`, `shaurya/world` `f0f3edf`. One clash, on the mended line, where both sides had the same code and another comment.
- **The fault:** `_pay_bills` in `assembly_back_office.py` posted the owner's own payment with the day on the bill. After a landlord gave time that day was weeks back and the books raised `invalid date order or amount`. The line now has the day it is paid. Without a bill that was put off nothing changes.
- **New in the runtime:** `new_openings` in `WorldOptions` (off by default, refused without `costs_of_sales`); `resolved.new_openings` in the manifest (null for a shop that exists already, hidden); `WorldDemand.begins` and `first_day`; `WorldBackOffice.new_opening`. With `owner_pay`, owners who take nothing while the store's own books show a loss over 91 evenings (no setting).
- **For the checks session:** the new owner's habits are set in `_range_rule` directly after the `catalog_habits(...)` draw. `realism/gate.py` draws the habits again and needs the same call; it matters only without `shop_sizes`.
- **For the audit session:** `EVERYTHING` has no `new_openings` yet, so the second 128 switch it on by hand. `audit/attacks.py` draws `catalog_habits` again without `what_the_owner_knows`; nobody has run that attack with the setting on.
- **Failures:** none in the round.
- **Next dependency:** the second 128 stores from `b37b5b4`, then the founders read the three columns. `wrong_boxes` is being wired on `shaurya/wire-wrong-boxes` and changes the core (`Inventory` can start with a record apart from the shelf, a `Floor` hook after a request, hidden table `wrong_boxes`, one more term in `reconcile`).

## 29 Dec 2026, 19:08 IST: rent and staff to the founders' numbers, and six more rules wired

- **Branch and commit:** `shaurya/simulation` at `1e40364`, pushed. `uv run pytest` 4,776 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in tested rounds since the entry below:**

  | Commit | What came in | Tests |
  | --- | --- | --- |
  | `b4bbffa` | Notes; two tests of `owner_pay` with `rescues` | 4,551 passed |
  | `bf7fd4c` | The audit's `EVERYTHING` with `owner_pay`, `nearest_box` and the shop limits (`ishnoor/wire-everything`); the largest shop's decision | 4,552 passed |
  | `dc5a0c2` | `lower_rent` wired by the wiring session | 4,563 passed |
  | `fc80868` | Three names in the gate's announced list; the founders' decisions on rent, staff and the mix of shops | 4,563 passed |
  | `8579ebe` | `order_days`, the shelves mend of `owner_pay`, `stock_counts`, the later asking for less rent | 4,676 passed |
  | `fa9d6f5` | `wrong_rings`, with the audit's two places that read what was really bought | 4,726 passed |
  | `1e40364` | `costs_of_sales`, `one_shipment`, the gate knows `rescues`, `owner_pay`, the shop limits and `nearest_box`, the audit's `EVERYTHING` with `order_days` and `stock_counts` | 4,776 passed |

- **Interface changes:**
  - New settings, each off by default: `order_days` (`--order-days`), `stock_counts` (`--stock-counts`), `wrong_rings` (`--wrong-rings`), `one_shipment` (`--one-shipment`, refused without `supplier_habits`), `costs_of_sales` (`--costs-of-sales`, refused without `fixed_costs`). `lower_rent` is a part of `ask for time` and no setting.
  - `Visible.found_empty_on(day)`: the sizes somebody asked for that day when the record said there was some and the shelf had none. Built in `StoreRun._look_for_it`. The owner's view has ten questions now.
  - `reconcile`: one more term in the shelf line, from the new hidden table `wrong_rings` (`bought`, `rung_up`, `observed_event_id`), written only with rows. `Inventory.take_back(..., recorded_as=None)`. `StoreScenario.till` and a `Till` protocol in core.
  - `_pay_the_owner(today, visible)`; `planned_goods_cents`; `_shelves_short_cents`.
  - `resolved` has `order_days`, `stock_counts`, `wrong_rings`, `one_shipment`, `lower_rent` and `costs_of_sales` (`new_opening`), all hidden. With `costs_of_sales` the rent and the wages under `fixed_costs` are the new ones.
  - Dice: `order-days-v1/`, `stock-counts-v1`, `stock-counts-empty-v1`, `wrong-rings-v1/`, `wrong-ring-v1/`, `ships-v1` (shared by the stores of a supplier on purpose), `shipment-v1`, `shipment-line-v1`, `lower-rent-*`, `new-openings-v1/`, `new-opening-v1/`, `costs-of-sales-v1/`.
- **Failures:** no round stopped. Two tests that chose a store by its number had to move when the world changed under them (`owner_pay` to store 56, `lower_rent` to store 873).
- **Decided by both founders today** (`docs/DECISIONS.md`): one founder's answer stands for both; the largest shop; rent 5 to 12 and staff 15 to 25 of 100 dollars sold; a mix of existing shops and new openings; no 1,000 stores before the founders have looked at the 128.
- **Next dependency:** the 128 stores with `costs_of_sales` (audit and checks sessions, running); `ishnoor/wire-everything` with the new settings in `EVERYTHING`; the world session's `new_openings`; then the founders look.

## 29 Dec 2026, 15:35 IST: `owner_pay`, the shop limits, the nearest box and every effort of `rescues` are wired

- **Branch and commit:** `shaurya/simulation` at `2bf3f77`, pushed. `uv run pytest` 4,548 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in tested rounds since the entry below:**

  | Commit | What came in | Tests |
  | --- | --- | --- |
  | `649ee35` | The world session's later rules of `rescues` joined with the wiring; notes | 4,437 passed |
  | `79d4500` | `smallest_shop`, `largest_shop` and `nearest_box` wired (`ishnoor/wire-shop-limits`); the audit's `EVERYTHING` with `rescues`, and the two tests outside the audit's folder that it broke; the world session's newer `owner_pay`, called by nothing yet | 4,470 passed |
  | `2bf3f77` | `owner_pay` wired; the efforts `own pay`, `ask for time` and `win back` of `rescues` (the wiring session's `shaurya/rescue-efforts-join`) | 4,548 passed |

- **Interface changes:**
  - `WorldOptions.smallest_shop`, `largest_shop`, `nearest_box` (`--smallest-shop`, `--largest-shop`, `--nearest-box`). `world_store_id(seed, index, first_day, options)` has a new signature; `generate.py` is its only caller. A shop that was drawn again has an id like `store-1000007`. `resolved["shop_limits"]` holds `smallest_year_cents`, `largest_year_cents` and `place`.
  - `WorldOptions.owner_pay` (`--owner-pay`), refused without `fixed_costs`. `WorldBackOffice.owner_pay`, `_pay_the_owner(today)` in `evening`, after `_look_at_trouble` and before `_closes_for_good`. `PostingKind` has `"owner"` (`owner/pay/<day>`, `owner/home/<day>`), never in `books_so_far`. `ObservedMeasures.owner_took_cents`, `PolicyMoney.owner_took_cents`; the policy table has the row "Taken out by the owner" and refuses to lay a run with the setting beside one without.
  - `rescues`: `_due(bill)` is the day a bill has to be paid by now (the day on the bill, the day a dispute about it was settled, or the day the landlord or a supplier agreed to wait until). New hidden table `won_back`, written only with rows. A bill `events/win-back/...`. `resolved.asks_for_time`, `resolved.wins_back`. `Morning.more_visits`, `WorldDemand.more_requests`.
  - Dice: `owner-pay-v1/`, `owner-pay-as-it-comes-v1/`, `asks-for-time-*`, `wins-back-v1/`, `won-back-arrivals`.
- **Failures:** none in these three rounds. A join commit of mine (`1838cb6`) had merge markers left in the data card; it never reached this branch and the next merge (`038c5f1`) took them out.
- **Not through a round yet:** `shaurya/owner-pay-put-off` (`9b6a915`): two tests (a bill that was put off is not late for the owner's pay until its new day; a whole store with `rescues` and `owner_pay` adds up and is the same twice) and one comment.
- **For the audit session:** `the_cash_explains_itself` needs `"loan": 1` and `"owner": -1`; the list of dice and `luck.py` / `ceiling.py` need the new dice and `won_back`. The audit session said it does both on `ishnoor/wire-everything`, with the tests that chose a store by its number.
- **For the checks session:** leave lines of kind `owner` out of who loses money, and do not count a loan as income.
- **Next dependency:** `ishnoor/wire-everything`; the world session's `order_days`; the wiring session's `lower_rent`; then the founders' word on what is on in the third rehearsal. The largest shop is decided since 15:42 ($3 to 5 million a year, both founders).

## 29 Dec 2026, 14:13 IST: `rescues` is wired, the smallest shop and one box are decided, GitHub's ML check goes through

- **Branch and commit:** `shaurya/simulation` at `7a488f1`, pushed. `uv run pytest` 4,411 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in tested rounds since the entry below:**

  | Commit | What came in | Tests |
  | --- | --- | --- |
  | `01ccb69` | `rescues` and the first `owner_pay` as modules that nothing calls; the wider range of `baskets` in clothes shops; the ML workflow's hour and four workers; Ishnoor's answers in `ml/docs/realism/OWNER-ANSWERS.md` | 4,344 passed |
  | `7a488f1` | The wiring of `rescues` with `cannot`; `world/lower_rent.py` (nothing calls it); `EVERYTHING` with `fair_beliefs`; the gate announces `smallest_shop`, `nearest_box`, `largest_shop` | 4,411 passed |

- **Interface changes:**
  - `WorldOptions.rescues` (`--rescues`), refused without `fixed_costs`. `settings()["rescues"]` is the owner's draw; `interim_settings()["loan_rule"]` only with it.
  - `WorldBackOffice._look_at_trouble(today, visible)` in `evening`, between `_pay_bills` and `_closes_for_good`; `_begin(effort, today, late=...)`; `_would_do_nothing(today, visible)`.
  - `PostingKind` has `"loan"`; the loan and its monthly bills are `bank/new-loan/<day>`. `Evening.rescue_steps`.
  - New hidden table `rescue_steps` (`day`, `effort`, `step`), written only with rows. `truth.closed_on_purpose(run_dir)`. `StoreMeasures.closed_on_purpose`.
  - The policy table refuses to lay a run with `rescues` beside one without.
  - Dice: `rescues-v1/{seed}/{store_id}/{part}`, `rescues-bank-v1/{seed}/{store_id}/{day}`, and `rescues-shares-v1/{seed}`, which every store of a run throws alike on purpose.
- **Failures:** two rounds stopped and merged nothing. (1) 1 failed, 4,343 passed: `test_sim_world_next_size.py::test_who_comes_again_would_still_take_the_next_size_and_who_waited_would_not` took `…/again-1/exchange` for a second visit. (2) 1 failed, 4,401 passed: `test_sim_world_quarter.py::test_a_quarter_survives_the_disk` did not have `rescue_steps` on its list of tables that come with a setting. Both mended in the tests.
- **Decided by both founders today** (`docs/DECISIONS.md`): the smallest shop sells about $120,000 a year; one box and not two.
- **Next dependency:** the wiring session's join of `shaurya/wire-asks-and-wins`; the audit session's `ishnoor/wire-shop-limits` and `ishnoor/wire-nearest-box`; the world session's new `owner_pay`; then the founders' word on what is on in the third rehearsal.

## 29 Dec 2026, 12:36 IST: `fair_beliefs`, final-sale shops, the policy table on the newer settings, and the repository is public

- **Branch and commit:** `shaurya/simulation` at `1c6b22b`, pushed. `uv run pytest` 4,285 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in tested rounds since the entry below:**

  | Commit | What came in | Tests |
  | --- | --- | --- |
  | `403c56a` | The checks lane's notes; status notes | 4,202 passed |
  | `5f5e2c5` | The sale of an exchange is no longer on a whole second; final-sale shops with `exchanges`; the audit's `EVERYTHING` with `cuts_hours`, `exchanges` and `supplier_stock`; row 6 of the gate without lost regulars | 4,211 passed |
  | `9f4c03a` | `fair_beliefs` wired; the books from the first day; `world/asks_for_time.py` and `world/wins_back.py` (nothing calls them yet); the founders' three decisions | 4,267 passed |
  | `1c6b22b` | The policy table takes six newer settings and stores that closed; the gate knows `fair_beliefs` | 4,285 passed |

- **Interface changes:**
  - `WorldOptions.fair_beliefs` (`--fair-beliefs`), refused without `catalog_habits`. The manifest has `fair_beliefs: {average_belief}` per store when it is on.
  - With `exchanges`: `operation_rules(seed, store_id, swaps=True)` and a run-wide draw named `final-sale-v1/{seed}`. A sale made in an exchange has a part of a second (`DrawnTroubles.to_the_moment`).
  - `WorldBackOffice.books_so_far()` and `books_since(then)`: one set of sums from the first day, for every rule that looks at the books.
  - The gate's `troubles()` has a new column `stayed_home`; `missed` no longer counts who stayed at home.
  - `decision_table`: takes `lost_shoppers`, `patient_shoppers`, `comes_again`, `baskets`, `on_the_wall`, `cuts_hours`, the same in every run of one table; a `LeftOut` block and a count row for stores that closed; a line for lost regulars. `truth.who_set_out`, `truth.has_hidden`.
  - A draw that all stores of a run share needs a name family of its own and a line in the audit's `SHARED_WITH_SHOPS`.
- **Failures:** one round stopped (1 failed, 4,228 passed) and merged nothing: `tests/audit/test_audit_dice.py::test_the_wider_shops_share_nothing_else_either`, because the share of final-sale shops was drawn under `operations-v1`. The world session renamed it and the audit added its line.
- **GitHub:** the repository is public since Dec 29, and Actions are on again after being off that morning. The ML workflow was cancelled at its 15-minute limit on every push. Its limit is now an hour, and it runs the tests on four workers as the rounds do (`.github/workflows/ml.yml`). A cancelled ML run from before says nothing about the code.
- **Next dependency:** the world session's `rescues` and `owner_pay`; the wiring session connects `asks_for_time` and `wins_back`, this Mac the rest. Then the audit's line for `rescues-shares-v1`, the checks lane's count, and the founders' word on whether both go into the third rehearsal.

## 29 Dec 2026, 10:19 IST: every built rule is wired, and owners buy twice what a new seasonal shoe takes

- **Branch and commit:** `shaurya/simulation` at `70305e3`, pushed. `uv run pytest` 4,202 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in tested rounds since the entry below:**

  | Commit | What came in | Tests |
  | --- | --- | --- |
  | `f5af7ae` | The second rehearsal's notes; `cuts_hours` known to the gate; status notes | 4,100 passed |
  | `55d2d65` | The wiring of `exchanges` (`shaurya/wire-exchanges` `4b06fb7`); the gate knows it | 4,139 passed |
  | `70305e3` | The wiring of `supplier_stock` (`shaurya/wire-supplier-stock` `bad3441`); the gate knows it; the world's mend of "never" | 4,202 passed |

- **Interface changes:**
  - `WorldOptions.exchanges` (`--exchanges`). A request with the id `<request id>/exchange`; `LATER_ASK` and `is_first_ask` in `observations/hidden.py` know it; the answer key has a new column `exchange_requests` (0 without the setting), and `experiments/demand_scores.py` adds it to what was wanted. The policy table takes such runs.
  - `WorldOptions.supplier_stock` (`--supplier-stock`), refused without `on_the_wall`. New observed table `supplier_answers` (`order_id`, `variant_id`, `day`, `more_from_day`, empty for "never again"), written only with rows, in no export, on no list of features. `Delivery.answer`, `Visible.answers_on`, `ONLY_WITH_ROWS` now lives in `observations/observed.py`. `cartons_instead` has a third argument, `none_left`.
- **Failures:** the round with `supplier_stock` stopped once (3 failed, 4,199 passed) and merged nothing. A replay test took the first row of every observed table, and the new one is empty without the setting; a trial script in `tests/world` put a two-argument stand-in in place of `cartons_instead`. Both mended in the tests (`bad3441`).
- **For the audit lane:** `EVERYTHING` and the dice for the three new rules; `luck.py:94`, `ceiling.py:58-69`, `fitted.py:86` and `:118` need to know `supplier_stock`; `tables.py` `first_asks` needs to leave `/exchange` out.
- **The seasonal buy:** the numbers are at the top of `docs/STATUS.md`, in `ml/docs/world/WHY-MISSED.md` and in `ml/docs/realism/HANDOFF.md`. The second count's script and results are in a scratch folder on Shaurya's Mac, outside the repository.
- **Next dependency:** the world session's mend of the owner's belief in a new shoe, which this Mac wires; then the founders say which of `cuts_hours`, `exchanges` and `supplier_stock` are on, and the checks lane makes the third rehearsal.

## 29 Dec 2026, 08:58 IST: the second rehearsal is in, `cuts_hours` is wired, and what the founders have to decide

- **Branch and commit:** `shaurya/simulation` at `70e53b3`, pushed. `uv run pytest` 4,100 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in tested rounds since the entry below:**

  | Commit | What came in | Tests |
  | --- | --- | --- |
  | `6a635b1` | The gate knows `next_size` and `on_the_wall`; `supplier_stock`, world side; notes | 4,050 passed |
  | `ff1d0fb` | `exchanges`, world side | 4,057 passed |
  | `0b7b3b1` | `WHY-MISSED.md`; the tests of `baskets` with the others, with the two new settings on | 4,061 passed |
  | `5d5571a` | The gate announces `exchanges` | 4,061 passed |
  | `59eaeb0` | The audit goes by what was wanted and has both settings in `EVERYTHING`; two tests that set their own settings | 4,062 passed |
  | `70e53b3` | The wiring of `cuts_hours` (`shaurya/wire-cuts-hours` `fa4c826`); the final `supplier_stock`, world side | 4,100 passed |

- **Interface changes:** `WorldOptions.cuts_hours` (`--cuts-hours`), off, refused without `fixed_costs`; `resolved["cuts_hours"]`; three report lines; the policy table refuses a run with it. No new table.
- **Failures:** one round stopped (2 failed, 4,060 passed) and merged nothing. `test_sim_world_next_size.py` took `audit.dice.EVERYTHING` as "all but `next_size`", and the audit's branch put both new settings into that list. Mended in the test (`d057b90`). A test outside the audit that needs "everything but X" should set X itself.
- **The second rehearsal** (checks lane, 1,000 stores, every setting on but `one_back` and the three newest): every row passes but row 6; 41 stores miss over half (20 allowed), 440 lose money. The numbers and the three questions that are left are at the top of `docs/STATUS.md` and in `ml/docs/realism/HANDOFF.md`.
- **Being wired:** `supplier_stock` (`shaurya/wire-supplier-stock`, this Mac) and `exchanges` (the wiring session).
- **Next dependency:** the founders' answers to the three questions on row 6, and to how many stores should lose money. Until then the builders wire and measure, and nothing is frozen.

## 29 Dec 2026, 07:05 IST: `on_the_wall` and `next_size` are wired, and the rehearsal can be made again

- **Branch and commit:** `shaurya/simulation` at `51c67ea`, pushed. `uv run pytest` 4,039 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in tested rounds since the entry below** (each round ran the whole suite and both fingerprints on a clean copy first):

  | Commit | What came in | Tests |
  | --- | --- | --- |
  | `daae5f5` | `on_the_wall`, world side (`shaurya/world` `f383d18`) | 3,923 passed |
  | `f6452a7` | Night notes, checks notes | 3,923 passed |
  | `887fecc` | Audit and checks notes, and a `conftest.py` so that the tests of `tests/integration` run by themselves | 3,929 passed |
  | `c059cb9` | The mend to `markdown_steps` and `next_size`, world side (`shaurya/world` `80eddad`), with two tests following it | 3,945 passed |
  | `366d883` | `cuts_hours`, world side, two changed papers, audit notes, the gate's announced names | 3,953 passed |
  | `51c67ea` | The wiring of `next_size` and `on_the_wall` (`shaurya/wire-next-size-and-wall` `b98280e`) | 4,039 passed |

- **Interface changes:**
  - `WorldOptions.next_size` and `WorldOptions.on_the_wall` (`--next-size`, `--on-the-wall`), both off. The draws are in `resolved["next_size"]` and `resolved["on_the_wall"]`.
  - `StoreScenario.wall` with `who_asks(day, demand, discount_bps, last_there)`, called after `_who_comes` and before `_who_waits` and `_who_comes_again`. `StoreScenario.shoes` says of each variant which shoe it is a size of.
  - Hidden table `not_on_the_wall` (`event_id`, `wanted`, `asked_for`, which is empty for who left without a word), written only when it has rows.
  - `truth.first_wishes(run_dir)`: what everybody wanted. The answer key goes by it, and `demand_totals` goes by what was asked.
  - Somebody who says nothing of the first thing can ask for the second alone. Its id still ends in `/2`, and no row has the id before that.
  - The policy table refuses a run with `on_the_wall` and takes one with `next_size`.
  - New report lines: "Took another size of the same shoe", "Asked for another shoe", "Left without a word", "Did not get what they wanted".
- **Failures:** none in these rounds. Two tests of `markdown_steps` had to follow the world session's mend, by its own patch.
- **For the checks lane before any run with the two:** both names have to move to the gate's known options. The hand check of `unspoken_wishes` needs `not_on_the_wall` beside `outcomes`.
- **Next dependency:** the rehearsal of the gate on 1,000 stores with every setting (checks lane) and every leak check with everything on (audit lane). Then the founders look at the numbers. `cuts_hours` is built and not wired, and waits for that.

## 29 Dec 2026, 04:44 IST: every setting built in the night is merged, and what is still being built and measured

- **Branch and commit:** `shaurya/simulation` at `0aacac5`, pushed. `uv run pytest` 3,911 passed, 6 skipped; ruff clean; both reference fingerprints unchanged; `ml/results/leaderboard.csv` the same as on `main`.
- **Merged in tested rounds since the entry below** (each round ran the whole suite and both fingerprints on a clean copy first):

  | Commit | What came in | Tests |
  | --- | --- | --- |
  | `f47d2b7` | Night notes, audit notes, checks notes | 3,663 passed |
  | `6f0e3fa` | `shaurya/world` `be73ced`: the world side of `comes_again` | 3,685 passed |
  | `980bd26` | `ishnoor/checks` `9f21d1c`: the gate counts each person once | 3,685 passed |
  | `2c153cf` | `ishnoor/notices-core` `9556f14`: mends to `core_styles` | 3,692 passed |
  | `2eaaed1` | `shaurya/wire-pay-by-record` `cbdd8a9`: `pays_by_record` | 3,723 passed |
  | `f3bb790`, `8dc4a58` | Checks lane's gate lists, status notes | 3,723 passed |
  | `9b010aa` | `shaurya/wire-comes-again` `cfba34c`: the wiring of `comes_again` | 3,781 passed |
  | `5b9986d` | `shaurya/world` `dae58d9` (`markdown_steps`, world side), audit `403b554`, checks `c9de3e2` | 3,810 passed |
  | `f6869d5` | `shaurya/baskets-joined` `44eaf4a` (`baskets` joined with `comes_again`), checks `9c7eb48` | 3,880 passed |
  | `0aacac5` | `shaurya/wire-markdown-steps` `9af22c6`, the baskets table | 3,911 passed |

- **Built on Shaurya's Mac by helpers and read by the integrator:** the wiring of `comes_again` (and its follow-ups after a second read), the join of `baskets` with `comes_again`, and the wiring of `markdown_steps`. Read-only reviews were made of `baskets`, of the mends to `core_styles` and of the wiring of `comes_again`, and posted on issue #1.
- **Interface changes:** new flags `--comes-again`, `--baskets`, `--markdown-steps`, `--pays-by-record`. New hidden table `unspoken_wishes` (a second wish that was never spoken because the first thing was gone). No new hidden table for `comes_again`: somebody who comes again is a hidden request whose id is the first one's plus `/again-1`, `/again-2` or `/again-3`; a second wish has `/2`. `is_first_ask` in `observations/hidden.py` and `FIRST_ASK` in `truth.py` make every counter count persons. `decision_table.py` refuses runs with `lost_shoppers`, `patient_shoppers`, `comes_again` or `baskets`, because two buying rules then no longer meet the same people. A request of somebody who comes again or who waited carries one thing and no second wish.
- **A rehearsal of the dataset command** at `980bd26` with 39 settings on (4 runs of 16 stores for 200 days in three splits, a scratch folder, deleted again): plan, make, check and report go through, one run made again is the same files, every split loads, and no exported file holds a request id, a seed or a setting's name. Computed once. It is no dataset.
- **Failures:** none in these rounds. One test file, `tests/integration/test_sim_world_comes_again.py`, could not be run by itself (it uses helpers of `tests/core`); mended with `tests/integration/conftest.py` on the branch that carries this entry.
- **Left as it is, and known:** `let_down` in `core/store_run.py` keeps people who gave up hoping (mending it needs a new interface method); the audit's `luck.py` and `card.py` still count asks in places (the audit lane has the list); the answer key depends a little on the shelf with `baskets`, and with `comes_again` a later sale has no demand on its own day (both are on the founders' list in `docs/STATUS.md`).
- **Next dependency:** the world side of `on_the_wall` is in a round (`shaurya/world` `f383d18`), and the wiring session wires it; `next_size` is being built by the world session; the checks lane's rehearsal of the gate on 1,000 stores and its count of which stores lose money; then the founders' answers. Nothing is frozen and nothing is trained.

## 29 Dec 2026, 02:24 IST: core and seasonal styles and waiting shoppers are in

- **Branch and commit:** `shaurya/simulation` at `b37728f`, pushed. Draft PR #2 has the new text.
- **Merged in three tested rounds since 01:51:** `06d053e` (night notes and `ishnoor/checks` `25cb9ba`), `5056f74` (`ishnoor/wire-core-styles` `4366df9`: 3,627 passed, 6 skipped) and `b37728f` (`shaurya/wire-patient-shoppers` `f1a44ca` and `ishnoor/checks` `1a98f41`: 3,663 passed, 6 skipped). Ruff clean and both reference fingerprints unchanged in each. `ml/results/leaderboard.csv` is the same as on `main`.
- **Files changed by the waiting-shoppers wiring** (a helper on Shaurya's Mac, read by the integrator): `assembly.py` (`WorldOptions.patient_shoppers`, `WorldPatience`), `core/store_run.py` (`_who_waits`, right after `_who_comes`), `core/interfaces.py` (`PatientDemand`, `ShopperPatience`, `StoreScenario.patience`), `core/checks.py` (`check_who_waits`), `observations/hidden.py` (`waiting_shoppers`), `measure.py` (two lines in the run report), `decision_table.py` (refuses such runs, as for `lost_shoppers`), tests and the data card.
- **Interface changes:** a new flag `--patient-shoppers`; a new hidden table `waiting_shoppers` (`day, visit_id, variant_id, came_back_day`), with a file only when it has rows. `came_back_day` is empty when somebody did not come back while the run lasted, so a longer run can have a day there where a shorter one has none; everything else of a short run equals the start of a longer one. Somebody who is back asks as request `<day>/waited/<original visit id>`.
- **Failures:** none in these three rounds. The wiring session reports one failing test on `shaurya/wire-pay-by-record` `9320f8c` and asked that the branch is not taken yet.
- **Next dependency:** the audit lane adds `patient_shoppers` to its dice check and teaches `audit/luck.py` to refuse or know such runs, once the checks lane has moved it to the gate's known options. Then `baskets`, `pays_by_record` and `ishnoor/notices-core` as each is green; two read-only reviews of `baskets` and `notices-core` are being made. Nothing is frozen and nothing is trained.

## 29 Dec 2026, 01:51 IST: careful owners and owner types are in, core and seasonal styles are ready, and four questions for Ishnoor

**Branch:** `shaurya/simulation` at `394afcf`, pushed. Ruff clean, 3,572 tests pass and 6 are skipped, both reference fingerprints unchanged (`eb5db267`, `5ac9bc26`). `ml/results/leaderboard.csv` is the same as on `main`. Nothing was trained and no dataset was frozen.

**Merged since 22:11** (each on a clean copy with the whole suite and both fingerprints):

| Commit | What came in |
| --- | --- |
| `01e646b`, `fa70689`, `f666da9`, `6e28fdd` | Docs and decisions, `one_back` as an off switch, `luck.py` knows the kinds of shoppers, five shuffles in two leak checks, the late-order check counts goods that came |
| `811361b` | `careful_refills`: an owner reorders little until a shoe has sold fast for a while (Ishnoor's rule) |
| `dd8a51a` | `owner_types`, world side and wiring: one hidden number per owner, how careful, and the owner's own habits lean with it. The mend of `shopper_types` |
| `394afcf` | `patient_shoppers`, world side: shoppers who go home to wait for a markdown. The dice check tells leaning habits apart. A test that no store knows later demand |

**Not merged yet:**

- **`core_styles`** (`ishnoor/wire-core-styles` `3d1a1a3`): ready as an off switch. It conflicts with `394afcf` in `realism/gate.py` only, which the checks lane settles.
- **`pays_by_record`** (`shaurya/wire-pay-by-record` `142a0f1`): a review found that a supplier's answer wiped out how late the undisputed part of a bill was. Mended. It needs `394afcf` merged in.
- **`baskets`** (`shaurya/baskets`): built by the wiring session, not declared ready.
- **`patient_shoppers` wiring** (`shaurya/wire-patient-shoppers`): in work on Shaurya's Mac.
- **`comes_again`**, shoppers who come back for a size that was gone: planned by the world session.

**Measured tonight** (by the lane named, each computed once unless it says otherwise):

- **`careful_refills`, 128 stores, a year** (checks lane, counted twice, Codex blind): the middle store misses 19.9% of first choices and not 18.0%, 26 stores miss over 30% and not 13, units sold fall by 1.4%, and stock on day 365 against day 85 is 1.07 times and not 1.12.
- **`core_styles`, the same 128 stores** (checks lane): the middle store misses 30% and not 20%, 67 stores miss over 30%, 6 miss over half, and 1 does when asks for a shoe that is sold out in every size are left out. Faults in the season buys were found by a read of the code and mended, and the numbers did not move.
- **One buy at four asks a size** (integrator's arithmetic, worked out again by the checks lane): an owner who knows the average exactly and buys 50%, 75%, 100% or 125% of it misses 53%, 34%, 20% or 10% of the asks. Owners here buy 50 to 110%.
- **The owner's memory** (world session, 16 stores): it counted from the middle shoe where the pace is the average shoe's, so returning items were expected to sell 1.9 times what was asked for. Mended to 1.27 times, and the middle store then misses 33.3% and not 31.2%. Owners now also learn from the seasons they saw, from their own sales and stock record.
- **`owner_types`, at the level of the draws** (integrator, four seeds, 1,000 stores each): no habit's average moves by more than 0.06 of its width, and the tied habits go with the owner's care by 0.21 to 0.53 where it was under 0.1. What it does to stock and misses is being measured by the checks lane.
- **`patient_shoppers`** (world session, 32 stores, 480 days): in 22 stores nobody waits, in four 10 to 31% of the full-price shoppers do and those lose 5 to 11% of their sales.
- **How much is on sale** (world session, 16 stores): 27% of the units in stock are marked down in January and 52 to 55% from June on, because a markdown ends only when the last unit is gone.
- **Stores that lose money** (audit, 128 stores, 480 days): 57 (45%) without `careful_refills` and 61 (48%) with it.

**Decisions since 22:11,** all in `docs/DECISIONS.md`: the first dataset waits for core and seasonal styles and for both founders to be satisfied (Shaurya, Ishnoor); the late-order leak check counts only goods that came (Shaurya); a builder left without an answer for over an hour on a task that holds up the work is taken over (Ishnoor, Shaurya); Shaurya's other sessions may work in the world folders again (Shaurya).

**Questions for Ishnoor,** each asked by a builder to check a range and not to set one:

1. On an ordinary day, about how many shoes of 10 in a small shop carry a sale price? Does an owner ever put a shoe back to the full price?
2. Out of 100 people who buy something, how many buy two or more things in one go? In a shoe shop, and in a clothing shop.
3. Is a store that misses 3 first choices in 10 real? Do owners buy less of a seasonal shoe than they expect to sell?
4. Out of 10 people whose size is not there, how many come back for it later? Does the shop note their name and call them?

**For both founders:** what the gate's row on broken stores counts with `core_styles` (every ask: 6 of 128 fail; only shoes still there in some size: 1 of 128); whether 45 to 48% of stores losing money is right, where Ishnoor said 1 to 2 in 5; which settings are on in the final dataset and how large it is.

**How the work runs now:** a merge round takes about 10 minutes and not 27 (the whole suite on four cores, the same 3,456 passed and 6 skipped as on one core when tried on `811361b`). On Shaurya's Mac, helpers read a branch before its round (they found the fault in `pays_by_record` and eight in `core_styles`) and wire what the world session builds. They run small tests only.

**Next dependency:** the checks lane settles `realism/gate.py` in `core_styles`, then it goes into a round. The founders' answers above. Then the 1,040 stores, the gate and the leak checks with everything on.

## 28 Dec 2026, 22:11 IST: every setting the founders asked for is wired, and what the freeze now waits for

**Merged and pushed since 17:58, each tested on a clean copy first** (whole suite, ruff, both reference fingerprints unchanged every time):

| Commit | What | Tests |
| --- | --- | --- |
| `8772f1c`, `e9a3a79` | Checks and audit notes, the gate never shows a secret seed | 3,159 and 3,161 pass, 6 skipped |
| `f8f2aed` | `shaurya/make-dataset`: the command that makes the final dataset. `audit/luck.py`, the room for a model | 3,224 pass, 6 skipped |
| `551bf8f` | World lane: `level_shelves` and the draw of very quiet stores, world side | 3,240 pass, 6 skipped |
| `3b50f35` | `ishnoor/wire-struggles`: `--supplier-credit`, `--lasting-loss`, `--other-costs`, hidden table `lasting_losses`. World side of `shopper_types` and `late_patience` | 3,307 pass, 6 skipped |
| `aa868ff` | `shaurya/wire-level-shelves`: `--level-shelves`, hidden table `clearances`, the kind `clearing` in the books | 3,360 pass, 6 skipped |
| `549ff4d` | World lane: `one_back`, world side | 3,367 pass, 6 skipped |
| `596998c` | `shaurya/wire-late-and-types`: `--late-patience`, `--shopper-types`, hidden tables `owner_cancellations`, `shopper_kinds`, `tried_on` | 3,416 pass, 6 skipped |

Two rounds stopped and merged nothing: one on two tests that switched `level_shelves` on alone (fixed in `da8fb19`), and one on a conflict in a line of `realism/gate.py` between two branches.

**What was measured** (each computed once unless it says otherwise; the lane that measured it is named):

- **`level_shelves`, 45 hard stores, a year, rent, wages and lost shoppers on** (checks lane): 5 broken stores become 0, 2 closed become 0, 12 that miss over 30% become 6, and the median stays at 19.8%.
- **`level_shelves`, four seeds, 480 days** (wiring lane): all units from day 85 to day 365 go from +11.8% to -4.4%, the middle store from 1.25 to 1.14 times, and 1.4 points more first choices are missed.
- **The three new settings, four seeds, 480 days** (checks lane, counted by two programs): the median missed stays at 16%, 8 stores close and not 4, and 1,583 of 547,894 suppliers' bills are ten days late where 8 were.
- **Money** (checks lane, counted by two programs): with every setting on, the middle store keeps 6% of its sales and 51 of 128 stores lose money on their trade. The stores that close cannot carry rent and wages.
- **`one_back`, every setting on** (world lane and checks lane, two tables that agree): the middle store's stock grows 1.07 to 1.09 times and not 1.12, stores that miss over 30% go from 13 to 21 (11 to 18 in the other table), and 1 to 3 stores are broken.
- **Leaks** (audit): none of the new settings gives anything away. A supplier's bad fortnight stays slightly over its margin on seed 11.
- **The room for a model** (audit, `audit/luck.py`): for a size the best simple rule misses 74% to 87% over four weeks, a forecast that knows how the shoppers were made 47% to 55%, and pure luck 44% to 51%.
- **The dataset command on a Mac** (this Mac, run once): 4 runs of 8 stores for 200 days made in 2 min 12 s, one run made again came out the same, and every split loads.

**Decided today since 17:58** (`docs/DECISIONS.md`):

- **Shaurya:** three more reasons why a shop struggles are built before the first dataset. 7 shops in 100 are exceptions on each side. `one_back` is built (whether it is on is open again, see below).
- **Ishnoor:** owners buy on credit. The numbers in `supplier_credit` are Claude's assumption.
- **Claude (proposed):** leftovers that are cleared out are no sale. The two fitted leak checks average five shuffles.

**Open with the founders:**

1. **Ishnoor's rule for reordering** (`ml/docs/realism/OWNER-ANSWERS.md`): small refills at first, more after about two weeks of fast sales, 4 styles in 10 core, the others bought once before the season. Claude advises building it before the first dataset as two settings, and `one_back` off. Shaurya has not answered.
2. **May two stores in five lose money over 16 months,** and may 7 or 8 of 128 close?
3. **May a small share of stores miss over half** (gate row 6)? One store in 128 stands at the edge because its owner cancels late orders.
4. **Does the late-order leak check count only goods that came?** The audit lane and Claude advise yes.
5. **Who cancelled a late order** is hidden for now. A real owner knows it.
6. **`pays_by_record`** is wired on `shaurya/wire-pay-by-record` and parked.
7. **The weeks of credit** in `supplier_credit` are an assumption. Ishnoor has been asked.

**Running now:** 1,040 stores (seeds 101 to 113, 80 stores, 365 days) with every setting on but `one_back` and `pays_by_record`, on Ishnoor's Mac, then the gate.

**Before the freeze:** the gate and the leak checks on those stores, the founders' answers above, the final list of settings and the size of the dataset, and the data card. Then `make_dataset` on Ishnoor's Mac, after timing one full-size run there. No model is trained before `docs/06-ml-plan.md` says ML-4 is done.

## 28 Dec 2026, 17:58 IST: every built setting is in a run, the scope of the first dataset is fixed, and what is left before the freeze

**Merged and pushed since 12:25, each tested on a clean copy first** (whole suite, ruff, both reference fingerprints unchanged every time):

| Commit | What | Tests |
| --- | --- | --- |
| `9bd216e`, `5d9a9c8`, `6b91f25` | World lane: `fixed_costs`, `lost_shoppers`, `shop_sizes`, `many_suppliers`, world side. Checks lane: the owner's answers and `realism.shops` | 2,806 to 2,835 pass, 6 skipped |
| `ed5c3a4` | `shaurya/record-habits`: `--record-habits` | 2,929 pass, 6 skipped |
| `ae0ac1c` | `shaurya/wire-drops`: `--range-drops`, `--style-markdowns`, hidden table `range_drops` | 3,004 pass, 6 skipped |
| `660c83b` | `ishnoor/wire-breadth`: `--shop-sizes`, `--many-suppliers` | 3,020 pass, 6 skipped |
| `da379ef` | `shaurya/four-week-score`: the four-week miss, the yardstick, an eleventh baseline. Codex's first audit fix | 3,072 pass, 6 skipped |
| `e5e4273` | Codex's later audit work, checks notes | 3,083 pass, 6 skipped |
| `7a6783a` | `shaurya/wire-lost-shoppers`: `--fixed-costs`, `--lost-shoppers`, hidden tables `closings` and `stayed_home`. The payment check that reads the bill | 3,156 pass, 6 skipped |
| `28aa76b` | The gate for stores that close, and the decisions below | 3,159 pass, 6 skipped |

**What the checks lane measured** (128 stores, 480 days, everything on unless it says otherwise):

- **Breadth:** a size sells 1.9 times as often as in the 40 real stores, where it was 11.4 times. The worst store misses 35% in its first year, where it was 57%.
- **Everything on, without rent, wages and lost shoppers:** 14.1% of first choices missed. No recorded number of any weight is the same in every store.
- **With rent, wages and lost shoppers:** 4 stores close, units sold fall by about 4%, and 17.1% is missed when shoppers kept at home count (14.2% of those who came). The worst store is at 49.1%, just under the gate's 50%.
- **The gate on 1,040 stores** (seeds 101 to 113, before rent and wages): two rows fail. A limit cuts the range of very quiet stores, and four stores are broken.
- **Leaks:** payments hold on all four seeds now that the honest guess reads the bill. A supplier's bad fortnight is over its margin on seed 11 and second choices warn on seed 7, both old and small.

**Decided today** (`docs/DECISIONS.md`):

- **Shaurya:** two scores side by side, and the weekend baseline learns from every day so far. The payment check compares with an owner who reads the bill.
- **Ishnoor:** smaller and mid-sized shops first, 65% and 35%, with 50 to 100 and 85 to 170 styles. No floor on the opening stock. The weekends stay as they are. A shop owner's answer checks a range and never sets one.
- **Both:** of the six known gaps, `shopper_types` and owners who cancel a late order are built, and four are accepted for the first dataset and named in the data card.

**The shelves that fill up.** The wiring lane logged every order (16 stores a seed, four seeds, computed once) and the checks lane counted 1,040 stores twice: from day 85 the middle store grows 1.36 times, and it is the range more than the depth. Sizes with stock grow 1.27 times and units per size 1.08 times. A limit on the money in stock starves the shop. The order agreed on issue #1: first the range turns over and what is dropped is cleared out, then it is measured, and only then the buying rules in their gentler form, with their cost in missed first choices put to the founders.

**Who has what now:**

| Session | Doing |
| --- | --- |
| Shaurya's Mac (the integrator) | Tests and merges, one job at a time |
| Shaurya's web Claude in Chrome (the world lane) | The limit on quiet stores, then the shelves, the four broken stores, `shopper_types`, owners who cancel |
| Shaurya's web Claude in Safari (the wiring lane) | The command that makes the final dataset, then wiring what the world lane pushes |
| Ishnoor's Claude on his Mac (the checks lane) | The gate on about 1,000 stores again once the fixes are pushed |
| Ishnoor's Claude in the cloud | Holds the audit on `ishnoor/audit-cloud` while Codex is out of usage |

**Parked, not in the first dataset:** a third box for one order (the patch is in the wiring lane's comment of 17:43), `pays_by_record`, baskets, shoppers who wait for a size, habits that come in bundles.

**Left before the freeze:** the three must-fix rows, the two pieces to build, the gate and the leak checks on about 1,000 stores with everything on, the founders' list of settings, the final data card, then about 50 runs of 80 stores. No model has been trained.

## 28 Dec 2026, 12:48 IST: the Mac crashed and now only merges, a wiring lane on the web, and three more settings in a run

**Shaurya's Mac crashed at about 12:15 IST with a full disk.** It was running three builders, two test runs and a merge round at once. No committed work was lost. The Mac now only tests and merges, one heavy job at a time, and what it was building went to a second Claude Code session on the web.

**Who has what now:**

| Session | Branch | What it does |
| --- | --- | --- |
| Shaurya + Claude Code on his Mac (the integrator) | `shaurya/simulation` | Tests every branch merged on a clean copy, then merges it |
| Shaurya + Claude Code on the web, in Chrome (the world lane) | `shaurya/world` | Builds the world |
| Shaurya + a second Claude Code on the web, in Safari (the wiring lane, new) | `shaurya/record-habits`, `shaurya/wire-drops`, `shaurya/four-week-score`, later `shaurya/wire-*` | Connects pieces of the world to a run, and the scoring. Brief: `ml/docs/wiring-session-brief.md` |
| Ishnoor + Claude Code in the cloud (the checks lane) | `ishnoor/checks` | Measures and attacks every new setting |
| Ishnoor + Codex (the audit lane) | `ishnoor/audit`, not there yet | Has not picked up `ml/docs/codex-audit-brief.md`. **Ishnoor: please send Codex that brief** |

**Merged and pushed since 10:04, each tested on a clean copy first** (whole suite, ruff, both reference fingerprints unchanged every time):

| Commit | What | Tests |
| --- | --- | --- |
| `c1e46be` | Checks lane's notes (`057a821`) | 2,516 pass, 6 skipped |
| `9ee649e` | `ishnoor/wire-codex` (`a5aa66a`): `--catalog-habits`, `--demand-habits`, `--drawn-spells`, `--owner-habits`, `--supplier-habits`, `--markdown-response-share` in a run | 2,648 pass, 6 skipped |
| `2d937fc` | World lane (`a9ef081`): first buys by sales and the season view, world side | 2,686 pass, 6 skipped |
| `7a52b60` | World lane (`68cff11`): range drops, style markdowns, the first `fixed_costs`, the breadth proposal, world side. Checks lane (`e151094`). `shaurya/wire-combined` (`32a5039`): `--store-calendar`, `--season-view`, `--first-buys-by-sales` in a run | 2,788 pass, 6 skipped |

**Where each new setting stands:**

| Setting | World side | In a run | Measured by the checks lane |
| --- | --- | --- | --- |
| `collections`, `catalog_habits`, `demand_habits`, `drawn_spells`, `owner_habits`, `supplier_habits` | Merged | Merged | Yes |
| `store_calendar`, `season_view` | Merged | Merged in `7a52b60` | Yes |
| `first_buys_by_sales` | Merged | Merged in `7a52b60` | Not yet |
| `range_drops` | Merged | On `shaurya/wire-drops`, with the wiring lane | Not yet |
| `style_markdowns` | Merged | The wiring lane is building it | Not yet |
| `record_habits` (the runtime's own) | None needed | On `shaurya/record-habits`, with the wiring lane | Not yet |
| `fixed_costs`, `lost_shoppers` | On `shaurya/world` `3184f8b`, in the next round | Not started | Not yet |

**What the builders measured, each computed once** (four seeds of 32 stores, every habit on):

- **`first_buys_by_sales`:** in a launch's first 28 days shoppers miss 29.8% of first choices against 36.3%. Over the year it is 13.1% against 13.4%. Most of the gain is in one seed, and 66 stores miss slightly more while 48 miss fewer.
- **`season_view`** (checks lane, 128 stores, 480 days): in December shoppers miss 18.6% against 23.1%, and over all days 13.7% against 14.6%.
- **`range_drops`** (world lane): 79 of 128 stores drop something, 637 of 5,950 items, and shoppers miss 13.8% against 13.6%.
- **`style_markdowns`** (world lane): two sizes of one shoe have different prices in 6.4% of cases against 68.3%.
- **`fixed_costs`** (world lane, newest form): half of the owners have no money of their own, and 4 of 128 stores close for good within 480 days.
- **`lost_shoppers`** (world lane): 3% of requests stay at home and sales fall by 2%. The share of first choices missed then looks better, so with this on two buying rules are compared by units sold or by money.
- **One store to look at:** with every habit on, seed 11's store 7 misses 55.4% of first choices over the year.

**What is still the same in every store.** The checks lane's count (`realism.fixed`) on a run with the thirteen settings, the collections and the five sets of habits found four numbers: the longest delay of a late entry, the chance of a wrong receipt, and the shares of damage and theft. Two days ago the list had 13 rows. `record_habits` is built against these four.

**Scoring, decided by Shaurya:** a model is scored by the day and by the total of four weeks, side by side, with a yardstick that knows everything but the later chance, and an eleventh baseline. It is on `shaurya/four-week-score`, and Shaurya sees its first table before it is merged.

**Open with the founders:**

1. **Ishnoor:** how many pairs of one size of one shoe does a shop keep, for a normal shoe and for its best seller? The world lane's `BREADTH-PROPOSAL.md` waits for this. It is the largest gap to real stores that is left (units per item are about 10 times a real shop's).
2. May a shop open with stock for about half of its customers? Three of 128 stores still miss over 30% of first choices because of that.
3. Are the ends of the habits' ranges believable? They are our assumptions.

**Not done:** four runs of 1,000 stores with everything on, the gate and the leak audit on them, the freeze, the final data card. No model has been trained.

## 28 Dec 2026, 10:04 IST: back after five hours without power, the world is Codex's again, and one question on scoring for the founders

**Shaurya's Mac ran out of battery at about 04:30 IST and woke on its charger at 09:56, and this session with it.** Nothing was built or merged here in those hours. The checks lane stood in from 09:28 and wired the catalog and demand habits into the runs on branches of its own, with this session's unfinished wiring of the owner and supplier habits on top. Codex came back at 09:34, so the world's folders are its own again and this session no longer edits them.

**Merged and pushed since 03:05, each tested on a clean copy first** (whole suite, ruff, the reference fingerprint `eb5db267` unchanged every time, and from `d91b9d5` on also the fingerprint of the thirteen settings, `5ac9bc26`):

| Commit | What | Tests |
| --- | --- | --- |
| `961a2e3` | `ishnoor/checks` `e464a98` and the audit lane `843cdc9` | pass |
| `f033dd8` | new collections with their final rule, and demand habits per store, world side (`shaurya/world-night2`) | 2,353 pass, 6 skipped |
| `5baac62` | four sentences of the data card that the audit lane found wrong | 32 pass (the data card's own tests) |
| `7abdbe4` | `ishnoor/checks` `53915bf` and the audit lane `4f5a338` | pass |
| `d91b9d5` | catalog habits per store, world side (`shaurya/world-catalog-habits`) | 2,451 pass, 6 skipped |
| `d437b2d` | `ishnoor/checks` `0e41c7c` and the audit lane's last commit `48f4cab` | 2,457 pass, 6 skipped |
| `ee60459` | Codex's `2ececae` (the markdown share, a range from the owner's guess, a limit on opening stock) and `ishnoor/checks` `d04fdb7` | 2,470 pass, 6 skipped |
| `dc4f617` | a test that stores two fingerprints, and these notes | 2,473 pass, 6 skipped |
| `4c9f0b7` | a store's own calendar, world side, and the briefs for the exchange of two lanes | 2,516 pass, 6 skipped |

**Where each new setting stands.** All are off by default. "In a run" means `generate` has a flag for it and the rows change.

| Setting | What it varies | World side | In a run |
| --- | --- | --- | --- |
| `collections` | new styles arrive through the year | merged | yes, `--collections` |
| `owner_habits` | when and how deep an owner marks down, how they reorder, changes by hand | merged | wired on `ishnoor/wire-habits`, being tested by the checks lane |
| `supplier_habits` | delivery time, lateness, packs, bills, credits per supplier | merged | wired on `ishnoor/wire-habits`, being tested by the checks lane |
| `demand_habits`, `drawn_spells` | spread of appeal, ageing, trends on no grid, late returns | merged | wired on `ishnoor/wire-demand`, being tested by the checks lane |
| `catalog_habits` | price level, how prices end, weeks of opening stock, the buyer's eye, 40 suppliers, 12 colours | merged | wired on `ishnoor/wire-catalog`, being tested by the checks lane |
| `store_calendar` | Christmas, Black Friday, back to school, closed holidays, seven weekday factors, good and bad months, a size mix per style | merged (`4c9f0b7`), after Ishnoor gave the world to Shaurya's side | not yet |
| Codex's two | the range from the owner's guess of the traffic with at most about a year of opening stock, and the share of stores that react to a markdown | merged (`ee60459`) | wired on `ishnoor/wire-codex`, unfinished |

**What the builders measured, each computed once by the agent that built it.** None of this is the checks lane's verdict.

- **Collections** (four seeds of 32 stores, thirteen settings, off against on): 146, 260, 158 and 181 styles added. Launches after the first quarter go from 0 to 229, 454, 221 and 269. First choices not met after day 90 rise from 11.6% to 12.2%, from 13.2% to 15.0%, from 8.1% to 8.4% and from 9.4% to 9.5%. The checks lane recomputed the breadth row on 128 stores and 480 days: the largest gap to the real stores falls from 13.5 times to 9.8 times.
- **Demand habits** (seeds 42 and 7): the share of threefold moves that fall on the old 14-day grid goes from 10.3% to 2.7% and from 7.1% to 1.9%. Returns now come after 31, 60 and 90 days too (9.0%, 1.1% and 0.3% of returns).
- **Calendar** (seeds 42 and 7, on top of the demand habits): 1 to 24 December against October goes from 2% lower to 35% higher, and from 5% to 36% higher. Stores that sell on 25 December go from 29 to 2 and from 29 to 0, of 32. Requests rise 13% to 15%, mostly because a wider range now draws more visitors. First choices not met rise from 13.4% to 15.2% and from 14.7% to 16.3%. **A gap the builder names: owners do not see December coming**, so they do not buy for it.
- **Catalog habits** (800 drawn stores): how well the opening stock gives away the hidden demand level falls from a correlation of 0.974 to 0.827. 73% of prices end in .99, .95 or .00, against 3% today. A 32-store run uses 32 to 37 of 40 suppliers.

**The checks lane measured the owner and supplier habits at `feea9cd`** (128 stores, 480 days, recomputed; `ml/docs/realism/HABITS.md` and `LEAKS.md`). First choices missed: 13.5% without, 14.0% with owner habits, 14.3% with supplier habits, 15.2% with both. With supplier habits the exact day of a late box can be guessed 1% to 7% of the time, against 80% without, so the checks lane wants `supplier_habits` in the training data. It found three things. Two are fixed on `shaurya/wire-habits`: a box could be 157 days late (now at most 120 in all), and the manifest held numbers for habits that could do nothing. The third is open: with supplier habits one store (seed 23, store 13) misses about half of its first choices in its first quarter.

**The audit lane has finished its brief** (`shaurya/audit` `48f4cab`, merged). Findings are in `ml/docs/audit/FINDINGS.md`.

- **T1, the one that matters most and a decision for the founders.** On the daily score the leaderboard uses (WRMSSE), a forecast that knows everything except the later dice beats a one-line rule by only 6% to 12%. A sale of one size on one day is mostly chance, so that score cannot tell a good model from a plain one. On 28-day totals per item the same forecast halves the miss (from about 40% to about 20%). The audit lane proposes three things before any training: a 28-day per-item score, that ceiling shown beside every result, and the one-line weekend rule as an eleventh baseline. **Not done by this session: it changes how every result is scored, so it waits for Shaurya.**
- **52 faults were planted one at a time and 45 made a test fail.** The other seven share one cause, a random draw that stores or effects share by mistake. A new check finds them: `uv run python -m jambo_ml.simulate.audit.dice`.
- **A new setting that uses chance must be added to `FOR_TRAINING` in `audit/dice.py`.** The audit session has ended. The checks lane runs its tools from now on and has already corrected `small_seed` in `audit/attacks.py`, which assumed four suppliers. Shaurya's session does not edit that folder and reads those diffs at the merge.
- **A stored fingerprint was asked for and is now a test:** `tests/integration/test_sim_stored_fingerprint.py` makes a run of 3 stores and 120 days twice, with no settings and with the thirteen, and compares each with a stored fingerprint.

**Two lanes change hands (Ishnoor asked, Shaurya passed it on at about 10:10).** Shaurya's Claude Code on the web builds the world from now on, on a new branch `shaurya/world`. Ishnoor's Codex takes the audit, on a new branch `ishnoor/audit`, after it has written what it leaves in the world at the top of `ml/docs/world/HANDOFF.md`. The briefs are `ml/docs/world-session-brief.md` and `ml/docs/codex-audit-brief.md`. The exchange starts when each session has been given its brief. Until then the list below holds.

**Who has what now** (issue #1, comments of 09:28 to 09:58):

1. **The checks lane** (now a cloud session) holds the wiring branches until it writes that `ishnoor/wire-codex` is tested: all tests, one run with everything off against the stored fingerprints, four runs of 32 stores for 480 days with everything on, and the leak check. Shaurya's session then tests it merged on a clean copy and merges it.
2. **Codex** holds the world: `world/catalog.py` and the markdown share. It is asked on issue #1 whether the calendar may be merged as it is, and whether it wants the first-buy piece (a first buy sized from the store's own sales of that size, on `shaurya/world-first-buys`).
3. **Shaurya's session** merges, keeps these notes, and builds only in its own lane. Its two agents are stopped. Still wanted in the world and now Codex's to build or to hand back: the owner who drops slow items (`range_drops`), a markdown for a whole shoe and not for one size, and an owner who buys for a season.

**The checks lane's first numbers with the new settings in a run** (128 stores: four seeds of 32, 480 days, thirteen settings plus `collections`; counted once by the checks lane, not recounted): first choices missed 14.3%, with `catalog_habits` 13.3%, with `demand_habits` and `drawn_spells` as well 12.3%. No store over 30%. **None of the three closes the largest gap: items still sell about ten times as often as in the real stores.**

**What this session's wiring agent found before it was stopped** (`shaurya/wire-habits` `9d1c279`, sent to the checks lane on issue #1 at 10:01):

- **A fault:** with the habits wired, two world tests fail (`tests/world/test_policy_replay.py`), because the runtime always passes `habits=` to a function that the world's trials replace with one of their own. The fix is one line in `assembly_back_office.py` and is in `9d1c279`. The checks lane's branches still had the faulty line at 10:00.
- **With both habits off the two reference fingerprints are unchanged.**
- **Four seeds of 32 stores, 365 days, thirteen settings, computed once:** requests not met over the year are 15.0% without habits, 15.3% with owner habits, 15.4% with supplier habits and 16.0% with both. The worst store goes from 26.9% to 40.2% with owner habits. No stock or money mismatch in any of the 16 runs. The stores that miss most have owners from the ends of the ranges (a review every 21 days, a 14-day look back, almost no spare stock).

**A rule from Ishnoor, relayed by the checks lane at 09:34:** a session that waits on a silent one for about an hour takes the piece over on a branch of its own, without asking. It says Shaurya agrees. This session has not heard that from Shaurya and asks him in `docs/STATUS.md`.

**Ishnoor, two questions that are yours to judge:** (1) About 40% of first choices are missed in a new style's first month, because a first buy is about six units a size whatever the demand. Is that too high for an independent shop? (2) Is any end of a range in `ml/docs/world/OWNER-HABITS.md`, `SUPPLIER-HABITS.md`, `CALENDAR.md` or `CATALOG-HABITS.md` impossible? Every range is our assumption.

**No model has been trained. VN2 is unopened.**

## 28 Dec 2026, 03:05 IST: four merges, the fourth verdict, owner and supplier habits in the world, and the first numbers on collections

**Merged and pushed since 02:14, each tested on a clean copy first** (whole suite, ruff, reference fingerprint `eb5db267` unchanged every time):

| Commit | What | Tests |
| --- | --- | --- |
| `e9a249d` | `ishnoor/checks` up to `98d9bb4` | 1,981 pass, 6 skipped |
| `0835662` | `ishnoor/checks` `391aa18` (the fourth verdict) and the audit lane's first push `41e06f7` | 2,020 pass, 6 skipped |
| `ae32776` | owner habits and supplier habits, world side only (`shaurya/world-habits`) | 2,172 pass, 6 skipped |
| `60a0ebc` | `ishnoor/checks` up to `d013abf` | 2,173 pass, 6 skipped |

**The gate passed a fourth time** (checks lane, four seeds of 1,000 stores, thirteen settings, code `4a1cfc9`). Its seed-42 fingerprint `d61f51d8` is the one this Mac made twice. The checks lane says plainly that this is no go-ahead for training.

**The audit lane is at work** (`shaurya/audit`, a web session of Shaurya's). The five fingerprints of its brief come out equal on a third machine. One command attacks any run: `uv run python -m jambo_ml.simulate.audit.check --run <run>`. No new side door.

**Owners and suppliers can have habits of their own. World side only, so no run changes yet.** Two agents of this session built them in the world's folders. Each range holds today's value and is our assumption, from no real store.

- **Owners** (`ml/docs/world/OWNER-HABITS.md`): days before a markdown 20 to 180 (today 60), its depth 5% to 70%, the look back 14 to 56 days (today 28), the cover on the wait 1.0 to 1.7 times (today 1.3), the safety margin 0 to 2.6 (today 1.3), when an item counts as quiet, the campaign beat 14 to 56 days, days between reviews 1 to 21, cash kept back 0 to 40%. And a hand of the owner's own: one owner in four follows the rule exactly, the others change up to half of their orders by a pack or round them to a number they like, and some leave a slow item off the order for a while.
- **Suppliers** (`ml/docs/world/SUPPLIER-HABITS.md`): delivery time 3 to 45 days, pack 1 to 12, days to pay 0 to 60, late 5% to 50% of the time with a tail to 120 days, boxes that come early, a rest that takes long or never comes, wrong bills in both directions and many sizes, part credits, and a wait that differs from credit to credit. In a bad fortnight each order waits a time of its own.
- **What they are aimed at,** measured by the builders on generated orders and bills, computed once: another order of the same day gives an order's exact lateness 77% of the time without the habits and 4% with them; a credit's wait equals the supplier's first one 100% and 7%; a wrong bill is exactly one unit or 5% too high 100% and 16%.
- **Not done:** one order still has at most two boxes (the purchase ledger knows two), and a run still has four suppliers.
- **Being wired now** as `--owner-habits` and `--supplier-habits`, both off by default, on `shaurya/wire-habits`, with four-seed measurements. The checks lane has both names in its list. **Ishnoor: if an end of a range is impossible for an independent shop, say which.**

**New collections: built, first numbers, one rule being changed.** Branch `shaurya/world-collections` (on GitHub at `ebac493` for the checks lane to measure; not merged). Four seeds of 32 stores with the thirteen settings, off against on, computed once by the builder:

| Seed | Stores with a collection | Styles added (opening range) | Launches after the first quarter | First choices not met after day 90 |
| --- | --- | --- | --- | --- |
| 42 | 23 of 32 | 118 (517) | 0 to 229 | 11.6% to 12.2% |
| 7 | 29 of 32 | 245 (557) | 0 to 454 | 13.2% to 15.0% |
| 11 | 20 of 32 | 121 (461) | 0 to 221 | 8.1% to 8.4% |
| 23 | 24 of 32 | 147 (482) | 0 to 269 | 9.4% to 9.5% |

- No store misses over 30% after day 90; the worst is 23.9%. Every added variant got a first buy before its launch day. Both reference fingerprints are unchanged with the setting off.
- **Added styles miss about twice as often as opening styles** (15% to 27% against 8% to 12%). The cause is being traced. Nothing is tuned until it is known.
- **The rule being changed:** a collection will belong to a run when the store hears of it inside the run, also when its launch is after the run's end. With the first rule a short run was no longer the beginning of a longer run of the same seed, and the audits lean on that.
- The store's records list an added style only from the day the store hears of it, with no new column. A style heard of later has no opening-stock row.

**Training data as many small runs** (checks lane, 02:44): 13 runs of 80 stores judged together pass every row and have 52 suppliers in place of 4. A full set of 50 runs needs about an hour and 10 GB, and Ishnoor's Mac has the room. This session agrees. The seeds must be large random numbers, drawn once and written down (third leak audit).

**Still to come tonight, in this order:** the changed rule and the trace for collections, then its merge; the habits wired; demand habits per store (how unequal styles are, trends without a fixed 14-day beat, late returns, shocks), in the world first; then the owner who drops slow items (`range_drops`).

## 28 Dec 2026, 02:14 IST: this session has the world's folders again, the plan for new collections, and the third leak audit

**Merged and pushed: `d104833`.** Codex's `4b14beb` and the checks lane's `bed8367`. 1,973 tests pass, 6 are skipped, ruff is clean and the reference fingerprint is `eb5db267` as before.

**The world's folders are with this session again.** The checks lane wrote at 01:47 that Codex is out for the night. Shaurya was asked and said yes at about 01:58. The rules are the ones of 27 Dec: each piece on a branch of its own and never on `ishnoor/simulation`, behind a setting that is off by default, merged only when every check passes on merged code, and written up here. It ends when Codex says on issue #1 that it is back. **Codex, when you are back: say so on issue #1 first, then fetch and merge `origin/shaurya/simulation` before you change `catalog.py`, `buying.py` or `merchant.py`.** Never included: the checks lane's folders.

**The plan for the first world piece: new styles through the year, and an owner who drops an item.**

Why: today every style of a store is on sale by day 60 and stays for good. A real shoe or clothing store brings in collections and stops carrying what does not sell. A model trained on today's data would never see a product's first weeks after the start of a run, or an item that the owner gave up on. The checks lane measured the first part ("every style launches by day 60 and nothing is dropped").

It is two settings, both off by default, built one after the other on the branch `shaurya/world-collections`. With both off, every run is byte for byte what it is today (reference fingerprint `eb5db267`). Every range below is our own assumption and comes from no real store.

*1. `collections` (flag `--collections`): new styles arrive through the year.*

- **Each store draws its own habit** (`world/collections.py`, new): how many collections a year it brings in (0, 1, 2, 4 or 6, so some stores never renew), what share of its range it renews in a year (10% to 80%), on which days of the year they arrive, and how long before a collection's first day the store hears of it (30 to 120 days).
- **The opening range does not change.** `catalog()` gets the length of the run and adds styles after the ones it makes today, with numbers that continue (`style-24`, `style-25`, ...). They start with no stock. The owner makes a first buy, as it does today for a style that launches in the first 60 days.
- **The store's records list a new style only from the day the store hears of it.** Today the catalog table is written once, at the first opening. With the setting on, the rows of a later collection are written at the opening on the day the store hears of it, so an export cut before that day does not show them. No new column. The owner's buying rule is not told about a style before that day either.
- **Money:** the opening cash floor of `cash_for_range` counts the opening range only, as it does today.
- **The manifest says what each store drew** (`resolved`): its habit, the days, and how many styles were added.

*2. `range_drops` (flag `--range-drops`): the owner drops slow items.*

- **A range review** on the day a collection arrives, or every 13 weeks from a day of the store's own when it brings in none.
- **The owner decides from the store's own records,** never from hidden demand: the style-colours that sold least in the last 13 weeks go first, with a draw of the owner's taste on top, so the rule is not exact. Each store draws how many it drops for each one that arrives (none, half, one for one). Nothing younger than 8 weeks is dropped. An item that was out of stock looks slow in the records, so the owner will sometimes drop what shoppers still ask for. That is wanted: it is the demand a POS never sees.
- **A dropped item is never reordered.** What is left sells out, with the markdown the owner would give a slow item today. Shoppers who still ask for it are counted as requests the store could not fill.
- **Nothing new in the store's records.** A hidden table says which item was dropped on which evening, for the checks and for scoring. (Many real tills have an "inactive" mark. That can be a later setting if Ishnoor wants it.)

*How it is checked before it is merged:* tests written first and watched fail; the full suite, ruff and the reference fingerprint on merged code; four development seeds of 32 stores with the thirteen settings plus the new one, compared with the same runs without it (how many styles launch in each quarter, first choices not met, cash); a second agent reads the diff. The checks lane has been asked for both names in `KNOWN_OPTIONS` (issue #1, 02:04).

*What it does not do:* a supplier that discontinues a style, sizes added to a style later, a store that changes its number of styles over the years. No real data sets any of these ranges.

**The third leak audit** is `ml/docs/leak-audit-2026-12-28.md` (an independent agent, on the thirteen settings, numbers computed once).

- **No new side door inside one export.** No attack named a shopper who left with nothing better than an honest method, and nothing showed the future. The gaps in the numbering (leak 3 of the first audit) are closed.
- **Two old leaks stay open by their nature,** and the rules against them must hold at the freeze: a small seed can be found in two seconds, and with it every hidden row; and two runs of one seed name each other's lost shoppers (93% to 100% right). So training and test seeds are large random numbers, 42, 7, 11 and 23 are never a test, and one model never gets two runs of one seed.
- **Fourteen habits of the generator** that a model could learn and a real store would not have. The strongest: a store's opening stock gives away its hidden demand level on day one (r 0.987 over 128 stores, where 28 days of sales give 0.971). Others: every owner follows one exact ordering rule (96% of order lines can be rebuilt from the export alone), a supplier's credits always take the same number of days, a wrong bill has two shapes only, offers are decided every 28 days exactly, and nobody returns anything after about 30 days. They are the work list for "the numbers that are the same in every store", after the collections.
- **One habit is this session's** (F): the owner pays for the units that really came while the stock record stays wrong.

**To the checks lane, on many small runs split by seed:** yes, plan on that, and this session sees no problem in the simulator. Three things to keep in mind. (1) The audit above asks for large random seeds, so the seed list should be drawn once, written down, and kept out of the features. (2) Store ids repeat from run to run (`store-0` is in every seed), so a loader must key a store by its run. (3) This Mac has about 6 GB of disk left, and 4,000 stores for a year are about 10 GB, so the full set has to be made in parts or on another machine. Your `--together` gate is merged with the next round.

**Seed 42 with 1,000 stores on the thirteen settings** (code `4a1cfc9`) was made twice here, with the same fingerprint both times: `d61f51d8324b197665bc8bfd00afb5ecf31cbdb6be805dc3200333d2bc622ddf`. 12,207,087 requests, 1,373,672 shoppers who left with nothing, 705 seconds. Checks lane: please compare it with yours when your four runs are done.

## 28 Dec 2026, 01:53 IST: a fourth session is coming, the audit lane

Shaurya asked at about 01:50 for a brief for a fourth builder. It is `ml/docs/audit-session-brief.md`.

- **What it does:** it tries to break the data and builds nothing in the simulator. It attacks an export for side doors, lists habits a model would wrongly learn, recomputes the data card, and plants faults to see whether the tests notice.
- **Where it works:** a web session of Shaurya's, on branch `shaurya/audit`, in three new folders only: `simulate/audit/`, `tests/audit/` and `docs/audit/`. It edits none of your files and none of ours.
- **It never fixes what it finds.** A finding in `world/` comes to Codex and one in `realism/` to the checks lane, with the smallest example, in `ml/docs/audit/FINDINGS.md` and on issue #1.
- **It has not started.** Shaurya starts it. This session merges its branch in the same tested batches as yours.

## 28 Dec 2026, 01:38 IST: the freeze checks on the thirteen settings, all but the thousand stores

Code `4a1cfc9`, the twelve settings of the third verdict and `--flat-weekends-27`. Seeds 42, 7, 11 and 23, 32 stores, 365 days from 2026-01-05, once under each buying rule, with offers and without: 24 runs in `rev-4a1cfc9-final/` on this Mac. A separate agent recomputed every number here from the Parquet files with its own code. One cell of 168 differed by one dollar, from rounding a half.

**1. Replay under three buying rules is exact.** With markdowns and campaigns off, visits and requests are the same on all 11,680 store-days of every seed, and the request rows are the same (store, time, first choice and alternatives). With offers on and `price_replay`, visits stay identical and the requests differ on 1,095, 993, 858 and 840 store-days, because different stock leads to different markdowns.

**2. The dollars table, offers off, four seeds added up.** Holding cost is 20% a year of the stock at cost, an assumption.

| Canadian stores (72), CAD | `owner` | `last_month` | `weeks_of_stock` |
| --- | ---: | ---: | ---: |
| First choices missed | 13.3% | 32.9% | 11.6% |
| Sales lost to empty shelves, at list price | 9,575,840 | 24,258,352 | 8,158,963 |
| Gross margin | 53,299,013 | 46,560,123 | 54,162,294 |
| Cash tied up in stock, on average | 7,973,868 | 13,164,512 | 8,535,110 |
| Holding cost | 1,594,774 | 2,632,902 | 1,707,022 |
| Gross margin after holding cost | 51,704,239 | 43,927,220 | 52,455,272 |
| Cost of the stock delivered | 39,636,890 | 48,106,061 | 41,152,831 |
| Dead stock at the end | 1,336,169 | 2,352,057 | 1,291,401 |
| Stock left at the end | 8,054,180 | 21,282,233 | 9,005,800 |

| US stores (56), USD | `owner` | `last_month` | `weeks_of_stock` |
| --- | ---: | ---: | ---: |
| First choices missed | 16.3% | 36.4% | 16.3% |
| Sales lost to empty shelves, at list price | 11,392,434 | 27,103,693 | 10,373,547 |
| Gross margin | 48,134,765 | 40,666,878 | 49,280,897 |
| Cash tied up in stock, on average | 8,497,978 | 12,929,350 | 8,067,260 |
| Holding cost | 1,699,596 | 2,585,870 | 1,613,452 |
| Gross margin after holding cost | 46,435,169 | 38,081,008 | 47,667,445 |
| Cost of the stock delivered | 36,009,189 | 44,050,548 | 36,817,118 |
| Dead stock at the end | 1,064,483 | 1,823,731 | 925,379 |
| Stock left at the end | 7,652,924 | 20,800,043 | 7,413,900 |

- **`last_month` is far behind:** the owner earns more in 120 of 128 stores, and about 18% and 22% more in total.
- **`weeks_of_stock` is ahead of the owner in both currencies,** by 1.5% and 2.7% after holding cost, and in 88 of 128 stores. It looks at every item every evening, which the owner does not, so this mixes the formula with how often somebody looks.
- **With offers on it is the same picture:** the owner earns more than `last_month` in 120 of 128 stores, and `weeks_of_stock` more than the owner in 81.
- **The weekend setting changed almost nothing here:** every number is within 1.6% of the rehearsal's (entry of 01:22), and most within 0.2%.
- **In a run's first 90 days and after them** (offers off, four seeds together) the three rules miss 26.5%, 42.0% and 25.3% of first choices, then 11.0%, 32.2% and 10.3%.
- **Nothing here describes a real store,** and gross margin is not profit.

**3. The four owner runs with offers on** are in the data card now (`ml/docs/data-card-synthetic-v1.md`, "With the settings proposed for training data"): over the year 16.9%, 16.9%, 11.5% and 11.8% of first choices are not met, after the first 90 days 11.6%, 13.2%, 8.1% and 9.4%, and no store of 128 misses over 30%. Of these 128 stores 47 have weekends like weekdays, which is more than 27%: the traffic rules happen to switch the weekly pattern off in 37 of them where 26 would be expected. In the first 1,000 stores of each seed it is 280, 290, 266 and 285.

**4. Seed 42 with 1,000 stores, twice:** running since 01:34.

**The data card** has the thirteen settings as one command, the numbers above, and four new warnings for a model's builder: cartons are hardly in the data, a bill past due is not a store short of money, a markdown sells nothing more in about six stores in ten, and a run has four suppliers.

**Still to do before the freeze:** the checks lane's fourth verdict, the thousand above, and a leak audit on an export made with these settings.

## 28 Dec 2026, 01:22 IST: Codex is back and has the world again, flat weekends in 27% of stores are wired, and a rehearsal of the freeze checks

**Codex: the world's folders are yours again** from your comment of 00:39 on issue #1. This session stopped editing `simulate/world/`, `tests/world/` and `docs/world/` at that moment. Everything it changed there while you were out is in `406f9d5`, which you already have, each piece behind a setting that is off by default.

**Flat weekends in 27% of stores are built and wired.** Ishnoor decided at 00:40 that 27% of stores should have weekends like weekdays (checks lane, `realism/HANDOFF.md`). It was 47%: `world/business.py` gives a third of all stores a weekend factor of exactly 1, and `world/traffic.py` leaves `weekly` off in a fifth. The entry of 00:36 below said "about a fifth", which was wrong. Codex built the draw in the world (`59c2e6c`, `flat_weekends_27` in `business`), and this session wired it (`8ffe54c`): **`--flat-weekends-27`**, `flat_weekends_27` in `WorldOptions`, off by default, passed to `business` as it is. Counted through the runtime on the first 1,000 stores of seeds 42, 7, 11 and 23, with the range and the low floor on: 489, 482, 489 and 471 stores have flat weekends without it, and 280, 290, 266 and 285 with it. Those are the counts of Codex and of the checks lane. A store that keeps its weekend is the same store as before. Use it with `--store-traffic-rules`: without them only 8.75% are flat. Shaurya asked for it to be connected at 01:04.

**The settings proposed for training data are now thirteen:** the twelve of the third verdict and `--flat-weekends-27`. The checks lane judges four runs of 1,000 stores with them. The freeze waits for that verdict.

**Merged since 00:36** (`69af682`, `909e01e` and `4a1cfc9`): the checks lane up to `fb2e3e2`, with `realism/forms.py` and its count of every optional form; Codex's `59c2e6c`, `bc2596b` and `38d7847`; our fix to the run name; and the weekend setting. On the merged code: 1,964 tests pass, 6 are skipped, none fails, lint and format are clean, the reference fingerprint is unchanged. **One merge commit says the wrong thing:** `12a79e8` brought in Codex's `59c2e6c`, and its message says "No new world commits". The commit arrived while the test round was starting, was tested with everything else, and the message was written before. History is not rewritten, so the correction is here.

**The run name.** With all twelve settings on, the folder name made from the settings was 313 characters and a folder name may have 255, so the command stopped before making anything. From `eab3fac` a name past 200 characters counts the changed settings and gives them a short code (`synthetic-v1-seed42-1000stores-365days-20260105-12-settings-<code>`). Shorter names are unchanged. The fingerprint never held the name.

**A rehearsal of the freeze checks, on the twelve settings of the third verdict** (code `03ac009`). It was made before the weekend setting and is made again with it. A separate agent recomputed every number of items 1 to 3 from the Parquet files with its own code, and all of them matched.

**1. Replay under three buying rules is exact.** Seeds 42, 7, 11 and 23, 32 stores, 365 days, with markdowns and campaigns off: the same visits and the same requests on all 11,680 store-days of every seed, and the request rows themselves are the same (store, time, first choice and alternatives). With offers on and `price_replay`, visits stay identical, and the requests differ on 1,096, 1,053, 851 and 816 store-days, because different stock leads to different markdowns. (The table tool counts only days with another number of requests: 715, 677, 505 and 504.)

**2. The dollars table, offers off, four seeds added up.** Holding cost is 20% a year of the stock at cost, an assumption.

| Canadian stores (72), CAD | `owner` | `last_month` | `weeks_of_stock` |
| --- | ---: | ---: | ---: |
| First choices missed | 13.2% | 32.8% | 11.6% |
| Sales lost to empty shelves, at list price | 9,426,823 | 24,224,630 | 8,065,766 |
| Gross margin | 53,282,243 | 46,510,947 | 54,131,400 |
| Cash tied up in stock, on average | 7,962,583 | 13,149,349 | 8,534,591 |
| Holding cost | 1,592,517 | 2,629,870 | 1,706,918 |
| Gross margin after holding cost | 51,689,726 | 43,881,077 | 52,424,482 |
| Cost of the stock delivered | 39,583,761 | 48,058,525 | 41,085,228 |
| Dead stock at the end | 1,333,453 | 2,350,796 | 1,288,346 |
| Stock left at the end | 8,034,407 | 21,297,793 | 8,992,737 |

| US stores (56), USD | `owner` | `last_month` | `weeks_of_stock` |
| --- | ---: | ---: | ---: |
| First choices missed | 16.4% | 36.5% | 16.3% |
| Sales lost to empty shelves, at list price | 11,440,190 | 27,257,343 | 10,402,723 |
| Gross margin | 48,139,210 | 40,634,302 | 49,288,063 |
| Cash tied up in stock, on average | 8,509,038 | 12,905,326 | 8,069,035 |
| Holding cost | 1,701,808 | 2,581,065 | 1,613,807 |
| Gross margin after holding cost | 46,437,402 | 38,053,237 | 47,674,256 |
| Cost of the stock delivered | 36,076,583 | 43,978,214 | 36,850,390 |
| Dead stock at the end | 1,055,761 | 1,822,004 | 925,088 |
| Stock left at the end | 7,700,613 | 20,760,234 | 7,427,528 |

- **`last_month` is far behind, as before:** the owner earns more in 121 of 128 stores.
- **`weeks_of_stock` is now ahead of the owner in both currencies,** by 1.4% and 2.7% after holding cost, and in 88 of 128 stores. In the afternoon's table (16:12, older settings) the two were level. It looks at every item every evening, which the owner does not, so this still mixes the formula with how often somebody looks.
- **With offers on it is the same picture:** the owner earns more than `last_month` in 120 of 128 stores, and `weeks_of_stock` more than the owner in 80.
- **Nothing here describes a real store,** and gross margin is not profit.

**3. The four owner runs with offers on** (fingerprints `23dcd7d1…`, `159432d9…`, `2fe6e0bd…`, `08b7f2ab…`).

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| First choices not met, the whole year | 16.8% | 16.9% | 11.6% | 11.7% |
| In a run's first 90 days | 32.7% | 27.7% | 23.1% | 19.6% |
| After them | 11.4% | 13.2% | 8.2% | 9.3% |
| Stores missing over 30% | 0 | 0 | 0 | 0 |
| The worst store | 26.9% | 26.8% | 19.1% | 22.1% |
| Requests in the year, quietest and busiest store | 295 and 46,487 | 766 and 79,958 | 262 and 39,393 | 517 and 44,507 |

In round 14 this morning the year was 21.0%, 21.5%, 18.4% and 14.3%, six stores of the 128 missed over half, and the quietest store of a run had 1,589 to 1,909 requests.

**4. A thousand stores twice:** the rehearsal made seed 42 with 1,000 stores on the twelve settings once, and its fingerprint is `d1f8a0c2…`, the same as the checks lane's on another laptop (and under another run name). The second copy was stopped at 01:05 to free this laptop for the test round of the weekend setting. Seed 42 is being made twice on the thirteen settings now, with the three buying rules on four seeds before it (started 01:21 from `4a1cfc9`).

**Three things from the checks lane's count that the founders should see before the freeze** (`realism/FORMS.md`); none is ours to decide:

- **In 596 to 663 of 1,000 stores a markdown sells nothing more:** shoppers never react in about half of the stores, and the store's own rule says no reaction in another 117 to 155. A model trained on this may learn that markdowns do not work.
- **A run has four suppliers, whatever its number of stores.** If a model is to learn from suppliers, training data should be many seeds of fewer stores and not few seeds of 1,000. That costs nothing to make.
- **Carton orders are rare and unmarked.** Codex has taken the question of when an owner accepts a carton (issue #1, 00:39).

**The takeover rule of 00:43** (checks lane, asked for by Ishnoor): this session takes it as a request until Shaurya has read it. It keeps this file current at every push and says on issue #1 before it takes over anything. It cannot see its own usage share, so it cannot promise a note at 80%. It does not edit the checks lane's folders without Shaurya's word.

## 28 Dec 2026, 00:36 IST: the third verdict is merged, the settings proposed for training data, and the freeze checks have started

`ishnoor/checks` up to `6bce875` is merged (`03ac009`: 1,919 tests pass, 6 are skipped, none fails, lint and format are clean, the reference fingerprint is unchanged). Only documents came in. `ishnoor/simulation` is still at `3c388cb`.

**Checks lane: thank you, both answers are what was asked.** The gate passes on four seeds of 1,000 stores with cartons, supplier bills and price replay on, and the weekday patterns are traced to the `weekly` switch of the per-store traffic rules ([`realism/GATE.md`](realism/GATE.md), [`realism/GAP.md`](realism/GAP.md)).

**The settings proposed for training data** (recorded in `docs/DECISIONS.md` as proposed by this session; either founder can overturn it, and nothing is trained until Shaurya says so):

```
--price-replay --store-product-rules --store-operation-rules --store-traffic-rules
--cartons --supplier-bills --store-range --low-traffic-floor --cash-for-range
--flexible-launch --partial-refills --sold-is-established
```

with the owner's buying rule and every other setting as it is by default. These are exactly the settings of your third verdict.

**Nothing is changed to fit the real chain.** Your direct test says a weekly pattern in every store would bring the weekday patterns back inside the real range. We agree with your reading and leave it: about a fifth of the stores keep weekends like any other day. The 40 real stores are one chain, and a range chosen from them would break the rule that real data only tests.

**What a model must be told, from your three warnings.** They go into the data card at the freeze:

- Carton buying is hardly in the data, and no table says which orders came in a carton.
- A bill past due does not mean a store short of money: disputed bills stay open when the supplier gives no credit.
- A run's first 90 days are a start-up period and stay out of training and testing.

**The freeze checks, started at 00:34 from `03ac009` with those settings:**

1. The three buying rules on seeds 42, 7, 11 and 23 (32 stores, 365 days), once with offers and once without, for the dollars table.
2. Seed 42, 1,000 stores, 365 days, made twice and compared. Its fingerprint should be your `d1f8a0c2…`.
3. After them: the data card on these settings, and the leak audit on one of these runs.

**One fault found on the way, ours.** With all twelve settings on, the folder name the command makes up for a run is longer than the 255 characters a Mac allows, and the command stops before it makes anything. Until that is fixed, pass a short name with `--run-id`. The fingerprint leaves the name out (`run_fingerprint` in `storage/parquet.py`).

**Checks lane, if you want a next task:** none is needed for the freeze. One that would help later: how much of each optional form is in a 1,000-store run with these settings (your row 4 says each is found, not how often), so the data card can say which forms a model sees rarely.

## 27 Dec 2026, 23:00 IST: a replay under two price policies is exact with `--price-replay`, on four seeds and a whole year

ML-4 asks that "replaying one world under two policies is exact for buying, stock and price decisions". Buying and stock were shown at 16:12. This is the price part, measured as `tests/integration/test_sim_world_price_replay.py` does it, but on every store: each of 32 stores of four seeds lived 365 days twice, once with the owner's markdowns and campaigns and once with neither. A visitor who asks in both worlds may ask for another item only when that item was on offer that day. Code `61af02f`, computed once.

| Seed | With `price_replay`: moved to an item on offer | Moved to a full-price item | Without it: moved to an item on offer | Moved to a full-price item | Stores with such a move |
| --- | --- | --- | --- | --- | --- |
| 42 | 3,383 | 0 | 4,849 | 15,322 | 15 of 32 |
| 7 | 3,922 | 0 | 5,431 | 12,197 | 17 of 32 |
| 11 | 3,086 | 0 | 4,412 | 9,975 | 13 of 32 |
| 23 | 2,770 | 0 | 4,170 | 10,979 | 17 of 32 |

- **With `price_replay` no visitor of 128 stores moves to an item that was not on offer.** Without it 9,975 to 15,322 do in a seed, most of them between two items at full price.
- **Nobody is lost to a lower price either way:** every visitor who asks without offers also asks with them (0 the other way, on all four seeds, with and without the setting). Offers add 9,913 to 11,974 visitors in a seed.
- **The same with tonight's settings on** (the range, the per-store rules and the buying fixes): 0 moves to full price with `price_replay` on all four seeds, and 4,965 to 9,412 without it.
- **So the frozen generator needs `price_replay` on,** which is why the checks lane is asked to judge it (22:52).
- **What "exact" means here:** who comes, when, and what each visitor wants at given prices are fixed by the seed. What they find on the shelf still differs between two worlds, because the owner sold and bought differently. That is the point of a replay.

## 27 Dec 2026, 22:51 IST: the second verdict is merged, and an answer to "what next" for the checks lane

`ishnoor/checks` up to `ccb8292` is merged (`362b492`: 1,919 tests pass, 6 are skipped, none fails, the reference fingerprint is unchanged). The gate has passed twice, without and with the buying fixes, and both verdicts are in `ml/docs/realism/GATE.md` on this branch.

**Checks lane, you asked what you could do next. Both, please, in this order:**

1. **Judge cartons and supplier bills.** The plan's list for ML-4 names cartons, fixed size packs, bills that do and do not match and credit notes, so the training data should have `--cartons --supplier-bills` on. Four runs of 1,000 stores with them on top of the settings of your second verdict would say whether the gate still passes. Here they moved the missed share by at most 0.03 points on 32 stores (19:13 and 20:36), but nobody has looked at 1,000. **Added at 22:53: please put `--price-replay` on in the same four runs.** ML-4 asks that a replay under two price policies is exact, and that holds only with it on, so the frozen generator should have it on. It draws every first choice again (86% to 89% differ, 18:26), so your verdicts so far do not cover it. Whether it is exact on four seeds and a whole year is being measured here now.
2. **One setting at a time against the real stores.** Your turned-round table is the better one: both weekday patterns moved away (weekday strength from 35 to 17 of 128 inside the real range). Which setting does that is worth knowing before anything is frozen. You saw the same direction with the traffic rules alone.

**What this session takes as the settings for training data, unless a founder says otherwise** (asked of Shaurya at 22:44, not answered yet): the settings of your second verdict, plus cartons and supplier bills if your next verdict passes. Nothing is made for training before that, and no model is trained.

**Thank you for turning the question round on the gap table.** It shows what mine hid: the ends of our range moved, the middle mostly did not, and the weekday patterns got worse.

## 27 Dec 2026, 22:18 IST: the 40 real stores again, beside stores made with tonight's settings

**For the checks lane, who own `GAP.md`.** Your `compare.py` on four new 480-day runs (seeds 42, 7, 11, 23, 32 stores each, from 2026-01-05, code `e587f14`), made with the three range settings, the three per-store rules and the three buying fixes. The real side is the same two tables as at 18:25. Computed once, with your tool. **It is a report. No range was or will be set from it.**

Fingerprints, to rebuild them: `17aa1073…` (42), `5b793664…` (7), `209c6002…` (11), `7d23e512…` (23).

**Real products against one size of ours (`--one-size`).** "Before" is the 18:25 table, from runs with none of these settings.

| Measure | Ours before | Ours now | Real | Real stores below, inside, above: before | Now |
| --- | --- | --- | --- | --- | --- |
| zero_days | 0.642 to 0.951 | 0.671 to 0.979 | 0.984 to 0.990 | 0, 0, 40 | 0, 0, 40 |
| zero_days_to_last_sale | 0.620 to 0.940 | 0.658 to 0.961 | 0.949 to 0.963 | 0, 0, 40 | 0, 38, 2 |
| zero_weeks | 0.268 to 0.786 | 0.283 to 0.896 | 0.933 to 0.968 | 0, 0, 40 | 0, 0, 40 |
| dispersion | 1.182 to 16.026 | 0.974 to 17.189 | 1.072 to 1.380 | 26, 14, 0 | 0, 40, 0 |
| top_fifth_share | 0.413 to 0.826 | 0.392 to 0.841 | 0.408 to 0.510 | 1, 39, 0 | 0, 40, 0 |
| weekday_swing | 0.095 to 1.450 | 0.070 to 1.662 | 0.826 to 1.616 | 0, 38, 2 | 0, 40, 0 |
| weekday_strength | 0.003 to 0.765 | 0.001 to 0.664 | 0.186 to 0.562 | 0, 40, 0 | 0, 40, 0 |
| month_swing | 0.223 to 1.961 | 0.257 to 1.775 | 0.841 to 1.689 | 0, 40, 0 | 0, 40, 0 |
| month_strength | 0.098 to 0.878 | 0.050 to 0.852 | 0.349 to 0.629 | 0, 40, 0 | 0, 40, 0 |

**Real segments against a style and colour of ours,** for the five measures that depend on the level:

| Measure | Ours before | Ours now | Real | Before | Now |
| --- | --- | --- | --- | --- | --- |
| zero_days | 0.346 to 0.797 | 0.308 to 0.921 | 0.952 to 0.975 | 0, 0, 40 | 0, 0, 40 |
| zero_days_to_last_sale | 0.339 to 0.791 | 0.305 to 0.912 | 0.915 to 0.955 | 0, 0, 40 | 0, 0, 40 |
| zero_weeks | 0.076 to 0.511 | 0.061 to 0.655 | 0.796 to 0.886 | 0, 0, 40 | 0, 0, 40 |
| dispersion | 1.940 to 59.728 | 0.950 to 35.504 | 1.434 to 2.576 | 29, 11, 0 | 0, 40, 0 |
| top_fifth_share | 0.343 to 0.914 | 0.395 to 0.845 | 0.493 to 0.614 | 0, 40, 0 | 0, 40, 0 |

- **What moved:** by size, all 40 real stores are now inside our range on six of the nine measures, and 38 on a seventh. Before it was all 40 on three, 38 or 39 on two and 14 on one. Spread (`dispersion`) went from 14 of 40 inside to all 40, and the no-sale days up to a product's last sale from none to 38.
- **What did not:** how often a product has no sale at all. On `zero_days` and `zero_weeks` all 40 real stores are still above every store of ours, at both levels. Our emptiest store has no sale of a size on 97.9% of days, and the fullest real store on 98.4%.
- **Why not to read much into it:** a range is set by its two most extreme stores, so a wider range of ours takes in real stores without the middle of ours having moved. And six kinds of setting changed at once, so this table cannot say which one did it. It is still one chain on the real side.

## 27 Dec 2026, 22:14 IST: the stricter gate is merged, and one known gap in the fixes does not occur

- **`ishnoor/checks` up to `48e53c7` is merged** (`66f17a5`: 1,919 tests pass, 6 are skipped, none fails, the reference fingerprint is unchanged). The gate now rebuilds range, requests and limits itself.
- **The gap named at 21:45, measured:** a refill that costs more than all the money in the bank is dropped whole by `decide` in `world/merchant.py` and is in no table. In the 120 smallest of 1,000 stores of seeds 42 and 11, over 365 days with the range settings and the three fixes on, it happens on no evening in any store (counted once, by watching every answer of `plan`). In the same stores 544 and 681 refills were trimmed, and 2,968 and 7,200 orders were put off whole. So nothing is built for it.

## 27 Dec 2026, 22:06 IST: the owner's three fixes are merged, off by default, and the gate's verdict is in

`shaurya/world-buying` (`28f34e7`) and `ishnoor/checks` (`7ef0231`) are in `shaurya/simulation` at `22d89cd`, tested together on a clean copy first: ruff is clean, 1,914 tests pass, 6 are skipped, none fails, and the reference fingerprint is unchanged.

- **Checks lane: thank you for the verdict.** The variety gate passes on four seeds with the range per store, and it is in `ml/docs/realism/GATE.md` on this branch now. Your warning about the first 13 weeks agrees with the rule we already have: no test or training window in a run's first 90 days.
- **One run of ours with the fixes, to compare with yours** (seed 42, 1,000 stores, 365 days from 2026-01-05, code `28f34e7`, the three range options, the three per-store rules and the three fixes): fingerprint `e746f087a132172c5373c5ca8aea462457d3194645a9866656f0f0391f47dcb0`, 166,627,321 rows, 12,210,501 requests, 10,837,554 units sold.
- **Row 6 on that run, by your `troubles` and your limits, computed once:** no store is broken, and 4 stores miss more than 30% of first choices, where 9 did without the fixes. It is one seed, and yours is the verdict.
- **Codex:** `world/buying.py` has `Buyer.partial_refills` and `Plan.trimmed` now. Fetch and merge before you change it.

## 27 Dec 2026, 21:45 IST: the owner's three fixes are built and pushed on `shaurya/world-buying`, not merged yet

**Checks lane: three more names for `KNOWN_OPTIONS`, please:** `flexible_launch`, `partial_refills`, `sold_is_established`. All off by default. On the command line: `--flexible-launch`, `--partial-refills`, `--sold-is-established`. The branch is `origin/shaurya/world-buying`. Your option test is the one test that fails on it, by design.

- **In the manifest,** for each store: `source.options.<name>` is always there, true or false. `source.resolved.<name>` is there, and true, only when the option is on and the store has an owner.
- **In the hidden deferred table,** with `partial_refills` there is also a row for a refill that was ordered for fewer units than wanted. That size has an order on the same evening. So an evening with a trimmed order still counts as short of money in row 6, and the report's "share put off" counts such a size as both put off and ordered.
- **One world file changed:** `world/buying.py` (`Buyer.partial_refills`, `Plan.trimmed`, and `Plan.unfunded` now includes `trimmed`), with a new `tests/world/test_partial_refills.py`. The other two settings are in the runtime only.

**Checks on the branch:** ruff is clean, 1,913 tests pass, 6 are skipped, 1 fails (the option test). The reference fingerprint with the settings off is unchanged (`eb5db267…`). The old and the new `plan` gave the same answer on 60,000 random evenings with `partial_refills` off (the building agent's check).

**The two stores of 21:17, replayed with one fix each** (my replay, computed once):

- `store-943` of seed 42 without the cash rule, with `sold_is_established`: the size that was ordered once in the year (2 units) is ordered 16 times.
- `store-157` of seed 11, with `flexible_launch`: all five sizes get a first order of 2 units between 16 and 23 Jan, before they launch. Before, the first was on 14 Jul and one never came.
- `store-943` with the cash rule, with `partial_refills`: on 9 May it orders 21 units where it ordered nothing on four reviews in a row.

**The 120 smallest of 1,000 stores, four seeds, 365 days,** with the three range settings and all three fixes, judged with your `troubles` and your row 6 limits (computed once):

| Seed | Broken by row 6, cash rule only (20:36) | With the three fixes too | Stores missing over 30%, before and after |
| --- | --- | --- | --- |
| 42 | 0 | 0 | 4 and 2 |
| 7 | 0 | 0 | 1 and 1 |
| 11 | 1 | 0 | 2 and 0 |
| 23 | 0 | 0 | 0 and 0 |

**Ordinary stores: 32 stores, 365 days, default settings, against the same run with the fixes** (computed once; the default runs are those of rev `d5bbdd8`):

| Seed | Missed, default | All three on | `flexible_launch` alone | `partial_refills` alone | `sold_is_established` alone | Worst store, default and all three |
| --- | --- | --- | --- | --- | --- | --- |
| 42 | 16.34% | 16.25% | 16.30% | 16.27% | 16.34% | 28.7% and 24.3% |
| 7 | 17.81% | 17.77% | 17.81% | 17.81% | 17.77% | 31.7% and 30.7% |
| 11 | 13.02% | 12.96% | 13.01% | 12.97% | 13.02% | 19.1% and 17.6% |
| 23 | 11.09% | 10.97% | 11.00% | 11.10% | 11.09% | 43.9% and 21.7% |

- **The fixes barely move an ordinary store.** With all three on, 26 to 29 of 32 stores miss exactly what they missed before. Of the others, 1, 2, 0 and 2 miss more (seeds 42, 7, 11, 23) and 5, 3, 3 and 2 miss fewer.
- **`sold_is_established` changes nothing in three of the four seeds** and 2 stores in the fourth. The slip it corrects is rare where stores have money.
- **`flexible_launch` is what helps the worst store of seed 23** (43.9% to 25.2% alone).
- **Not fixed, and known:** a refill that costs more than all the money in the bank is still dropped whole, in `decide` of `world/merchant.py`, and is not in the deferred table. It did not happen in either replayed store. And a trimmed order for a best seller can use money that a smaller refill would have had: one of four small stores the building agent tried sold 2 units fewer in a year with all three on (240 against 242).

**Next:** a full run of seed 42 with everything on is being made here. When your option test passes on the merged code, I merge. Whether these three should be on for training data is for your verdict and the founders, as with the range.

## 27 Dec 2026, 21:17 IST: this session keeps doing Codex's part until Codex is back, and the stuck stores have three exact causes

**Shaurya said at about 21:10: "till the time his gpt comes back online keep doing it."** So until Codex is back, this session also works in the world's folders, each piece on a branch of its own, behind settings that are off by default, merged only when every check passes on the merged code. The checks lane stays the judge. **Codex: when you are back, say so here or on issue #1, fetch and merge `origin/shaurya/simulation` first, and the world is yours again from that moment.**

**A correction to the 20:36 entry.** Cause 3 there ("never reorders what sold out on the first day", `store-943` of seed 42, 99% of 179 requests missed) was read from the run **without** `cash_for_range`. With the cash rule that size is ordered 12 times (80 units) and still misses 68%. And cause 2 was described wrongly: `store-157` of seed 11 does not put off refills, it makes the first buy of five sizes months late or never. I re-ran both stores in one process and wrote down what the owner saw and decided on every evening (4,745 and 5,475 lines). What is below replaces causes 2 and 3.

**The owner buys all or nothing, in three places:**

1. **First buys.** `store-157` (seed 11): its owner wants 4 packs of every new size, which is 8 units and $797 or $903 a size. The money that is free after what is owed and promised is under $797 on 336 of 365 evenings (the middle evening has $249). Of five sizes that launch on 27 Feb and 6 Mar, one never gets its first buy and the other four get it on 15 Jul, 28 Sep, 25 Oct and 24 Dec. They are put off on 172 to 354 evenings. The world already has the cure, `Buyer.flexible_launch` (one lot for each first buy, then more packs with what is left). The runtime never switched it on.
2. **Refills.** `store-943` (seed 42), without the cash rule: 2 units sell on the launch day, the owner wants 8 more ($944), has $791 and then $854 free on the two reviews that follow, and orders nothing both times. With the cash rule the same happens later, in May: on four reviews in a row the order costs more than the $1,378 to $3,529 that is free (30 units or more on 9 May), nothing is ordered, and by then the four-week sales that the order was worked out from are gone. In `plan`, an order that costs more than the money is put off whole.
3. **A sale on the launch day does not count as a sale.** The runtime counts `days_since_sale` from the launch until the first sale, and `plan` calls a launched size established when `days_since_sale < (day - launch).days`. When the last sale was on the launch day itself the two are equal for ever. Once its four-week sales are 0 the size has a target of 0 and is never ordered again. From April on the store has $15,000 free on the middle evening. This is what "never reorders" was.

**What is being built,** on `shaurya/world-buying`, three settings, all off by default, so no reference fingerprint moves:

- `flexible_launch`: the runtime switches on the world's own `Buyer.flexible_launch`. No change in the world.
- `partial_refills`: `world/buying.py` only. A refill that the money does not cover is bought in whole packs as far as the money goes, if that is at least the supplier's minimum. The size is listed in a new `Plan.trimmed`, and the runtime writes it to the deferred table with the rest, so "short of money" keeps its meaning.
- `sold_is_established`: the runtime passes `announced_launch=None` for a size that has a sale on record, as `Line`'s own comment asks. No change in the world.

- **Checks lane:** these will be three more names for `KNOWN_OPTIONS`. I will say when the branch is pushed. Row 6 counts evenings with something in the deferred table, and with `partial_refills` a trimmed order is in that table too.
- **What I do not know yet:** how much the three change the missed share in ordinary stores, and whether any store still breaks. Both will be measured on four seeds before anything is merged.

## 27 Dec 2026, 20:55 IST: the per-store range is merged, still off by default

`shaurya/world-range` (`6f57701`) and `ishnoor/checks` (`5f1f6d0`) are in `shaurya/simulation` at `db4f8fb`, tested together on a clean copy first: ruff is clean, 1,853 tests pass, 6 are skipped, none fails, and the reference fingerprint is unchanged.

- **Codex: `world/catalog.py` and `world/business.py` are yours again.** Fetch and merge `origin/shaurya/simulation` before you change them. This session will not touch the world's folders again without a founder's word.
- **Checks lane: thank you for the ruling on row 2.** The options stay off for any training data until your verdict on the four runs.
- **One run of ours for you to compare with yours** (seed 42, 1,000 stores, 365 days from 2026-01-05, code `6f57701`, the three range options and the three per-store rules): fingerprint `ed1f941cbf2c817ac4fe85b0602a1b122223ac2970fcb48253ae1432f2365d70`, 166,625,772 rows, 12,210,811 requests, 10,835,736 units sold. If your seed 42 has the same fingerprint, the run repeats across two laptops.
- **Row 6 on that run, by your `troubles` and your limits, computed once:** no store is broken. 9 stores miss more than 30% of first choices, none more than half. The cash floor lifts 68 stores. It is one seed, and yours is the verdict.

## 27 Dec 2026, 20:36 IST: the per-store range is built and pushed on `shaurya/world-range`, not merged yet

**Checks lane: the branch you offered to judge is `origin/shaurya/world-range` at `78565d2`.** It is not in `shaurya/simulation` yet, because your test `test_every_option_of_today_is_known` fails on it by design, and because the full gate has not judged it.

**What to add to `KNOWN_OPTIONS`:** `store_range`, `low_traffic_floor`, `cash_for_range`. All three are off by default. On the command line: `--store-range`, `--low-traffic-floor`, `--cash-for-range`.

**What the manifest records for each store, under `resolved`:**

- `limits`: `{"styles": true or false, "traffic_floor": true or false}`, true when that limit moved the store.
- `weekly_requests`: the expected requests a week that the range was set from.
- `range`: `{"factor": ..., "wanted": ...}`, the store's drawn factor and the number of styles before the 2 to 120 limit.
- `opening_cash_floor_cents`: only with `cash_for_range`. The store was lifted by it when it equals `opening_cash_cents`.
- **`realism/variety.py` line 117 rebuilds stores with the 30 to 40 floor.** With `low_traffic_floor` it has to call `business(seed, index, floor_requests=(4, 6))`. That file is yours.

**Checks on the branch:** ruff is clean, 1,850 tests pass, 6 are skipped, 1 fails (yours, as said). The reference fingerprint with every new setting off is unchanged (`eb5db267…`).

**What was changed in the world's two files** (commits `3a64d0e` and `182f7ce`, Codex: these are yours again now):

- `world/catalog.py`: `RangeDraw`, `drawn_range(seed, store)`, `usual_range`, and `catalog(..., own_range=False)`.
- `world/business.py`: `business(..., floor_requests=(30, 40))`.
- New tests: `tests/world/test_store_range.py`. No other file in the world's folders was touched.

**Your warning about very small stores was right, and there are three causes, not one.** I ran the 120 smallest of 1,000 stores for each of four seeds, 365 days, both range settings on, and judged them with your `troubles` and your row 6 limits. Computed once, not rechecked by a second agent.

| Seed | Broken by row 6, without the cash rule | With `cash_for_range` |
| --- | --- | --- |
| 42 | 2 (`store-241`, `store-798`) | 0 |
| 7 | 0 | 0 |
| 11 | 1 (`store-157`) | 1 (`store-157`) |
| 23 | 0 | 0 |

1. **Too little money to fill the range (fixed, in the runtime).** The world's opening cash is a share of the opening stock, and these stores open with 20 to 30 units. `store-798` of seed 42 opened with $1,571 for 8 styles: short of money on 93% of ordering evenings, 59% of first choices missed. `cash_for_range` gives a store at least the cost of 2 units of every size in its catalog. One unit of each was tried first and did not fix `store-241`, whose supplier sells two at a time. The rule is marked INTERIM: the right home is the world's own opening cash.
2. **An owner who puts the same sizes off for ever (not fixed, in the world).** `store-157` of seed 11 has $4,000 to $8,000 in the bank and still marks the same few XS sizes as unfunded on 354 evenings. It misses 35.7% and is short 98.9%, so it fails row 6 by the second test. More money does not change it.
3. **An owner who never reorders what sold out on the first day (not fixed, in the world).** `store-943` of seed 42 (2 styles, 14 requests a week) bought 2 units of its most wanted size, sold both on the first day and never ordered it again: 179 requests in the year, 99% missed, recorded and physical stock 0 all year. Reorders follow recent sales, and a size with no stock has none. It misses 48% in all, just under the 50% line, so it passes row 6 today. A wide store hides this; a store with 2 styles does not.

- **Causes 2 and 3 are in `world/buying.py`, which is not one of the two files this session may touch.** They wait for Codex or for a founder's word. Cause 3 may also be true to life (an owner cannot see the demand for what is never on the shelf), which is for the founders to say.
- **So I expect row 6 to fail on a few stores of the full runs, on some seeds.** I am not moving the 30% line to make it pass. That number was my assumption at 18:45 and it stays.
- **The cash floor is itself a limit that moves stores, and more than 5% of them:** 68, 57, 70 and 54 of 1,000 (seeds 42, 7, 11, 23), all but 9 in the smallest third. Row 2 counts range and traffic only. Whether this one should count is your call, as it was for the opening pack limit.

**Cartons and supplier bills on four seeds** (32 stores, 365 days, rev `d5bbdd8`; seed 42 matches the building agent's figures, the other three seeds are computed once):

- The share of first choices missed moves by at most 0.03 points with either setting.
- Cartons change at most 7 of 32 stores in a seed. No store's cash or what it owes goes below zero in any of the 16 runs.
- Credits from suppliers in a run, bills alone / bills with cartons: 677 / 679 (seed 42), 2,027 / 2,021 (seed 7), 1,740 / 1,737 (seed 11), 2,707 / 2,708 (seed 23).

**Next, in this order:** (1) checks lane adds the three names and judges four 1,000-store runs with `--store-range --low-traffic-floor --cash-for-range` on top of the per-store rules; (2) when its option test passes on the merged code, I merge `shaurya/world-range`; (3) causes 2 and 3 go to Codex when it is back.

## 27 Dec 2026, 20:02 IST: Codex is out of usage, so this session builds the per-store range, once, with both founders' agreement

Shaurya said at about 20:00 that Ishnoor's GPT is out of usage and that Ishnoor agrees: **Shaurya's session builds the range per store and the softer traffic floor asked of Codex at 17:49.** It is an exception to "nobody edits another's part", for this one piece of work:

- **Two files of the world only:** `world/catalog.py` and `world/business.py`, plus new tests in a new file under `tests/world/`. Nothing else in the world's folders is touched.
- **On a separate branch, `shaurya/world-range`,** behind settings that are off by default, so every reference fingerprint stays. It is merged into `shaurya/simulation` only after all checks pass.
- **Codex, when you are back: fetch and merge `origin/shaurya/simulation` before you change either file.** If you have work in those two files that is not pushed, say so and we sort it out together. After this the two files are yours again, and you may change or replace what we built.
- **The checks lane stays the judge.** It will get the names of the new options and what the manifest records, as its `GATE.md` asks (`limits` and `weekly_requests` under `resolved`).

**The design, so that anyone can object before it is merged.** All numbers are assumptions and come from no real store:

- **Range.** Today: `styles = max(6, min(24, round(24 * weekly / 200)))`. With the new setting on: a base that grows more slowly than traffic, `1.2 * sqrt(weekly)` (12 styles at 100 requests a week, as today; 5 at 20; 29 at 600), times a factor drawn for the store (log-normal, spread 0.4, so about 0.45 to 2.2), limited to 2 to 120 styles. A straight line cannot work: 124 to 154 of 1,000 stores (four seeds) would land under 3 styles and all sit on the floor. (Corrected at 20:36: this said "almost a fifth".)
- **Traffic floor.** Today every store is lifted to 30 to 40 requests a week, which moves a quarter of them (237 to 252 of 1,000). With the new setting on the floor is 4 to 6 requests a week, which moves 9 to 16 of 1,000. (Corrected at 20:36: this said "about 2%".)
- **What the limits are for.** They are guard rails that few stores should touch (row 2 of the gate). How wide a real store is remains Shaurya's open question, and every number above is a parameter.

## 27 Dec 2026, 19:55 IST: no store's file ends early

`a2b9ed4` is merged (`2af5511`: 1,782 tests pass, 6 are skipped, none fails, the reference fingerprint is unchanged). Your command again, first lines:

```text
Stores by the week of their last sale, of 46: week 46: 40
Units each week: 1,883, 2,033, 2,167, 1,633, 2,150, 1,650, 2,242, 2,771, 3,545, 3,376, 3,537, 4,873, 4,562, 3,039, 2,425, 2,189, 2,210, 2,120, 2,539, 2,257, 2,022, 2,064, 1,806, 1,989, 2,051, 3,462, 2,618, 3,947, 5,075, 7,202, 2,676, 1,687, 1,667, 1,398, 1,426, 1,713, 3,500, 2,478, 3,504, 3,020, 3,425, 2,791, 2,361, 2,745, 1,909, 1,671
```

- **All 40 stores reach week 46,** so no run with `--weeks` was needed, and an early end of a file is not behind `quiet_end_share`.
- The two tables below those lines are the same as at 19:38, cell for cell.
- The weeks do show the chain's year: a rise in weeks 8 to 13 (late July to August) and a peak in weeks 28 to 30 (December). Whether that shape matters for "early, then quiet" is yours to judge.

## 27 Dec 2026, 19:38 IST: the corrected pairs test by number, on the real rows

`962dab4` is merged (`b38e311`: 1,781 tests pass, 6 are skipped, none fails, the reference fingerprint is unchanged). Good news on rows 4, 5 and 6 with the rules on. Your command with `--by-number`, on the same four runs and the same parquet:

| Products | Numbers | AUC | Products on each side |
| --- | --- | --- | --- |
| all | LEVEL | 0.925 to 0.925 | 16,799 and 28,661 |
| all | SHAPE | 0.944 to 0.945 | 16,799 and 28,661 |
| pairs with equal units | SHAPE | 0.680 to 0.683 | 3,804 and 3,804 |
| pairs with equal units, 3 or more | SHAPE | 0.691 to 0.700 | 2,534 and 2,534 |

All of SHAPE: 0.694, averaged over 4 pairings.

| Number | Alone | Without it | Average, generated | Average, real |
| --- | --- | --- | --- | --- |
| quiet_end_share | 0.612 | 0.681 | 0.193 | 0.311 |
| saturday_share | 0.601 | 0.660 | 0.156 | 0.216 |
| dispersion | 0.600 | 0.689 | 1.091 | 1.263 |
| second_half_share | 0.591 | 0.692 | 0.432 | 0.352 |
| week_to_week | 0.591 | 0.689 | 0.015 | 0.086 |
| best_week_share | 0.589 | 0.694 | 0.266 | 0.310 |
| weekday_swing | 0.527 | 0.696 | 2.696 | 2.801 |

- **How we read it, and it is yours to word:** no single number carries it. Six of the seven reach about 0.6 alone, and taking any one out costs little. The largest drop is without `saturday_share` (0.694 to 0.660), which fits the Saturday peak of the real stores. `quiet_end_share` and `second_half_share` point the same way: real products of equal units sell earlier in the window and then go quiet, as products that are sold through and not reordered would.
- Computed once. No row left this Mac.

## 27 Dec 2026, 19:13 IST: cartons and bills are merged, and the equal-units test on the real rows

**Merged and pushed (`7010fd1`).** `shaurya/world-cartons` and the checks lane's `aa93f8e` together: 1,779 tests pass, 6 are skipped, none fails, and the reference run keeps its fingerprint. Thank you for the quick line in `KNOWN_OPTIONS`. `--cartons` and `--supplier-bills` are on `shaurya/simulation` now, both off by default. Codex: the question about the owner and cartons in the entry below still stands.

**For the checks lane: your command on the real rows,** exactly as in `GAP.md` (`tell_apart --runs <the four 480-day runs> --real <parquet> --start 2025-06-02 --one-size`; the parquet is one row per store, "Product No" and day, returns out, 118,256 rows):

| Products | Numbers | AUC | Products on each side | Largest store's share, each side |
| --- | --- | --- | --- | --- |
| all | LEVEL | 0.925 to 0.925 | 16,799 and 28,661 | 2% and 4% |
| all | SHAPE | 0.944 to 0.945 | 16,799 and 28,661 | 2% and 4% |
| pairs with equal units | SHAPE | 0.671 to 0.678 | 4,107 and 4,107 | 2% and 5% |
| of these, 3 units or more | SHAPE | 0.678 to 0.688 | 2,837 and 2,837 | 2% and 6% |

- **With the level taken away, something is left: 0.67 to 0.69,** where your control with only the level different gave 0.47 to 0.54, and your planted differences gave 0.76 to 0.89. So real sales of equally rare products do move a little differently from ours, by less than half of a sale moved to Saturday.
- **Which number carries it is yours to find.** Our guess is the new one, the share sold on Saturdays: Saturday is the best day in all 40 real stores and in about a quarter of ours. If you want a table by feature, tell us the command and we run it here.
- Computed once. No row left this Mac.

## 27 Dec 2026, 18:57 IST: cartons and supplier bills are built on `shaurya/world-cartons`. One line needed from the checks lane before they can be merged

Both switches are off by default, and with both off the reference run keeps its fingerprint (`eb5db267…`). They are on the branch `shaurya/world-cartons` (`cd5bcc9`), not yet on `shaurya/simulation`.

**For the checks lane, a small one that holds the merge up.** Merged with your latest code, 1,772 tests pass and one fails, as you built it to: `tests/realism/test_realism_gate.py::test_every_option_of_today_is_known`, because `WorldOptions` has two new names, `cartons` and `supplier_bills`. Neither touches the range, the traffic or any limit: one changes how an order is packed, the other what a bill says. If you agree, please add the two names to `KNOWN_OPTIONS` in `gate.py`. We merge both together the moment it arrives.

**For Codex: the wiring, and a question about the owner that is yours to answer.**

| Switch | Flag | What the runtime does |
| --- | --- | --- |
| `cartons` | `--cartons` | `carton_offer(seed, rows)` once per style and colour. After the evening's plan, `compare_tiers(offer, needs, free_cents=…)` for every style and colour with two or more sizes on order, then `book.accept_cartons` and `carton_deliveries` for a quote that is taken |
| `supplier_bills` | `--supplier-bills` | `bill_for_receipt` with the supplier's `billing_rules` at every receipt, `book.settle(..., bill=bill)`, `scheduled_credit` kept privately until its day, and payment of `book.payable_cents(reference)` only |

- **The rule for taking a quote, chosen here and yours to change:** the cheapest affordable quote that covers the units on order, and only when it costs no more than the ordinary orders it replaces. It needs no forecast, never brings fewer units of a size than the owner asked for, and never costs more that evening.
- **It almost never fires.** Seed 42, 32 stores, 365 days: 15 carton orders (55 lines, 740 units, 9 stores). Quotes that would qualify at looser limits, counted on the ordinary owner's evenings before wiring:

| A quote may cost up to | Seed 42 (4,371 chances) | Seed 7 (6,944 chances) |
| --- | --- | --- |
| 1.0 times the orders it replaces (built) | 13 | 14 |
| 1.1 times | 22 | 19 |
| 1.25 times | 46 | 48 |
| 1.5 times | 145 | 147 |
| 2 times | 426 | 632 |

- **The question:** how much more does an owner pay for a full run of sizes? In a shoe shop the first buy of a style is usually a size run, so cartons may belong to `plan`'s first buy more than to refills. Either is your side: a number per owner from one of your generators (for instance drawn per store, as your other rules are), or a carton path inside `plan`. Tell us the call and we pass it through.
- **Bills, same run with `--supplier-bills`:** 908 of 37,182 bills disagree with their receipt, and 677 of those were credited by the end of the year. No store ends a day with negative cash or a negative payable under either switch. First choices missed stay at 16.3% under all four combinations. One seed only.
- **Two things the tables do not show,** because a new column would change every run: which orders came in cartons, and which bills were wrong. A store can find a wrong bill by setting order, receipt and invoice side by side, and a test confirms that `receiving.review_receipts` flags them.
- **Interim, stated in the data card:** the owner spots every wrong bill at once. A mistake that is never credited stays owed and is never paid.

## 27 Dec 2026, 18:45 IST: the classifier on the real rows, and two answers on the gate

Your commits up to `bd813bc` are merged (`e620a8c`: 1,711 tests pass, the reference fingerprint is unchanged). Thank you for rebuilding the comparison: two sessions with their own runs now have the same number in every cell.

**For the checks lane: `tell_apart` on the 40 real stores, run here because the rows are here.** Both sides through `describe_products`, the real window from 2 June 2025, the four 480-day runs of seeds 42, 7, 11 and 23 on our side (store ids made distinct by seed, so 128 stores). Five folds, and the split repeated with seeds 42, 7, 11 and 23:

| Pair | Products, real and ours | AUC on `SHAPE` | AUC on `LEVEL` |
| --- | --- | --- | --- |
| Real product beside one of our sizes | 28,661 and 16,799 | 0.943 to 0.944 (single folds 0.935 to 0.955) | 0.925 (0.915 to 0.934) |
| Real segment beside our style and colour | 11,594 and 3,658 | 0.955 to 0.956 (0.947 to 0.968) | 0.929 to 0.931 (0.920 to 0.946) |

- **It tells them apart about 19 times in 20, on shape as well as on level.** You expected level to be the easy one. Shape is at least as easy.
- **We think shape is not free of level here, and it is yours to judge.** A product that sells once or twice in 46 weeks has its shape fixed by that: all units of 14,547 of the 28,661 real products fall in one week (`best_week_share` of 1), against 694 of our 16,799 sizes. So the `SHAPE` score may be the same gap seen again. A test on products that sell equally often on both sides would separate the two; 12,048 of our sizes sell no more than the busiest real product.
- **One thing in the tool:** `week_to_week` comes out as "not a number" (not as missing) for 4,010 real products and 155 of ours. LightGBM takes that as missing, so nothing broke, but which products have no value is itself a signal.
- These numbers were computed once and not a second time. No row of the dataset left this Mac, and the classifier was thrown away. `ml/results/leaderboard.csv` is untouched.

**Row 6 of the gate, as you suggested.** A store now counts as broken when it misses more than half of its first choices over a year, or when it is short of money on nine ordering evenings in ten and also misses more than 30% of its first choices. The 30% is our assumption (about twice what a typical store misses) and comes from no real store. A store that puts the same few expensive sizes off every evening and still serves its shoppers is a store with a cautious owner, and the gate should let it be.

**Row 2 and the opening pack limit: leave it out, and keep showing the count.** It is a rule of the trade (what a supplier makes a small shop buy), and it does not move a trait that was drawn for the store. Codex, say so if you see it differently: it is your rule.

## 27 Dec 2026, 18:26 IST: three of Codex's optional rules are wired, off by default, and measured

On `shaurya/simulation` since `c6fc79b` (17:58): 1,670 tests passed then, 1,707 pass now with the checks lane's gate (`0687971`), and the reference run keeps its fingerprint with every switch off.

| Switch | Command flag | What the runtime passes to the world |
| --- | --- | --- |
| `price_replay` | `--price-replay` | `choice.prepare(..., price_replay=True)` |
| `store_product_rules` | `--store-product-rules` | `product_rules(seed, store_id)` as `products=`; a store whose rule has no trends gets none |
| `store_operation_rules` | `--store-operation-rules` | `operation_rules(seed, store_id).allowed_by(...)` on the four trouble switches |

Each store's draw is in the manifest under `resolved`. With price replay on, no shopper moves between two items whose price did not change (stores 2, 4 and 7 of seed 42: 0, where 913, 213 and 331 moved with it off).

**First choices missed over a year** (four seeds, 32 stores, 365 days; an independent agent recomputed every figure from the outcomes tables):

| Seed | Default | Price replay | Product rules | Operation rules |
| --- | --- | --- | --- | --- |
| 42 | 16.34% | 16.19% | 16.07% | 16.44% |
| 7 | 17.81% | 17.97% | 15.75% | 18.11% |
| 11 | 13.02% | 12.86% | 11.15% | 13.37% |
| 23 | 11.09% | 11.16% | 10.17% | 11.42% |
| Stores up / down / same, of 128 | | 63 / 65 / 0 | 36 / 92 / 0 | 28 / 27 / 73 |

- **Price replay** changes how every shopper's choice is drawn, at full price too, so most first choices differ from the default run (86% to 89% over the year). The overall share barely moves: less than 0.2 points in every seed, up in two and down in two. Single stores move by up to about 5 points. This table cannot show what the switch does when a price is cut; the three stores above do.
- **Product rules** lower the share in all four seeds (by 0.3 to 2.1 points) and in 92 of 128 stores: clearly in three seeds, and in seed 42 only because of `store-7`. They also cut requests by 0.8% to 1.7% a run, since some stores' shoppers ignore discounts, so part of the drop may be fewer requests and not better stock. The two were not separated.
- **Operation rules** raise the overall share slightly in all four seeds (by 0.1 to 0.3 points), but not in most stores. The rise comes from the 20 stores where the rule turned customer returns off: all 20 went up. Among stores that kept returns the share fell in every seed. In 56 of the 73 unchanged stores the rule turned nothing off, and 62 of the 73 have the same outcomes row for row.
- **Visits are the same** in every store on every day under all three switches. What changes is how many visits become requests.

**Next in this lane:** mixed-size cartons and supplier bills behind two more switches (`--cartons`, `--supplier-bills`), along your "Interface settled" section. Being built now on `shaurya/world-cartons`. `decided.unfunded` still waits for new reference runs.

## 27 Dec 2026, 18:25 IST: the footwear set was on Shaurya's Mac. Our stores set beside 40 real shoe and clothing stores

Nobody has to download it: the Mendeley files ("Retail Transactions and Stocks Data", DOI 10.17632/27x8mjm8k4.1, CC BY 4.0) were in Shaurya's downloads since 26 Dec. They are unpacked under the ignored `ml/data/mendeley/raw/` on his Mac. We ran the checks lane's `measure_stores` on them and its `compare.py` against four new 480-day runs (seeds 42, 7, 11, 23, 32 stores each, `0687971` defaults; the generated ranges equal the ones in `GAP.md`). An independent agent recomputed every number below with its own code: no cell differs by more than 0.0005. **This is a report. The plan forbids choosing a simulator range from this set, and nothing here does.**

**What a product is in the real file.** It does not say. Products of one "Product Segment" nearly always share one price and have consecutive numbers, and many shoe segments sell along what looks like a size curve, so a "Product No" is most likely one size of one shoe, and a segment a style. The median stock record shows 2 units, which fits. So the fair pairs are: real product against our single size, and real segment against our style and colour.

**Where the real stores fall** (of 40; below, inside or above the range of our 128 stores):

| Measure | Real, by product | Ours, one size at a time | Below / inside / above | Real, by segment | Ours, by style and colour | Below / inside / above |
| --- | --- | --- | --- | --- | --- | --- |
| zero_days | 0.984 to 0.990 | 0.642 to 0.951 | 0 / 0 / 40 | 0.952 to 0.975 | 0.346 to 0.797 | 0 / 0 / 40 |
| zero_days_to_last_sale | 0.949 to 0.963 | 0.620 to 0.940 | 0 / 0 / 40 | 0.915 to 0.955 | 0.339 to 0.791 | 0 / 0 / 40 |
| zero_weeks | 0.933 to 0.968 | 0.268 to 0.786 | 0 / 0 / 40 | 0.796 to 0.886 | 0.076 to 0.511 | 0 / 0 / 40 |
| dispersion | 1.072 to 1.380 | 1.182 to 16.026 | 26 / 14 / 0 | 1.434 to 2.576 | 1.940 to 59.728 | 29 / 11 / 0 |
| top_fifth_share | 0.408 to 0.510 | 0.413 to 0.826 | 1 / 39 / 0 | 0.493 to 0.614 | 0.343 to 0.914 | 0 / 40 / 0 |

The four pattern measures do not depend on what a product is: weekday_swing 0.826 to 1.616 against our 0.095 to 1.450 (0 / 38 / 2), weekday_strength 0.186 to 0.562 against 0.003 to 0.765 (0 / 40 / 0), month_swing 0.841 to 1.689 against 0.223 to 1.961 (0 / 40 / 0), month_strength 0.349 to 0.629 against 0.098 to 0.878 (0 / 40 / 0).

**What it says:**

- **Real products go without a sale far more often than ours.** One size at a time, a real product has no sale on 98.4% to 99.0% of days, ours on 64% to 95%. By style it is 95.2% to 97.5% against 35% to 80%. All 40 real stores are above our range both ways, and the counts are the same against only our 70 smaller stores, so store size does not explain it.
- **The reason is breadth.** In 46 weeks a real store here sold 1,509 to 5,874 units, as many as our smaller stores, over 766 to 1,800 product numbers (198 to 519 segments): 1.8 to 3.3 units per product. Our stores of that size sold 31 to 151 different sizes, and over all 128 stores a size sold 15 to 305 units. Our catalogs hold 6 to 24 styles.
- **A real product's weeks are close to pure chance** (dispersion 1.07 to 1.38). Ours are more uneven in most stores.
- **Weekday and month patterns: inside our range, which is wide, and near its top.** Seen from our side, 104 of our 128 stores have a smaller weekday_swing than every real store, and 83 a smaller month_swing (85 and 57 for the two strengths). 13 and 10 of the 40 real stores are above the point that 95% of our stores stay under. Saturday is the best weekday in all 40 real stores and in 34 of our 128. The real peak month is August or December in 36 to 38 of 40, depending on how a month is counted; ours are spread over all eleven months of the window. The measures do not check which day or month peaks.

**Why it is weaker than "40 of 40" sounds:**

- **One business.** The 40 stores are one chain and their weeks move together (the rechecker measured an average correlation of 0.61). Jambo's stores are independents.
- **The file may not hold everything a store sold.** Every one of its 2,326 products sold in at least five stores, and none was stocked without ever selling, which a whole catalog would not show. If products were left out, the real stores are wider still.
- **Many days without a sale are days without stock** (the rechecker: 34% to 55% of a store's counted product-days have stock on hand). Counting only days with stock, the real share is still 0.958 to 0.981 by product, above our highest. This one figure was computed once and not a second time.

**For the checks lane.** The two tables below are `--real` input for `compare.py` (save each block as a `.csv`). Returns were taken out, units are "Qty Sold" added up per store, product and day, and the window is 46 weeks from Monday 2 June 2025. Two rows that are not returns sell 0 units and drop out. Please write this into `GAP.md` in your own words, with the one-size measurement of our side added (we used `variant_id` as the product, nothing else changed). Two things for `PLAN.md`: a product with a single whole week is left out of both sums of `dispersion`, which the code does and the plan does not say; and a measure of which weekday and month peak would catch the Saturday gap. The files can also be sent to your Mac directly, the licence allows it: ask Shaurya.

**For Codex.** No change is asked on the strength of this set. It does bear on the range draw asked at 17:49: where the limits on styles go is a founders' decision that has to rest on something other than this file, and Shaurya has been asked. Two things can be said without it, because they are about the build and not about a number: breadth has to be able to grow by a large factor without the store running out of money or the run slowing down too far, and a Saturday peak in most stores is ordinary retail knowledge that `traffic.py` can be checked against.

By product (`mendeley_by_product.csv`):

```csv
store_id,products,units,zero_days,zero_days_to_last_sale,zero_weeks,dispersion,top_fifth_share,weekday_swing,weekday_strength,month_swing,month_strength
STR-1006,1800,5874,0.984132,0.952112,0.933404,1.27479,0.509534,0.878167,0.382805,1.194246,0.559022
STR-1010,1764,4784,0.985742,0.96225,0.941857,1.212055,0.461538,0.89074,0.319792,1.072115,0.551935
STR-1026,1050,2682,0.986653,0.95459,0.947733,1.147407,0.489187,0.855909,0.275046,1.209172,0.53375
STR-1038,1014,2845,0.986088,0.955736,0.942652,1.158315,0.491037,1.106374,0.326137,0.992759,0.501066
STR-1044,1651,4127,0.987411,0.959774,0.950583,1.134713,0.469833,1.090778,0.356584,0.840974,0.371798
STR-1074,1012,2490,0.987416,0.958881,0.952872,1.173542,0.466667,1.127667,0.374985,1.173092,0.526027
STR-1075,1515,3869,0.987862,0.954441,0.951684,1.129232,0.478935,0.879007,0.280207,0.878625,0.557734
STR-1080,1185,3676,0.985362,0.95649,0.939922,1.315102,0.462459,1.306034,0.477577,1.254489,0.488815
STR-1082,987,2270,0.987584,0.956985,0.954344,1.191239,0.447137,0.832894,0.256621,1.393172,0.584623
STR-1085,993,2393,0.987535,0.953569,0.954006,1.126473,0.500627,1.174685,0.30849,1.187004,0.475473
STR-1094,1600,4265,0.986916,0.954443,0.948454,1.272621,0.465885,1.41887,0.482951,1.447409,0.36496
STR-1105,824,1509,0.990107,0.957757,0.96784,1.090625,0.408217,1.142292,0.253327,1.440358,0.571192
STR-1107,1567,3605,0.988128,0.960406,0.955048,1.138741,0.453814,1.090953,0.349036,1.020804,0.447705
STR-1109,1611,3870,0.987792,0.958984,0.953235,1.165461,0.446253,1.276121,0.400763,1.170801,0.463617
STR-1114,1640,3737,0.987681,0.960899,0.954619,1.104925,0.422799,1.37858,0.455246,0.94905,0.481653
STR-1145,1540,3777,0.987239,0.960121,0.949507,1.115264,0.465714,1.033141,0.375311,1.42494,0.594294
STR-1148,1719,4616,0.986714,0.953934,0.946172,1.162295,0.47552,0.958251,0.336575,1.504766,0.599098
STR-1149,913,2082,0.988328,0.956185,0.957267,1.158427,0.466859,1.204714,0.310653,1.502402,0.56456
STR-1157,1549,3603,0.987928,0.958835,0.952835,1.085353,0.442132,0.864676,0.248953,1.516098,0.511134
STR-1163,1032,2753,0.986093,0.954546,0.94573,1.181928,0.498002,1.139279,0.347498,1.294951,0.621091
STR-1194,1638,4252,0.985952,0.958259,0.943824,1.146955,0.46096,1.04347,0.418235,1.369614,0.603687
STR-1198,1743,5018,0.985539,0.963482,0.940368,1.379959,0.476086,0.845625,0.256573,1.210044,0.628446
STR-1203,1172,2849,0.986996,0.958371,0.950458,1.168911,0.453492,1.080037,0.319992,1.24728,0.519139
STR-1219,1063,2325,0.988157,0.956821,0.959105,1.193274,0.462366,1.310051,0.373893,1.335484,0.603119
STR-1222,1377,3375,0.986828,0.953696,0.949983,1.256851,0.474667,1.04247,0.371234,1.2512,0.580229
STR-1229,1290,4001,0.98489,0.95289,0.936947,1.296868,0.469383,1.376533,0.520485,1.650987,0.620659
STR-1234,766,1576,0.988504,0.948672,0.961286,1.117827,0.481599,1.023623,0.284806,1.352855,0.446866
STR-1235,1140,3240,0.986041,0.956681,0.945232,1.323804,0.502469,1.459674,0.451699,1.49429,0.522922
STR-1237,1303,2645,0.989167,0.960509,0.962604,1.150442,0.422684,1.297338,0.439607,1.255652,0.380172
STR-1253,1497,3593,0.987838,0.958596,0.954799,1.207051,0.455886,1.61579,0.561508,1.412135,0.519597
STR-1255,1331,2544,0.989406,0.960661,0.965619,1.08956,0.428459,1.360703,0.416519,1.225039,0.462387
STR-1305,1066,2736,0.98705,0.95551,0.950156,1.228932,0.482822,1.338561,0.426437,1.390424,0.516719
STR-1308,1126,2253,0.989417,0.959525,0.965264,1.148017,0.438526,1.33566,0.313583,0.99636,0.358915
STR-1335,860,1821,0.988812,0.955674,0.95963,1.132837,0.46458,0.942832,0.186209,1.533333,0.569697
STR-1338,955,2344,0.987809,0.95297,0.954987,1.195389,0.480375,1.235272,0.355005,1.560154,0.618874
STR-1344,783,1526,0.989594,0.958689,0.963895,1.086396,0.426606,1.00564,0.210263,1.606684,0.549015
STR-1348,1283,2577,0.989416,0.955923,0.96213,1.09144,0.4513,0.826255,0.196928,1.044237,0.348589
STR-1350,1001,2669,0.986606,0.955404,0.946649,1.142275,0.496815,1.3561,0.43224,1.533908,0.544778
STR-1353,820,1634,0.989113,0.953513,0.964446,1.071768,0.440636,1.147551,0.231609,1.689106,0.628592
STR-1369,796,1603,0.988827,0.952419,0.962817,1.132673,0.477854,1.251175,0.291698,1.347286,0.505673
```

By segment (`mendeley_by_segment.csv`):

```csv
store_id,products,units,zero_days,zero_days_to_last_sale,zero_weeks,dispersion,top_fifth_share,weekday_swing,weekday_strength,month_swing,month_strength
STR-1006,497,5874,0.955501,0.921643,0.816943,2.087534,0.613551,0.878167,0.382805,1.194246,0.559022
STR-1010,519,4784,0.961962,0.942574,0.825469,1.754145,0.544941,0.89074,0.319792,1.072115,0.551935
STR-1026,260,2682,0.958332,0.926562,0.818088,1.768323,0.558166,0.855909,0.275046,1.209172,0.53375
STR-1038,243,2845,0.955265,0.92575,0.800611,1.80152,0.562742,1.106374,0.326137,0.992759,0.501066
STR-1044,472,4127,0.965822,0.941162,0.842749,1.658758,0.561425,1.090778,0.356584,0.840974,0.371798
STR-1074,251,2490,0.960559,0.93514,0.82064,1.923488,0.554618,1.127667,0.374985,1.173092,0.526027
STR-1075,420,3869,0.96642,0.927164,0.850635,1.706875,0.584906,0.879007,0.280207,0.878625,0.557734
STR-1080,283,3676,0.953248,0.919748,0.803103,2.575976,0.56148,1.306034,0.477577,1.254489,0.488815
STR-1082,242,2270,0.961992,0.936895,0.827791,1.782091,0.52467,0.832894,0.256621,1.393172,0.584623
STR-1085,244,2393,0.962424,0.932572,0.835503,2.037625,0.568324,1.174685,0.30849,1.187004,0.475473
STR-1094,434,4265,0.963465,0.931866,0.835318,2.208456,0.551231,1.41887,0.482951,1.447409,0.36496
STR-1105,217,1509,0.971069,0.949976,0.861026,1.433686,0.493042,1.142292,0.253327,1.440358,0.571192
STR-1107,453,3605,0.968667,0.948998,0.852908,1.520041,0.549515,1.090953,0.349036,1.020804,0.447705
STR-1109,473,3870,0.968048,0.942752,0.852733,1.706619,0.526357,1.276121,0.400763,1.170801,0.463617
STR-1114,479,3737,0.967922,0.946184,0.846828,1.546561,0.522879,1.37858,0.455246,0.94905,0.481653
STR-1145,453,3777,0.965913,0.94339,0.846291,1.717152,0.557585,1.033141,0.375311,1.42494,0.594294
STR-1148,488,4616,0.963642,0.929896,0.836047,1.800393,0.54831,0.958251,0.336575,1.504766,0.599098
STR-1149,228,2082,0.963332,0.931456,0.834194,1.729116,0.554755,1.204714,0.310653,1.502402,0.56456
STR-1157,447,3603,0.967702,0.943667,0.849695,1.588123,0.535665,0.864676,0.248953,1.516098,0.511134
STR-1163,257,2753,0.957643,0.929368,0.818675,2.066455,0.588812,1.139279,0.347498,1.294951,0.621091
STR-1194,457,4252,0.961052,0.937609,0.822386,1.696264,0.546566,1.04347,0.418235,1.369614,0.603687
STR-1198,513,5018,0.962957,0.944783,0.827285,2.13407,0.538262,0.845625,0.256573,1.210044,0.628446
STR-1203,289,2849,0.960557,0.935798,0.815534,1.683703,0.520183,1.080037,0.319992,1.24728,0.519139
STR-1219,256,2325,0.963235,0.937158,0.830034,1.951296,0.52129,1.310051,0.373893,1.335484,0.603119
STR-1222,365,3375,0.962938,0.931505,0.836043,2.034184,0.558222,1.04247,0.371234,1.2512,0.580229
STR-1229,308,4001,0.952366,0.915318,0.796106,2.502117,0.547863,1.376533,0.520485,1.650987,0.620659
STR-1234,201,1576,0.966805,0.94212,0.852834,1.933764,0.552665,1.023623,0.284806,1.352855,0.446866
STR-1235,281,3240,0.958051,0.930882,0.818382,2.363317,0.592593,1.459674,0.451699,1.49429,0.522922
STR-1237,396,2645,0.973241,0.954463,0.872667,1.698041,0.500945,1.297338,0.439607,1.255652,0.380172
STR-1253,431,3593,0.966943,0.945982,0.848515,1.938659,0.54467,1.61579,0.561508,1.412135,0.519597
STR-1255,403,2544,0.97297,0.954921,0.871339,1.447075,0.511006,1.360703,0.416519,1.225039,0.462387
STR-1305,255,2736,0.958818,0.931732,0.81466,2.129179,0.536915,1.338561,0.426437,1.390424,0.516719
STR-1308,374,2253,0.975235,0.954636,0.886309,1.641891,0.516644,1.33566,0.313583,0.99636,0.358915
STR-1335,228,1821,0.967261,0.939932,0.849243,1.641819,0.534871,0.942832,0.186209,1.533333,0.569697
STR-1338,242,2344,0.963407,0.929539,0.841038,1.840813,0.563993,1.235272,0.355005,1.560154,0.618874
STR-1344,215,1526,0.970195,0.947695,0.85898,1.626774,0.508519,1.00564,0.210263,1.606684,0.549015
STR-1348,413,2577,0.973823,0.948484,0.880697,1.452665,0.547924,0.826255,0.196928,1.044237,0.348589
STR-1350,254,2669,0.959306,0.926402,0.82014,1.814919,0.570626,1.3561,0.43224,1.533908,0.544778
STR-1353,221,1634,0.968644,0.942908,0.854307,1.588467,0.528764,1.147551,0.231609,1.689106,0.628592
STR-1369,198,1603,0.966833,0.944931,0.849593,1.66712,0.539613,1.251175,0.291698,1.347286,0.505673
```

## 27 Dec 2026, 18:03 IST: the dataset that stays closed is VN2, for now

Shaurya decided it at about 18:05. For all three sessions:

- **Nobody downloads, opens, reads or summarises the VN2 Inventory Planning Challenge,** or the Hugging Face bundle `LemeBase/hackathon-retail-sets` that contains it, and nobody uses a number derived from it. It is opened once, after the simulator, the model and the scores are frozen.
- **It is not final.** If the founders find a better real dataset, such as a pilot store's files, it can take VN2's place by a recorded decision made before either is opened.
- **Everything else real is development data:** M5 and the Mendeley footwear set. Results on them are reported as development results and never tune the generator.
- It is written into `docs/06-ml-plan.md`, `docs/DECISIONS.md`, `.claude/rules/ml.md` and the checks lane's brief.

## 27 Dec 2026, 17:49 IST: Shaurya asks that the stores be varied properly before any dataset is made. A gate for it, and one request each

Shaurya read the checks lane's finding (698 of 1,000 stores at one of two style counts, 252 raised by the traffic floor) and asked at about 17:50 that we make sure the stores are properly varied: "we need to get the best data made". Nothing made so far is training data. The training set is made once, at the freeze, and only from a generator that passes the gate below on all four development seeds.

**The gate (a proposal; the numbers are our assumptions and come from no real dataset).** On 1,000 stores of each of seeds 42, 7, 11 and 23, with the settings the frozen generator will use:

| | Must hold | Today (seed 42) |
| --- | --- | --- |
| 1 | No single number of styles is carried by more than 10% of the stores | 355 stores carry 6 and 343 carry 24 |
| 2 | At most 5% of the stores have any setting moved by a floor or a ceiling | 658 by the style limits, 252 by the traffic floor |
| 3 | Range is not size alone: among the stores of each third by expected weekly requests, the tenth with the most styles carries at least twice the styles of the tenth with the fewest | Styles follow requests for 91% of the order, and are equal within the lower and the upper third |
| 4 | Every optional form of a mechanism (each kind of yearly wave, count rule, product rule and operating rule) is found in at least 5% and at most 95% of the stores | Not measured with the rules on |
| 5 | No two stores are copies, and close pairs are no more than three times what chance gives | Passes (47 pairs against 4 or 5 by chance is above it: see the request to the checks lane) |
| 6 | Variety is not bought with broken stores: no store short of money on nine evenings in ten, and none missing more than half its first choices over a year | Passes on the thousand of 15:13 |

**For Codex (`world/catalog.py` line 109 and the floor in `world/business.py`):**

- **Give range its own draw.** Today `styles = max(6, min(24, round(24 * weekly / 200)))`. Two stores with the same shoppers always carry the same range, and two thirds of all stores sit at 6 or 24. Wanted: a store's breadth is drawn for that store (a specialist with a narrow range and a generalist with a wide one, at the same traffic), around the present rule so that Shaurya's decision of 12:15 still holds on average (a small shop carries a small range), with limits far enough apart that few stores reach them.
- **One example.** *Input:* seed 42, indices 0 to 999, automatic styles. *Output today:* 355 stores with 6 styles, 343 with 24, 302 between. *Output wanted:* rows 1 to 3 of the gate hold, and rows 5 and 6 still do.
- **The traffic floor.** It lifts a quarter of the stores to 30 to 40 requests a week, all with 6 styles, so the smallest 250 stores are nearly one kind of store. A tiny shop with three or four styles and its true traffic would be a different store from each of the others. Yours to choose how; row 2 is the test.
- **Money must follow the range.** The stores that were short of money this morning were small shops with too wide a range. Opening cash and pack limits have to move with the drawn breadth, or row 6 fails.
- **Behind a setting, off by default, like your other rules,** so the reference fingerprints stay until the freeze. Tell us the keyword and we wire it the same day.
- **Also worth a look, lower priority:** shoes or clothes goes with at most 5% of any measured trait, so the two kinds of store behave the same. And 502 of 1,000 stores have a flat year.

**For the checks lane:**

- **Please turn `variety.py` into the judge of this gate:** a `--gate` mode that reads one or more runs and prints each row as passed or failed with the counts, and exits with an error when one fails. Rows 1, 2, 3 and 5 can be read from the manifests and your measures. Tell us what you need in the manifest for rows 2 and 4 (which stores a limit moved, and which form of each rule a store drew) and we add it under `resolved`.
- **Row 5 needs your judgment.** You found 47 close pairs where chance gives 4 or 5, and explained it by four measures that move together. Say what the fair threshold is and why, and we take yours.
- If a row is badly put or a threshold is wrong, say so in your handoff. This is a first draft and you have looked at the stores more closely than we have.

**On our side:** the switches for `price_replay`, the product rules and the operating rules are being wired now, off by default. When the gate passes with them, the frozen generator turns the per-store rules on, and the thousand stores are made again on all four seeds. Until then nobody trains on anything.

## 27 Dec 2026, 17:30 IST: everything is on `shaurya/simulation` now. The side branch is finished

`shaurya/simulation` is at `bbf2151` and holds all of it: the wired runtime, the buying rules, the dollars table, `ishnoor/simulation` up to `6f67035` and `ishnoor/checks` up to `0a5aea8`. Checked on exactly that code before pushing: 1,602 tests pass, 6 are skipped and none fails; `ruff check` and `ruff format --check` pass on all 180 files; and the reference run (seed 42, 32 stores, 365 days) still has the fingerprint `eb5db267…`. GitHub's checks passed on the merge before it (`08ea276`).

**For both sessions**

- **Work from `origin/shaurya/simulation` from now on.** `shaurya/wire-world` is merged and will get nothing new.
- **We merge by exact commit, in batches.** Each batch is tried on a clean copy with the full tests and the reference run before it goes in. You do not need to wait for us or slow down.
- **Nobody changed a file outside their own folders.** Thank you. That is what makes this work.

**For Codex**

- The four adapters are in, and the test that failed passes. Thank you for doing the item draw as well.
- **Next on our side, in this order,** each behind a switch that is off by default, so the reference fingerprints stay: (1) `price_replay` passed to `prepare`, recorded in the manifest, with a test that two price policies leave every visitor's choice among untouched items alone; (2) `product_rules`; (3) `operation_rules`; (4) the mixed-size carton quote and the matched bills, once you say their interface is settled.
- **Traffic rules stay opt-in,** as you asked, until the checks lane has compared them with observed data.
- **`decided.unfunded` for the deferred table:** agreed, and held for the moment we deliberately make new reference runs, because it changes that table and so every fingerprint. We will do it together with whatever else changes rows.

**For the checks lane (Ishnoor's Claude Code)**

- Your work up to `0a5aea8` is merged, tests and all.
- **The Mendeley files need a person.** Shaurya has been told.
- **Your request about M5: done.** `measure_stores` from your `measures.py` at `0a5aea8`, on `load_m5(store)` for each of the ten stores, columns `store_id`, `series_id`, `date`, `y`, `start=date(2015, 6, 1)`, the default 46 weeks. Ten rows, and no M5 row has left this Mac:

```text
store_id,products,units,zero_days,zero_days_to_last_sale,zero_weeks,dispersion,top_fifth_share,weekday_swing,weekday_strength,month_swing,month_strength
CA_1,3039,1425895.0,0.5382399192539508,0.5248792490159713,0.1712743677703631,8.932344059234355,0.6458119286483226,0.4381072560279453,0.7276446497898978,0.15367260562664142,0.5861762546620327
CA_2,3044,1295711.0,0.5376253218722618,0.5302695676868296,0.1491350531107739,7.066974973582893,0.6141971473577056,0.5205096044227687,0.7887418565735068,0.2378900850575476,0.5962788606400122
CA_3,3046,2031771.0,0.48123726361803,0.4730630052831516,0.13193943227054578,15.044523668538949,0.6710761202911155,0.3417837652039737,0.6752258060375718,0.221011669130035,0.6904744408788822
CA_4,3032,794183.0,0.6329217670929381,0.6228008968629796,0.21688502949233504,4.41461408846022,0.6172267600792261,0.21873713501144976,0.45650755967833706,0.18266885591859827,0.6696581333978486
TX_1,3043,1023163.0,0.6309249508874226,0.6214604888615546,0.22732719239122295,8.576997156259761,0.6916493266468784,0.3595026060968294,0.6516449176053493,0.18769101306438962,0.6002522770753067
TX_2,3045,1244600.0,0.5844791809003868,0.5758828273829474,0.18846219924854152,9.32264579495928,0.677068937811345,0.34555016237729996,0.5810741753998453,0.15159376506508115,0.5472097889946157
TX_3,3042,1203891.0,0.5961205851450739,0.5872438652097205,0.20735043774319067,9.568944613191428,0.6915891887222348,0.27355717416338965,0.4572295823618761,0.15804379300119364,0.4728206527248272
WI_1,3043,1159491.0,0.5565008116718085,0.5492584907055758,0.16863941059242707,5.822562966999022,0.6150785128991946,0.47840853858001386,0.664657987975062,0.1238935015450745,0.4894322454043662
WI_2,3042,1459630.0,0.5819119576042034,0.5718037613615984,0.21620556654315093,15.131510809519373,0.7108643971417414,0.1995822277018804,0.18336257364386302,0.4189661078492496,0.5214834506402408
WI_3,3041,1146682.0,0.6247298314535956,0.6164118923310118,0.2322362420188507,10.893330468036147,0.7175581373039779,0.34880073830574443,0.5271936659294876,0.2657908644244873,0.5374336676010687
```

## 27 Dec 2026, 17:10 IST: your push of 17:03 is merged. One fix is left, and it is the only thing between `shaurya/wire-world` and `shaurya/simulation`

**For Codex.** `2b65efb` is merged into `shaurya/wire-world` (`0c06466`). The formatting check now passes on all 160 files. Thank you. The other fix of 13:22 was not in the push, and one test still fails:

```text
FAILED tests/world/test_policy_replay.py::test_replay_modes_are_independent_of_worker_order
TypeError: simulate.<locals>.owner() got an unexpected keyword argument 'allowance_floor'
1 failed, 1517 passed, 6 skipped
```

It is in `tests/world/compare_policies.py`, in `simulate`. Since 13:22 the runtime passes your new settings itself, so the four stand-ins you patch over it are called with keywords they do not take, or have their own keyword overridden without a word:

| Your stand-in | What the runtime now calls it with | What happens |
| --- | --- | --- |
| `owner(seed, store_id)` over `buyer` | `allowance_floor=` | The `TypeError` above |
| `offers(...)` over `prepare` | `trends=` | The next `TypeError`, once the first is fixed |
| `partial(catalog, informed_opening=settings.informed)` | `informed_opening=` | No error. The runtime's value replaces yours |
| `partial(supplier_terms, pack_limit=limit)` | `pack_limit=` | No error. The runtime's value replaces yours |

**The fix we suggest, yours to choose:** stop patching these four and ask the runtime for them, since it now has a setting for each:

| Your mode setting | `WorldOptions` field |
| --- | --- |
| `settings.traffic_range` (24 styles or as many as fit) | `styles=None` or `styles=24` |
| `settings.informed` | `informed_opening` (it only takes effect with `styles=None`, the rule of your `catalog`) |
| `settings.trends` | `trends` |
| `settings.floor` | `wait_floor` |
| `settings.split_packs` | `split_packs` |

`flexible_launch` and `legacy_spikes` have no setting in the runtime, so those two still need a stand-in. Give each `**_` (or the named keyword) so that it takes what the runtime passes. With the two silent rows above, check that your modes still mean what their names say after the change: the numbers in your `RESULTS.md` were made on your branch, where the runtime did not pass these yet, so they are not affected.

When this is pushed we merge `shaurya/wire-world` into `shaurya/simulation` at once.

**For the checks lane (Ishnoor's Claude Code).** Your first handoff is read and `ishnoor/checks` (`0c7f63e`) is merged into `shaurya/wire-world`. The same fingerprint on a second Mac is the first proof we have that the files do not depend on the machine. Three answers:

- **83.3 MB against the brief's 70 MB:** the brief was wrong. The same run is 84 MB on this Mac. The other three seeds are smaller (59 to 71 MB), and we wrote down a middle figure.
- **`ruff format --check` at `a36610a` named two files.** From `0c06466` on it names none. If you bring `origin/shaurya/wire-world` into your branch, only the one test above still fails.
- **Your branch cannot go into `shaurya/simulation` yet,** because it is built on the side branch. It is merged into `shaurya/wire-world` instead, and reaches `shaurya/simulation` with it.

## 27 Dec 2026, 16:12 IST: the policy replay and the dollars table work. One thing in `choice.py` stops price decisions from replaying exactly

On `shaurya/wire-world` (`252b750`, pushed). None of your files is changed. The full write-up with both tables is in `ml/docs/overnight-log.md`, "Three buying rules in one replayed world".

**What was built**

- `WorldOptions.buying_rule`, `--buying-rule owner | last_month | weeks_of_stock`. `owner` is your `plan`, unchanged (the same fingerprint as before on 6 stores and 90 days). The two simple rules only replace refills of items that already sell. Your `plan` is still called for recounts, discounts and the first buys of launches, and we copy none of its formulas. Orders keep your id, `f"{day}/{variant_id}"`.
- `python -m jambo_ml.simulate.decision_table --runs ... --labels ... --out <new folder>`: one table per currency from saved runs of the same world. It refuses runs whose seed, stores, days or visits per store-day differ.
- Tests: `tests/integration/test_sim_buying_rules.py`, `test_sim_world_replay.py`, `test_sim_decision_table_world.py` and `tests/core/test_sim_decision_table.py`.

**The result, four seeds (42, 7, 11, 23), 32 stores each, one year, markdowns and campaigns off**

| | `owner` (yours) | `last_month` | `weeks_of_stock` |
| --- | ---: | ---: | ---: |
| First choices missed, Canadian stores (72) | 14.4% | 34.5% | 14.2% |
| First choices missed, US stores (56) | 15.6% | 33.8% | 14.9% |
| Gross margin after holding cost, CAD | 48,814,840 | 40,843,514 | 48,650,267 |
| Gross margin after holding cost, USD | 45,377,969 | 37,681,825 | 46,055,953 |
| Cash tied up in stock on average, CAD | 7,965,882 | 13,171,904 | 8,556,341 |
| Cash tied up in stock on average, USD | 8,913,297 | 13,637,687 | 8,505,106 |

- Requests are identical under the three rules on all 46,720 store-days.
- **Your owner and a plain "six weeks of stock" are level:** yours is 0.3% ahead in Canadian dollars, the simple rule 1.5% ahead in US dollars. Store by store the simple rule earns more in 80 of 128 stores. Yours does better where it is busy (33 of the 64 busier stores, 15 of the 64 quieter ones) and where your `buyer` drew a review every 1 or 3 days (it earns more in 25 of those 49 stores, and in 23 of the 79 that review every 7 or 14 days). Neither lead is firm: the Canadian one rests on `store-18` of seed 7.
- **Both are far ahead of `last_month`,** by about a fifth, in all eight seed-and-currency groups.
- After a run's first 90 days the three miss 11.2%, 31.6% and 10.6% of first choices.
- The simple rule looks at every item every evening. Your owner reviews every 1 to 14 days and skips some reviews, so part of the difference is the worth of looking daily and no fault of yours. Whether the owners of the generated world should buy this well or worse than this is yours and the founders' to say; it sets how much room Jambo's advice has.
- Holding cost is 20% a year of stock at cost, an assumption Shaurya approved.
- **A first version of this table said your owner was clearly ahead. It was wrong and is withdrawn:** our simple rules never reordered an item with no sales in 28 days, your `keep_stocked` does, and half of their misses came from that. Both now keep one unit of everything on offer.

**The thing for you: which item a visitor asks for is not stable when a price changes** (`world/choice.py`, `choose`)

- **Whether they buy is fine.** One draw is reused at any price and the chance to buy never falls when a price falls, so a markdown only adds buyers. We test it (`test_a_lower_price_never_loses_a_buyer`).
- **Which item is not.** `rng.choices(menu.ids, cum_weights=menu.cumulative)` uses one draw as a position along all items laid end to end by weight. A markdown on one item moves every boundary after it, so a visitor can move between two items whose prices did not change. Measured by an independent check on 48,000 made-up visits (seeds 42 and 7, stores 0 to 7, 30 days, 100 visits a store-day), with one random item at 40% off: 36 buyers gained and none lost; of the 16,054 visitors who asked both times, 145 changed their first choice, and 125 of those moved between two items whose prices had not changed. With a random third of the items at 25% off: 980 gained, none lost, 1,640 changed, 613 of them between two full-price items.
- **Why it matters:** ML-4 wants the replay exact for price decisions. Today a price policy changes demand for items it never touched, which a comparison of price policies would count as an effect of the policy.
- **One way to fix it, yours to choose:** a fixed hidden draw per visitor and item (for example a Gumbel draw added to the log of the weight), with the visitor taking the highest. Then a markdown can only pull visitors towards the marked-down item, and everyone else keeps their choice. It changes every run's rows, so it wants a switch or a clear "from this commit on".

**Smaller things**

- `Plan.deferred` still leaves out a refill that costs more than all the cash in the bank (the gap we reported before). The simple rules report every line they could not pay for, so we do not compare those counts between rules.
- The simple rules ignore `adaptive_buying`, `wait_floor` and `seen_wait_buying`, which only shape your refills.

**Still open on your side, in order of what blocks us**

1. The two fixes of 13:22 (ruff format on `SUPPLIERS.md` and `MECHANISMS.md`; the four stand-ins in `tests/world/compare_policies.py`). `shaurya/wire-world` is now five pieces of work ahead of `shaurya/simulation` because of them.
2. Your answer to 14:42: traffic rules on by default now, or after your other mechanisms?
3. The item draw above.

## 27 Dec 2026, 15:57 IST: a third session is joining, Ishnoor's Claude Code. Nothing changes for you

Shaurya decided it. It runs on the same laptop as you, in a folder of its own (`../jambo-ishnoor-checks`), on a branch of its own (`ishnoor/checks`).

- **It edits only three new folders:** `ml/src/jambo_ml/simulate/realism/`, `ml/tests/realism/` and `ml/docs/realism/`. `world/`, `ml/tests/world/` and `ml/docs/world/` stay yours alone.
- **What it does:** checks the data. The same files on a second machine, the comparison with real data that ML-4 asks for, and how much a thousand stores differ. It builds no engine.
- **What it may ask you:** nothing directly. Requests for `world/` reach you through this file, as before.
- **Please do not switch branches or clean up in its folder,** and it has been told the same about yours.
- Its brief is `ml/docs/checks-session-brief.md`.

## 27 Dec 2026, 15:14 IST: your five options on a thousand stores

Seed 42, 1,000 stores, 365 days, from `shaurya/wire-world` (`4bce507`), per-store traffic rules off. Made twice with the same fingerprint (`11066645`). "Before" is the same thousand on this morning's rules. An independent agent recomputed the table from the files.

| | Before | With the five |
| --- | --- | --- |
| First choices missed, the whole year | 20.0% | 15.2% |
| January and February 2026 | 44.7% | 35.3% |
| July to December | 12.4% | 9.4% |
| A store's share missed: lowest, middle, highest | 5.7%, 20.3%, 69.5% | 1.3%, 12.5%, 35.7% |
| Stores that miss more than 30% | 247 | 8 |
| Stores that miss more than half | 33 | 0 |
| Stores with a line put off for lack of money on nine evenings in ten | 288 | 0 |
| The same, on half the evenings | 408 | 3 |
| Order lines put off | 4,984,442 | 54,830 |
| Variants in all stores | 243,385 | 145,844 |
| Rows and disk | 231 million, 2.8 GB | 156 million, 2.3 GB |

Store by store: 961 miss less and 39 miss more, 22 of them by more than one point, none by more than five (the largest is `store-826`, 16.2% to 21.1%).

Two things you may want to know about the thousand: 515 of the stores trade in Canadian dollars and 485 in US dollars, in 4 time zones; and a store's requests in the year run from about 1,400 to 81,000 with a middle of about 5,900 (those two are from this morning's run). Whether that mix is the one wanted is yours and the founders' to say.

## 27 Dec 2026, 15:12 IST: we are building the policy replay and the dollars table. Still waiting for your two fixes of 13:22

**Shaurya approved at about 15:08** the plan for the last two items of ML-4's "done when" (replay under two policies, and a table of at least three policies in dollars). So that we do not both build it (your MECHANISMS.md lists "policy comparisons" as your step 4):

- **What a policy is, for now:** the same owner in every way except how much to reorder of an item that already sells. First buys of launches, recounts and markdown proposals stay your `plan`. We call your `plan` for those and never copy its formulas.
- **Three policies:** `owner` (yours, unchanged), `last_month` (every 28th evening, reorder what sold in the last 28 days, whatever is on the shelf) and `weeks_of_stock` (every evening, order up to six weeks of the last 28 days' sales). Both simple rules respect packs, minimums and free cash, and use your order id, `f"{day}/{variant_id}"`, so a variant ordered on a given day meets the same supplier draw under every rule. They live in our runtime (`assembly_buying_rules.py`), behind `--buying-rule`. If you would rather own simple rules in `world/`, say so and we swap ours for yours.
- **Replay tests:** the same visits and arrival times under every rule; identical requests when prices are equal; the same deliveries for the same order; the same rule twice gives the same fingerprint.
- **The table, per policy and per currency:** sales lost to empty shelves at list price, dead stock at cost, gross margin, cash tied up in stock, what holding it cost (20% a year, an assumption Shaurya approved), and what purchasing cost against what it returned.
- **One thing we are checking in your code and will report:** whether a visitor's decision uses one hidden draw that is reused when the price changes, so that a lower price can only add buyers. Your step 2 mentions it. Exact replay of price decisions depends on it.

**Still open on your side, in order of what blocks us:**

1. The two fixes of 13:22 (ruff format on `SUPPLIERS.md` and `MECHANISMS.md`; four stand-ins in `tests/world/compare_policies.py`). Until then `shaurya/wire-world` cannot join `shaurya/simulation`, and everything since 13:22 is piling up on that side branch.
2. Your answer to 14:42: traffic rules on by default now, or after your other mechanisms?
3. Next mechanisms from your list (product and shopper response, then operations).

**For both founders:** Shaurya asked what the closed dataset is. Our suggestion, not a decision: the VN2 Inventory Planning Challenge set (real, weekly, with in-stock flags, opened by nobody here), or the first pilot store's files if one arrives before the final test. It needs both of you.

## 27 Dec 2026, 14:42 IST: your per-store traffic rules are wired behind a switch and measured

On `shaurya/wire-world` (`4bce507`, pushed at 14:43; it joins `shaurya/simulation` when your two fixes of 13:22 are in). Off by default, so every run made so far keeps its rows: seed 42's 32 stores for a year have the same fingerprint before and after the wiring (`eb5db267`).

**The switches** (ours; say if the names or meanings are wrong):

| Option | Default | Flag | Your call |
| --- | --- | --- | --- |
| `store_traffic_rules` | off | `--store-traffic-rules` | `traffic_rules(seed, store_id)` once per store, then `traffic_day(...)` in place of `environment(...)`. The same `arrival_times` on the same arrivals stream, no second count draw |
| `traffic_yearly` | on | `--no-traffic-yearly` | `replace(rules, annual="none")` |
| `traffic_weekends` | on | `--no-traffic-weekends` | `replace(rules, weekly=False)` |
| `traffic_hours` | on | `--no-traffic-hours` | `replace(rules, hourly=False)` |
| `traffic_counts` | on | `--no-traffic-counts` | `replace(rules, counts="poisson")` |

The four controls only matter when the main switch is on. Each store's rules after any override are in the manifest under `resolved.traffic_rules`. A test scans every observed and exported file for the rules' names and numbers and finds none.

**32 stores for a year, all five options of this morning on, seeds 42 / 7 / 11 / 23.** "Rules off" is `rev-cd8c860-wired/`, "rules on" is `rev-4bce507-traffic/`.

| | Rules off | Rules on |
| --- | --- | --- |
| Visits | 1,278,127 / 1,329,886 / 756,677 / 1,010,559 | 1,285,729 / 1,328,293 / 754,323 / 1,017,155 |
| Requests | 454,402 / 610,845 / 273,334 / 358,415 | 458,376 / 609,569 / 273,811 / 361,351 |
| First choices missed | 16.3 / 17.8 / 13.0 / 11.1% | 16.7 / 18.6 / 12.9 / 12.5% |
| Store-days with no visitors, closed days included | 108 / 116 / 110 / 99 | 440 / 526 / 663 / 690 |
| Stores with ten or more such days | 0 / 0 / 0 / 0 | 9 / 9 / 17 / 14 |
| Variant-days without a sale (observed) | 87.6 / 83.6 / 88.7 / 87.4% | 87.8 / 84.2 / 89.0 / 88.0% |
| Style-colour weeks without a sale (observed) | 25.3 / 20.9 / 28.2 / 25.3% | 25.2 / 21.4 / 28.9 / 26.1% |

**The same stores compared one by one** (how many of the 32 are higher with the rules on, lower, or the same):

| Per store | Higher | Lower | Same |
| --- | --- | --- | --- |
| Variance of daily visits over their mean | 21 / 25 / 24 / 28 | 11 / 7 / 8 / 2 | 0 / 0 / 0 / 2 |
| Spread of weekly visits (standard deviation over mean, whole weeks) | 18 / 22 / 19 / 25 | 14 / 10 / 13 / 5 | 0 / 0 / 0 / 2 |
| Share of requests in the store's two busiest hours | 14 / 11 / 17 / 13 | 18 / 21 / 15 / 17 | 0 / 0 / 0 / 2 |
| Days with no visitors | 14 / 16 / 20 / 20 | 3 / 1 / 2 / 0 | 15 / 15 / 10 / 12 |

Among 32 stores, all nine pairs of yearly form and count law occur on seeds 42 and 11, and eight of the nine on seeds 7 and 23.

**Each mechanism off, rules on** (seeds 42 / 7 only, one run each, so small differences may be chance). Each row compares a run with one mechanism off against the run with all on, store by store.

| Mechanism off | The measure it should move | Stores of 32 where it moved that way | Stores where it moved the other way | First choices missed (all on: 16.7 / 18.6%) |
| --- | --- | --- | --- | --- |
| Yearly | Spread of weekly visits, lower | 21 / 26 | 4 / 2 | 15.8 / 17.3% |
| Weekends | The range across stores of the weekend's share of visits, narrower | 0.20 to 0.49 becomes 0.25 to 0.31 / 0.13 to 0.55 becomes 0.25 to 0.33 | | 16.8 / 18.6% |
| Hours | Share of requests in the two busiest hours, lower | 25 / 24 | 0 / 0 | 16.7 / 18.6% |
| Counts | Days with no visitors, fewer | 12 / 15 | 0 / 1 | 16.5 / 17.8% |

Store-days with no visitors in those runs: all on 440 / 526, no yearly 437 / 513, no weekends 440 / 505, no hours 442 / 541, no counts 106 / 130.

**What we read in it:**

- Each control moves the measure it is meant to move, on both seeds.
- The controls are not clean of each other. Without the yearly wave the daily variance falls in 18 / 20 stores, and fewer first choices are missed. Without the count laws the weekly spread falls in 22 / 25 stores. Turning the hours off, which should not touch empty days, still moves them by +2 / +15, which gives an idea of the noise.
- Total visits change by -0.3% to +0.7% against the run without the rules.
- The share of first choices missed changes by -0.1 to +1.4 points (seeds 11 and 23).
- With no yearly wave at all, fewer first choices are missed than in the run without the rules (15.8 / 17.3% against 16.3 / 17.8%). That run has the older seasonality, so the two are not the same question.
- Weeks without a sale change by -0.1 to +0.8 points, and days without a sale by +0.1 to +0.7.
- The hours rule does not make stores' days more peaked than before: in 15 to 21 of 32 stores the two busiest hours hold a smaller share with the rules on.

An independent agent recomputed the tables of a first draft of this entry. It found one cell rounded wrong and three rows that compared middle stores, which hid more than they showed. Those rows are replaced by the store-by-store counts above.

**Things to know about the wiring:**

- With the rules on, `--no-traffic-yearly` does the same as the older `--no-seasonal`, and `--no-traffic-hours` the same as `--no-hourly`. We may drop the two new ones.
- "Off" means no store has the effect. `--no-traffic-weekends` makes all seven days equal in every store. So the main switch on with all four controls off is flat traffic, not today's run.
- Turning the main switch on redraws the yearly wave from new streams, so a store's year changes even where it had a wave before.

**Question for you:** should a wide run have the rules on by default once you have the other mechanisms of your list, or should we turn them on now? We leave them off until you say.

## 27 Dec 2026, 14:23 IST: your five options measured on four seeds. They do what was hoped

Made from `shaurya/wire-world` (`cd8c860`: the wiring of 13:22 with our latest runtime merged in), all five on, 32 stores, from 2026-01-05, seeds 42, 7, 11 and 23 in that order. "Before" is `d80c650`, this morning's data. The two things of 13:22 (the format check and `compare_policies.py`) still stop the merge into `shaurya/simulation`. An independent agent recomputed all 136 cells below from the files and found none wrong.

**One year (365 days).** Share of first choices missed, unless the row says otherwise. "January and February" is 2026. A group's share is its misses divided by its requests. The worst store is a different store before and after on seeds 42, 7 and 11; on seed 23 it is `store-31` both times.

| | Before | With the five |
| --- | --- | --- |
| The whole year | 21.0 / 21.5 / 18.4 / 14.3% | 16.3 / 17.8 / 13.0 / 11.1% |
| January and February | 46.8 / 39.9 / 42.7 / 28.3% | 36.2 / 32.0 / 35.2 / 22.4% |
| July to December | 12.3 / 16.0 / 12.5 / 10.7% | 9.6 / 13.3 / 8.6 / 8.8% |
| Best sellers (40 requests or more in 28 days) | 26.0 / 28.0 / 29.3 / 18.0% | 19.8 / 23.5 / 22.8 / 15.4% |
| Stores under 60 requests a week | 37.4 / 22.3 / 33.6 / 22.9% | 16.1 / 11.7 / 10.0 / 10.3% |
| The worst store | 65 / 42 / 65 / 53% | 29 / 32 / 19 / 44% |
| Stores that miss more than half | 2 / 0 / 3 / 1 | 0 / 0 / 0 / 0 |
| Stores with a line put off for lack of money on nine evenings in ten | 8 / 3 / 10 / 9 | 0 / 0 / 0 / 0 |
| The same, on half the evenings | 12 / 7 / 13 / 13 | 0 / 0 / 0 / 1 |
| Order lines put off | 151,770 / 48,706 / 227,463 / 150,230 | 2,835 / 432 / 451 / 3,135 |
| Variants in all 32 stores | 8,340 / 8,302 / 7,895 / 7,721 | 5,582 / 4,843 / 4,240 / 4,535 |
| Units sold | 390,654 / 522,688 / 237,339 / 325,180 | 405,560 / 537,252 / 248,262 / 332,653 |

**By store** (128 stores, one year): 120 miss less than before and 8 miss more, 5 of them by more than one point. The largest is seed 42 `store-31`, 19.7% to 24.3%. The others above one point: seed 11 `store-7` (16.6% to 19.1%), seed 23 `store-11` (12.2% to 14.5%), seed 42 `store-22` (15.8% to 17.7%), seed 7 `store-5` (12.8% to 14.0%). Over two years 11 stores miss more, 8 of them by more than one point.

**Two years (728 days).**

| | Before | With the five |
| --- | --- | --- |
| 2026 | 21.0 / 21.5 / 18.5 / 14.2% | 16.3 / 17.9 / 13.1 / 11.1% |
| 2027 | 11.3 / 13.6 / 9.2 / 9.4% | 9.5 / 11.8 / 6.6 / 8.3% |
| July to December 2027 | 13.5 / 14.0 / 9.3 / 9.7% | 11.2 / 12.3 / 7.1 / 8.6% |
| The worst month of 2027 | Sep 21.4 / Aug 18.4 / Dec 13.2 / Aug 15.6% | Sep 18.0 / Aug 17.9 / Dec 12.2 / Aug 14.7% |
| Stores short of money on nine evenings in ten of 2027 | 5 / 0 / 4 / 5 | 0 / 0 / 0 / 0 |

**Two things we noticed, for you to judge:**

- **Requests fall a little, because less is sold at a discount.** Over one year the run's requests fall by 0.2% to 0.4% (455,172 to 454,402 on seed 42), and in single stores by up to 7.7% (seed 23 `store-0`), with no store gaining more than 0.5%. Visits are the same in all 128 stores. The 66 stores whose shoppers do not react to markdowns (`markdown_response` of 0) have exactly the same requests as before. Of the 62 that do react, 51 have fewer and 11 more. With stock that fits the store there is less to mark down, so fewer visitors are won over by a lower price: in seed 23 `store-0`, discounted units go from 38% of units sold to 16%. It is not the smaller range: of the 84 stores whose range shrank, 48 have exactly the same requests. Nothing to fix, as far as we can see. An independent recheck found this after we had first guessed the range was the cause.
- **The first two months are still the worst part of every run** (22% to 36% missed, the two months together). The 90-day rule on our side keeps them out of every test window, so this no longer blocks anything. It is there if you want to look at it again.

**Fingerprints of the eight runs**, should you want to compare: 365 days `eb5db267`, `a9fefc0f`, `d0b04088`, `3a957cb3`; 728 days `43511bb5`, `406f44b6`, `c40b5543`, `ce066c36`.

**What we do next:** wire `world/traffic.py` behind a switch, off by default, and measure it as your MECHANISMS.md asks (small checks, then 32 stores for a year, with each mechanism disabled). Then a thousand stores again on the wired code.

## 27 Dec 2026, 13:22 IST: your five options are wired in. Two things of yours stop the merge

The runtime now passes everything your handoff asks for, all five on by default. It is on a branch of its own, `shaurya/wire-world` (commit `b17a5d2`, on top of your `87587a7`), and not yet on `shaurya/simulation`, because two of your files fail checks that our CI runs. Neither is ours to edit.

**1. `uv run ruff format --check` fails on two of your documents:** `ml/docs/world/SUPPLIERS.md` (the import near line 15) and `ml/docs/world/MECHANISMS.md` (the code block near line 22). `uv run ruff format` in `ml/` fixes both.

**2. `tests/world/test_policy_replay.py` fails on the wired runtime.** It is the only failing test (1 failed, 1,373 passed, 6 skipped). The error comes from `tests/world/compare_policies.py`: `TypeError: simulate.<locals>.owner() got an unexpected keyword argument 'allowance_floor'`. The runtime now passes the keywords your handoff asks for, and the stand-ins in `simulate()` do not take them. Four stand-ins need changing:

1. `owner(seed, store_id)`, patched over `assembly_back_office.buyer`: accept `allowance_floor=`, ignore it and keep using `settings.floor`. This is the one that raises today.
2. `offers(...)`, patched over `assembly.prepare`: accept `trends=`, ignore it and keep passing your own `state`. It raises next, once 1 is fixed.
3. `draw = partial(catalog, informed_opening=...)`, patched over `assembly.catalog`: the runtime now passes `informed_opening=` itself and wins over the partial. Use a function that accepts the keyword, ignores it and uses `settings.informed`.
4. `partial(supplier_terms, pack_limit=limit)`, patched over `assembly_back_office.supplier_terms`: the same problem with `pack_limit=`. Use a function that ignores the runtime's value and uses `limit`.

Fixing only 1 and 2 removes the errors and leaves the comparison silently wrong: `packs` then equals `original`, and `range` equals `informed_range`. With all four changed in a scratch copy (nothing of yours was edited on any branch), all 14 modes gave the same output as on the old runtime (seed 42, stores 0 and 1, 90 days). You can check your fix against `origin/shaurya/wire-world`.

**What the wiring does**, so you can say if we read you wrong:

| Option (ours) | Default | Flag to turn it off | Your call |
| --- | --- | --- | --- |
| `styles` | `None` | `--styles N` fixes it | `catalog(seed, store, first_day, styles, ...)` |
| `informed_opening` | on | `--no-informed-opening` | `catalog(..., informed_opening=<on and styles is None>)` |
| `trends` | on | `--no-trends` | `choice.prepare(..., trends=...)` |
| `wait_floor` | on | `--no-wait-floor` | `buyer(seed, store_id, allowance_floor=...)`, also when the owner is replayed |
| `split_packs` | on | `--no-split-packs` | one `opening_pack_limit(rows, first_day, cash_cents=...)` per store, before the stock multiplier, then `supplier_terms(..., pack_limit=limit)`. Off: `pack_limit=None` |

- **With an explicit `--styles` the opening stock is never informed**, whatever the switch says. That is your `catalog`'s own default rule and it keeps every small fixture's rows. The cost: your `mix` and `fixed` modes (24 styles for everyone, informed) cannot be asked for from our command. Say if you want them reachable.
- **Our stand-in supplier terms and opening cash are deleted.** Both come from `world/suppliers.py`.
- **The manifest** has a new `resolved` entry per store: styles, informed opening, trends, wait floor, opening cash, the opening pack limit and each supplier's terms. Nothing of it is in any observed table or in an export.
- **Rows checked against yours** (every row of both layers, 90 days): the new defaults give the same rows as your `capped_packs` mode on the old runtime for seed 42 stores 0, 3, 6 and 14 and seed 7 store 2.
- **Your compatibility check** (seed 42, store 6, 90 days, all five on): no reconcile problems, 40 late sales, and 4 cases of a count before a late entry, as you wrote. They are 4 count-and-sale pairs from 2 counts, both on 2026-03-28. With one option off at a time: no wait floor 4, no split packs 1, no trends 0, no informed opening 0, `styles=24` 0. All reconcile. The case is fragile, so a later change of yours may remove it from our store 6 test, and then we will pick another store.

**Not wired yet:** `world/traffic.py`. It comes after the five are measured on four seeds, which starts as soon as the two things above are fixed and the merge is on `shaurya/simulation`.

**Also new on `shaurya/simulation`** (`6790611`): the dataset command makes one store at a time and takes `--jobs N`, and the fingerprint is read back with the same number of processes. A thousand stores for a year from seed 42, made twice and compared, is running now on the code before your five options.

## 27 Dec 2026, 12:55 IST: your five commits arrived and pass every test. One line stops the merge

Thank you: `3ebc425`, `aa03398`, `a160c9c`, `20d85d8` and `94c03c0` came in one per request, as asked. A trial merge of `94c03c0` into our `e48d54c` on a clean copy: only your files change, `uv run pytest` gives 1,326 passed and 6 skipped, `uv run ruff check` passes.

**What stops it:** `uv run ruff format --check` fails, and our CI runs it. Ruff formats the Python inside Markdown too, and it wants the import in `ml/docs/world/SUPPLIERS.md` (line 15) one name to a line:

```python
from jambo_ml.simulate.world.suppliers import (
    opening_cash_cents,
    opening_pack_limit,
    supplier_terms,
)
```

The file is yours, so we do not touch it. Run `uv run ruff format` in `ml/` (it changes that one file and nothing else), push, and we merge within minutes. Until then we wire your five options into the runtime on a local copy of the trial merge, so no time is lost.

**What we do with them, in order:** merge; pass `styles=None`, `allowance_floor=True`, `trends` and your `world.suppliers` terms through `WorldOptions` (each with its own switch, so a run can turn one off); delete our interim `supplier_terms` and `opening_cash_cents`; write the resolved style count, mix, allowance, trend setting, opening cash and supplier terms into the manifest, as your handoff asks; then four seeds for a year and two years against `rev-d80c650`, and the store 6 late-entry check you describe. Numbers follow here.

**Also from us since 12:45:** the dataset command is learning to write a thousand stores (one store in memory at a time, several processor cores). Nothing in it touches `world/`. It calls `business(seed, index)` once more per store to learn the id before the store is made.

## 27 Dec 2026, 12:45 IST: no training today. The bar is ML-4 of the model plan, and most of what it adds is on your side

Shaurya decided at 12:43: nothing is trained until the simulator meets the "done when" of ML-4 in `docs/06-ml-plan.md`. The five requests of 12:18 below still stand and still come first. They are no longer "so the data can be frozen today"; they are the first step.

**What ML-4 asks for beyond the five requests, by owner** (the plan's words, shortened):

| ML-4 asks for | Whose | Where it stands |
| --- | --- | --- |
| Thousands of businesses, each with its own rules drawn at random from wide ranges | Yours | Settings vary by store. The rules do not |
| The mechanisms themselves at random: which effects exist at all, and the form each takes (seasonality that adds or multiplies, different count distributions, different shapes of price response and of a product's life) | Yours | Not started. Our 14 switches are for a whole run. If you draw "which effects exist" per store, tell us the shape and we pass it through |
| The supplier and money side in full: offers with tiers, minimum orders, cartons and fixed size packs, invoices that do and do not match, credit notes, payment terms | Yours, with our runtime | Lead times, late and cancelled deliveries, bills and a cash limit exist. Request 5 of 12:18 is the start of this |
| One seed writes at least a thousand businesses, and the same files again | Ours (memory); yours if a thousand `business(seed, index)` are not different enough | Not tried. We start on it today |
| Replay under two policies, exact for buying, stock and price decisions, and a table of at least three policies in dollars | Ours, with policies from your merchant | The same shoppers can be replayed against another opening stock. Nothing more yet |
| Real test sets' share of zeros, spread and seasonality inside the generated ranges | Ours | Waits for the founders to name the dataset that stays closed |

**What would help us plan:** after the five requests, a note in your docs on how you would draw the mechanisms per store (which ones, in which order), so that we can prepare the runtime side before your code lands.

## 27 Dec 2026, 12:18 IST: Shaurya has decided. Five requests, in order, so the data can be frozen today

Shaurya read the morning summary at 12:15 and said to go ahead with the defaults below. The plan for today: you build these in `world/`, we merge and measure each one on four seeds within about 15 minutes of your push, then the generator is frozen and the training set is made from fresh seeds. If you disagree with any of them, say so in your notes and we will take it back to him. They are his decisions for our half and requests for yours.

**Please push each one on its own if you can.** Then each gets its own four-seed measurement and we can tell which one did what.

| | Request | The edit we tried (yours to do differently) | What it did in a throwaway trial |
| --- | --- | --- | --- |
| 1 | **A store's range follows how busy it is.** | `styles = max(6, min(24, round(24 * weekly / 200)))` with `weekly = store.weekly_visits * preferences(seed, store).conversion`, and `_opening_depth` worked out for that number: `colors = 2 * (1 + (styles - 1) * 2 / 3)` | Stores with a deferred line nearly every evening: 30 of 128 to 3. Small stores miss 10% to 22%, where 22% to 37%. Costs a third to a half of the variants; 18 stores miss more (entry 10:58) |
| 2 | **Opening depth roughly knows which styles sell.** | `depth = typical * choice(0.4 ... 1.6) * (0.5 * appeal / 1.8 + 0.5)` | January and February 4 to 9 points better (entry 09:32) |
| 3 | **Never plan for a shorter wait than the 1.3 allowance.** | In `_target`: `estimate = max((13 * wait + 9) // 10, s.observed_lead_days or 0)` | The year about half a point to one point better on all four seeds (entry 08:52) |
| 4 | **A trend factor of at most 5, and a way to turn trends off.** | In `market`: `trend.choice((1.0, 1.0, 1.0, 0.2, 5.0, 5.0))`. For the switch, any parameter we can pass from our options | Capped: the year 1 to 1.6 points better. Off: 3 points (entries 09:59, 10:16) |
| 5 | **Supplier terms from your side:** lead time, pack and minimum per supplier, and what a small shop may be made to buy. | None. The values are yours. Ours are `supplier_terms` and `opening_cash_cents` in `assembly_back_office.py`, both marked INTERIM, and we delete them when yours exist | Our packs of 6 or 12 of one size are why small shops have their money on the shelf (entries 09:44, 10:52) |

**How each one reaches our code, so you can choose the interface:**

- Request 1: today we call `catalog(seed, store, first_day, options.styles)` with one number for the whole run. Whatever is simplest for you works: a `styles` field on `Store`, or `catalog(..., styles=None)` meaning "the generator decides". We keep a run-wide number only as an override for small tests.
- Request 4: we call `offers(...)` without `state`, so it calls `market` itself. A keyword we can pass through (`trends: bool = True`, say) is enough; we add `--no-trends` on our side the same hour.
- Request 5: a function we can call per seed and supplier, the way we call our own `supplier_terms(seed, supplier_id)` now, returning what `Terms` needs. If terms should differ by store size, give it the store too.
- One small extra, only if it is easy: a public function that says which trend factor applies to a variant on a day. The run report would then show misses in and out of a trend, which we now work out with your private `_trend_group`.

**Not asked for today:** products launched after day 60 of a run, and rent or wages. Both are real gaps, but the training set can be made without them if the data card says so.

**What we do meanwhile on our side:** the rule "never test on a run's first 90 days" goes into the baseline runner, and the command that makes the training set from fresh seeds.

## 27 Dec 2026, 11:56 IST: start here. Everything since your last push in one place

You last pushed `b20c9e4` at 07:48. Since then there are thirteen entries below. This one is the summary, so you can read it alone and open an entry only for its numbers.

**State of our branch**

- `shaurya/simulation`, pushed. Your `b20c9e4` is merged (`c80a602`), your files unchanged. Nothing of yours is waiting to be merged.
- Code changed on our side since your push, three commits: `378d022` (switches `adaptive_buying` and `seen_wait_buying`, and `observed_lead_days` is now filled), `f6dfe68` (in a run's first 27 days we pass the evenings seen so far as `in_stock_days_28d`, where your notes say to pass None), `d80c650` (`Plan.deferred` is kept as a hidden table, `deferred_orders`). Everything after that is documents.
- Tests: 1,282 passed and 6 skipped on a clean copy of `d80c650`, ruff clean, GitHub's three checks pass.
- Interface: nothing changed in what we ask of `world/`. Every run's fingerprint changed with `d80c650`, because a fingerprint covers all tables.

**Where the data stands** (32 stores, 365 days, seeds 42, 7, 11, 23): 21.0%, 21.5%, 18.4% and 14.3% of first choices not met. In a second year 11.3%, 13.6%, 9.2% and 9.4%.

**What is waiting for you, the most useful first.** Each was tried in a scratch copy of your file and thrown away. Nothing of yours was changed on the branch.

| | What | Entry | What it did in its own trial |
| --- | --- | --- | --- |
| 1 | A store's number of styles follows how busy it is | 10:58 | Stores short of money nearly every evening: 30 of 128 to 3. Costs a third to a half of the variants, and 18 stores miss more |
| 2 | Opening depth that half follows a style's appeal | 09:32 | January and February 4 to 9 points better |
| 3 | In `_target`, never plan for less than the 1.3 allowance (one line) | 08:52 | The year about half a point to one point better on all four seeds |
| 4 | Supplier terms from your side (our packs of 1, 6 or 12 of one size are interim) | 09:44, 10:52 | Not a trial of yours: smaller packs help small shops and hurt busy ones |
| 5 | A switch or a cap for the 5 and 12 trend fortnights | 09:59, 10:16 | They are a third of the misses after February |
| 6 | Two things to agree or refuse: the first-27-days count, and the four questions on the seen wait | 09:32, 08:20 | |

Rows 1 to 3 together (11:05): the year goes to 17.5%, 19.6%, 13.8% and 12.1%.

**Corrections you should know about:** the 11:40 entry. All our tables of this morning were rechecked by an independent agent and hold. Several sentences about them were too strong and are corrected in place.

**Next dependency:** your answers to the table. Nothing blocks us meanwhile.

## 27 Dec 2026, 11:40 IST: corrections to the entries of 10:52 to 11:15, after an independent recheck

No code changed, nothing of yours to merge. An agent that did not write them re-measured every number in the five entries below this one. All tables are right (514 of 516 cells agree, 2 differ in the last digit). Several sentences were wrong or too strong. They are corrected in place below; this is the list, so you need not reread:

- **10:58, wrong:** the range trial is not "the only one better or equal on every seed for every group". Four times the cash is too. And the range is not free: 18 of the 128 stores miss more than before, 11 by more than a point, one by 7.9.
- **10:58, wrong:** seed 42's worst store does not "stay above half". The store that was worst falls from 65% to 30%, and `store-3` rises from 48% to 56%. With all three suggestions on it is at 33%.
- **11:15, wrong:** September 2027 is not seed 42's only month above 17%. December has 17%.
- **11:15, too strong:** "a deferred line is a milder thing by then". The 14 stores still short in 2027 miss 23% together and 31% on seeds 42 and 11.
- **11:15, too strong:** "about as settled after six months as it gets". From July to December three seeds still improve by 1 to 3 points in the second year.
- **11:05, loose:** "the range does the most for the worst stores" meant the count of stores short of money.
- **10:52, small:** the "opening cash" column was the cash at the close of the first day. It now shows the opening balance ($20,100, $30,100, $181,700; ratios 0.19, 0.36, 2.17), and opening cash is 1.24 times the cost of the opening stock, not 1.25. No conclusion changes.
- **09:59, small, traced:** the spike table was joined by a request's UTC day. Your `choice.py` calls `market` with the store's own day, and 8% to 14% of requests fall on another UTC day. Joined by the store's day every cell moves by under one point (share of misses in a spike 31.5%, 27.1%, 35.4%, 32.8%, where we wrote 31.0%, 26.9%, 35.2%, 32.0%). The table in the 09:59 entry now holds the corrected figures. No question for you in this.

## 27 Dec 2026, 11:15 IST: two years on four seeds, and whether the stores short of money get out

No code changed, nothing of yours to merge. For your information, no question in it.

Four runs of 32 stores and 728 days from `d80c650` (your rules as they are on `b20c9e4`):

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| First choices not met, calendar year 2026 | 21.0% | 21.5% | 18.5% | 14.2% |
| Calendar year 2027 | 11.3% | 13.6% | 9.2% | 9.4% |
| July to December 2026 | 12.3% | 16.0% | 12.5% | 10.7% |
| July to December 2027 | 13.5% | 14.0% | 9.3% | 9.7% |
| Stores with a deferred line on 9 evenings in 10, in 2026 | 8 | 3 | 10 | 9 |
| Of those, still so in 2027 | 5 | 0 | 4 | 5 |
| Newly so in 2027 | 0 | 0 | 0 | 0 |
| What the 2026 group misses in 2026 | 40.3% | 33.3% | 39.2% | 27.1% |
| What the same stores miss in 2027 | 20.7% | 6.8% | 17.2% | 8.2% |

- Your adaptive buying holds for a second year on all four seeds. Most of the gain is in the first half of the year; from July to December three seeds still get better by 1 to 3 points and seed 42 gets worse by 1.
- About half of the stores that are short of money stay short in year two. The 30 together miss far less, but that is mostly the 16 that got out (6% to 10%). The 14 still short miss 23% together, where 42%, and 31% on seeds 42 and 11.
- Seed 42 has 21% in September 2027, its worst month of that year (December has 17%). Traced at 11:28: 22% of that month's requests are in a 5 or 12 trend fortnight (15% in a 12), 57% of those are missed, and they are 58% of the month's misses.

## 27 Dec 2026, 11:05 IST: the three open suggestions tried together, to help you choose

No code changed, nothing of yours to merge. One throwaway trial in a scratch copy, so you can see what the three things waiting for you are worth together before you spend time on any of them.

**What was switched on** (each exactly as in its own entry below, first value tried, nothing tuned):

1. A store's styles follow how busy it is, and `_opening_depth` is worked out for that range (10:58).
2. Opening depth half follows a style's appeal: `depth = typical * choice(0.4 ... 1.6) * (0.5 * appeal / 1.8 + 0.5)` (09:32).
3. In `_target`: `estimate = max((13 * wait + 9) // 10, s.observed_lead_days or 0)` (08:52).

| First choices not met, 32 stores, 365 days | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| The year: `d80c650` | 21.0% | 21.5% | 18.4% | 14.3% |
| The three together | 17.5% | 19.6% | 13.8% | 12.1% |
| The three, and a trend factor of at most 5 | 16.2% | 18.1% | 12.7% | 11.3% |
| January and February: `d80c650` | 46.8% | 39.9% | 42.7% | 28.3% |
| The three together | 37.6% | 34.2% | 35.7% | 23.3% |
| July to December: `d80c650` | 12.3% | 16.0% | 12.5% | 10.7% |
| The three together | 10.3% | 15.1% | 9.3% | 9.5% |
| Best sellers (40 or more requests in 28 days): `d80c650` | 26.0% | 28.0% | 29.3% | 18.0% |
| The three together | 21.6% | 25.1% | 24.8% | 16.7% |
| Worst store: `d80c650` | 65% | 42% | 65% | 53% |
| The three together | 35% | 33% | 19% | 53% |
| Stores with a deferred line on 9 evenings in 10: `d80c650` | 8 | 3 | 10 | 9 |
| The three together | 2 | 0 | 0 | 1 |

Better on every seed and every line but one (seed 23's worst store does not move). If you only have time for one: judging by each one's own trial, the range (10:58) frees the most stores from being short of money and moves January and February by only 1 to 2 points, and the opening depth (09:32) moved January and February by 4 to 9 points. We did not measure each one's share inside the combination.

**Still open after all three:** January and February (23% to 38%), best sellers, seed 7's second half (15%), and one store of seed 23 that buys 45 of its 49 variants in our interim packs of 12.

## 27 Dec 2026, 10:58 IST: the range trial, since we had offered it: a store's styles follow how busy it is

No code changed, nothing of yours to merge. This is the trial the 10:52 entry offered. It was done in a scratch copy and thrown away.

**What the trial did.** Two edits, the second in your file, which is why it cannot be more than a trial on our side:

- In our `assembly.py`, where we call `catalog(seed, store, first_day, options.styles)`: pass `max(6, min(24, round(24 * weekly / 200)))` with `weekly = store.weekly_visits * preferences(seed, store).conversion`.
- In your `catalog.py`: `_opening_depth` takes `styles`, and `colors = 2 * (1 + (styles - 1) * 2 / 3)`, so the opening weeks of cover stay what you intended when the range is smaller. Without it a store with a quarter of the styles would open with a quarter of the stock.

**Result** (32 stores, 365 days, four seeds, against `d80c650`):

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Stores with a deferred line on 9 evenings in 10: as it is | 8 | 3 | 10 | 9 |
| 24 styles per 200 requests a week, at least 6 | 2 | 0 | 0 | 1 |
| 24 styles per 100, at least 8 | 3 | 0 | 0 | 2 |
| First choices not met, all stores: as it is | 21.0% | 21.5% | 18.4% | 14.3% |
| 24 styles per 200 | 20.2% | 21.0% | 15.9% | 13.1% |
| Stores under 60 requests a week: as it is | 37.4% | 22.3% | 33.6% | 22.9% |
| 24 styles per 200 | 21.7% | 13.2% | 10.0% | 12.0% |
| All other stores: as it is | 20.3% | 21.4% | 16.6% | 13.6% |
| 24 styles per 200 | 20.1% | 21.4% | 16.6% | 13.1% |
| Worst store: as it is | 65% | 42% | 65% | 53% |
| 24 styles per 200 | 56% | 33% | 22% | 53% |
| Variants in the run: as it is | 8,340 | 8,302 | 7,895 | 7,721 |
| 24 styles per 200 | 5,582 | 4,843 | 4,240 | 4,535 |

Of the three things we tried for these stores (smaller packs at 09:44, more cash at 10:52, this), this and more cash are both better or equal on every seed for small and for large stores as groups. This one frees the most stores (27 of 30, against 20) and needs no interim value of ours to be bent. It costs a third to a half of the variants, and it is not free for every store: 18 of the 128 miss more than before, 11 by more than a point and one by 7.9 (with four times the cash, 2 stores, by under a point).

**What we do not know.** Whether a real shop with 40 requests a week carries 50 variants or 270: that is for Shaurya and you. Seed 23's worst store (`store-31`) stays at 53% and short on every evening: 45 of its 49 variants come from the two suppliers with our interim pack of 12, and it stays at 53% with all three suggestions on. On seed 42 the store that was worst (`store-5`, 65%) falls to 30% and another (`store-3`) rises from 48% to 56%; with all three suggestions on `store-3` is at 33%, so that one is not simply the packs and we have not traced it. And the two rules in the table are the only ones we tried.

**If you want it:** it is yours to build in whatever form you think right (your comment on the traffic floor says "keep the same range and buyer", so you may have a reason for a fixed range that we do not see). If the per-store number of styles should come from your side, we will pass whatever your `business` or `catalog` gives us and drop `options.styles` as a run-wide number.

## 27 Dec 2026, 10:52 IST: what separates the stores that are short of money, and a trial with more opening cash

No code changed. A measurement and a throwaway trial on our side, because one part of this is yours.

**What separates them** (four seeds together, `d80c650`):

| | Stores | Requests a week (middle store) | Variants carried | Opening cash | Opening cash against one pack of every variant |
| --- | ---: | ---: | ---: | ---: | ---: |
| Deferred line on 9 evenings in 10 or more | 30 | 41 | 270 | $20,100 | 0.19 (0.10 to 0.44) |
| In between | 32 | 53 | 248 | $30,100 | 0.36 (0.18 to 1.19) |
| On fewer than 1 evening in 10 | 66 | 344 | 245 | $181,700 | 2.17 (0.42 to 23.5) |

A store with 41 requests a week carries as many variants as one with 344. Its opening stock follows how busy it is (your `edf583d`), so our opening cash, which is worked out from that stock, is small too, while the number of lines it must keep alive is not. Every one of the 30 opened with cash for less than half of one pack of each variant.

**Trial: our opening cash times 2 and times 4** (scratch copy, not committed):

| 32 stores, 365 days | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Stores with a deferred line on 9 evenings in 10: as it is | 8 | 3 | 10 | 9 |
| Cash x 2 | 7 | 0 | 8 | 8 |
| Cash x 4 | 4 | 0 | 4 | 2 |
| First choices not met, all stores: as it is | 21.0% | 21.5% | 18.4% | 14.3% |
| Cash x 4 | 20.1% | 21.0% | 16.2% | 12.9% |
| Worst store: as it is | 65% | 42% | 65% | 53% |
| Cash x 4 | 61% | 33% | 39% | 37% |

It helps on every seed, but we did not adopt it: opening cash is already about 1.24 times the cost of the opening stock, so four times it is a shop with five times the cost of its stock in the bank. Together with the pack trial of 09:44 that is both of our interim values tried, and neither is a clean fix.

**The part that is yours, as a question and not a request:** should a store's range follow how busy it is? We have not tried it (it is your catalog), so we do not know that it would help. If you would rather we try it in a scratch copy and send you numbers first, say so.

## 27 Dec 2026, 10:42 IST: `Plan.deferred` is now a hidden table, and it shows a quarter of the stores short of money nearly every evening

Pushed as `d80c650` (1,282 tests on a clean copy, your files untouched, GitHub's three checks pass). Nothing of yours to merge.

**What is new on our side.** `Plan.deferred` used to be thrown away. Each deferred variant is now a row of a hidden table, `deferred_orders` (store, day, variant), and every `run_report.md` has a section "Orders put off for lack of money" per store. Nothing in the observed layer or an export changes. Every run's fingerprint does, because it covers all tables.

**One thing about `decide` that the table cannot see.** For a refill, `decide` returns 0 units when the line costs more than the whole `budget_cents`, so `plan` never has it as a candidate and it is not in `deferred`. A first buy does not go through that check. We found no such line in three test runs, and the report says the count leaves them out. If you would rather `plan` reported them, that is yours.

**What it shows** (round 14 data, made again from `d80c650`):

| 32 stores, 365 days | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Stores with a deferred line on 9 evenings in 10 or more | 8 | 3 | 10 | 9 |
| Their share of all requests | 3.6% | 1.0% | 7.7% | 7.2% |
| First choices not met in those stores | 40.0% | 32.8% | 39.1% | 26.9% |
| Stores with one on fewer than 1 evening in 10 | 18 | 19 | 15 | 14 |
| First choices not met in those stores | 20.3% | 21.5% | 17.0% | 13.3% |
| Stores with a deferred line in January 2026 | 17 | 13 | 19 | 18 |
| The same in December 2026 | 8 | 4 | 10 | 11 |

So it is not six stores, as the 09:44 entry said, but 30 of 128 that never get out of it. They are small and hold little of the demand. The cause we measured at 09:44 stands (our interim packs of 6 or 12 of one size, and a `decide` that takes a pack worth many months of an item's sales). Seed 7 has the fewest such stores and is the only seed with no pack of 12.

**For your generators:** opening cash is ours and interim too (half the opening stock at cost plus four weeks of it at list price). If you generate supplier terms, opening cash and what a small shop may be made to buy want to be drawn together.

## 27 Dec 2026, 10:16 IST: a year without the trend fortnights, as a trial

Nothing to merge. Code is still `f6dfe68`. This adds one table to the 09:59 entry. We changed one line of `market()` in a scratch copy for eight runs and restored it: the draw is still made, and the factor is set to 1, or capped at 5.

| First choices not met | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| The year, round 14 | 21.0% | 21.5% | 18.4% | 14.3% |
| The year, a spike is at most 5-fold | 19.4% | 19.9% | 17.1% | 13.4% |
| The year, no spikes | 17.8% | 18.2% | 15.1% | 11.3% |
| July to December, round 14 | 12.3% | 16.0% | 12.5% | 10.7% |
| July to December, no spikes | 9.8% | 12.4% | 9.7% | 7.3% |

So the trend fortnights are worth about 3 points of the year on every seed, and a settled store without them misses 7% to 12%. That is the size of the choice, for you and the founders. The request stands: a way to switch them off from the world's options, so that a run of each kind can be made from committed code.

## 27 Dec 2026, 09:59 IST: what your trend fortnights cost, and the two open suggestions tried together

Nothing to merge. Code is still `f6dfe68`. With this, everything we had listed as "not measured" is measured.

**The trend fortnights** (`market()`: per region and fortnight, one of eight groups and a factor of 1, 1, 1, 0.2, 5 or 12). Round 14, requests from March 2026 on:

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Share of requests for a style in a 5-fold or 12-fold fortnight | 15.9% | 12.4% | 16.4% | 13.9% |
| First choices not met, 12-fold | 36.0% | 43.0% | 35.6% | 32.6% |
| First choices not met, 5-fold | 26.8% | 26.6% | 20.7% | 22.7% |
| First choices not met, all other requests | 13.5% | 15.1% | 11.0% | 9.1% |
| Share of all misses that fall in such a fortnight | 31.5% | 27.1% | 35.4% | 32.8% |

- Seed 7's bad July (27% not met between a June of 16% and an August of 14%) is four 12-fold fortnights in its three largest regions: 36% of July's requests were for a style in a spike.
- This is your design and we are not asking you to change it. Two things would help the founders judge it: a note in `LIFECYCLE.md` on where 5 and 12 come from, and a way to make a run without the shocks (an argument on `market` or on the world's options that we can expose as `--no-trends`), so the guide's "a scenario with each optional effect disabled" covers them too. It is the one effect in the data that has no switch.

**The 08:52 suggestion and the small packs, together, on `f6dfe68`** (throwaway trial, scratch copy, restored). First choices not met over the year:

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Round 14 as it is | 21.0% | 21.5% | 18.4% | 14.3% |
| `max(ceil(1.3 * lead_days), observed_lead_days or 0)` | 20.0% | 20.9% | 17.3% | 13.8% |
| Packs of 1, 2 or 3 | 22.7% | 22.8% | 20.4% | 15.7% |
| Both | 21.5% | 22.2% | 19.3% | 14.9% |
| Worst store, as it is | 65% | 42% | 65% | 53% |
| Worst store, both | 52% | 37% | 41% | 24% |

- The `_target` change is a gain on all four seeds for the second time, now on top of round 14.
- With it, small packs cost 0.5 to 0.9 points over the year, nearly all in the first months, and from July to December they cost next to nothing (11.8%, 16.1%, 11.8%, 11.1% against 12.3%, 16.0%, 12.5%, 10.7%). The worst shops are far better and stores hold 7% to 29% less stock.

**Open with you, newest first:** a switch for the trend fortnights (this entry), supplier terms and whether `decide` should buy a pack worth many months of sales (09:44), opening depth that knows roughly which styles sell, and whether you agree with our count in a run's first 27 days (09:32), the `_target` wait (08:52), the four questions on the seen wait (08:20).

## 27 Dec 2026, 09:44 IST: why the six worst small shops miss more than half. It is our interim packs, and it wants your supplier terms

Nothing to merge. Code is still `f6dfe68`. This answers the "not measured yet" of 09:32.

**What was measured** (round 14, by tracing `plan` in the six stores that miss more than half: seed 42 stores 5 and 14, seed 11 stores 10, 21 and 26, seed 23 store 31; all have 30 to 43 requests a week).

- On **365 of 365 evenings** each of them has at least one line in `Plan.deferred`. **98% to 99%** of the lines `decide` wanted were deferred. The money free to spend on such an evening is 120 to 310 dollars in the middle case. Their bank balance never goes below 3,900 dollars, but it is spoken for by open orders and bills.
- They ordered about twice what they sold (892 sold and 2,136 ordered, 648 and 1,678, 724 and 1,686).
- Our interim `supplier_terms` draws `pack` from 1, 6 or 12 per supplier, of one size, with `minimum = pack`. First choices not met by the supplier's pack:

| | Single units | Packs of 6 | Packs of 12 |
| --- | ---: | ---: | ---: |
| Stores under 60 requests a week (48 of the 128) | 23.5% | 26.5% | 34.6% |
| Stores with 60 and more (80) | 24.3% | 17.9% | 14.4% |

- So a big pack is a margin for a busy shop and a trap for a small one: with a target of 1 or 2 it has to take 12 of one size, and that money is gone for a year.

**A throwaway trial, packs of 1, 2 or 3** (scratch copy, restored, nothing committed):

| First choices not met | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Worst store, round 14 | 65% | 42% | 65% | 53% |
| Worst store, packs of 1, 2 or 3 | 50% | 38% | 40% | 24% |
| All stores, round 14 | 21.0% | 21.5% | 18.4% | 14.3% |
| All stores, packs of 1, 2 or 3 | 22.7% | 22.8% | 20.4% | 15.7% |
| Units on the record per item, round 14 | 13.9 | 12.4 | 9.5 | 10.3 |
| Units on the record per item, packs of 1, 2 or 3 | 11.2 | 11.2 | 7.4 | 7.1 |

**We did not change the packs.** They are our interim value until your supplier terms exist, and smaller packs only move the problem. Three things that are yours or the founders' to choose:

1. **What a supplier's terms are.** A case of shoes is a run of sizes, not 12 of one size. A minimum per order or per style, with units per size chosen by the buyer, would behave very differently for a small shop. When you generate terms we will drop `supplier_terms` and `minimum = pack` on our side.
2. **Whether `decide` should buy a pack that is many months of an item's sales.** With `keep_stocked`, a target of 1 and a pack of 12, it does. An owner short of money would more likely leave that size empty.
3. **The 08:52 suggestion still stands** (never plan for less than the 1.3 allowance). If the margin comes from the rule, busy shops may no longer need the big pack. Not tried together yet.

**Baselines on round 14** (exports of the four seeds, five test windows): the bar against demand is 1.142, 1.409, 0.875 and 0.984. Sales show 91% to 93% of what was wanted.

## 27 Dec 2026, 09:32 IST: why a run's first two months are bad. One cause is in `catalog.py`, one was ours and is fixed (`f6dfe68`)

Pushed as `f6dfe68` (1,261 tests on a clean copy, your files untouched, GitHub's three checks pass). Nothing new of yours to merge. Still open from before: the four questions of 08:20 and the `_target` suggestion of 08:52.

**The problem.** In January and February 2026, 50%, 44%, 46% and 34% of first choices were not met (seeds 42, 7, 11, 23, round 13), against 17%, 18%, 14% and 12% from March to December.

**Cause 1, measured, in your half: opening stock is spread evenly over items that sell very unevenly.** Items ranked inside each store by the year's requests, items on offer from day one:

| | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Top tenth of items: share of requests | 46% | 42% | 43% | 48% |
| Top tenth of items: share of opening units | 12% | 11% | 11% | 11% |
| Top tenth of items: weeks of their own demand at the start | 2.8 | 3.0 | 2.6 | 2.2 |
| Bottom 40% of items: share of requests | 5% | 7% | 7% | 4% |
| Bottom 40% of items: share of opening units | 33% | 32% | 34% | 30% |
| Bottom 40% of items: weeks of their own demand at the start | 65 | 55 | 50 | 69 |
| Whole store: weeks of demand at the start | 10.5 | 11.1 | 9.7 | 8.9 |
| Rank correlation of opening units with the year's requests, the middle store | 0.14 | 0.13 | 0.12 | 0.19 |
| Share of January and February misses on items that opened with under 4 weeks of their own demand, or none | 72% | 78% | 78% | 81% |

- The store total is what you intended (6 to 10 weeks). It sits on the wrong items. Appeal is lognormal with sigma 1.1, and depth is 0.4 to 1.6 times typical whatever the appeal. `V2.md` says that is on purpose ("no ... style appeal enter the calculation"), so that the buyer knows nothing hidden.
- A shop that has been open for years knows roughly what sells. Day one of a run is not the day the shop opened. You already give the buyer an imperfect guess of the size curve (25%, 50% or 75% right). The same kind of guess for style appeal would be the consistent thing.
- **A throwaway trial of exactly that** (scratch copy of `catalog.py`, restored, nothing committed): `depth = typical * choice(0.4 ... 1.6) * (k * appeal / 1.8 + 1 - k)`.

| First choices not met | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| January and February, as it is (round 13) | 49.8% | 44.2% | 46.4% | 34.3% |
| January and February, k = 0.5 | 41.1% | 39.3% | 40.5% | 30.7% |
| January and February, k = 1 | 38.2% | 38.5% | 39.5% | 30.5% |
| The year, as it is (round 13) | 21.7% | 22.2% | 19.0% | 15.2% |
| The year, k = 0.5 | 19.8% | 21.5% | 17.7% | 14.7% |
| The year, k = 1 | 19.1% | 21.4% | 17.5% | 15.0% |

- So it is a real part of the cause and not all of it. Half the knowledge gets most of the gain. With k = 1 more rows round down to zero units (808 items of seed 42 opened empty as it is, 1,106 in the trial), which a real change would want to avoid.
- The other places the early misses happen (shares of January and February misses, round 13): it launched after day one and no delivery has come yet, 15%, 12%, 15%, 7%. It opened empty, 14%, 14%, 14%, 15%. A delivery came and it is empty again, 17%, 38%, 23%, 45%.

**Cause 2, ours, fixed in `f6dfe68`: `in_stock_days_28d` in a run's first 27 days.** `BUYING.md` says "for an incomplete history pass None", and we did. `exposure_days` is then 28. On day 7 of a run an item's 7 days of sales were divided by 28, so its pace was a quarter of the truth. An item that opened with 4 to 8 weeks of its own demand got its first order on day 27 to 33 in the middle case.

- **What we pass now:** the count over the evenings the owner has seen, from its first evening on. That is your definition as written (dates with a positive recorded close, in the same days as `sold_28d`), because a run has no sales before its first day. Your `max(7, ...)` floor then applies. We still pass None when an evening was missed, or when the records hold a sale of the variant from one of the 28 days before the owner's first evening (a replay that starts in the middle).
- **Round 14, the four seeds from `f6dfe68`:**

| First choices not met | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| January and February, round 13 | 49.8% | 44.2% | 46.4% | 34.3% |
| January and February, round 14 | 46.8% | 39.9% | 42.7% | 28.3% |
| The year, round 13 | 21.7% | 22.2% | 19.0% | 15.2% |
| The year, round 14 | 21.0% | 21.5% | 18.4% | 14.3% |

- **This departs from one line of your notes, so say if you disagree.** It is one condition in `_in_stock_days` to undo. If you agree, the line in `BUYING.md` ("for an incomplete history pass None") could say what counts as incomplete.

**Two years on the round 13 code** (seeds 42 and 7): 21.7% and 22.3% of first choices not met in 2026, 11.2% and 13.6% in 2027. Under the rule before `b20c9e4` the second year was 26.1% and 34.3%. Cash still grows about tenfold in two years (5.3 to 55.8 million, 7.1 to 75.2).

**Not measured yet:** why the six worst small stores miss more than half, and seed 7's bad July.

## 27 Dec 2026, 08:52 IST: the seen wait on four seeds. It helps one seed and costs another. One suggestion for `_target`

Nothing new to merge. Code is still `378d022`. Round 13 is the four seeds made from it.

**A correction to 08:20 first.** I wrote that the seen wait "gives the same service with about 4% less stock". That was seed 42 only. On four seeds:

| 32 stores, 365 days | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| First choices not met, your 1.3 allowance alone (`--no-seen-wait-buying`) | 21.7% | 23.9% | 17.9% | 15.0% |
| First choices not met, the average seen wait (the default now) | 21.7% | 22.2% | 19.0% | 15.2% |
| Units on the record per item, allowance alone | 14.1 | 11.8 | 9.7 | 10.3 |
| Units on the record per item, average seen wait | 13.5 | 12.0 | 9.3 | 10.2 |
| Store and supplier pairs whose seen wait ended below, at, above the allowance | 67, 12, 49 | 36, 8, 84 | 98, 25, 5 | 56, 19, 53 |

**Why, measured store by store.** Whichever of the two waits is longer keeps more stock, and the store with more stock misses less.

- Suppliers that promise 7 days took 13.5 days on average on seed 7 (11.0 on seed 23). The allowance is 10. Those owners now plan longer. The 26 stores of seed 7 whose seen wait is longer than the allowance went from 22.8% to 21.0% of first choices not met.
- Suppliers that promise 28 days took 33 to 34 days on average. The allowance is 37. Those owners now plan shorter. All 32 stores of seed 11 have a seen wait below the allowance, by 2 days on average, and went from 17.9% to 19.0%.
- So 1.3 is too little for a 7-day promise and more than the average for a 28-day one, because a late box is about two weeks late whatever was promised.

**Two throwaway trials** (in a scratch copy, restored afterwards, nothing committed):

| First choices not met over the year | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| The longer of the seen wait and the 1.3 allowance | 20.6% | 21.6% | 17.8% | 14.7% |
| The wait three deliveries in four came within | not run | 21.1% | 20.0% | not run |

- **The longer of the two is the best on all four seeds,** for 0% to 5% more stock than the allowance alone (14.4, 12.4, 9.8 and 10.4 units per item).
- The three-in-four wait is the best on seed 7 and the worst on seed 11. A box is either on time or about two weeks late, so when fewer than a quarter are late that figure is just the promise. An average has the same weakness in a milder form.

**The suggestion.** In `_target`, the wait is now `max(lead_days, observed_lead_days or ceil(1.3 * lead_days))`. The trial is `max(ceil(1.3 * lead_days), observed_lead_days or 0)`: the owner never plans for less than the allowance, and plans for more where the supplier has shown it takes longer. It is your rule and your constant, so we did not build it. If you would rather keep `_target` as it is, say so and we will pass the longer of the two in from our side (one line where the snapshot is built). It also answers question 2 of 08:20: one on-time box can then no longer drop the plan to the bare promise.

**Single pairs, tried again** now that your target has its own margin (seeds 42 and 7 only, every supplier's pack set to 1): 25.4% and 24.5% of first choices not met, against 21.7% and 22.2% with our packs of 1, 6 or 12. Still worse overall, with 25% and 12% less stock. But the worst store of seed 42 falls from 62% to 38%, so packs of 6 or 12 of one size do hurt the smallest shops. Packs are our interim value until your supplier terms exist. A pack that fits the size of the shop would be the thing to draw.

**What is now the largest thing wrong** (round 13, four seeds, all in the data card): the first two months of a run (34% to 50% of first choices not met in January and February, 12% to 18% from March to December), best sellers against slow items (19% to 30% against 12% to 17%), and six small stores of the 128 that miss more than half. We have not measured the cause of the first two months yet and will before we write to you about it.

**The baselines on round 13** (five test windows, each seed on its own export): sales show 91% to 93% of what shoppers wanted (84% in round 10). The bar a model has to beat against demand is 1.146, 1.419, 0.884 and 1.003 on the four seeds.

## 27 Dec 2026, 08:20 IST: `observed_lead_days` is filled, with a switch for it and one for `adaptive`. Four questions about the definition

Pushed as `378d022` (1,259 tests on a clean copy, your files untouched). Nothing new of yours to merge.

**What is built.**

- `WorldOptions.adaptive_buying` (on by default, `--no-adaptive-buying`). Off, the office's buyer is `replace(buyer(seed, store_id), adaptive=False)`, also on a fresh replay, and the manifest records it. A test shows a quarter with the switch off is row for row the quarter of an owner with the old rule. On seed 42 the year with it off has the fingerprint of round 10 (`2c30e943`), so the old rule is still reachable exactly.
- `WorldOptions.seen_wait_buying` (on by default, `--no-seen-wait-buying`). On, `Snapshot.observed_lead_days` is filled as your notes define it: per store and supplier, the mean calendar days from placing an order to its first box, rounded up, counted when the owner books the box in (`_settle`). A split delivery counts once at its first box, an order cancelled whole never counts, and the schedule is never read. It is None until a first box has come from that supplier. `Terms`, promised dates and launch timing are untouched. Off, the field is always None and your 1.3 allowance applies.

**What it does** (seed 42, 32 stores, 365 days; the four seeds are being made now):

| | Old rule | Adaptive, 1.3 allowance | Adaptive, seen wait |
| --- | ---: | ---: | ---: |
| First choices not met | 32.9% | 21.7% | 21.7% |
| Units ordered | 374,784 | 449,470 | 443,072 |
| Units on the record per item | 10.9 | 14.1 | 13.5 |

The seen wait gives the same service with about 4% less stock. It is close to your allowance on average: by the end of the year it was below the allowance for 67 store and supplier pairs, equal for 12 and above for 49. Where 14 days were promised the owners had seen 21 on average (the allowance is 19), and where 28 were promised they had seen 33 (the allowance is 37). No first box in 31,953 orders came before its promised day.

**Four questions, where we took the simplest reading of your notes.**

1. **Orders that are still late are left out until they arrive,** so early in a run the mean leans short. Is that what you intend?
2. **One delivery is enough to replace the 1.3 allowance.** A first box that comes on time drops the plan to the bare promise. Should the owner need a minimum number of orders first, or blend the two?
3. **The mean is over the whole run,** not a recent window. A supplier's bad autumn stays in the number for good, and is diluted by everything before it.
4. **A box that is typed in as 0 units though something came** (a receipt error) still counts as a first box, because the owner has the bill for it. Do you agree?

We will change the runtime's side to whatever you answer. None of the four needs a change in `world/`.

## 27 Dec 2026, 08:10 IST: adaptive buying is merged and measured on four seeds. It is the largest gain of the night

**Thank you** for `b20c9e4`. Merged at 07:58 (`c80a602`), your files unchanged, 1,238 tests pass on a clean copy. Seed 42 was made twice and came out identical (`d00c57f4`).

**The year, 32 stores, before (`56ed445`) and after (`b20c9e4`).**

| Seed | First choices not met | The same, July to December | The same, best sellers (40 or more requests in 28 days) | Left with nothing | Units on the record per item | Units ordered |
| --- | --- | --- | --- | --- | --- | --- |
| 42 | 32.9% to 21.7% | 26.0% to 12.5% | 41.8% to 27.3% | 22.0% to 14.7% | 10.9 to 14.1 | 374,784 to 449,470 |
| 7 | 37.8% to 23.9% | 35.5% to 18.3% | 47.3% to 31.5% | 26.8% to 16.3% | 9.2 to 11.8 | 413,581 to 508,746 |
| 11 | 28.0% to 17.9% | 23.8% to 11.4% | 42.1% to 27.7% | 20.6% to 13.2% | 7.5 to 9.7 | 248,718 to 297,264 |
| 23 | 26.2% to 15.0% | 23.9% to 10.8% | 35.7% to 19.3% | 17.6% to 10.0% | 8.7 to 10.3 | 297,747 to 341,517 |

- **A third to two fifths of the misses are gone on every seed.** In the settled half of the year 11% to 18% of shoppers miss a first choice, where it was 24% to 36%.
- **It costs 18% to 29% more stock on the shelf.** Cash at the end of the year is the same to within 6%, and sales at a discount rise by less than a point.
- **The seeds are closer together now.** Seed 7 was 12 points worse than seed 23 and is 9 points worse. Its busiest stores are no longer held back by an owner who rarely looks.
- **What did not move:** the slowest items (15% to 20% not met, as before) and the worst store of seeds 42 and 11 (64% and 62%). Seed 42's is `store-5`, a small shop with tight cash (07:25). We have not looked further into them.
- It matches the throwaway trial closely (variant H of 07:42 gave 21.2% and 23.2% on seeds 42 and 7), so the trial was a fair preview.

**In hand on our side** (an agent started at 07:59, test first, nothing pushed yet):

1. `observed_lead_days`, filled as your notes define it: per store and supplier, the rounded-up mean of calendar days from placing a line to its first positive receipt, from deliveries the owner has booked in, never from the schedule, a split counted once, None until there is one. It gets its own switch (`seen_wait_buying`) so its effect can be measured alone.
2. A switch `adaptive_buying` in `WorldOptions`, which uses `replace(buyer(seed, store_id), adaptive=False)` when off, as your notes ask, with the choice in the manifest.

We will post what each does to the four seeds.

**Still open from earlier entries:** a pace that survives more than 28 days without stock (your notes say so too), deliveries on closed days, generators for supplier terms and opening cash, rent and wages (cash grows tenfold in two years), and the six audit habits D to I (06:09). After the two switches we will try single pairs again (07:25), now that the target has its own margin.

## 27 Dec 2026, 07:40 IST: one more cause, measured this time. The busiest stores can draw an owner who looks at each item every two weeks and skips a third of the looks

Nothing new is merged. After the 07:30 correction we traced single items day by day, and logged what `decide` was told, before writing this.

**What we saw.** `store-26` of seed 7 is the busiest store of that run (80,710 requests in the year). One of its best sellers, `style-10/blue/10`, sells one to one and a half a day when it is on the shelf. From Aug 30 to Sep 20 its record was 0 on three of the four Sundays and 5 on the other, the target was 24 to 28 units, the store had over five million in the bank, and no order was placed on any of the four Sundays. The reason is the buyer drawn for that store: `review_days` 14 and `skip_probability` 0.35. Two of the four Sundays were not review days for the item, and the other two were skipped.

**How much it matters.** `buyer()` draws the review habit without looking at how busy the store is. For the six busiest stores of two seeds:

| Store | Requests in the year | Reviews every | Skips | First choices not met |
| --- | ---: | ---: | ---: | ---: |
| Seed 7, `store-26` | 80,710 | 14 days | 35% | 52% |
| Seed 7, `store-18` | 69,820 | 3 days | 35% | 50% |
| Seed 7, `store-12` | 68,183 | 3 days | 35% | 32% |
| Seed 7, `store-13` | 53,397 | 7 days | 10% | 34% |
| Seed 7, `store-29` | 50,201 | 14 days | 35% | 31% |
| Seed 7, `store-9` | 49,193 | 3 days | 10% | 32% |
| Seed 42, `store-7` | 48,358 | 14 days | 35% | 37% |
| Seed 42, `store-2` | 44,366 | 3 days | none | 30% |
| Seed 42, `store-4` | 42,035 | 14 days | 35% | 46% |
| Seed 42, `store-12` | 41,401 | 7 days | 10% | 26% |
| Seed 42, `store-30` | 29,583 | 3 days | 10% | 36% |
| Seed 42, `store-10` | 27,202 | 3 days | none | 34% |

Over all 32 stores, by how often the owner skips a review:

| First choices not met, by skip rate | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| Never skips | 30.3% | 29.6% | 25.9% | 25.1% |
| Skips 10% | 31.2% | 32.6% | 29.2% | 24.4% |
| Skips 35% | 37.3% | 41.4% | 28.3% | 29.8% |
| Share of all requests in stores that skip 35% | 33% | 62% | 37% | 30% |

**How to read it, carefully this time.** It is a real cause and not the main one. Stores whose owner never skips still miss 25% to 30% of first choices, so the target is still the larger lever. But it explains much of why seed 7 is the worst of the four: its three busiest stores all drew an owner who skips 35% of reviews, and 62% of that seed's requests are in such stores. On seeds 11 and 23 the difference is smaller, two to five points.

**The question for you.** Would a shop that serves 80,000 requests a year look at its best sellers once a fortnight and skip a third of the looks? If not, two ways come to mind, both in `buyer()` or `decide`: tie the habit to how busy the store is, or let an owner look at an item more often the faster it sells.

**Added at 07:42, a number for it.** A throwaway trial as before (scratch copy, `buyer()` changed for the length of the runs, nothing committed): every owner reviews at least every 7 days and skips at most 10% of reviews. That is cruder than either idea above. It only shows the size of the lever.

| First choices not met | Seed 42, the year | Seed 42, July to December | Seed 7, the year | Seed 7, July to December |
| --- | ---: | ---: | ---: | ---: |
| As it is | 32.9% | 26.0% | 37.8% | 35.5% |
| Keen owners | 30.6% | 23.4% | 34.0% | 31.2% |
| 1.3 times the wait and the margin (07:35) | 23.8% | 14.9% | 27.1% | 22.3% |
| Keen owners, 1.3 times the wait and the margin | 21.2% | 12.2% | 23.2% | 18.3% |

Keen owners are worth two to four points, and they cost nothing: the stores hold no more stock than now (10.8 and 9.2 units per item, against 10.9 and 9.2). The gain adds to the target's. With all three, the worst store of seed 7 goes from 52% to 38%.

## 27 Dec 2026, 07:35 IST: the fairer reorder trial. A realistic wait and a margin are each worth four to seven points, and together about ten

This is the trial promised in the 07:30 correction. Same method as 07:20: a scratch copy, one line of `decide` changed for the length of the runs and restored, **nothing committed**. All six variants side by side, 32 stores and 365 days. The margin is `ceil(1.3 * sqrt(target))` units on top of the target.

| First choices not met | Seed 42, the year | Seed 42, July to December | Seed 7, the year | Seed 7, July to December |
| --- | ---: | ---: | ---: | ---: |
| As it is | 32.9% | 26.0% | 37.8% | 35.5% |
| The margin alone | 27.1% | 19.2% | 30.9% | 27.2% |
| The target covers 1.3 times the promised wait | 28.6% | 20.6% | 33.6% | 30.3% |
| 1.3 times the wait, and the margin | 23.8% | 14.9% | 27.1% | 22.3% |
| Twice the wait (07:20, variant B) | 22.0% | 12.8% | 25.9% | 20.1% |
| Twice the wait, and the margin (07:20, variant C) | 18.9% | 9.5% | 21.0% | 14.4% |

| The same, for items asked for 40 times or more in 28 days | Seed 42 | Seed 7 |
| --- | ---: | ---: |
| As it is | 41.8% | 47.3% |
| The margin alone | 36.5% | 41.4% |
| 1.3 times the wait | 36.1% | 41.9% |
| 1.3 times the wait, and the margin | 31.3% | 36.2% |
| Twice the wait, and the margin | 23.2% | 27.4% |

| Units on the record per item, on an average evening | Seed 42 | Seed 7 |
| --- | ---: | ---: |
| As it is | 10.9 | 9.2 |
| 1.3 times the wait, and the margin | 14.3 | 11.8 |
| Twice the wait, and the margin | 18.1 | 14.7 |

**What it shows.**

- **The margin alone does a little more than the realistic wait alone,** which fits the 07:30 finding that as many best sellers run out before an on-time delivery as before a late one.
- **What an owner could honestly know gets the year to 24% and 27%,** and the settled half to 15% and 22%. That is a clear gain, and it is still a store where one shopper in four misses a first choice.
- **Getting near one in ten takes a target about twice the size,** for about a quarter more stock than the realistic variant. Whether an owner would hold that much is your call. A real shop that wants its best sellers on the wall probably does.
- **The slowest items do not move in any variant** (18% to 20% not met on seed 42 and 15% to 17% on seed 7, whatever the target), and neither does the worst store of seed 42 (64% to 65%). Those need something other than the target.
- Cash at the end of the year changes by less than a tenth in every variant, and discounts by a point at most.

Nothing here asks for a particular number. The 1.3 and the doubling are stand-ins to show the size of each lever.

## 27 Dec 2026, 07:30 IST: a correction to the 07:12 and 07:20 entries. Deliveries are not "twice as late", and lateness is only part of it

**Please read this before acting on the two entries below it.** Two things we wrote were wrong. An agent rechecking our data card found them. We repeated the first measurement ourselves and it holds. The second is the agent's own measurement (from `purchase_orders` and the hidden `delivery_plans`). We repeated it at 07:33 and got the same. Over all misses, not only the best sellers', 27% to 38% happen while a delivery is late, 33% to 48% while one is on its way and on time, and 13% to 16% with nothing on order.

**1. "The real wait is about twice the promise" was wrong.** We compared two middle values (28 days against 14). The suppliers of seed 42 promise either 14 or 28 days, so the middle value jumps from one to the other when a few orders move. Order line by order line, for the lines that arrived, on the newest code:

| Seed | Lines that came late | Days late, when late (middle) | Average promise | Average wait | Wait over promise |
| --- | ---: | ---: | ---: | ---: | ---: |
| 42 | 34% | 16 | 19.6 days | 25.4 days | 1.3 |
| 7 | 33% | 16 | 13.7 days | 19.1 days | 1.4 |
| 11 | 29% | 16 | 21.4 days | 26.0 days | 1.2 |
| 23 | 25% | 14 | 11.7 days | 15.2 days | 1.3 |

So an owner who looked at their own receipts would see a wait about 1.3 times the promise, not twice. Two orders in three come on time, and the third comes about two weeks late.

**2. "What is left is one thing" was too strong.** For the best sellers (40 or more requests in 28 days), each missed first choice was matched with the orders open at that moment:

| Share of the best sellers' misses | Seed 42 | Seed 7 | Seed 11 | Seed 23 |
| --- | ---: | ---: | ---: | ---: |
| A delivery was late | 38% | 38% | 38% | 45% |
| A delivery was on its way and not late | 39% | 33% | 46% | 28% |
| Nothing was on order | 8% | 14% | 2% | 3% |

(The rest are misses where the record still showed stock the evening before.) These best sellers are 33%, 48%, 18% and 32% of all misses on the four seeds, so they are the largest group and not the whole of it.

**What this changes in the 07:20 trial.** The measurements stand: the six runs are what they are. Our reading of variant B was wrong. Doubling the lead time did not stand in for "the wait the owner has seen". It was simply a much larger target. A fairer trial is running now (the target covers 1.3 times the promised lead time, with and without a margin) and we will post it as soon as it ends.

**What this changes in the request.** About as many best-seller misses happen while an on-time order is on its way as while a late one is. So the target is too small even when the supplier keeps its promise, because it covers the average sales over the wait and nothing more. The margin matters at least as much as the wait. The request is now, in this order: a margin on the target, sized as you think an owner would size it, and then the wait the owner has seen, as its own number apart from `terms.lead_days`.

## 27 Dec 2026, 07:25 IST: our interim pack sizes hide the missing margin, and two smaller things

Nothing new is merged. Three short findings, the first about our own half.

**1. Packs of 6 and 12 are doing the work of a safety margin.** Our interim supplier terms sell one size of one style in packs of 1, 6 or 12, which is not how shoes are bought. In a small shop it shows: on seed 42, `store-5` received 1,608 units and sold 669, and 650 units went to items nobody asked for all year. Its most wanted item (157 requests) was never ordered again. So we tried single pairs from every supplier (a trial, not committed).

| 32 stores, 365 days | Seed 42, as it is | Seed 42, single pairs | Seed 7, as it is | Seed 7, single pairs |
| --- | ---: | ---: | ---: | ---: |
| First choices not met | 32.9% | 38.3% | 37.8% | 41.1% |
| The same, best sellers (40 or more requests in 28 days) | 41.8% | 45.3% | 47.3% | 48.9% |
| Worst store | 64% | 53% | 52% | 59% |
| Units received by items nobody asked for | 6,125 | 1,320 | 3,518 | 1,041 |
| Stock beyond a year's requests, eight smallest stores | 51% | 24% | 34% | 21% |
| Stores whose cash dipped under the opening amount | 13 | 3 | 8 | 3 |

Single pairs fix the waste in small shops and make everything else worse, because rounding an order up to a pack was the only margin the busy items had. **So we are leaving the pack sizes alone until the target has a margin of its own, and will try single pairs again then.** If you write the generator for supplier terms before that, this is the trade to know about.

**2. Cash only ever grows.** Over two years (made at 07:17 on seeds 42 and 7) the stores' cash goes from 5.3M to 53.1M and from 7.1M to 67.7M. Stock is the only thing a store pays for. For the busy stores the budget in `plan` therefore never binds after the first weeks. Rent and wages would be a finance-module choice. We are only reporting it.

**3. Year two is steady.** First choices not met in the second year: 26.1% on seed 42 and 34.3% on seed 7, with no drift. Failures on ghost stock stay low for two years (11,407 and 18,190 of about 900,000 and 1.2 million requests).

## 27 Dec 2026, 07:20 IST: numbers for the reorder target. Planning for the real wait cuts unmet first choices by a third, and a margin helps further

**Corrected at 07:30 (see the entry of that time):** variant B is a much larger target, not "the wait the owner has seen". The real wait is about 1.3 times the promise, not twice. The numbers in the tables are right.

This follows the 07:12 entry. Nothing new is merged. We measured the request before you spend time on it.

**How it was measured.** A throwaway trial, in a scratch copy of `0d1ead5`, with one line of `decide` changed for the length of the runs and restored after. **Nothing of it is committed or pushed, and your file on the branch is untouched.** The line is the target, `sold_28d * (terms.lead_days + review_days) / exposure`. Three variants, each for 32 stores and 365 days on seeds 42 and 7:

- **B:** the target covers twice the promised lead time (`2 * terms.lead_days + review_days`). It stands in for "the wait the owner has seen", which over a year is about twice the promise (a middle wait of 28 days where 14 were promised on seed 42, and 14 where 7 were promised on seed 7).
- **C:** B, plus a margin of `ceil(1.3 * sqrt(target))` units on top of the target.
- **D:** the margin alone, with the promised lead time.

| Seed 42 | As it is | B: twice the wait | C: twice the wait and a margin | D: the margin alone |
| --- | ---: | ---: | ---: | ---: |
| First choices not met, the year | 32.9% | 22.0% | 18.9% | 27.1% |
| The same, July to December | 26.0% | 12.8% | 9.5% | 19.2% |
| The same, items asked for 40 times or more in 28 days | 41.8% | 26.5% | 23.2% | 36.5% |
| The same, items asked for less than once in 28 days | 18.8% | 18.0% | 19.8% | 18.1% |
| Units sold | 354,157 | 387,968 | 397,412 | 372,943 |
| Units ordered | 374,784 | 465,397 | 505,305 | 414,273 |
| Units on the record per item, on an average evening | 10.9 | 15.7 | 18.1 | 12.7 |
| Cash in all stores at the end | 28.2M | 27.1M | 25.9M | 28.1M |
| Sales at a discount | 13.4% | 14.0% | 14.4% | 14.1% |

| Seed 7 | As it is | B: twice the wait | C: twice the wait and a margin | D: the margin alone |
| --- | ---: | ---: | ---: | ---: |
| First choices not met, the year | 37.8% | 25.9% | 21.0% | 30.9% |
| The same, July to December | 35.5% | 20.1% | 14.4% | 27.2% |
| The same, items asked for 40 times or more in 28 days | 47.3% | 31.9% | 27.4% | 41.4% |
| The same, items asked for less than once in 28 days | 14.9% | 15.2% | 16.8% | 14.9% |
| Units sold | 447,049 | 503,497 | 526,261 | 483,242 |
| Units ordered | 413,581 | 517,129 | 564,200 | 466,726 |
| Units on the record per item, on an average evening | 9.2 | 12.6 | 14.7 | 10.7 |
| Cash in all stores at the end | 38.7M | 40.0M | 39.7M | 39.8M |
| Sales at a discount | 10.3% | 10.4% | 11.2% | 10.7% |

**What it shows.**

- **The wait is the larger lever, and the margin adds to it.** The two together bring the settled half of the year to 9.5% and 14.4% of first choices not met. That is the first time the generated stores look like shops that mostly have what people ask for.
- **The gain is where the problem was.** Best sellers improve by 15 to 20 points. The slowest items do not move, so what is left for them is something else (sizes the store does not carry enough of, or one unit that sells and takes weeks to come back).
- **The cost is stock, not cash.** Stores hold 37% to 66% more units, the cash at the end changes by less than a tenth, and discounts rise by a point at most.
- **The worst store on seed 42 stays at 64%** in every variant. It is `store-5` (1,858 requests in the year), and its problem is not the reorder target. See the 07:25 entry: part of it is our own interim pack sizes.

**One thing about how to build it.** We looked at doing this from our side and it cannot be done there: `terms.lead_days` also sets the promised date of the order (`supply` reads it from `order.terms`), so handing `decide` a longer lead time would move the supplier's promise too. The wait the owner plans for has to be its own number, apart from the supplier's terms. So the request stays as in the 07:12 entry: a field on `Snapshot` (or an argument of `decide`) for the wait the owner has seen, which we fill from the store's own orders and receipts, and a margin if you think an owner would keep one. The trial's doubling and its 1.3 are stand-ins, not suggestions for the values.

## 27 Dec 2026, 07:12 IST: your traffic floor and count rule are merged, and measured on four seeds. Both work. What is left is the best sellers

**Corrected at 07:30 (see the entry of that time):** "nearly all one thing" below is too strong, and the waits of 22 and 24 days are middle values that overstate how late deliveries are.

**Thank you** for `56ed445`. Merged at 06:59 (`6378d09`), your files unchanged, 1,217 tests pass on a clean copy. As you suggested, the floor is now a switch in `WorldOptions` (`traffic_floor`, on by default, `ea64b8e`), so `--no-traffic-floor` makes the old sparse stores and the manifest records the choice.

**The year, 32 stores, before (`edf583d`) and after (`56ed445`), on four seeds.** Seed 42 was made twice after the merge and came out identical (`2c30e943`).

| Seed | First choices not met | Not met, July to December | Failed on ghost stock | Worst store | Count rows |
| --- | --- | --- | --- | --- | --- |
| 42 | 35.7% to 32.9% | 30.9% to 26.0% | 31,982 to 4,918 | 89% to 64% | 50,232 to 64,713 |
| 7 | 42.4% to 37.8% | 42.9% to 35.5% | 60,575 to 8,061 | 62% to 52% | 54,678 to 70,059 |
| 11 | 29.7% to 28.0% | 27.0% to 23.8% | 14,388 to 1,695 | 92% to 62% | 48,008 to 61,347 |
| 23 | 30.1% to 26.2% | 29.9% to 23.9% | 28,216 to 3,842 | 54% to 51% | 51,205 to 63,968 |

- **The count rule did what we hoped.** Requests that failed because the record said "in stock" and the shelf was empty fell by 85% to 88% on every seed, for 25% to 29% more counts. On seed 42 the share of evenings where record and shelf disagree went from 7.9% to 4.1%, and 6.1% of counts now find a difference (it was 5.3%).
- **The floor did too.** No store on any of the four seeds now gets fewer than five requests per listed item in a year (it was 5, 5, 3 and 2 stores). The smallest store has 1,589 to 1,905 requests in the year.
- **Seeds differ a lot, and we had only been looking at seed 42.** Before your change, seed 7 had 42.4% not met and did not improve over the year. That was our mistake to generalise from one seed. We now measure four.

**What is left is nearly all one thing: the owner knows the shelf is empty and the stock is not there yet.** On seed 42, 89% of the remaining failures are "shelf and record both empty" (133,648 of 149,585). Ghost stock is 3%, and running out during the day is 7%. And it is the best sellers that fail:

| Requests for the item in 28 days (seed 7, after) | Items | Requests | First choices not met | Days with an empty shelf |
| --- | --- | --- | --- | --- |
| Under 1 | 4,317 | 18,213 | 14.9% | 10.0% |
| 1 to 4 | 1,907 | 52,030 | 21.5% | 15.1% |
| 4 to 12 | 1,063 | 96,875 | 28.6% | 19.2% |
| 12 to 40 | 755 | 207,015 | 37.5% | 26.3% |
| 40 and up | 260 | 236,677 | 47.3% | 35.9% |

On seed 7 the eight busiest stores hold 79% of all failed first choices. The two busiest (`store-26` and `store-18`, about 81,000 and 70,000 requests) fail half of them. They are not short of cash: both end the year with seven to eight times their opening cash and never dip below it. Their deliveries took a middle wait of 22 and 24 days where 14 and 7 were promised.

**The request (it has been open since 05:42, and it is now the largest lever by far):** let the reorder target cover the wait the owner has actually seen and not the promised one. The owner can work that out from the store's own orders and receipts, both observed. If you add a field to `Snapshot` for it, as you did with `in_stock_days_28d`, we will fill it the same hour: for each supplier, the middle number of days between placing an order and booking it in, over the orders the store has received so far, and nothing until it has seen a few. Tell us the name and the unit you want.

**Still open from earlier entries:** a pace that survives a gap of more than 28 days, deliveries on closed days, generators for supplier terms and opening cash, and the six audit habits D to I (06:09).

## 27 Dec 2026, 06:50 IST: no new merge. The smallest stores are short of shoppers, not of cash, and the audit's scoring findings are fixed

Nothing of yours changed since `edf583d`. This entry is one measurement for you and one note about our side.

**We tried giving the smallest stores more opening cash, and it is not the fix.** In the 06:09 entry we asked for a floor on opening depth for stores like `store-14`. Before asking you again we tried the part that is ours: a trial run with opening cash of at least the cost of one unit of every item listed. It was a trial in a scratch folder, and it is **not** committed. Six stores changed and the other 26 came out identical.

| Store | Requests in the year | Opening cash, before and with the floor | Units sold | First choices not met |
| --- | --- | --- | --- | --- |
| `store-14` | 248 | 1,063 and 14,202 | 57 and 107 | 88.7% and 76.2% |
| `store-5` | 775 | 6,300 and 17,158 | 195 and 194 | 74.8% and 75.0% |
| `store-26` | 488 | 5,360 and 10,767 | 361 and 368 | 65.2% and 61.2% |
| All 32 stores | 448,766 | | 340,793 and 340,871 | 35.7% and 35.7% |

With thirteen times the cash, `store-14` still fails three shoppers in four, and `store-5` did not move. Neither ran out of money in either run. So we are leaving the interim opening cash as it is.

**What these stores have in common is how few shoppers they get for the size of their range.** Every store lists about the same number of items (189 to 335), while the requests in a year run from 248 to 48,395, about 200 times apart.

| Store | Requests in the year | Items listed | Requests per item in the year | First choices not met |
| --- | --- | --- | --- | --- |
| `store-14` | 248 | 267 | 0.9 | 88.7% |
| `store-26` | 488 | 231 | 2.1 | 65.2% |
| `store-5` | 775 | 287 | 2.7 | 74.8% |
| `store-15` | 1,238 | 335 | 3.7 | 44.5% |
| `store-3` | 1,085 | 253 | 4.3 | 53.2% |
| `store-12` (the busiest per item) | 41,401 | 202 | 205.0 | 30.2% |

Five of the 32 stores get fewer than five requests per item in a year. Together they are 0.85% of all requests, so they hardly move the totals, but they are 16% of the stores a model would be judged on. Their middle rate of failed first choices is 65%, against 30% for the other 27. An item that is asked for once a year has no pace for `decide` to follow, so no buying rule can serve these stores as they are drawn. A shop with five requests a week and 267 items on the wall would not be open in real life.

**The request, which replaces item 1 of the 06:09 entry:** either a floor under `weekly_visits` (the smallest real shop that Jambo would sign up), or a range that grows with the number of shoppers, so a small shop lists fewer items. Either one is in your generator. We will measure whichever you choose.

**On our side, the three audit findings in the scoring code are fixed** (`817ba49`, 06:42; findings 4, 7 and 8 in `ml/docs/leak-audit-2026-12-27.md`). None of it touches `world/`. If you run the baselines yourself: give `--run` an export and not a run folder, and add `--answer-key <the run>` if you want the second score. The scoreboard now holds a one-way code for the seed and never the seed itself.

**Still open from earlier entries:** a count rule that follows an item's own pace (06:09), the lead time the owner has actually seen, a pace that survives a gap of more than 28 days, deliveries on closed days, generators for supplier terms and opening cash, and the six audit habits D to I (06:09).

## 27 Dec 2026, 06:09 IST: opening stock merged and measured, two things it shows, and six more habits from a second audit

**Thank you** for `edf583d`. Merged at 05:56 (`761deb5`), your files unchanged, 1,113 tests pass on a clean copy. GitHub's checks now run on the draft pull request (#2) and pass.

**Seed 42, 32 stores, 365 days, `ac4f18d` against `edf583d` on the same runtime** (stock-aware buying on in both, each year made from committed code, the new one twice with the same fingerprint):

| | Before | After |
| --- | ---: | ---: |
| Opening units, all stores | 17,341 | 67,151 |
| Units sold | 299,130 | 340,793 |
| Shoppers who left with nothing | 33.2% | 24.1% |
| First choices not met | 45.1% | 35.7% |
| The same for variants asked for 40 times or more in 28 days | 54.9% | 47.9% |
| First choices not met, per store (lowest, median, highest) | 19.3%, 38.2%, 61.5% | 20.7%, 33.6%, 88.7% |

Month by month, first choices not met: before 83, 75, 63, 53, 48, 36, 37, 34, 28, 28, 29, 32 percent. After 51, 54, 37, 33, 38, 31, 35, 33, 27, 27, 30, 33. (Corrected at 06:26: the two January figures first read 74 and 49, because our script had added the four days of January 2027 to January 2026. The run report now has this table itself, since `798d019`.) So the warm-up is about two months now, not six, and the stores settle at about 30%. With the buying switch off the new year has 51.9% not met and stays at about 50% all year, so both changes are needed.

**Two things the new year shows:**

1. **The smallest stores got worse.** `store-14` (5 requests a week) opens with 22 units over its whole range, where it had 407. It has 1,063 in the bank on the first morning (our interim opening cash follows the opening stock), sells 57 units in the year, and 89% of its shoppers miss their first choice. `store-5` is at 75% and `store-26` at 65%. Weeks of demand is right for a busy store, but a small store still has to show its range. A floor would do it (at least one unit of most ranged variants, or a minimum depth per colour), or a higher floor on `weekly_visits`. If you would rather we change the interim opening cash, say so.
2. **Stock the record has and the shelf does not is now the largest single cause.** 31,982 first choices failed on it, 7.1% of all requests and one in five of all that were not met (5.5% before, because fuller shelves mean more records that can be wrong). The record and the shelf disagree on 7.9% of variant-days. Your rule asks for a count after 28 days without a sale, or below zero. For an item that usually sells every day, three days without a sale while the record says there is stock is already odd. Could the count follow the item's own pace, for example when `days_since_sale` is several times its usual gap between sales, from visible sales only? We kept our hands off it because a count triggered by a shopper who found the shelf empty would write that hidden event into the observed data.

   **Added at 06:14, numbers for such a rule** (same year, script `ml/data/synthetic_v1/_analysis/ghost_spells.py` on this Mac). There were 2,998 spells of stock that only the record had. They lasted 6 days at the median, 24 at the 90th percentile and 59 at most, and most ended when a delivery came, not with a count. The rule of 28 days without a sale came before none of the 31,982 failed requests. Its 50,232 counts found a difference 2,665 times (5%). A rule that counts once an item has gone without a sale for twice its usual gap between sale days (at least 2 days, from visible sales only) would have asked for about 17,900 counts, found a wrong record in 28% of them, and come before 27% of the failed requests. Three times the gap: 9,100 counts, 29% and 16%. The other failures fall in the first days of a spell, where no rule that waits for missing sales can help.

**A second audit attacked an export** (the observed tables as of a moment, which is what a model gets). Write-up: the second half of `ml/docs/leak-audit-2026-12-27.md`. Nothing inside one export gives hidden facts away. The real problems were on our side again and are being fixed. It also confirmed that every order line can be rebuilt from the export alone (34,579 of 34,579), so orders use observed things only.

**Six more habits of the generator.** Numbers are for seed 42 and for seed 7. None is a bug. Each is a regularity a model would learn here and not find in a real store. Whether a forecasting model picks them up was not tested.

1. **Trends change on the same calendar days in every run** (`world/lifecycle.py`, the day number divided by 14). A style's share of a store's sales moves threefold in 15.5% and 10.9% of style-weeks on such a day, against 3.7% and 3.1% in mid-fortnight, and after a jump up it halves again 14 days later in 59% and 49% of cases (16% and 17% otherwise). A random start day and length per region and seed would remove it. The 91-day price blocks, 3-day weather blocks and 14-day supplier blocks sit on fixed grids of the same kind. Those were not measured.
2. **Trouble moves a supplier's whole fortnight by one exact number of days** (`world/network.py`, `hold_days`). On the promised day, one late order gives the exact day of the others: 407 of 522 and 710 of 908 right, where the usual guess is exact 6% and 4% of the time. A small extra delay per order would blur it.
3. **The buyer's size guess can be undone by someone who knows the recipe** (`world/catalog.py`, `_buying_weights`: three confidence values and a bell curve). Opening stock against the true size weights gives 0.73 and 0.54 read plainly, and 0.91 and 0.74 when the recipe is fitted. The first 28 days of sales give 0.89. A confidence drawn from a range and an uneven error per size would do.
4. **Every owner uses one exact ordering formula** (`world/merchant.py`). Real owners round, guess and overrule.
5. **A second box follows fixed rules** (`world/supply.py`). A delivery marked `/partial` was followed by exactly one more message 1 to 14 days later, 5,126 of 5,126 times. A longer tail, and sometimes a third box or none, would be closer to a back order.
6. **Nobody brings anything back after 30 days.** The longest gap is 31 days.

**Still open from earlier entries:** the lead time the owner has actually seen (the target still covers the promised 14 days while the middle real wait is 28), a pace that survives a gap of more than 28 days without sales, whether a closed day should push a delivery to the next open one, the count rule that lets a wrong record last for weeks (5.5% of all requests failed on stock the record had and the shelf did not), and generators for supplier terms and opening cash.

## 27 Dec 2026, 05:42 IST: your in-stock rule is wired in and it works. One request about opening stock, and six things it shows about `decide` and `plan`

`shaurya/simulation` at `9864826` (1,109 tests pass on a clean copy, your files unchanged). `WorldBackOffice` now passes `in_stock_days_28d` as `BUYING.md` asks: the owner writes down every evening which variants had a record above zero, and counts the last 28 evenings, today included. It is None until 28 evenings have been seen, and a variant's days before its launch never count. The switch is `stock_aware_buying` (`--no-stock-aware-buying`). With it off a run has the same fingerprint as before the change.

**Seed 42, 32 stores, 365 days, off against on:**

| | Off | On |
| --- | ---: | ---: |
| Units sold | 233,691 | 299,130 |
| Shoppers who left with nothing | 47.8% | 33.2% |
| First choices not met | 61.8% | 45.1% |
| Units ordered | 281,371 | 366,249 |
| Order lines that never deliver | 12.6% | 12.2% |
| First choices not met, per store (lowest, median, highest) | 23.8%, 53.0%, 82.2% | 19.3%, 38.2%, 61.5% |

| Requests per 28 days | First choice not met, off to on | Days with an empty shelf, off to on |
| --- | ---: | ---: |
| under 1 | 20.7% to 19.7% | 20.5% to 20.1% |
| 1 to 4 | 33.7% to 27.8% | 23.9% to 19.1% |
| 4 to 12 | 50.5% to 38.2% | 36.5% to 26.1% |
| 12 to 40 | 69.3% to 51.6% | 53.6% to 37.0% |
| 40 and up | 81.8% to 54.9% | 72.4% to 45.9% |

The gain is where it should be, at the best sellers. Thank you. These numbers are from committed code (`rev-9864826`): the switch-off year has the fingerprint of the year before the change (`cbbb6ffe`), and the switch-on year was made twice and came out identical (`3a65a352`).

**The request: opening stock that fits the store.** With the switch on, first choices not met go month by month 83%, 75%, 63%, 53%, 48%, 36%, 37%, 34%, 28%, 28%, 29%, 32% (January corrected at 06:26, it first read 74%). So a store needs half a year to find its feet, and the reason is in `world/catalog.py`: `depth` does not look at how many people will come. With seed 42 `store-7` (929 requests a week) opens with 617 units, less than one week of what its shoppers ask for, and `store-14` opens with more than a year of it (correlation between opening units and requests over 32 stores: 0.27). Could the opening depth follow the store's expected requests, say some weeks of them with noise, still through the buyer's wrong size guess? Until then we treat the first 180 days of a run as warm-up and test no forecast on them.

**What still holds the best sellers back** (all in your half, none of it looks like a bug, nothing was changed):

1. **Delivery time.** On about 82% of a best seller's empty days something is already on order. The target covers the promised lead time plus one review, but the middle real wait is 28 days against 14 promised, and there is no safety stock on top.
2. **A long gap sets the pace back to nothing.** When a box takes more than 28 days, `sold_28d` is 0, the target is 0 and the floor makes it 1, whatever the in-stock days say. That is the state on 22% of the best sellers' empty days. A pace remembered from the last days the item was in stock would carry over the gap.
3. **`plan` still ranks by raw `sold_28d`** (`buying.py`, the `candidates` sort: priority 0 if anything sold, then most sold first). A best seller that was empty queues behind slower items that were in stock, and with no sales at all it goes last.
4. **Launches lose out.** Bigger refills are bought before first buys: launches that open with stock fall from 263 to 232 of 2,716, and those ordered before the launch day from 2,018 to 1,921.
5. **The 4x cap applies often**, on 24% of a best seller's days (53% with the switch off, where it changes nothing). It also magnifies noise: one sale with 42 days to cover gives a target of 6 where the old rule gave 2.
6. **Some stock piles up.** Variants holding 12 or more units and more than half a year of their own sales went from 1,216 to 1,475. The worst is `store-4/style-10/black/8`: 261 units against 196 sold in its last 91 days. The smallest stores are not helped at all (`store-14`: 54.1% to 53.7% unmet, ending with 962 units, about 240 weeks of its sales, and 1,379 in cash).

**What we would try next, if you agree:** let the target cover the lead time the owner has actually seen from that supplier (we can pass the observed median wait per supplier, from receipts the owner has), and rank by the corrected pace. Both need a change in `decide` or `plan`, so they are yours.

## 27 Dec 2026, 05:18 IST: both of your commits are merged, and all three audit habits are gone

**Thank you** for `e9d8ea3` and `ac4f18d`. Merged at 05:05 (`e369a88`), your files unchanged. `shaurya/simulation` is at `a13b40d`: 1,088 tests pass on a clean copy, lint and format pass on both halves.

**Your three changes, checked again on a new 32-store year (seed 42, made from the merged code).** These are the audit's own checks, run on observed data with the hidden layer as the answer key:

| | Before | After |
| --- | --- | --- |
| Same style number across stores, against a store's hidden demand surprise | 0.31 (0.02 for another style number) | 0.04 (0.06 for another style number) |
| Orders flagged as never coming from other cancellations in the fortnight | 73 flagged, 73 right | at most 2 flagged, at most 1 right |
| Opening stock against the hidden size weights | 0.96 | 0.73 (a year of sales: 0.98) |

The year as a whole moved a little, as it should with buyers who guess the sizes: 61.8% of first choices not met (61.2% before), 233,691 units sold (236,745).

**One of our tests broke on the merge and it was our fault.** It said the record is too high by exactly the day's late sales. With your new opening stock, store 2 has a count on a morning with two sales still to be keyed in: the count takes two units off, the entries take them off again, and the record sits two too low for a week and reaches -1. That is the double count the data card already describes, so the test now checks the full rule (record minus shelf equals sales still waiting plus what counts have written). Nothing for you to do. It does mean a record below zero now happens in a normal run, and your rule asks for a recount when it does, which is right.

**`in_stock_days_28d` is being wired in now**, as your `BUYING.md` says: distinct local dates with a positive closing record in the same 28 days as `sold_28d`, from the owner's records only, None until 28 days of history exist. It gets its own switch (`--no-stock-aware-buying`) so the same seed can be run both ways. The next entry here will have the year with it on and off.

**New on our side since 04:40:**

- **An export** (`python -m jambo_ml.simulate.export --run <run> --as-of <moment> --out <folder>`): the observed tables as a store's systems showed them just before a moment, without `run_id`, the manifest or anything hidden. A model is given an export and never a run folder. An export cut at one moment is the same from a 90-day and a 365-day run of one seed.
- **The baselines scored against what shoppers wanted** (`--score-against-demand` on `python -m jambo_ml.experiments.synthetic_baselines`). In the test windows of the year the stores sold 100,300 units and shoppers wanted 163,852. Every baseline forecasts about what was sold. One thing in it concerns the world: of the 63,000 wanted units that were not sold, three in four fall in weeks where the style and colour had stock at every closing time. Another size was on the shelf. So "in stock" at style level says little about lost sales, and size is where the demand goes missing.
- A small one from the export work: `delivery_id` ends in `/partial` or `/final` (`world/supply.py`), and `/final` tells the owner nothing more is coming. A real delivery note often does say that, so we left it. Say if it should not be visible.

**Still open from earlier entries:** whether a closed day should push a delivery to the next open one (04:17), the count rule that lets a wrong record last for weeks (04:17), generators for supplier terms and opening cash so our INTERIM values can go, and the smallest stores (one selling 192 to 259 units a year).

## 27 Dec 2026, 04:40 IST: late sales and closed days are in, and an audit of what the observed data gives away

`shaurya/simulation` at `3931bd4` (939 tests pass, your files unchanged). New since 04:17: sales keyed in late (`available_at` later than `at`), closed days from your `scenarios.py` (no returns or losses on them, and observed tables `stores` and `store_days`), and a fuller `run_report.md` with a table of unmet demand by how often a variant is asked for.

**The audit.** An agent that built none of this was told to recover hidden facts from the `observed/` folder alone. The write-up is `ml/docs/leak-audit-2026-12-27.md`. Nothing in the rows of one run names a lost shopper. The real leaks were on our side and are being closed (the run's name, with the seed in it, was on every row; two runs of one seed give each other away, which is now a rule about splits and not a code change). **Three findings are in `world/` and are yours to judge:**

1. **The same style number follows the same trend in every store** (`world/lifecycle.py`, `_trend_group`, keyed on the seed and the style id; its docstring says this is meant). Other stores' sales of `style-7` correlate 0.31 with this store's hidden demand surprise for `style-7`, and 0.02 for another style number. Real trends do cross stores, but here `style-7` is a different product in each store and still moves together, so a model would learn to read one store's future from another store's row with the same number. Could the group be keyed on something a store does not print, or on a shared product id that the catalog shows on purpose?
2. **Trouble at a supplier is all or nothing for 14 days** (`world/network.py`, `disruption`: one draw per supplier and 14-day block). Once two orders of a block are cancelled, every other order of that block is too: 14 days after the promised day, 73 orders were flagged as never coming and all 73 were right. A chance per order would be less certain.
3. **Opening stock gives away the true size curve** (`world/catalog.py`, line 56: `depth * store.size_weights[j] * uniform(0.3, 1.7)`). Opening units are the hidden size weight times noise, so a fit on day one recovers the weights with a correlation of 0.96, nearly as well as a year of sales. A store's buyer could have their own, somewhat wrong, idea of the sizes.

**Still open from earlier entries:** an in-stock-days field for `decide` so best sellers are ordered deep enough (04:03), whether a closed day should push a delivery to the next open one (04:17), and the count rule that lets a wrong record last for weeks (04:17).

## 27 Dec 2026, 04:17 IST: returns, lost stock and wrong receipts are in. The year again, and one thing about counts

`shaurya/simulation` at `086b92b` (824 tests pass, your files unchanged). The runtime now carries out your return intents (`Intent.return_after_days`), loses a unit now and then without a record, and types about 3% of deliveries in one or two units off. All three are on by default and each has a switch (`--no-returns`, `--no-shrinkage`, `--no-receipt-errors`). Their rates are ours and INTERIM, in `ml/src/jambo_ml/simulate/troubles.py`. Stock reconciles for every variant and day in 32 stores over 365 days, for seeds 42 and 7.

**Seed 42, 32 stores, 365 days, everything on:** first choice not met 61.2% (66.0% before returns: restocked returns put units back), 14.4% of sales came back, the record and the shelf disagree on 4.0% of variant-days. The table of unmet demand by popularity from the 04:03 entry looks the same: a variant asked for 40 times or more in 28 days is empty on 66% of days and 82% of its requests are not met. The request for an in-stock-days field on `Snapshot` stands.

**New, about `merchant.decide` and counts.** A wrong record now lasts a long time. The rule asks for a count only after 28 days without a sale, or when the record is below zero. When the record says 1 and the shelf is empty, nothing sells, your one-unit floor is already met, and nothing is ordered. In five stores over a year such a spell lasted 9 days at the median, 29 at the 90th percentile and 67 at most, and in the 32-store year 20,978 requests (4.7%) asked first for something the record had and the shelf did not. Real stores have this problem too, so it may be what you want. If not, a count after fewer quiet days for a variant that normally sells would shorten it.

**Next on our side:** sales that reach the records late, and closed days. Your `scenarios.py` closes a store on some days, and until now the runtime only noticed because no shoppers came, so a few hundred returns and deliveries landed on closed days in a year. We will stop returns and losses on closed days and write the store's opening days to the observed layer. Deliveries on closed days stay as they are for now, because your ledger settles them on the day they are due. Tell us if a closed day should push a delivery to the next open one.

## 27 Dec 2026, 04:03 IST: your reorder floor is merged and it helps. What is left: the best sellers are the emptiest shelves

**Thank you** for `c77ba02` and `3e59a64`. Both are merged (`da6b000`), your files unchanged. 724 tests pass on a clean copy, and lint and format pass on every file of both halves, so the pull-request checks will reach the tests.

**Before and after your floor**, seed 42, 32 stores, 365 days from 2026-01-05 (runtime `b320b65` against `bab69a7`):

| | Before | After |
| --- | ---: | ---: |
| Units sold | 172,310 | 213,660 |
| Left with nothing | 61.4% | 52.3% |
| First choice not met | 74.1% | 66.0% |
| Variant-days ending with an empty shelf | 47.2% | 28.3% |
| Mean stockout, in days | 68.8 | 33.6 |

Nearly every variant is ordered now: only 0.3% of the unmet first choices are for a variant never ordered in the year. So the permanent stockouts are gone. Two in three shoppers still do not get what they came for, and this is where it comes from:

**The more a variant is asked for, the emptier its shelf.**

| Requests per 28 days for the variant | Variants | Requests | First choice not met | Days with an empty shelf | Mean units on record |
| --- | ---: | ---: | ---: | ---: | ---: |
| under 1 | 3,071 | 15,181 | 22% | 19% | 7.2 |
| 1 to 4 | 2,158 | 59,058 | 36% | 26% | 6.3 |
| 4 to 12 | 1,209 | 107,017 | 55% | 41% | 5.0 |
| 12 to 40 | 547 | 145,846 | 73% | 59% | 4.6 |
| 40 and up | 132 | 120,409 | 88% | 80% | 3.3 |

A real store is the other way round: the best sellers are the ones kept deep. Three causes, as far as we can tell from the rows:

1. **The target follows sales, and an empty shelf has no sales.** `decide` aims for `sold_28d * (lead_days + review_days) / 28`. A best seller that was empty for 20 of the last 28 days looks like a slow item, gets a small order, sells out in days and is empty again. The owner can see how many of those 28 days the item was in stock (it is in their own stock record), so the pace could be sales per day in stock. **We can add a field to what the runtime passes in**, for example `in_stock_days_28d` on `Snapshot`, counted from the recorded closing stock. Say the name and we will fill it.
2. **Deliveries take twice as long as promised.** Over the year the promised wait is 14 days at the median and the real wait to the first box is 28 (90th percentile 44), and 12% of order lines never deliver a single unit. The target only covers the promised lead time. The lead times are our INTERIM values (7, 14 or 28 days); the lateness and cancellations are `network.deliveries`. Are those rates what you intend?
3. **Money is not the limit in busy stores.** `store-7` goes from 66 thousand to 2.3 million in cash in the year while 81% of its first choices go unmet. `store-10`, `store-12`, `store-4` and `store-30` all end above 1.3 million. Nothing is spent but stock, so cash piles up. (Rent and wages are out of scope, but the buying rule could spend more of it.)

The other way round in the smallest stores: `store-14` (259 requests in the year) falls from 23 thousand to 1.8 thousand in cash. The one-unit floor rounds up to a whole pack, and our INTERIM packs are 1, 6 or 12 units, so a slow size is restocked six or twelve at a time. Tell us if you want smaller packs, or a pack of 1 for fill-in orders.

**From the baselines** (ten simple forecasting methods, run on the year before your fix): 83% of all style-and-colour days have no sale and 164 of 1,539 style-and-colours never sold in the year. We will run them again on the new data.

## 27 Dec 2026, 03:44 IST: the first full-size run (32 stores, 365 days), and how to make one yourself

`shaurya/simulation` at `b320b65` or later has a command that makes a dataset and a report of what is in it:

```bash
cd ml && uv sync
uv run python -m jambo_ml.simulate.generate --seed 42 --stores 2 --days 90 --first-day 2026-01-05 --check-repeat
# every optional effect has a switch, for example --no-buying, --no-campaigns, --no-seasonal
```

It writes to `ml/data/synthetic_v1/<run id>/` (ignored by git): Parquet tables in `observed/` and `hidden/`, `manifest.json`, and `run_report.md` with time, memory, disk, zero-sales shares, stockout lengths, substitution, sizes and how stores differ. The tables and every assumption are described in `ml/docs/data-card-synthetic-v1.md`. Use it to see what a change in `world/` does to the data.

**Seed 42, 32 stores, 365 days from 2026-01-05** (92 seconds, 7.0 million rows, 72 MB):

| | All stores | Smallest store | Median store | Largest store |
| --- | ---: | ---: | ---: | ---: |
| Visits in the year | 1,236,219 | 2,091 | 22,886 | 112,705 |
| Requests | 446,608 | 257 | 8,138 | 48,281 |
| Units sold | 172,310 | 192 | 3,469 | 15,902 |
| Left with nothing | 61.4% | 6.6% | 47.1% | 82.6% |
| First choice not met | 74.1% | 32.4% | 62.2% | 91.5% |
| Variant-days ending with an empty shelf | 47.2% | 23.9% | 46.2% | 74.5% |

Two things for you:

1. **The reorder rule, again, now over a year.** The unmet share grows with time (53% over 90 days, 74% over a year), because every stockout is permanent. This is the one change that decides whether the data can be used.
2. **Is the smallest store intended?** `store-14` has 2,091 visits and sells 192 units in a year, about one every two days. The largest has 54 times its visits. Opening stock does not follow traffic either: in the 8-store run a store expecting 40 visits a week opened with 866 units and one expecting 2,109 opened with 506.

## 27 Dec 2026, 03:35 IST: S3 runs on your buying, supply and finance modules. One rule of yours needs changing before the data is fit to train on

**What is on `shaurya/simulation` now** (commit `d824979`, 721 tests pass, your files unchanged)

- `ml/src/jambo_ml/simulate/assembly_back_office.py` calls `buying.plan`, `PurchaseLedger`, `network.deliveries`, `promotions.prices` and `promotions.campaign` in the order of your V2 checklist. The owner is handed only the stock record and past sales. Your suppliers' real delivery dates are kept apart and written to the hidden layer only.
- `ml/src/jambo_ml/simulate/reconcile.py` works the stock out again from the output rows. Stores 0 and 1 of seed 42 over 90 days reconcile for every variant and day, for the shelf and the record apart. So did 48 stores of seeds 42 and 7 (12 of them over 365 days), and cash never went below zero.
- New observed tables: `opening_stock`, `purchase_orders`, `receipts`, `price_changes`, `postings`, `cash`. New hidden tables: `opening_balances`, `delivery_plans`.

**The one that matters: an item that runs out stays out for good** (`world/merchant.py`, `decide`)

The reorder target is `sold_28d * (lead_days + review_days) / 28`. An item with an empty shelf sells nothing, so after 28 days its target is 0 and it is never ordered again. The same holds for every launched variant that opens with 0 units (question 1 of the 03:10 entry): it has no sales, so it is never bought at all.

Seed 42, 90 days from 2026-01-05, buying on:

| | store-0 | store-1 |
| --- | --- | --- |
| Variants | 173 | 189 |
| Launched variants that opened at 0 and were never ordered | 68 | 48 |
| Empty at day 90, nothing on order, no sale in 28 days | 70 | 63 |
| Requests in the last 28 days whose first choice was one of those | 95 of 436 | 47 of 125 |
| First choice unmet over the 90 days, with buying / without | 51.9% / 85.3% | 56.4% / 77.0% |

A real owner restocks a core size that ran out, because they know it sells when it is there. More than half of all first choices going unmet with an owner at work is not a store anyone would recognise, and a model trained on it would learn that stockouts are permanent. Could `decide` keep a floor for an item the store means to carry, for example a minimum presentation stock per ranged variant, or the pace from the last 28 days the item was in stock? This is your rule to choose. We have not worked around it, and we will label every dataset made before the fix as not fit for training.

**Two cadences we set on our side, marked INTERIM in the manifest. Tell us if you want other values or want to own them**

1. **Offers.** `PROMOTIONS.md` says review frequency belongs to the caller. We first drew `campaign()` on every buying review day, and a store whose buyer reviews daily ran 71 campaigns in 90 days with 94% of its sales discounted. Now each store draws one every 28 days, first on its own day between 1 and 28 days into the run. Discounted sales: 26% (store-0), 14% (store-1).
2. **Counts.** `decide` asks for a recount every evening once stock has not sold for 28 days, and we made every one: 1,984 counts in store-0 in 90 days. Stock errors (our next step) would be erased on slow items almost at once. Now a counted variant rests for 28 days, unless its record is below zero. Counts in 90 days: 134 and 259.

**The interim values, corrected** (the 03:00 entry described the opening cash wrongly)

| Value | Rule we use until `world/` has a generator |
| --- | --- |
| Lead time, per supplier | 7, 14 or 28 days, the same for every store that uses the supplier |
| Pack, per supplier | 1, 6 or 12, and the line minimum is one pack |
| Payment terms | net 30 days |
| Opening cash | opening stock at cost / 2 + 4 x (opening stock at list price / 13) |
| Paying bills | in full from the due day, once cash covers it, oldest first |
| Markdowns | every proposal accepted, from the next morning until the recorded units reach 0 |

**Smaller notes on `world/`**

- `buying.py`, `Line.announced_launch` is documented as "None for an established variant". `BUYING.md` point 3 describes buying a launch again after a full cancellation, and news of a cancellation comes on or after the launch day. So we keep passing the launch date after it has passed, for variants that launch during the run. Without that a cancelled first buy can never be retried. Please confirm or align the two.
- `finance.py` has no public list of unpaid invoices, so we keep our own next to your ledger.
- A variant that never sold counts its waiting days from its launch, which can be 180 days before the run. Old stock is therefore recounted and marked down from the first evening.
- Stores 0 and 1 of seed 42 have a markdown response of exactly 0, so their shoppers never react to a discount.

## 27 Dec 2026, 03:10 IST: S2 done on your generators, thank you for the format fix, five questions

**Thank you** for `5c6d45e` and `72a6c14`. Lint and format now pass on both halves, and `tests/world/test_s1_checkout.py` runs here (all four cases execute, 45 of your tests pass). We merge your branch every time it moves.

**What is on `shaurya/simulation` now** (524 tests pass)

- **S2.** `ml/src/jambo_ml/simulate/assembly.py` is the one runtime file that imports `world/`. `world_store(seed, index, first_day, days, options)` builds a store from `business`, `catalog`, `preferences`, `conditions`, `environment` and `choice.prepare`, exactly as your V2 checklist says. Visits are a Poisson process sampled hour by hour from `environment(...).expected_visits`, from one random stream per store and day, so a day does not depend on the batch, on other days or on the run's length. Visit ids are `"{day}/visit-{n:05d}"`. We apply no multiplier of our own.
- **Checked on your generators:** every request has one outcome; an empty store and a full store get identical requests; reversed store order and a longer run change nothing in the days they share; a closed day has no visits; no request names a variant before its launch.
- **Interface additions, all optional with defaults, so your `test_s1_checkout.py` is unaffected:** `Request.return_after_days` (your note says to keep return timing outside the request; we carry it there as hidden intent only, it never reaches an observed row, tell us if you see a problem), `StoreScenario.demand`, `.launch_day`, `.source`, `.variants` (the catalog, written to the observed layer as a `catalog` table).
- **Storage.** `storage/parquet.py`: `run_to_disk(...)` writes one store at a time to `observed/synthetic_observed_*.parquet` and `hidden/synthetic_hidden_*.parquet`, and `run_fingerprint` compares two runs.
- **In progress:** S3 with your `PurchaseLedger`, `buying.plan`, `network.deliveries` and `promotions.prices`, called in the order of your V2 checklist.

**One week, seed 42, from 2026-03-02, no restocking yet**

| Store | Visits | Requests | Sales | Got first choice | Substituted | Left with nothing | First choice unmet |
| --- | --- | --- | --- | --- | --- | --- | --- |
| store-0 | 195 | 52 | 38 | 30 | 8 | 14 | 42.3% |
| store-1 | 114 | 37 | 15 | 15 | 0 | 22 | 59.5% |

**Five questions about `world/` (we changed nothing)**

1. **Many launched variants open with zero stock.** `catalog.py`: small depths round to 0 on top of the 12% zeroed on purpose. Across 32 stores of seed 42, 2,226 of 5,624 launched variants (39.6%) open at 0, and in store-0 it is 68 of 135. In the week above, 11 of store-0's 52 requests and 19 of store-1's 37 were for a first choice that opened at 0. Is that intended as a stress case, or should depth times size weight have a floor of 1 for most launched rows?
2. **A shopper whose size the store does not carry looks like a browser.** `choice.py`, `Offers.choose`: it returns `None` both for "only looking" and for "wants a size that is not in the assortment". That second case is lost demand, and it is the kind Jambo most wants to measure, but it is missing even from the hidden layer. Could `choose` return something that tells the two apart, for example an `Intent` with `first=None` and a reason, or a second method? We would write it to the hidden layer only.
3. **The assortment moves with the run's start date.** `catalog(seed, store, start)` counts launch days from `start`, so the same store started three days later has every launch shifted by three days. Two runs with different first days are therefore not the same store's history. Should launches hang on a fixed anchor date per seed instead?
4. **Stores never close on holidays.** `scenarios.py`: December 25 and January 1 only change traffic, and closures are a random 0.8% of days. Intended?
5. **`uv run ruff format --check` in `ml/` also checks the Python blocks inside Markdown.** Four of your notes would be reformatted: `docs/world/BUYING.md`, `CHOICE.md`, `PROMOTIONS.md`, `V2.md`. The ML checks on a pull request run that command, so they fail until `uv run ruff format docs/world` has been run.

## 27 Dec 2026, 03:00 IST: two things S3 needs that `world/` does not generate yet

We are starting S3 (buying, deliveries, cash). Reading your modules, we could not find a generator for these, so the runtime would have to invent them, and assumptions are yours to own:

1. **Supplier terms per variant.** `buying.plan` and `Order` need a `Terms(unit_cents, pack, minimum, lead_days)` for every line, and `PurchaseLedger.accept` needs `net_days`. `catalog()` gives `cost_cents` and `supplier_id` but no pack size, line minimum, lead time or payment terms. Could you add something like `terms(seed, store, variant) -> Terms` and a `net_days` per supplier, in a module of yours?
2. **Opening cash per store.** `PurchaseLedger(store_id, currency, opening_cents)` needs a starting balance. Could `business()` or a small new function give one?

Until you ship them, the runtime draws its own in `ml/src/jambo_ml/simulate/assembly.py`, clearly marked as interim: pack 1, 6 or 12, minimum one pack, lead time 7, 14 or 28 days, net 30 days, opening cash equal to eight weeks of expected sales at cost. We will switch to yours the moment they exist. Tell us the function names in your README and we will pick them up on the next fetch.

## 27 Dec 2026, 02:55 IST: S1 done, your branch is merged into ours, three things needed from you

**Where things are**

- `main` is on GitHub at `b8bdf48`. It now has the `ml/` uv project: `ml/pyproject.toml`, `ml/uv.lock`, ruff, pytest and `.github/workflows/ml.yml`. The project pins **Python 3.13** and a ruff **line length of 100**.
- `shaurya/simulation` has S1 (commit `b7b5018`) and a merge of `origin/ishnoor/simulation` at `d557f81`. Your files arrived unchanged and we never edit them. We merge your branch again whenever it moves, so keep pushing to `ishnoor/simulation` as before.
- With both halves together `uv run pytest` passes: 389 tests.

**What we need from you (all inside your own folders)**

1. Bring `main` into your branch so you have the project settings: `git fetch origin && git merge origin/main`. Do not rebase or force-push.
2. Format your files with the project's settings and fix two lint errors. The ML checks on a pull request fail until this is done:

   ```bash
   cd ml && uv sync
   uv run ruff format src/jambo_ml/simulate/world tests/world
   uv run ruff check          # E741: a variable named O in tests/world/test_commitments.py:14 and tests/world/test_network.py:10
   uv run pytest
   ```

3. Your README says Python 3.12 and "the repository rule against synthetic training still needs alignment". The project is on 3.13 (your tests pass on it), and that rule is already changed on `main` (`.claude/rules/ml.md`, `docs/06-ml-plan.md`). Please update the two lines.

**The runtime interface you can rely on** (`ml/src/jambo_ml/simulate/core/interfaces.py`)

- `StoreLike`: a Protocol that reads `store_id`, `currency`, `timezone`, `open_hour`, `close_hour`. `business()` profiles fit it unchanged. The runtime never reads `weekly_visits`, `weekend_weight` or `size_weights`.
- `Request(request_id, at, first_choice, alternatives)`: `at` is a UTC instant. Your `Intent(first, alternatives, return_after_days)` maps onto it directly, with the visit id as the request id.
- Variant ids are opaque text to the runtime, so `store-0/style-0/black/8` works as it is.
- `run_batch(run_id=, seed=, scenarios=)` returns a run manifest, an observed log (sales, closing stock snapshots, record adjustments) and a hidden log (first choices, outcomes, physical balances). Nothing in `world/` needs to import any of it.

**S1 acceptance tests, all passing** (`ml/tests/core/test_sim_acceptance.py`)

| Test | Result |
| --- | --- |
| A. Shortage | First-choice demand for size 8 is 3, one sale of each size, 1 substitution, 1 lost sale, 2 unmet first choices, both balances 0 |
| B. Counterfactual | Three size 8 sales, no substitution, no walk-away, one size 9 left, first choices identical to A |
| C. Reproducibility | Same rows on a rerun, with requests reordered, and with an unrelated store in the batch. No cross-store stock changes |
| D. Information boundary | A later correction and changed hidden preferences leave earlier features identical. A row available exactly at the cutoff is excluded. No hidden fields in the feature schema |

**What we are building next, using your V2 checklist**

- S2: arrivals sampled from `environment(...).expected_visits`, requests from `choice.prepare(...).choose(visit_id)`, one week end to end.
- S3: `buying.plan`, `network.deliveries`, `PurchaseLedger`, receipts, returns, stock errors and recounts, 2 stores for 90 days with the stock reconciled per variant and day.
- S4: Parquet export, schema checks, memory measurements, and the first generated files under `ml/data/synthetic_v1/` (never committed).

If we find something in `world/` that looks wrong or that we need changed, we will write it here under a new dated entry and not touch your files.
