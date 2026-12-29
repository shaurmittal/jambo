# Findings of the audit lane

One row per finding. "Computed once" unless it says otherwise. Original runs unless specified otherwise: 32 stores, 365 days from 2026-01-05, the thirteen settings, seeds 42, 7, 11 and 23 (development seeds, never test seeds).

## Audit tooling on the wider settings

| ID | Evidence | Owner | State |
|---|---|---|---|
| A-CLOSE | Store 274 closed during a forecast window. Its partial requests still contributed to size scores. Excluding that window changed own-size miss from 76.3% to 74.2% and curve miss from 71.9% to 71.0% (computed once). Colour scores unchanged. | Audit, `habits.py` | Fixed and tested against fixed-cost wiring. |
| A-LUCK | With the newest settings the best simple rule misses 66% to 80% of a size's four weeks, and a forecast that knows how the shoppers were made 42% to 54%. Pure luck is 39% to 49%. So there is room for a model, and much that nobody can win. | Audit, `luck.py` | Measured on four seeds, also with `lost_shoppers`. A-CEILING is answered for the four-week miss and open for the daily score. |
| A-EXCH | With `exchanges` the new sale is made at the moment of the refund, and refunds are at whole seconds. All 12,977 such sales of seed 23 have no fraction of a second, and none of the other 380,473. Second choices are 0.013 ahead there (margin 0.01) and 0.005 without those sales (computed once). | Runtime, `store_run.py`, `_exchange` | Closed: mended by the integrator in `eadf2ad`, and 0.000 ahead on seed 23 after it. With `supplier_stock` on and before the mend: 0.014 ahead on seed 23, and 0.001 without those sales. |
| A-LATE3 | With `comes_again`, `patient_shoppers` and `pays_by_record` the bad fortnight is over its margin on seeds 7, 11 and 23, and 5.6 points ahead on the four together (52 against 19 of 593). If every box drew its own day in the same trouble, 35 would be right, and 14 to 63 in 95 of 100 draws. | Audit, `attacks.py`: what it compares with. `own_day.py` recounts | Within luck. For the founders: compare with that instead? Nothing changed until they say. With everything on, the wall and the next size too: 53 against 19 of 669, and 39 if every box had its own day (18 to 68). With `supplier_stock` as well: 35 against 17 of 587, and 30 by own days (11 to 58), inside the margin on all four seeds. With `fair_beliefs` too: 33 against 17 of 560, and 32 by own days (12 to 62). |
| A-LATE2 | With `core_styles` the bad fortnight is 8.0 and 6.7 points ahead on seeds 11 and 23 (margin 5), and 5.2 on the four together: 59 against 26 of 636 orders (computed once). Before it 2.7. | `world/network.py`, as S3 | See A-LATE3: 41 would be right by mild trouble alone. |
| A-LOST2 | With `owner_types`, seed 11, half its stores: lost shoppers 0.014 ahead (margin 0.01). Four samples average between -0.001 and +0.004, single ones lie between -0.011 and +0.014 (computed once). | Audit, `fitted.py`: one sample of rows is too few | Not a leak. Four samples decide since 29 Dec 2026. |
| A-ALL | Everything that is wired, `7a6783a`, four seeds. Payments and lost shoppers hold. The bad fortnight is at 7.7 points on seed 11 (21 against 9 of 155) and 3.1 on the four together. Second choices warn on seed 7 in the store (+0.025) and not within the day (-0.004). | S3: `world/network.py`. Second choices: audit | Open, both known. |
| A-CLOSE2 | Runs in which a store closes: payments, second choices within the day and lost shoppers hold on four seeds. The bad fortnight is at 7.1 points on seed 11 (margin 5, 22 against 9 of 183 orders, counted twice) and 3.5 on the four seeds together. | `world/network.py`, as S3 | Open, one seed over its margin. |
| A-TWIN | Two runs of one seed under two buying rules, everything on: 31% to 38% of lost shoppers named, 97% to 99% right (computed once). | The loader that will feed a model, as S2 | Open. Nothing calls `exports_that_share_a_seed` yet. |
| A-PAY3 | The split rule of A-PAY2, unchanged, on the three seeds it was not made on, with everything on. Payment is ahead by 0.65, 0.14 and 0.15 points on seeds 42, 11 and 23, and by 1.51, 1.35 and 2.09 against the order alone. Counted by two programs. | Audit, `attacks.py` | Closed on 28 Dec 2026: Shaurya decided that the check reads the bill. The margin is still 1 point, and the old comparison stays in the detail. |
| A-TILL3 | Four seeds with everything on, five draws each. Only seed 7 is over 0.01 on average (+0.0188), and +0.0025 with the same-day shuffle. Single draws swing by 0.02 to 0.04 (computed once). | Audit, `fitted.py`: one draw is too few for this question | Open. |
| A-TILL2 | Moving the six fields together within store and day reduced the mean advantage to +0.00472 with individual records, −0.00373 without. One of ten samples exceeded +0.01 (computed once). | Audit, `second_choice_probe.py` | Seed 7 only. No sign-off on other seeds. |
| A-PAY2 | Follow-up to A-PAY. With a net invoice on splits and the order on singles, payment wins by only 6 of 4,843 with individual recordkeeping, 13 of 5,023 without. Independently verified on wide seed 7. | Audit and runtime settlement | Exploratory. Original warning retained pending other seeds. |
| A-WAVE | At minimum valid history no settled days remained for the seasonal fit. The first fold produced non-finite predictions. | Audit, `habits.py` | Weekend fallback until there are enough days. Regression in `test_habit_rules.py`. |
| A-CEILING | The old hidden yardstick rejects demand habits, variable spells and store calendars. It blocked the visible habit scores as well. | Audit, `ceiling.py` | Open for hidden benchmark. Use explicit `--rules-only` for observed rules. |
| A-PAY | Payment beat order by 33 of 5,023 mistyped paid receipts with recordkeeping off and 54 of 4,843 with it on. The second exceeds the one-point margin. A matching invoice did worse than the order in both. Seed 7, 480 days, counts independently checked. | Runtime settlement and receipt recording, integrator | Open. See invoice comparison in [handoff](HANDOFF.md). Original control retained. |
| A-TILL | Seed 7 wide stores, 480 days. All fields vs store shuffle averaged +0.00423 with individual recordkeeping off and +0.01799 on. Sequence alone vs within-day shuffle never crossed +0.01 in ten draws (computed once). | Audit, `fitted.py` and runtime sale records | Open. [Controls and reproduction](SECOND-CHOICE.md). No threshold changed. |
| A-BILL | Rent and wages have no receipt suffix. Splitting on that suffix crashed the payment and carton checks. In the synthetic payment fixture only 4 units (computed once) belong to the order, even with an unrelated supplier using the same delivery ID. | Audit, `attacks.py` | Fixed in both probes. See `test_bill_scope.py`. Full fixed-cost run pending. |

