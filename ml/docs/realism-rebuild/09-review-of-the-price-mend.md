# A review of the price mend, by an agent that built none of it

Written Jan 1, 2027. The brief asks for an independent challenge of each important change. After the second price mend was pushed (`2cd887d` on `shaurya/mend-price-kink`), an agent that had no part in it was asked to break it: check the formula by hand, look for plans that exploit it, say why a lower price so seldom pays, and plant mistakes to see which tests catch them. It could read the branch and run the rule on drawn shops. It could not run whole shops for a year.

**Its verdict stands: the mend does not close the audit's first fault, and it opens a new one-sided plan.** This lane checked the two main findings itself (the code for the first, a re-run of the reviewer's script for the second) and took back its own claim on issue #1 the same hour.

## What was done about each finding

| # | Finding | Checked by this lane | What was done |
| --- | --- | --- | --- |
| 1 | The "usual price" is the shop's own middle markup times the shoe's cost, not what the shoe costs elsewhere. A shop drawn dear as a whole still cannot be found out | Yes, in `Goods.usual_markup`: the median of the shop's own tags over its costs | The claim is taken back on issue #1 and in the report, the issue list (N-80), the register and the handoff. The real mend is a usual price from outside the shop. That is a new rule, so it waits for the founders and the checks lane |
| 2 | With the mend, putting every tag at the shop's middle markup wins margin in 24 shops of 24 by the rule alone (6 and 3 of 12 before the mend) | Yes: the reviewer's script re-run, the same numbers | `flat_markup.py`, a diagnostic and no setting, tries the plan in whole shops with the mend and without it. Results: see below |
| 3 | For a shoe that crosses the line upward the formula keeps a part of the old share | The reviewer's hand cases read; not re-derived | Not changed. After the whole runs the branch is left as a record and nothing more is built on it |
| 4 | A rise by a new price list costs the whole reaction, the same rise by `price_level` only the share | Not checked | Older than the mend. Listed as N-98 |
| 5 | Three planted mistakes survive the mend's tests, and no test sees a shoe cross the line | The list read; not re-run | Not written, for the same reason: the branch is not going further |
| 6 | Docstrings, a comment and the data card say "what such a shoe costs elsewhere" and that a shop too dear can now be found out | Yes | The branch is marked on issue #1 as not to be taken (01:51 and 02:08). Its wording is corrected in this lane's documents and left on the branch |
| Why a lower price seldom pays | Markdowns stacked on the level explain it by the rule alone; the reviewer's two small runs did not support this lane's stock-out reading | Not checked | Run in whole shops, seed 42. With markdowns and offers off a twentieth off still pays in 1 shop of 12 and a twentieth on in 5 to 7, so the reviewer's reading does not hold in a run. With a six-week buying rule a cut pays in 1 to 4 and a rise in 4 to 6, so this lane's reading moves it a little and does not turn it. A plain sum says why most cuts lose (a cut needs a reaction above one over the gross margin, 1.6 to 3.3 here, and got 0.5 to 2.6) and does not say which shops gain. Report, section 3 |

## Whole runs of the flat-markup plan

Seed 42, 12 shops, 365 days. Every tag is put at the shop's own middle markup times the shoe's cost, and each run is compared with its own control (`uflat-42` with `uj-42`, `mflat-42` with `mj-42`). The diagnostic is `scripts/realism_rebuild/flat_markup.py`. It sets no option; with a share of 0 its rows are byte for byte the paired tool's.

