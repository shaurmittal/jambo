# Realism rebuild: progress and handoff

**Start here if a session takes over.** Branch `ishnoor/realism-rebuild`, folder `~/jambo-ishnoor-rebuild`, cut from
`shaurya/simulation` `b289c9c`. Assignment: Ishnoor's master brief of 31 Dec 2026 (rebuild the simulator's realism from the
three audits and from outside research, then audit the result again).

## Rules
- Every new rule is a `WorldOptions` setting, off by default. Fingerprints `eb5db267` and `5ac9bc26` must not move.
- No training, nothing to `main`, no reserved data (VN2, LemeBase, Mendeley). Nothing generated is committed.
- Evidence (`evidence/*.jsonl`) says measured / survey / trade / anecdote. A number without evidence is labelled OUR ASSUMPTION.
- Never tune a rule so that one policy wins. State before each change what result would disprove it.

## Known before starting (disclosure)
This session worked on the simulator for four days and knew the audits' subjects before researching. This is **not** an
independent blind review. The outside research was done by four helpers who were given questions, not the findings.

## Pieces
| Piece | Where | State |
| --- | --- | --- |
| Canonical issues C01-C38 | `ISSUES.md` | written |
| Register: every audit entry mapped to an issue | `register/*.jsonl` | helpers at work |
| Outside evidence | `evidence/*.jsonl`, `*.md` | helpers at work |
| Paired-test harness | `src/jambo_ml/simulate/audit/paired.py` | works |
| Baseline reproduction, seeds 42 and 7 | `data/audit/paired/{b,nomark,stock3,weeks,hours,records}-*.jsonl` | running |

## Design (settings to build, in risk order)
| Setting | Issues | What it links | Would be disproved if |
| --- | --- | --- | --- |
| `real_pull` (in `choice.prepare_kinds`: a factor per style that changes how many ask at all, next to `wishes`, which only moves them) | base of the next four | demand level <- product, price, weather, age | - |
| `tag_price` | C09, C01 | asks <- tag price and price paid, one elasticity a shop | tripled prices still cost nothing |
| `kinds_of_goods` | C10, C11 | each style has a kind (cold, warm, all-year, school, dress); season <- calendar + region's weather, moving by weeks; spells of weather | seasons still start evenly over 12 months |
| `goods_age` | C01 | interest in a style falls after its season and with a broken size run | never marking down still wins everywhere |
| `stock_costs` | C02, C19 | cash <- insurance and storage of stock, freight and handling per shipment; room limit | three times the stock still wins |
| `floor_staff` | C03, C07 | shoppers served <- hours on the floor; mistakes and unopened boxes <- busyness | cutting hours still costs nothing |
| `owner_time` | C06, C07 | orders, prices, counts, bills <- owner's evenings, days away, backlog | longest gap without action still 5 days |
| `owner_hears` | C04 | owner's order <- a share of missed asks, told by staff | best sizes still empty as often as slow ones |
| `request_log` | C05 | an observed table: partial, skewed log | - |
| `more_bills` | C18, C17 | sales tax held and remitted, overheads, surprise bills, early-pay discount | - |
| `sound_shops` | C12 | owner's pay, rent, staff, stock drawn to fit the shop's sales | rescues still start in week two |
| `word_of_mouth` | C08 | visits <- how well regulars were served, both ways | - |
| `rep_offers` | C16 | closeouts and early-booking offers with a deadline | - |
| `named_days` | C23, C24 | big days have a cause and a cap; region's trade moves together | - |
| adviser policies | C13, C14, C25 | `buying_rule` through approve / edit / delay / skip and trust; scored by net contribution | - |
| messy export | C21 | a second, untidy export of the same truth | - |

## Log
- 31 Dec 17:14 IST: started. Read agent 3 documents 00, 01, 11, 14, 15, 16 and agent 2 document 03 in full myself.
- 31 Dec 17:35 IST: built `world/place.py` (weather in spells, season lean, region trade; `local_trade` is declared, **not wired yet**) and
  `world/goods.py` (kinds, trade calendar, weather, age, tag price), settings `goods`, `tag_price`, `price_level`, wired in
  `choice.py` (`draws`, `takes_off`) and `assembly.py`. No tests written yet for either.
- Reproduced on the old rules (seed 42, 4 shops, 200 days): every price x3 changed nobody's asking (+0.0%) and earned +1273% (middle shop).
  With `tag_price` x3: asks -75%, but margin still +57% in 4 of 4. Cause: elasticity 0.5-2.5 is too low.
  Decision: a shop that keeps 45% gross margin (EM-001, EM-004) and prices about sensibly has shoppers of elasticity about 1/0.45 = 2.2.
  Use triangular (1.4, 3.5, 2.2) unless `evidence/customers.md` says better. This is an inference, not a measurement.