## Side doors: an engineer's fix

| # | What, in plain words | The number | Seeds | Whose file | State |
|---|---|---|---|---|---|
| S1 | **A small seed can be found by trying numbers.** With it and the code, every hidden row can be made again | The seed is the only match below 100,000, found in about a second | all four | How runs are made (Shaurya's session) | Left as it is: known since the first audit. Seeds for training and testing have to be large random numbers |
| S2 | **Two runs of one seed name each other's lost shoppers** | Against the same stores under `last_month`: 21% of lost shoppers named, 93.5% of the names right. Under `weeks_of_stock`: 31%, 98.1% right | 42. The third audit has all four | The loader that will feed a model (Shaurya's session) | Open: `exports_that_share_a_seed` finds such pairs, and nothing calls it yet |
| S3 | **When a supplier is in trouble, one late box tells the exact day all the others come** | Right to the day for 82%, 80%, 80% and 79% of the late orders it speaks about (517, 1,074, 203 and 184). The commonest lateness of all other suppliers and fortnights is right for 0.2%, 1.1%, 31% and 0%. It speaks about 0.5% to 2% of orders | all four | `world/network.py` | Open, known since the second audit (habit E) |

**Tried again and closed:** gaps in the row numbers at any moment, order of rows in a file, rows that point at something not yet visible, a cut at the exact moment a late sale is keyed in, a stock record or a bank balance that moves without a visible reason, hidden words or columns, and fits that look for lost shoppers or second choices in row numbers, clock digits, the books, orders and counts.