| Code | Units | Sales | Earned at cost | 26 weeks | Sold up | Shops that earn more |
| --- | --- | --- | --- | --- | --- | --- |
| With the second mend (`2cd887d`) | +0.8% | +3.6% | +3.4 points of sales | +3.5 | +3.3 | 12 of 12 on every valuation |
| Before it (`e8b171b`) | −4.0% | −0.9% | +1.2 | +0.9 | +1.0 | 8 of 12 on every valuation |
| With the mend, only half way to the middle markup | −0.5% | +2.1% | +2.6 | +2.8 | +2.7 | 11 of 12 on every valuation |
| With the mend, seed 7 | +0.7% | +4.3% | +2.7 | +2.5 | +2.0 | 11 / 11 / 12 of 12 |
| Before it (`e8b171b`), seed 7 | −3.3% | −1.8% | −0.6 | −0.7 | −0.9 | 4 of 12 on every valuation |
| The base as it is (`7912a77`), seed 42 | −4.8% | −1.2% | +1.1 | +0.6 | +1.2 | 8 / 7 / 8 of 12 |
| The base as it is, seed 7 | −3.2% | −2.2% | −0.4 | −0.5 | −0.5 | 4 of 12 on every valuation |

- **The review's second finding holds in whole shops.** With the mend the plan earns more in 12 shops of 12, by 3.4 points of sales. The owner needs nothing hidden for it.
- **On the base the plan is two-sided:** it earns more in 8 shops of 12 on seed 42 and in 4 of 12 on seed 7, on the base as it is and on the first-evening mend alike. This page first said, from seed 42 alone, that the base already had a mild form of the plan. Seed 7 says it has not. The mend is what makes it one-sided.
- By the rule alone the count before the mend was 6 of 12, so here again the rule alone did not predict the run (N-93).
- With the mend, half way to the middle markup already gives most of the gain, and on seed 7 the plan wins in 11 or 12 shops of 12.
- Posted on issue #1 at 02:08 IST.

## The reviewer's report, word for word

Scripts are in the session's scratch folder (`review3/`), which a restart can clear. Paths in the report are as the reviewer wrote them.

**Verdict: take it with fixes, and do not call the audit's first fault closed.** The arithmetic is safe, and a cut behaves as claimed. But the "usual price" is not what a shoe costs elsewhere. It is the shop's own median markup times cost. So a shop drawn too dear still cannot be found out, and a one-line pricing plan now wins margin in 24 of 24 shops at rule level.

All numbers are measured by me unless marked "reasoning". Scripts are in `/private/tmp/claude-501/s/376321879942/scratchpad/review3/`. Run one with `run.sh <script>`. "Points" means gross margin of first wishes as points of the drawn shop's sales, with no stock-outs.

### Findings, worst first

**1. High. The kink moved from each shop's own tags to each shop's own median tag, not to the market.**
- `Goods.priced`, `Goods.plain` and `goods_of` all use `usual = usual_markup * cost`. `usual_markup` is `median(tags/costs)` of this same shop. The catalogue draws each shop's middle markup between 1.6 and 3.2, and the rule never sees that difference.
- `d_usual.py` draws one shop with every tag scaled and the costs unchanged:

| Drawn tags | Own markup | Share of styles above "usual" | Buyers at x0.9 | Buyers at x1.1 |
|---|---|---|---|---|
| x0.6 | 1.41 | 0.48 | 1.0703 | 0.8480 |
| x1 | 2.35 | 0.48 | 1.0702 | 0.8482 |
| x3 | 7.06 | 0.48 | 1.0702 | 0.8482 |