- The "before" stress runs must run from a FROZEN copy of b289c9c (`$scratch/old/ml`), never from the folder that is edited.
  They write to `$scratch/old/ml/data/audit/paired/old-*.jsonl`. Copy them to `ml/data/audit/paired/` when done.
- In this Mac's zsh a command kept in a variable does not split into words: use `bash docs/rebuild/scripts/stress.sh` or a small script file.

## Numbers taken from the evidence (full text in `evidence/*.md`)
| For | Low / middle / high | Basis |
| --- | --- | --- |
| Carrying cost of stock a year, without markdowns or capital already modelled | 12 / 20 / 30 % of cost | secondary, low confidence (ES-030, 031) |
| Pair in the shop not found when asked | 1 / 4 / 12 % | one chain, low (ES-006, 007) |
| Receiving pace; days to the floor | 30 / 60 / 100 pairs an hour; 0 / 1 / 7 days | assumption (ES-038) |
| Stockroom | 5 / 8 / 11 pairs per sq ft | estimate (ES-039) |
| Absence; yearly leavers; hours a week each | 2 / 3.4 / 6 %; 20 / 45 / 80 %; 22-25 h | official (ES-033 to 035) |
| Misc-key lines; unlinked returns; wrong scan | 1/4/10 %; 2/10/25 %; 0.5/1.5/4 % | possible by documentation, frequency assumed |
| Booking to delivery; pre-season discount | 5/7/9 months; 0/3/8 % | dealer terms (EV-001 to 003) |
| Late fee; small-order surcharge | 1.5 % a month and shipment holds; $5-15 under 6 pairs | dealer terms (EV-003 to 005) |
| Closeout discount | 20/40/60 %, broken sizes | estimate only |
| Shares of a year's sales by month | table in suppliers.md section 7 (US shoes: Aug 10.8 %, Dec 11.5 %; clothing: no August peak) | official (EV-020, 021, 024) |
| Region trade, month on year before | -14 to +10 % | official (EV-023) |
| Gross margin; turns; labour; operating costs | 43-47 %; 1.7-2.45; 17-20 %; 38.5-41 % | StatCan independents (EM-001 to 004) |
| Cash buffer | 8/19/45 days | JPMC (EM-009) |
| Share losing money in a year | 15/25/35 % | estimate bounded by EM-006 |
| Advice followed | 25/50/75 % | estimate (EM-036, 037) |
| Pull to the middle in buying | 0.2/0.5/0.7 | estimate (EM-031 to 033) |

## New problems beyond the 38 (from the register helpers)
NEW-01 day-one stock is never old, so deadstock advice never meets old stock (SHOP-011, DEM-018). NEW-02 cutting or running out of
range loses no buyers (DEM-013). NEW-03 colours of one style are independent (DEM-004). NEW-04 people want a style before the shop has it
(DEM-017). NEW-05 no delay notices from suppliers (SUP-020). NEW-06 supplier shortages do not follow demand: winners are never scarce
(SUP-022, 024). NEW-07 every wrong bill is caught (SUP-028). NEW-08 the owner sweeps every surplus, making cash crises (FIN-018).
NEW-09 the owner's memory of last season comes from hidden truth (OWN-021). NEW-10 no check against real shops: transfer is unproven.
NEW-11 one door only, no transfers between two shops of one owner (RUN-002).
- 31 Dec 17:45 IST: elasticity (1.4, 3.5, 2.2) kept; `evidence/customers.md` independently suggests 1 / 2 / 3.5 (EC-017, very low confidence).
  Seed 42, 4 shops, 200 days, `tag_price` on: prices x3 -> asks -89%, earned falls in 4 of 4; prices x1.1 -> asks -19%, margin up in 2 of 4.
- Old rules, frozen copy, are running: `old-*` (see above).

| For (customers.md) | Low / middle / high | Basis |
| --- | --- | --- |
| Size missing: next size / other style / leaves | .15/.30/.50; .10/.20/.30; .25/.50/.65 | EC-001, 002 |
| Sales grow with traffic to the power | .4/.7/.85 (crowds convert less) | EC-010, 011 |
| Sales lost for too few staff at peak hours | 0/5/10 % | EC-012, 013 |
| Full-price sell-through; first markdown; shoppers who wait | .45/.60/.75; 10/20/40 %; .05/.20/.35 | EC-018 to 020 |
| Returns in a physical shop; window | 3/7/12 %; 14-30 days | EC-024 to 026 |
| Later buying after a failed visit | -5/-15/-25 % | EC-005 (catalogue) |
| Weather: sales lost mostly do not come back | - | EC-029 |