**Not a side door after all:** the owner pays for the units that really came while the stock record stays wrong. But the units ordered less the units cancelled already say the same in 99.3% to 99.8% of those deliveries, and a store has both. What stays odd is that an owner who knows does not correct the record (habit F of the third audit).

## Habits a model would wrongly learn

Only habits that no other document lists. Each was turned into a rule of a line or two and scored next to the same rule without the habit, on an export of each run. The rules, the scores and the yardstick come out of one command, in under a minute for the four runs together:

```bash
uv run python -m jambo_ml.simulate.audit.habits --run <a run's name or folder>
```

**Two scores, both "lower is better".** *Daily score:* WRMSSE against what sold, as in the leaderboard. *Four-week miss:* for each item, the units forecast for 28 days against the units shoppers asked for, all misses added up as a share of all units. That is close to what an owner needs for a reorder.

### The most important finding: the exam measures luck more than skill (T1)

We gave a forecast everything the simulator had decided about each store, and kept from it only the later throws of the dice (weather, shocks, later trends, how busy each day turns out). Nothing trained can be expected to do clearly better.

| Four seeds: 42, 7, 11, 23 | Daily score | Four-week miss |
|---|---|---|
| The last 28 days, a baseline we have | 0.981, 1.024, 0.810, 0.941 | 43.5%, 40.1%, 39.8%, 41.6% |
| The same, with one number per store for weekends | 0.945, 0.996, 0.772, 0.904 | the same |
| **Knows everything but the later dice** | **0.831, 0.936, 0.692, 0.830** | **19.1%, 19.7%, 19.9%, 22.6%** |

- **On the daily score a perfect model wins only 6% to 12%** over a rule of one line. A good model and a poor one would look nearly alike.
- **On four-week totals per item a perfect model about halves the miss.** There a good model can show itself.
- **So before anything is trained,** put a score per item over 28 days next to the daily one, and print this yardstick next to every result. The code is in `simulate/audit/ceiling.py`.
- **The one-line rule belongs in the baselines.** It beats all ten of today's on all four seeds. On seed 42 the lead over `auto_ets_7` is only 0.001 (0.945 against 0.946). A model that beats today's baselines by 3% may have learned only that weekends differ.

*Limits.* The yardstick does not know which offers will run, and it aims at the average, so the true limit is a little lower. It assumes the thirteen settings.

### For the founders to judge: is a real shop like this?

The first three matter most.

| # | Habit | The number | Whose file |
|---|---|---|---|
| H1 | **A store sells every style in the same mix of sizes.** One curve per store fits every shoe and every shirt. In a real shop some styles run small or draw other customers | Dividing a colour's sales by the store's one curve, and not by what each size sold: the four-week miss per size falls from 54.4% to 50.6%, 49.1% to 45.5%, 53.1% to 49.1% and 51.1% to 47.8%. **The habit with the most to win, and it wins on all four seeds.** A real shop has a curve too, so part of this gain is honest | `world/choice.py`, `world/business.py` |
| H2 | **There is no holiday season.** No run-up to Christmas, no Black Friday, no back-to-school | Units a day from 1 to 24 December against October: 0%, +5%, -11% and -2%. The week of Black Friday: -4%, -7%, -17% and -2% | `world/scenarios.py`, `world/traffic.py` |
| H3 | **The sizes of one shoe have different prices.** Each size is marked down alone, by its own fixed discount, and for one size in four that discount is nothing | When two sizes of a colour sold on one day and one was reduced, their prices differed in 59%, 59%, 52% and 59% of cases | `world/merchant.py`, `decide` |
| H4 | **Christmas Day is one of the best days of the year.** The card says that holidays never close a store. This is what it does | 25 December is the 5th, 2nd, 5th and 5th busiest of 365 days, and 32, 30, 31 and 29 of 32 stores sell something | `world/scenarios.py` |
| H5 | **Monday to Friday are exactly alike, and so are Saturday and Sunday** | One weekend number against seven weekday numbers: 0.003 to 0.012 better on the daily score, on all four seeds. Small | `world/environment.py` |
| H6 | **A good month says nothing about the next one.** Apart from the season, no store grows, fades or has a good spell | What is left of a store's week after its yearly wave does not carry over to the next week: a correlation of -0.01, -0.08, -0.05 and -0.10 | `world/traffic.py` |
| H7 | **What a store carries does not change how many people buy.** Each visitor decides to buy before the range comes in. Ten good styles or two, the store gets the same requests | By reading the code, not measured: the chance to buy is one number per store, moved only by discounts | `world/choice.py`, `prepare` |