- A shop drawn at seven times cost has the same buyers and the same reaction as one at 1.4.
- In 24 drawn shops (seeds 42 and 7, markups 1.75 to 3.14), 42 to 56% of items lie above "usual" in every one.
- With every shoe at its usual price, both directions lose again (`k_flat.py`). x0.95 pays in 3 of 24 shops and x1.05 in 3 of 24. That is the old fault, centred on the median.
- `usual_markup` and `price_factor` are older than this commit. The claim that this point is "elsewhere" is new.
- Smallest fix: take the markup from outside the shop (one per segment or price tier, or the shop's median pulled toward it). `at_first` can stay, so the shop as drawn keeps its buyers. If you don't want that now, reword the claim (finding 6).

**2. High. A free plan: tag every shoe at the shop's median markup times cost.**
- `j_own.py`, 12 shops per seed:

| Seed | Before the change | After the change | Range after |
|---|---|---|---|
| 42 | +0.7 points, 6 of 12 better | +6.0 points, 12 of 12 | 1.1 to 13.6 |
| 7 | 0.0 points, 3 of 12 better | +4.5 points, 12 of 12 | 0.7 to 14.1 |

- Half-plans work too (`e_exploit.py`, 10 shops). "Dear shoes down to usual" gives +2.5 points in 10 of 10 (it was +0.6 in 5). "Cheap shoes up to usual" gives +2.5 in 9 of 10 (it was -0.2 in 5).
- Reasoning: tags scatter around the median at random. The full reaction above it and the partial one below both push toward it. The owner's own costs and tags reveal that point exactly, so an adviser or a model would learn "flatten the markups".
- Fix: the one for finding 1, plus a hidden usual price per style that differs from median times cost. Test this plan in whole runs before trusting any pricing result.

**3. Medium. "Above the usual price the whole reaction counts" is false for a shoe drawn below it.**
- `usual - was` keeps the shoe's drawn excess in the base after the shoe has crossed over. `c_formula.py`, one shoe, usual price = 1, `new_buyers` 0.45:

| Wish factor, drawn to now | By hand | Code |
|---|---|---|
| 2 to 0.5 | 0.366 | 0.458 |
| 2 to 0.1 | 0.073 | 0.187 |
| 3 to 0.01 | 0.006 | 0.062 |

- The share that counts just above usual is 0.71, not 1. It falls toward 0.455 the higher the price goes.
- In whole shops (seed 42, mean of 12, `b_level.py`) it hardly matters near x1. Pairs at x1.05 are 0.901 against 0.900 with the fix. At x1.5 they are 0.320 against 0.284, and at x2 0.103 against 0.067. It does not explain your x1.05 result.
- Fix, tried in `choice_fix.py`. It matches all my hand cases and passes all 200 tests in the file:
```python
both = sum(w*more*max(0.0, min(price(it,off,hunter), drawn(it,hunter)) - at_usual) for w,off,more,it in items)
more_buy *= ((dear + both) / (was + both)) ** (1 - new_buyers)
```
- By the algebra, cuts are unchanged by it. At x0.8 to x0.95 the shop averages came out identical.

**4. Medium. Two rules for one rise.**
- `plain` follows today's tag. A rise from a new price list (`new_tags`) therefore costs the whole reaction even below usual. The same rise through `price_level` costs only the share.
- `d_usual.py`, every tag +10%: buyers x0.848 by `price_level`, x0.774 by a price list. "Usual" also stays at the first cost for ever, so list rises push shoes over the line.
- The behaviour is older. The new docstring ("a shoe that gets dearer there loses the same share") contradicts it.
- Fix: measure `plain` from the first tag, or say in the docstring that list rises are outside the rule. Moving "usual" with the trade's price lists is a separate decision.

**5. Medium. Test gaps.** I planted mistakes in copies (`plant.sh`).
- Survived, 200 of 200 passing:
  - `at_usual` 20% too high.
  - Bargain hunters ignored in `dear`.
  - `draws` weights dropped from both `dear` and `was`.
  - My fix for finding 3 also passes, so no test sees a crossing upward.
- Caught:
  - The dear part set beside its own part only (1 test).
  - `at_usual` = 1 (1 test).
  - `was` with a wrong cap (11 tests).
  - The discount ignored in `dear` (5 tests).
  - The dear side for losses only (4 tests) or for wins only (2 tests).
- Test by test:
  - *Dearer shop loses less than its parts*, *dearer and cheaper move by the same share*, *a dearer shoe sends buyers beside it*: strong for the share, but they run without `at_usual`, a mode the assembly never uses.
  - *Far above* and *far below*: good on the formula. They use 1e9 and 1e-9, so they never test where the line lies.
  - *A cut on dearer shoes wins more*: the most valuable one. It alone caught two mistakes.
  - *A whole shop moves by how much lies on each side*: only checks "between", so it misses the 20% error.
  - *Cut on cheaper shoes*, *shop as drawn*, *tag trick*: fine as guards.
  - Assembly test: proves the value is handed over, not that it is right.
- Add four tests: hand values for one shoe in all four crossings, one with `KEEN`, one with uneven `draws`, and one where a shop drawn 1.5 times dearer reacts differently. The last fails today.

**6. Words that claim more than the code does.**
- "What such a shoe costs elsewhere" (`at_usual`, `prepare_kinds`, the `NEW_BUYERS` comment, the data card) should read "this shop's median markup on its cost".
- "The kink is where the market is, and not at the shop's own tags": false, see finding 1.
- The `prepare_kinds` docstring and the data card say that until now a shop far too dear could not be found out. That implies it is cured. It is not.
- "Above the usual price every buyer lost is lost": see finding 3.

### Why a lower price still seldom pays

At rule level x0.95 raises gross margin in 12 of 24 shops, but by -0.1 points on average. It starts at break-even, so small things tip it (`f_why.py`, `g_cap.py`).

| Condition | x0.95 pays | x1.05 pays |
|---|---|---|
| No markdowns | 12 of 24 | 5 of 24 |
| After card fees and freight | 10 | 6 |
| Fees, a third of styles 15% off | 3 | 11 |
| Fees, a third of styles 30% off | 1 | 19 |
| Fees, no markdowns, sales move 80% of asks | 2 | 15 |

- **Best candidate: markdowns stacked on the level.** Marked-down shoes are mostly below usual, so only the share counts, and their margin is thin. This alone reproduces your pattern. My "third of styles at random" is a stand-in for `reasoned_sales`, not its real choice.
- **Your reading (extra shoppers find no pair):** possible in size, because an 80% follow-through would be enough. My small runs did not support it. I ran 2 shops of seed 42 for 90 days at x1 and x0.95:

| Shop | Asks | Units | First choice missing | Units on markdown | Margin |
|---|---|---|---|---|---|
| 1 | +5% | +8% | 0.41 to 0.40 | 35% | -$876 on $35,204 of sales |
| 3 | +10% | +9% | 0.30 to 0.31 | 6% | +$876 on $100,928 of sales |

  That is one pair of runs per shop, so weak evidence. It fits the markdown reading better.
- **Ruled out: `MOST`.** Removing it does not help cuts (1 of 24 either way at 30% off).
- **Ruled out without markdowns: the cap on the chance of buying.** It did not bind at x0.9 to x1.1. With everything 30% off it binds on up to 89% of one shop's menus, so it does limit deep storewide sales.
- **Cost of goods** does not move with the tag (`_tag` changes only the price). That is correct.
- **Usual computed from cost:** it does not block cuts. It does put about half of every range on the partial side, whatever the shop's level.
- **Needs whole runs:** the same level test with markdowns and campaigns off. If x0.95 then pays in about 10 of 24, markdowns are the cause. Also walk-outs, lost-shopper memory, and restocking over a year.

### Sound
- 6,000 random menus: no negative, NaN, infinite or complex value, and a dearer shoe never brought more buyers.
- Hand cases match for below to below, above to above, and above to below, at `new_buyers` 0.45 and 0.75.
- Tags +25% with 20% off gives exactly 0.0 points in 10 of 10 shops. Tags +50% with 20% off loses in all 10.
- One deep cut to pull people in loses (-1.0 points, 0 of 10). Cutting only cheap shoes is the same as before the change.
- One shoe's own reaction averages 0.98 to 1.00 of what `price_factor` says (lowest 0.83). A dear shoe's change is 100% new to the shop, a cheap one's about `new_buyers`.

### Not checked
- Findings 2 and 3 in whole shops over a year, because of the run limit.
- Your 12-shop figures, and the claim that five breaks each fail a test.
- Whether 100% new buyers for a cut on a dear shoe is realistic. My reasoning: people do trade down inside one shop, and the comment's own source says about a third of a promoted brand's gain comes from other brands.

I edited nothing in the worktree, and `git status` there was clean near the end. Two early script starts failed with an error. The second imported the worktree's own code before failing, so Python may have written cache files there.