**Next step:** `floor_staff` (C03): Morning carries the share of usual hours; shoppers who find nobody free leave unserved (own hidden rows,
never seen by the owner); chance rises with askers per staffed hour. Then `stock_costs`, `owner_time`, `owner_hears` + `request_log`, `more_bills`.
- 31 Dec 17:55 IST: all seven helper reports are in. Register files: a1 (two), a2, a3. `world/floor_staff.py` is written, NOT wired and untested.
  To wire: Morning.hours_share from the back office, a FloorStaff on StoreScenario, walkouts in `core/store_run.py` with their own hidden rows
  (written only when there are rows), and truth.py / measure.py must count them as a loss of their own, never as "missed for stock".
- 31 Dec, evening IST: built and wired `floor_staff`, `stock_costs`, `local_trade` (all off by default). Reference fingerprint eb5db267 unchanged
  with them off (32 shops, 365 days, checked). The BEFORE stress tests are done: `results/before-stress.txt` (seeds 42 and 7, 12 shops each):
  no markdowns earns more in 24 of 24 shops; stock x3 earns more margin in 19 of 24; `cuts_hours` changes no sales on seed 42.
  First sight, seed 42, 6 shops: with `stock_costs`, stock x3 earns less in 6 of 6 (before: 4 of 6, and units +5%).
- Known simplification: whoever hears that a pair cannot be found leaves; in life some take another pair.
- 31 Dec ~18:10 IST: `owner_time` (missed evenings are caught up on; without catching up it cost 8 points more missed, which was too harsh) and
  `owner_hears` (+ observed table `request_notes`) built, tested, in the data card. Fingerprint eb5db267 unchanged with all off.
- AFTER, first five settings, seed 42, 12 shops (`new1-*`): stock x3 earns less in 12 of 12; prices x1.1 earn more in 7 of 12 (before: free money);
  NO markdowns and campaigns still earns more in 10 of 12 (before 12 of 12). OPEN: C01 is not solved. Shops sell half their units on offer in campaigns.
- Split with the two cloud Claudes is on issue #1 (comment 8253771055): checker on `cloud/rebuild-check`, messy records and offers on `cloud/messy-records`.
- 31 Dec ~18:35 IST: `adviser` + `always_follows` built (C13, C25; `world/adviser.py`, observed table `advice_given`): sales / notes / "all-requests"
  (diagnosis only). First sight, seed 42, 8 shops, 270 days, against no adviser: sales up in 7 of 8, missed -1.8 points, but earned up in only 4 of 8
  and cash down in 6 of 8. Followed in full: earned up in 4 of 8. So advice is NOT a sure win. Kept as it is.
- Seed 7, five settings: no markdowns earns more in 12 of 12 (11 of 12 with dead stock at 30%), but has less cash in 9 of 12 and 2 shops close against 1.
  So blanket sales buy cash with margin. Whether a narrow markdown can win is what `md2y-*` asks (two years; none / slow shoes only / all).

## Taking over (31 Dec ~18:45 IST, 77% of the 5-hour limit used; it resets 21:10 IST)

Everything is pushed on `ishnoor/realism-rebuild`. Running on the Mac from frozen copies, results land in `ml/data/audit/paired/` (not in git):
`md2y-{base,none,slowonly}-42` (10 shops, two years) and `adv1-{none,sales,notes,all}-{101,202}` (12 shops, a year: the worked missed-demand test).

Found while looking at why shops earn so little (seeds 42 and 7, 24 shops, five settings on):
- **C22 is worse than it sounded.** Refunds are up to a third of sales, because `preferences()` in `world/shopper.py` draws the return rate evenly from
  0 to 40% and returners bring back 30-80%. The evidence says 3 / 7 / 12% (EC-024, 025). Next: a setting `sound_returns` that draws the rate from
  triangular(0.02, 0.16, 0.07) and has the shop refuse worn goods and returns after its own window (14-45 days, mostly 30; EC-026).
- **A fault in our own measure:** `margin` in `audit/paired.py` takes the refund off and does not give the cost of a restocked return back, so margins of
  shops with many returns look far too low. `earned` is right (it values the stock). `margin` lines in `results/` so far are too low on both sides.