### An engineer's fix

| # | Habit | The number | Whose file |
|---|---|---|---|
| E1 | **All five test dates fall on the same day of the trend cycle.** Trends change every 14 days on fixed dates, and the test dates are 28 days apart, so each one is the third day of a trend | A rule that knows the dates of the cycle against the same rule half a cycle off: four-week miss 49.9% against 51.4%, 44.3% against 45.6%, 45.0% against 46.5%, 45.0% against 46.2%. Both lose to the plain 28 days, so nobody gains from it yet | `backtest/folds.py` or `world/lifecycle.py`. Habit H of the third audit has the cycle, and this adds the test dates |

### Looked for, and worth little or nothing

- **The yearly wave is one perfect curve.** A rule that knows the curve gains 0.8, 0.7 and 2.5 points of four-week miss on three seeds and loses 1.1 on the fourth. With a wrong year of 250 days it does about as well on two of them.
- **Styles age along four exact curves.** Fitted to the sales of each item, they helped on two seeds and hurt on two. A trained model may still find them. (Tried in a scratch script, not in the command.)

## The data card, number by number

Worked out again with code that shares nothing with `measure.py`:

```bash
uv run python -m jambo_ml.simulate.audit.card --run <a run's name or folder>
```

**Both tables of "With the settings proposed for training data" are right.** All 31 rows that can be worked out from the files are equal in all four columns, and so are the fingerprints and the rows in millions. The space on disk is the same to within 1 MB (seed 11 has 59.5 MB of tables here, and the card says 60). Time and memory depend on the computer and were not checked. The sentences under the tables are right too: best sellers, the first two months, 13, 9, 12 and 13 stores with flat weekends, 37 of them because the weekly pattern is off, and 280, 290, 266 and 285 in the first 1,000 stores.

**Four sentences elsewhere in the card were not right. All four are fixed in `5baac62`,** read again here and right now:

| # | The sentence | What we found | How |
|---|---|---|---|
| C1 | Under `traffic_floor`: without it a store "can be as low as five requests a week" | It can be lower: 2.1, 1.7, 2.3 and 2.8 requests a week in the quietest of 1,000 stores. The comment on `traffic_floor` in `assembly.py` says five too | Each store made without the floor, its visits times its chance to buy |
| C2 | "A wrong delivery can be found from the observed layer alone: the supplier's bill is for what really came" | Not with `supplier_bills`, which is one of the settings for training. A bill differs from what was typed in 1,725, 5,195, 3,344 and 4,093 deliveries, and only 52%, 31%, 23% and 22% of those are typing mistakes. The rest are wrong bills | Bill divided by the unit cost, against `received_units`, marked with `receipt_errors` |
| C3 | Cartons, in two places: "no table says which orders came in one", and "15 times in a year (...) against 35,974 order lines" | No table has a column for it, but a price under the catalog's or a bill not due in 30 days gives most of them away: 13 of the 15. The 15 and the 35,974 are from a run with only `--cartons`. With the thirteen settings seed 42 has 37,146 order lines and at least 14 cartons, and seeds 7, 11 and 23 have at least 19, 14 and 18 | One run made again with only `--cartons`, which has exactly 35,974 lines |
| C4 | `received_units` "can be 0 when the supplier only cancels" | Also when one unit came and 0 was typed: 98, 199, 61 and 91 deliveries. A model could take that for a cancelled order | Receipts with 0 units and nothing cancelled, all of them in `receipt_errors` |

**Every setting in "Settings you can change" does what its row says,** as far as a run can show it. We made 73 small runs. Every setting on the command line changes the data, apart from the two below. The claims that something "does nothing" or "then does the same" were tried as fourteen pairs of runs, and each pair came out equal, table by table.

