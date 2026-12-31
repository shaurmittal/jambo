# The two rebuilds, compared

Written Dec 31, 2026. For both founders and for every session that builds on the rebuild.

On Dec 31 two Macs worked through the same brief for about an hour without knowing of each other. This sets the two results side by side and says which rule to keep for each question.

- **A** is `shaurya/realism-rebuild` (read at `c3f1b9c`, with the three corrections below).
- **B** is `ishnoor/realism-rebuild` (compared at `700220b`, and the faults read again at `2a2fd4e`).

**It comes together on B.** The checks lane agreed on Dec 31 (issue #1, its comment of 12:52 UTC). Pieces of A move over as small branches cut from B. Nobody merges the two with `git merge`: a trial merge had 9 files in conflict in 33 places, and four more files joined without a conflict and came out wrong (two copies of one function in `store_run.py`, `observed.py`, `export.py` and `_tag` in `assembly.py`).

**How this was checked.** An agent that built neither side read both and made the trial merge. Every fault of B listed here was then read again in B's code by the integrator, at the file and line given. Nothing here was run on B's branch. Faults of A were corrected and their tests pass.

## Faults found in A, and what became of them

| Fault | State |
| --- | --- |
| A line of the request book carried the hidden number of the visit and the exact time (`note/{request_id}`) | Corrected. A line is `note-000001`, stamped with the close of its day. A test holds it |
| The owner heard nothing as soon as an adviser was on | Corrected. With `advice_adoption` the owner's own plan uses what they heard |
| The paper said first buys ignore what was heard | Corrected in `HEARING.md` |
| A shop asking 20 times the price took in 1.7 to 2.5 times the money. In 59 shops of 100 a higher price earned more | Corrected. Above the usual price the wish falls faster the further the tag goes, with no floor. Twice the price or more earns more in no shop. A 10% rise still earns more gross profit in 22 to 34 shops of 100, by the rule alone and not by a run (`PRICE-MATTERS.md`) |
| A brand that raises its list price loses no shopper | **Open.** The usual price is the brand's list of the day, so the rise is the new usual |
| `tests/realism/test_realism_gate.py` must fail: seven new settings are in neither list of `simulate/realism/gate.py` | **Open.** That file is the checks lane's. It closes when the pieces move to B |
| The scorecard does not know B's bill names (`premises/`) | Open until the scorecard moves to B |

## Faults found in B

Worst first. Each was read in the code at `2a2fd4e`.

1. **What the owner heard is counted as sales and then divided by the days in stock.** `assembly_back_office.py:3185` adds what was heard to `sold_28d`. The pace is that figure over `in_stock_days_28d`. A request is heard on a day the size was not there, so a size that sold 3 in 4 days on the shelf and was asked for 9 more times in 24 empty days comes out at 12 over the week that 4 days count as, which is 48 in 28 days. The right figure is 12 in 28 days. (An earlier version of this line said 3 a day. The days in stock never count as fewer than 7, so it is 1.7 a day: four times too many, not seven.) **A fix is on `shaurya/port-heard-pace` (`9b4f970`).** `adviser.py:88-100` does the same for the adviser. The simple rules read the same swollen `sold_28d`. So the arm "all requests" is neither an upper bound nor clean, and the earlier results of the adviser and the notebook on B should not be used.
2. **A higher tag and a bigger cut sells more than the usual price.** `goods.py:114-126`: the tag moves the wish by the elasticity, and a markdown by the elasticity times `BARGAIN` (1.0 to 1.6). A tag 25% up with 20% off is the old price, and at a bargain of 1.6 it is asked for about 16% more often. `LEAST = 0.02` also means a shop at 100 times its prices takes in twice the money. A had the second fault too and has corrected it.
3. **`patient_shoppers` still asks the old rule** whether a discount moves anybody (`moved_by_a_discount` in `choice.py`), so with `tag_price` on, two rules answer one question.
4. **The adviser's trust goes to its highest value in nearly every shop.** `adviser.py:164`: an order counts as a success if one unit of it sold in 35 days, and nearly every order sells one. Trust rises 0.03 for each and stops at 0.95.
5. **Shoppers who walk out are not in "missed".** `audit/paired.py:63-69` counts only rows of `outcomes`. `walked_out` is reported beside it and is in no rate.
6. **The request notebook is exported** (`export.py:264`). Whether a model may read a shop's request book is a founders' question that has not been answered. A keeps the table out of the export until it is.
7. **The hidden draws of six rules are not in the manifest:** floor staff, stock costs, owner time, hearing, place, and the adviser's trust.
8. **No test of its own** for `goods.py`, `place.py` or `tag_price`. (The world lane said the same.)
9. **Smaller:** the costs in `sound_shops` are set from the sales they are then checked against; `floor_staff` does little in a shop with one seller; an owner who is away still pays the bills that day.

B's own list of open findings is in `ml/docs/rebuild/PROGRESS.md` and agrees with ours: no markdowns still earns more (10 shops of 12 on seed 42, 12 of 12 on seed 7, and 9 of 10 over two years), prices times 1.1 earn more in 7 of 12, and the adviser earned more in 4 of 8.

## Which rule to keep, question by question

| Question | Keep | From the other side |
| --- | --- | --- |
| Does the price move shoppers | B's `goods` and its name `tag_price` | A's curve: only the price asked counts, no floor, steeper above the usual price. A's tests for the tag trick and the absurd price |
| What the owner hears | A's rule: told and written apart, fewer on a busy day, forgotten after some weeks, a pace that does not count twice | B's ids of a note, B's wrong sizes in a note. One name: A's is renamed |
| A request book | A's partial book and hidden `heard_requests` | Out of the export until the founders decide |
| The missed-demand test | A's three rules (`assist_sales`, `assist_requests`, `assist_truth`) as benchmarks, the last one sealed as a diagnostic | B's four arms in `paired.py`, once fault 1 is corrected |
| An owner who does not always follow | B's adviser: a list, approve, edit, put off, skip, and a log | A's range of how much is followed (the 70% of one chain is no ceiling, see `06-independent-audit.md`), and a success test that compares with what was ordered |
| Returns | B's rule | A's rates (2 to 12 in 100, likeliest 5) |
| Extra stock costs money | Both: A's `stock_is_bought` and B's `stock_costs` | |
| Limited room | B's `stock_costs` | From `shaurya/rr-space` only what B has not: a room that follows the owner's plan, and "there, and not found" as its own reason in `measure.py` |
| Leftovers that age | A's `carry_over` and `next_versions` (`shaurya/rr-ageing`), beside B's `A_YEAR_LATER` | They answer one question twice and must be run on the same shops before one is kept |
| Staff | Not decided | B's `floor_staff` and `owner_time` against `shaurya/rr-staff`. Run both on the same shops |
| What a run earned | A's `scorecard.py` (leftover stock at cost, at 26 and 13 weeks of demand, and sold up), called from B's `paired.py` | B's bill names |
| Register and evidence | A's (1,407 entries in 180 issues, 713 claims, a check that fails on an unmapped entry) | B's proposals and its four evidence files |
| Seasons, weather, place, sound shops | B's | |

## The order of the move

Each step is a branch cut from B, small enough to read in one sitting.

1. Evidence, the three audits, the register and its check. No code.
2. `scorecard.py` and `stock_is_bought`, with B's bill names.
3. Ageing (`carry_over`, `next_versions`). The checks lane asked for this first of the code.
4. A's hearing in place of B's, under a new name, with the pace rule.
5. `paired.py` counts walkouts in "missed".
6. A's price curve inside `goods.py`.
7. The three assistant rules and the sealed diagnostic.
8. The adviser's trust and success test, and A's return rates.
9. The manifest lines, the gate lists, and tests for `goods` and `place`.
10. The whole suite, the fingerprints, and paired runs on development seeds. Earlier results for the adviser, the notebook and the price on either side are set aside.

## What neither side has

- **Never marking down still earns more.** On both branches, after price, seasons and ageing. On `shaurya/rr-ageing` it won in both shops that were run (500 days, seed 42). Two causes were found there: 52 to 70% of what is sold at a cut is core stock that loses nothing by waiting, and an old range drives no shopper away.
- **A bank balance below zero costs nothing** (issue N-01).
- **No competitor, and a sale brings nobody in.**
- **The rest is in `02-newly-found-issues.md`,** 43 entries when this was written (its numbers ran to N-62 with gaps). It now runs to N-76.