- Operating result (before the owner's pay): middle shop 0% on seed 42 and -10% on seed 7; 13 of 24 lose. Evidence: 3-5.5% in the middle and 15-35% losing
  (EM-002, EM-004, EM-006). So `sound_shops` (C12): an existing shop's rent and staff should fit what it really keeps; new openings may still be hopeless.

Next in order: `sound_returns`, fix `margin`, `sound_shops`, `more_bills` (utilities, insurance, marketing 2-7% of sales; late fees 1.5% a month),
`word_of_mouth` (C08), dice.py shared streams (place-v1, season-lean-v1), statuses for each register line, two fresh-seed reruns of all stress tests,
own re-audit, the five reports. Deferred with a reason: sales tax held and remitted (C18, needs money that is in the bank and not the shop's).

### 31 Dec ~19:15 IST
- `sound_returns` (C22), `sound_shops` (C12) built and tested; `margin` in `paired.py` corrected. All tests in core, world, generate and gate pass.
- **C01, two years, seed 42, 10 shops, first seven settings:** no markdowns or campaigns earns more than today's habits in 9 of 10 (+25%). Markdowns on slow shoes
  only beat today's habits in 6 of 10 (+4.5%), and beat no markdowns in 1 of 10. So C01 is still open. Stock nobody buys grows 9% without markdowns.
- Sound shops, seed 7: middle operating result -10.6%, 8 of 12 lose. Hardly better than before. Two new openings (stores 10, 11) and stock paid for but not sold
  explain part. Unpacking costs up to 19% of sales in store-9: **too dear, look at it**. Owner's pay is not in that number.
- Adviser on fresh seed 101 (12 shops, before the two new settings): sales only: earned up in 9 of 12 (+2.5%), missed -1.7 points; with the notebook: 9 of 12
  (+3.0%), -1.5 points. The notebook adds next to nothing. Running: `adv2-*` on seeds 101, 202, 303 with all nine settings.
- Unpacking was counted twice (staff hours and freight are paid already): now 2-15 dollars a shipment, 10-50 cents a unit. `sound_shops` LOST 0.09 -> 0.15, read off
  13 established shops. After it, established shops: middle +4.0% (seed 42, 10 shops) and -2.0% (seed 7, 7 shops), 8 of 17 lose, the worst 9% of sales.
  The evidence says 15-35 of 100 lose, so this is still a little too many, on few shops. Not tuned further. New openings: 4 of 7 lose, up to 39%.
- 31 Dec 18:35 IST, agreed on issue #1: everything comes together on this branch. From Shaurya's side come `stock_is_bought`, `scorecard.py`, `rr-ageing` (C01), and their
  register (1,407 entries with a check) and evidence as the one register. World lane: sizes (C15) and four gaps in `goods`/`place`. Wiring lane: `rr-staff`, to be measured
  against `floor_staff`/`owner_time`, one of them stays. Cloud: checker (`cloud/rebuild-check`) and messy records.

### 31 Dec ~18:55 IST: three fresh seeds (101, 202, 303; 36 shops, a year, nine settings), `adv2-*`
| Against the owner alone | Earned, points of sales (middle) | Up in | Missed, points | Worst / best shop |
|---|---|---|---|---|
| Adviser, sales only, some of it followed | +0.6 | 25 of 36 | -1.6 | -2.0 / +6.0 |
| Adviser, sales and notebook | +0.7 | 22 of 36 | -1.4 | -5.6 / +6.1 |
| Sales only, all followed | +1.5 | 27 of 36 | -5.1 | -12.0 / +15.0 |
| Sales and notebook, all followed | +1.4 | 27 of 36 | -5.1 | -12.0 / +15.0 |
| All requests known (diagnosis only) | +0.9 | 26 of 36 | -5.9 | -13.3 / +18.2 |
| No markdowns, no campaigns | +3.5 | 30 of 36 | -0.6 | -12.0 / +23.5 |
| Three times the opening stock | -15.3 | 1 of 36 | -6.3 | -52.8 / +7.2 |

- The notebook adds nothing measurable, and knowing every request does not beat sales only: the rule buys more for it and does not earn more. Not hidden, not tuned.
- Fewer misses is not the same as more money: "all followed" misses 5 points less and one shop in four still earns less.
- **C12:** on the fresh seeds 9 of 29 established shops lose (31%), middle +3.0, +5.5, +6.0%. With seeds 42 and 7: 17 of 46 (37%). The evidence says 15-35 of 100 lose
  and 3-5.5% in the middle. Seeds 42 and 7 set the number LOST, so only the fresh ones count as a check.
- Reference fingerprints eb5db267 and 5ac9bc26 unchanged at `ea39beb`.
- **C01, a cause found:** campaigns fell on the whole shop or on a random style, and a classic quiet for a few weeks was marked down like a boot in March. New setting
  `reasoned_sales` (experimental): 4 owners in 5 clear a season before it ends. Seed 101, 12 shops, of which 7 have the new rule: the seven sit between random sales and none.
  None is still better in most. A year that ends in January counts winter leftovers at cost, which flatters "none". Running: `two-*`, two years, seeds 101 and 202.
- Next for C01: `origin/shaurya/port-scorecard` (leftovers at what they would really sell for) and `origin/shaurya/rr-ageing`, then judge again. Mind that `goods` already takes
  a year of age off (`a_year_later`): never both.

### 31 Dec 22:05 IST: the branches are joined. Read [CONSOLIDATION.md](CONSOLIDATION.md) first
- **Ishnoor's order: finish the consolidation before another round of new functionality.** Joined: scorecard, prices, seasons, departments, climate, sizes, ageing, what is
  heard, the adviser, messy records, supplier offers (rules only), the independent check, one register. Not joined: `shaurya/port-staff`, whose lane is still measuring.
- New settings, off by default, from connecting them: `trades_calendar`, `departments`, `size_runs`. With `tag_price` people get used to a sale.
- **Checked at `b6d1819`:** the whole suite, 5,934 tests pass, 6 skipped, none fails. Fingerprints `eb5db267` and `5ac9bc26` unchanged. The rebuild lane ran the whole
  suite on a tree of its own with four of the branches: nine failures, all of them already on the old base, and all mended here.
- **Everything in the tables above this entry was measured on the older rules and is no finding any more**, C12 (how many shops lose money) included.
- Folder on the Mac: `~/jambo-ishnoor-connect`, branch `ishnoor/rebuild-connect`, pushed to `ishnoor/realism-rebuild`. The branch in `~/jambo-ishnoor-rebuild` holds a first try with a
  wrong merge message and conflict marks. It was never pushed: do not use it.
- Next, in this order: the staff branch when it is ready; the mends listed in CONSOLIDATION.md; then all stress tests again on fresh seeds; only then new rules.

### 31 Dec, late evening: first runs of the joined version (`7912a775`), seeds 101 and 202, 24 shops, a year
All settings of the rebuild but the adviser on (`join1-*`). Points of what the shop sold before the change, middle shop, computed once.

| Against the owner as they are | At cost | Leftovers at 26 weeks' demand | Up in (26 weeks) | Closed (the owner: 6) |
| --- | ---: | ---: | ---: | ---: |
| No markdowns, no campaigns | +4.6 | +1.8 | **21 of 24** | 6 |
| Three times the opening stock, paid for | -31.4 | -35.2 | 0 of 24 | 14 |
| All prices 10% lower | -3.6 | -2.0 | 3 of 24 | 5 |

- **C01 is still open.** Fair value for leftovers takes away more than half of what never marking down wins, and it still wins in nearly every shop, on both seeds.
- Three times the stock loses everywhere. A lower price for good rarely pays in these runs, though the rule alone says it pays in two shops of three.
- **How many shops lose money cannot be read off yet.** At cost 10 of 24 lose, middle +4.6% (new openings are in it). With leftovers at 26 weeks 15 lose, middle -11.1%, but
  that takes the opening stock at full cost and the stock at the end at less, so it is too low for a level. Both ends have to be valued alike first. Comparisons of two plans are not touched by it.

**1 January 2027, 02:00 to 06:30 IST, the Mac, while Ishnoor slept.** Joined the staff package, added what surrounds a shop, and ran the stress tests three times.

- New settings, all off by default and all in `REBUILT`: `economy`, `neighbours`, `opening_hours`, `known_dates`, `mishaps`, `settled_stock`, `thin_floor`, `paid_cover`, `overheads`, `closeouts`. A loan is fitted in `sound_shops`.
- Measured: [11-stress-tests.md](../realism-rebuild/11-stress-tests.md) (ten crude rules on 16 fresh shops) and [12-missed-demand.md](../realism-rebuild/12-missed-demand.md) (who learns of a missing size, and what it is worth).
- `settled_stock` over a year and 32 shops (1109, 1213): first wishes missed 34.1 to 30.8% and 30.6 to 27.0%, and what a shop earns does not move.
- Corrected: the reason first given for `thin_floor` was too strong. The World lane showed it with errors beside the numbers.
- Found by a long run and mended: a box cleared out on the morning it was to be unpacked stopped the run.
- **Next:** `price_elsewhere` from the World lane when it says ready, a slump year measured over many shops, runs of two years, a second audit of this version by somebody who did not build it.