- **`traffic_floor`** changes nothing on top of the other settings for training in the 12 stores we tried, because the low floor only lifts 9 to 16 stores in 1,000. The usual floor lifts 237 to 252.
- **`sold_is_established`** changes nothing at all in the full runs of seeds 42, 11 and 23. On seed 7 it adds 89 order lines in 3 stores. It is a correction and does no harm, but nobody should expect to see it work.
- **`stock_multiplier`** can only be set in code and was not tried.

**"What a model may see" agrees with the export.** All 13 tables have exactly the columns that the card lists, and the four allowed numbers are the four in `features.py`. About twenty further statements were checked on every row of the four exports, for example that a till price is always the last price change or the list price, that a refund is what was paid, that only sales are ever late, and that no box comes before the promised day. All hold but C4.

## Planted faults: would the tests notice?

We planted 52 faults, one at a time, in throwaway copies of `8c2dfb4`, and ran the tests on each. The first 35 were the ones we thought most likely. The other 17 went after the settings for training and one weak spot that had shown up.

**The tables are guarded well.** A request id in a visible column, the UTC day, a sale written twice, a late sale known too early, the true shelf in the stock record, the real delivery day as the promise, a hidden table in `observed/`, and nine settings that were ignored or lost: each made an ordinary test fail. So did 45 of the 52 in all. (Each run stopped at the first test that failed. We did not check in every case that it is the test you would expect.)

**The weak spot is chance itself.** Every random draw starts from a name, such as `traffic-day-v1/42/store-3/2026-03-02`. Leave the store out of the name, and all stores have their good and bad days on the same dates. Give two effects one name, and they move together. Every table still looks right. This was a real fault here once (one style number had the same trend in every store, fixed in `e9d8ea3`), and it could come back unnoticed:

| # | Planted fault | File | What noticed it |
|---|---|---|---|
| **P1** | **A store's busy and quiet days fall on the same dates in every store.** On seed 42, nine stores have days on which nobody comes. With the fault there is a date on which that happens to all nine, and without it to at most five. A model would learn the dates | `world/traffic.py`, `_daily_multiplier` | **Nothing. All 2,172 tests that ran let it through** |
| P2 | The same shoppers walk into every store | `world/choice.py`, `prepare` | Only stored fingerprints |
| P3 | Every store has the same offers | `world/promotions.py`, `campaign` | Only stored fingerprints |
| P4 | A style number has the same life in every store | `world/lifecycle.py`, `lifecycle` | Fingerprints, and one test that needs a certain store to have old stock |
| P5 | Every store is shut, or has a strange day, on the same dates | `world/scenarios.py`, `conditions` | Fingerprints, and four tests that need a certain draw |
| P6 | Theft and late sales use the same dice | `troubles.py`, `late_spell` | Fingerprints, and tests that need a late sale on a certain day |
| P7 | A store that loses more also enters more sales late | `troubles.py`, `late_day_chance` | Fingerprints, and tests that need a late sale on a certain day |

- **A stored fingerprint is a weak guard for this.** It says that something changed, not that it is wrong. After any wanted change somebody stores a new one, and the fault goes in with it.
- **The stored fingerprints in the tests are all of runs without the settings for training.** P1 sits behind `--store-traffic-rules`, so they could not see it.

**There is a check for all seven now,** in this lane's folders. It writes down the name of every draw while 16 stores are made, and fails when two stores or two places in the code use the same one. What stores share on purpose (weather, trends, suppliers) is a short list with reasons. It takes six seconds, runs with the tests, and passes on today's code with seeds 42, 7, 11 and 23:

```bash
uv run python -m jambo_ml.simulate.audit.dice
```

**What is still open:**

| # | Gap | Whose |
|---|---|---|
| P8 | No stored fingerprint of a small run **with** the thirteen settings. Two stores and 60 days would do, as in `test_sim_world_cartons.py` | Shaurya's session |
| P9 | A new setting that throws dice has to be added to `FOR_TRAINING` in `audit/dice.py`, or the check does not see it. Next: collections, owner habits, supplier habits, demand habits | Whoever merges it |

*Limits of the check.* It does not see one place in the code that uses a name for two things. We planted three of those (P1 is not one of them), and the tests of `world/` caught all three.
