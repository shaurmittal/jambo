# A check of these documents against the saved results, by an agent that wrote none of them

Written Jan 1, 2027. An hour after the review of the price mend caught this lane repeating a docstring as a fact, the handoff and the report were given to a second agent with one job: recompute the numbers from the saved rows and find the sentences that say more than the rows do. It ran no simulation and edited nothing.

**Its verdict: the tables are sound and the sentences were not.** It recomputed 637 table cells and found one row wrong. It found 19 groups of sentences, most of them in the handoff and in the report's summary sections, that the rows, the register or the code contradict. This lane recomputed the main ones itself (the lowest cash of the year, the price cuts that paid on the base, the six-week rule on seed 7, the register's counts, the wrong row, the closing shops, the pooled results by currency) and they hold.

## What was done about each finding

| # | Finding | Checked by this lane | What was done |
| --- | --- | --- | --- |
| 1 | "Cash never binds" is false: small shops run dry and stop ordering. A balance below zero is rare | Yes, from the base's rows: lowest cash at or near zero in 2 of 12 and 9 of 12 shops; 6 and 27 shop-days below zero | Handoff, N-01 and the next steps reworded: money has no price, and it does run out. "Likeliest root of the markdown result" is now "one candidate, untested" |
| 2 | "The original money pumps are gone" was not shown. Three times the stock never won in every shop, the base has no such run by this lane, and no markdowns still wins | Yes, in section 1's own table and in the folder of rows | The handoff's line is rewritten: two of three pumps are gone, the third is not, and the stock test is partly built to fail (N-89) |
| 3 | The sum for why a price cut fails names none of the shops where a cut paid | Yes: 5 shop-runs paid and the sum said no to all 5 | Section 3 and N-93 now say the sum explains why most cuts lose and does not say which shops gain |
| 4 | "Two readings were tested" when one was | Yes | The second test has since ended and is in section 3: a small move, no turn |
| 5 | "The two lines agree" used the four-week rule's figure for seed 7 | Yes: six weeks on seed 7 is −0.4% at cost and +0.9% at 26 weeks, 6 shops of 12 | Section 4 and the handoff corrected: the benchmark beats the owner in most runs and not in all |
| 6 | "Most of what they found is now built or measured" contradicts the register | Yes: of 180 audit issues 35 verified existing, 54 experimental, 81 deferred, 10 out of scope | The handoff's first paragraph gives those counts |
| 7 | "A lower price pays in no shop on the base" is false on seed 7 | Yes: a tenth off pays in 1 shop at 13 weeks and 2 sold up | Corrected in the handoff and in sections 3 and 5 |
| 8 | "What never happens" is contradicted for staff and for markdowns | The markdown count yes (11 and 10 of 12 gain from none); the staff figure is the second audit's | Section 5 and the handoff name the exceptions |
| 9 | "Tests hold the code to both" is not true of the base | Read in the second audit | The handoff says what was summed by hand and where the tests are |
| 10 | "Found no leak" is wider than the check | Read in the second audit | The handoff gives the size of the check and this lane's two weak signals |
| 11, 12 | "Raise it a little" and "same markup on the base" carry the wrong label | Yes | Corrected in the handoff |
| 13, 14, 15 | "Most results change sign", "loses once sold up" and "the book adds 0.2" are too strong | The depth figures yes; the count of 23 in 40 is the checker's | Corrected in the handoff and in section 4 |
| 16 | The readiness table is out of date | Yes | Corrected on `shaurya/mend-register-nf77`, where it lives |
| 17 | The two waiting branches are stacked | Yes | Said in the handoff |
| 18 | Closed shops on seed 7 are three or four, not one or two | Yes | Corrected in the handoff and section 3 |
| 19 | Smaller errors: one wrong row, one miss in six and not seven, a shop's takings and currency, sums across two currencies, stale lines | Each recomputed | Corrected where they stand |
| Code (b) | "A shop's elasticity is set so that its price is about right" is wrong: it is drawn with no tie to the shop's margin | Read in `goods.py` | The sentence is gone from section 3 |
| Missing | How thin the evidence is, N-05, the reserved data, the shops' health, the planted mistakes, where the rows live | | A paragraph at the top of the handoff, and lines in its lists |

**Not done:** the three claims for which the checker found no rows (staff sent home in 23 to 26 of 29 shops, the runs on seeds 101 and 202, the sample's size and time) are now marked in the handoff as another lane's or left as this lane measured them earlier in the session; they were not re-run.

## The checker's report, word for word

Documents read as they stood at 02:27 IST, Jan 1, 2027 (last commit `f45d83d`, 02:19). No simulation or test was run, and nothing was edited outside this folder.

## Verdict

The tables are sound: I recomputed 637 table cells of the report from the saved rows and only one row is wrong. The sentences are not: the handoff and the report's summary sections state as settled several things the rows, the register or the code contradict, and the worst are about cash, the original pumps, why price cuts fail, and how far the audits' findings were dealt with.

Labels: **[M]** measured by me from rows. **[C]** read in code by me. **[D]** read in another document. **[R]** reasoning only.
Short names: HO = `08-founder-handoff.md`, RP = `05-before-and-after.md`, NI = `02-newly-found-issues.md`.

## Findings, worst first

### 1. "Cash never binds" is false, and the second next step is built on it
- **Claimed:** HO 49, 59, 71 and 98; NI N-01. "A bank below zero costs nothing", "Until then cash never binds", and a price on a negative balance is "the likeliest root of the markdown result".
- **Code [C]:** the nightly order budget is `max(0, cash + credit)` (`assembly_back_office.py` 3381, base). Supplier bills wait until cash covers them. A shop whose rent or wages stay unpaid for 30 to 90 days closes for good (`world/fixed_costs.py`, `PATIENCE_DAYS`, `closes_down`).
- **Rows [M], base controls:** the lowest cash of the year was under 500 in 2 of 12 shops on seed 42 and in 9 of 12 on seed 7.
- **Its own report:** RP 542 to 546 shows a shop that "ordered nothing for four months" for lack of money. RP 573 says it "has no money to order with". HO 7 says stock "can close a shop".
- **A negative balance hardly happens [M]:** 6 shop-days in the whole seed 42 control (2 shops) and 27 on seed 7 (6 shops), out of about 4,380 each. A charge on those days alone can hardly move a markdown result in 11 shops of 12. **[R]** "Likeliest root" has no run behind it.
- **What is true:** cash does not bind in the larger shops, which on seed 42 never fall below about 20,000 to 430,000. In small shops it binds hard.

### 2. "What you can rely on: the original money pumps are gone" is not shown, and its premise is wrong (HO 41)
- **"In the audited world ... three times the stock won in every shop" is false [M].** Rows `b*_stock3`: at cost better in 6, 6 and 7 shops of 12; at 26 weeks 2, 2 and 1. RP 45 to 47 prints this. RP 394 says "harmless at cost". The register (RB-001) says margin was up in 19 of 24. Only the quarter on every tag won everywhere.
- **"On the base ... three times the stock loses in 12 of 12 on one [seed]" is not a run of the base [D].** I found no such row. On one seed, 12 of 12 is `PROGRESS.md` line 112, an older version with five settings. The second audit's 0 of 12 is 240 days and four shops from each of three seeds. The joined-base figure is 0 of 24 on seeds 101 and 202.
- **The "eight weeks deep" clause sits in a sentence about the base but is the author's own line [M].** The base has no eight-week run. On that line at cost it beats the owner in 8 or 9 of 12 on seed 42.
- **An original pump is still there.** "No markdowns" won in 36 of 36 audited shops and still wins in 10 to 12 of 12. HO says so elsewhere, not here.
- **Left out:** triple stock is partly built to fail. 7 of 12 shops open with a negative bank (N-89).

### 3. The explanation of why a price cut fails names none of the shops where a cut paid (RP 141, NI N-93)
- **Claimed:** "The plain sum fits shop by shop", it "names which shops gain from a cut in 10 of 12 on seed 42, 9 on seed 7 and 9 with markdowns off", "so it explains the cut well and the rise poorly".
- **Found [M], `price_reaction.py`:** a cut paid in 5 shop-runs. The sum said "no" to all 5. It said "yes" to 3, and all 3 lost.
- **Always answering "a cut never pays" scores 11, 9 and 11.** The sum scores 10, 9 and 9. It is never better than that guess and twice worse.
- **For a rise** on seed 42 it scores 11 against 9 for the best constant answer. On the other two sets it is 6 and 7, against 7 and 7.
- **What holds:** the middle reaction (1.5) is under the bar in most shops. That fits the general direction, not the shops.

### 4. "Two readings were tested in whole runs and neither holds": one had not been tested (RP 141)
- The same sentence group says the stock-out test "is still in the queue". RP 605 and N-93 agree it was not in. One reading was tested.
- `uws-42` arrived at 02:30, after the text was written. I did not use it.

### 5. "The two lines agree, and that is the finding" uses the wrong depth (RP 383 to 385)
- **Claimed:** on both lines a rule that keeps **six weeks** earns more at cost and at 26 weeks. "On this lane's line the same benchmark gains 3.5% on seed 42 and 1.5% on seed 7."
- **Found [M]:** 1.5% is the **four-week** rule. Six weeks on seed 7 is −0.4% at cost (6 of 12), +0.9% at 26 weeks (6 of 12), −0.8% at 13 weeks and −2.6% sold up.
- The author's checkpoint (line 228) says: "At six weeks the buying rules do not beat the owner on seed 7."
- **This reaches the front of HO.** Line 7, "a one-line buying rule beats the simulated owner on both lines and both seeds", is true only at 26 weeks, or at a depth picked afterwards. RP 290 says "At cost all four rules lose" on seed 7.
- **HO 46, "by 1 to 5% of takings on both lines", leaves out both ends [M].** On the base six weeks gives +4.7 and +7.5 at cost and +0.1 and 0.0 sold up. On the author's line on seed 7 the one-line rule at two to six weeks runs from −2.6 to +3.0, depending on depth and valuation.

### 6. "Most of what they found is now built or measured" contradicts the register (HO 7)
- **Found [M], `issues.jsonl` on `shaurya/mend-register-nf77`:** of 137 audit issues, 81 are "deferred pending evidence", which the register defines as "nothing is built that answers it". 54 are "experimental". None is "implemented and tested".
- For P0 and P1 only, 34 of 51 have something built. HO should say that, and say it is that subset.

### 7. "A lower price pays in no shop on the base" is false (HO 50, HO 60, RP 121, 242, 409)
- **Seed 7, a tenth off [M]:** 2 of 12 shops gain sold up and 1 at 13 weeks. RP 235 prints "0 / 0 / 2" and line 242 then says "in no shop".
- **Seeds 101 and 202 [D]:** 3 of 24 gain at 26 weeks. RP 110 quotes it. RP 409 still says "Loses in every shop, on both lines and every seed run".
- HO 60, "No run shows a shop that was priced too high", falls with it.
- Correct: "in 0 to 2 shops of 12, and 3 of 24 on two more seeds".

### 8. RP section 5's "What never happens" column is contradicted for staff and markdowns too
- **"A shop that needs its staff" / "No run shows a shop that needs its staff" (RP 401, 413):** the second audit found three of the four shops with six or more sellers lose when everybody goes home, by 28.2, 5.0 and 4.4% (07, line 102). "23 to 26 of 29" also means 3 to 6 did not gain.
- **"A shop in which markdowns pay" (RP 408) [M]:** on the base `store-1` (seed 42) and `store-3` and `store-11` (seed 7) earn more with markdowns, by 2 to 6 points at 26 weeks.
- "Hardly ever" is right. "Never" is not.

### 9. "Tests hold the code to both" is not true of the base (HO 39)
- The hand-summed valuation tests are in `test_sim_scorecard_valuations.py` on `shaurya/mend-audit2-tests`. HO 22 lists that branch as waiting. The file is not on the base **[C]**.
- The second audit calls the base's valuations "almost untested". Three planted scorecard mistakes survived there.
- The audit's hand sum covered two shops over 200 days, and it matched the at-cost and closed-shop results. That supports "the money adds up in two shops".

### 10. "Found no leak" is wider than the check (HO 42)
- The audit recorded what the adviser was handed in two shops, on 118 and 53 evenings. 4 of 59,826 sales lines differed and were not traced.
- It lists under "What I did not get to": leaks through the exported numbers. The author's six later probes (RP 584 to 597) say a clean probe shows only that one shortcut is absent.

### 11. "Raise it a little" is not a lesson of the base (HO 60)
- No run at 1.05 exists on the base (RP 132, "not run"). A tenth on loses in the middle shop on both seeds and pays in 2 to 4 of 12 **[M]**.
- The small rise that pays comes from the mend HO says not to join.

### 12. "Same markup: 8 shops of 12 on the base" was not run on the base (HO 61, N-97)
- `mflat-42` ran on `e8b171b`, the first-evening mend, which is not joined. One seed, computed once. The number is right **[M]**; the label is wrong.

### 13. "Most results change sign between" valuations is false (HO 70)
- I counted middle-shop results above +0.05 in one valuation and below −0.05 in another **[M]**: base 6 of 30 comparisons, audited world 4 of 21, author's stress tests 1 of 27, buying rules 23 of 40. In all 34 of 118.
- True for buying depth. Price and markdown results on the base do not flip at all.

### 14. "Beats the owner at cost and loses once the leftover is sold up" (HO 63)
- On the base the six-week rule is +0.1 and 0.0 sold up, 6 of 12: even, not a loss **[M]**.
- On the author's line two weeks gains 2.0 and 2.4% sold up, and on seed 7 six weeks loses at cost.

### 15. The request-book figure is a best case, and two documents disagree on it (HO 46, RP 301, 387)
- "Adds 0.2 of a point" compares best depths. By depth at 26 weeks **[M]**: seed 42 −0.4, +0.2, +0.2, +0.2, +0.2; seed 7 +0.2, −0.1, −0.7, +0.1, −0.2.
- RP 387 says it "adds nothing over the till on either seed". HO says it adds 0.2. The first is the fair reading.
- "That is the rule's weakness, not a measure of the book" is argued, not measured.

### 16. Pointed at by the handoff, and out of date: `04-readiness-by-task.md`
- HO 21 sends founders there for "what each task can be tested on today". It says every obeyed adviser on the base loses to the owner, and "the two lines give opposite answers". RP 368 and 385 withdraw both.
- The file is on `shaurya/mend-register-nf77` only, not in this lane's folder.

### 17. The two waiting branches are stacked (HO 22, 93)
- `shaurya/mend-audit2-tests` contains `e8b171b` **[M, git]**. Joining the tests also joins the first-evening mend, which is still question 8 for the founders. HO lists them as if separate.

### 18. "Any closed-shop count ... is one or two shops at the edge on each seed" (HO 53)
- On the base's seed 7, two small shops close in the control, and 3 or 4 of 12 under the four price levels **[M]**.
- On the author's line triple stock closes 3, 7 and 8. HO 7 relies on closures ("can close a shop") while HO 53 says to rely on none.

### 19. Smaller errors and stale lines
- **RP 192 [M]:** the "At 13 weeks" cell holds the sold-up figure. It says +2.0 and 12 shops; 13 weeks is +1.9 and 11. The only wrong row I found.
- **RP 560, HO 64, N-95 [M]:** "one miss in seven is for a size the record shows in stock". By its own table that is 17.2%, one in six. One in seven (14.1%) is the part where the shelf was empty.
- **RP 410 [M]:** a dearer price "wins in 4 to 8 on this line, 2 to 4 on the base". Seed 11 is 2 or 3, and a quarter on is 0 of 12 at cost on seed 42. The worst cases are left out.
- **RP 140 [M]:** "a quarter on loses in nearly every shop". Sold up it gains in 5 of 12.
- **RP 301 [M]:** the diagnostic is "about a point ahead of the till at every depth on seed 7". At six and eight weeks it is 3.4 and 1.7.
- **RP 346 [M]:** the adviser "earns less in 9 or 10 shops of 12". At cost it is 7.
- **RP 242 [M]:** a shop that "takes 525,000 dollars". It takes 596,612 Canadian dollars in the control. About 525,000 is its takings after it closes early.
- **RP 246, 250 [M]:** pooled 6.9% and 0.9% add Canadian and US dollars, which the tool's docstring says is never done. Split: 6.5 and 7.5% on seed 42, 0.8 and 1.4% on seed 7. At 26 weeks on seed 7 the pooled −13.3% hides −16.3% and −1.8%.
- **RP 252 [M]:** "10 of the 13 changed runs of this report". The report now has 15 on that seed: 10 of 15.
- **RP 19 and 421:** still say two seeds for this line's stress tests. Section 2 has three.
- **RP 605 against RP 141:** price levels with markdowns off are "running", and their results are quoted. `uhalf-42` was also in at 02:08 (+2.6 / +2.8 / +2.7, 11 of 12).
- **RP 402:** what the owner hears "is worth a tenth of a percent". Seed 7 is 0.3.
- **HO 52:** the adviser right "six times in ten" is the diagnostic told every request (61%). The two a shop could have were right 49 and 52%.

## The two code claims

**(a) "The usual price is the shop's own median markup times cost": true [C].** `Goods.usual_markup` is `median(tags[style] / costs[style])` over the shop's own styles, as drawn. `priced`, `plain` and `goods_of` multiply it by the style's cost. Three docstrings in `goods.py` and `choice.py` still say "elsewhere".

**(b) The elasticity sentence in RP section 3: half right, and overclaimed in two places [C].**
- Right: the range is (1.4, 3.5), likeliest 2.2, and the comment derives 2.2 as 1 / 0.45.
- **"A shop's elasticity is set so that its price is about right" is wrong.** It is drawn from the seed and the shop's name only. It never sees the shop's margin. Only the likeliest value comes from a trade average. Repeating the draw for 24 shops, elasticity over the shop's own bar runs from 0.58 to 1.51 **[M]**. N-73 says it has "no tie to the shop's margin", which contradicts RP 141 and N-93.
- **"A cut on every tag gets only 0.45 to 0.75 of it" is the unmended base's rule.** The runs in that paragraph are on the mend, where shoes above the shop's middle tag, about half of them, get the whole reaction. RP 139 and the comment on `NEW_BUYERS` both say so ("between this share of the elasticity and all of it").
- In the author's favour: elasticity times the share is under the bar in 24 of 24 shops **[M]**. So on the unmended base the drawn numbers alone make a small cut lose. That is a cleaner argument than the one in the report.

## What checked out

All **[M]**.

| Part | Cells recomputed | Wrong |
| --- | ---: | ---: |
| RP sections 1 and 2, every row | 267 | 0 |
| RP sections 4a and 4c, depth, valuation and "has a say" tables | 118 | 0 |
| RP section 3 (price, markdowns, first evening, seed 7) and 4d (obeyed on seed 42, "has a say" on seed 42, benchmarks) | 252 | 2, both in line 192 |

One more cell is a rounding matter: `lm-42` orders −70.5, printed −71. Also right:
- Both flat-markup rows: +0.8 / +3.6 / +3.4 / +3.5 / +3.3, 12 of 12; −4.0 / −0.9 / +1.2 / +0.9 / +1.0, 8 of 12.
- The mend's price levels on seeds 42 and 7, and the 0.95 and 1.05 runs with markdowns off.
- The deep-excess test: −1.3 / −0.5 / −0.4, better in 1, 2 and 2 shops.
- With markdowns off, the first-evening mend gives the base's rows field for field.
- The seed 7 adviser table, and suggestions taken on both seeds.
- `store-1`: takes 104,000, loses 60,000, misses half, closes in 10 of 13, nine on day 352.
- What the `sales` adviser pays after margin: up in 12 of 12, by 0.2 to 4.3 points in the 11 that stay open; 55 dollars an order in the middle.
- Triple stock closing dates, Feb 17 to Apr 15 on seed 11 and Feb 24 to Jun 8 on seed 7.
- Section 4b, every share, and 12 of 12 on seed 42. On seed 7 it is 11 of 12.
- Section 7: all history tables, both miss tables and the 26 to 43 wrong records, re-read from the four-shop dataset.
- HO's counts: 259 register issues, 716 evidence claims, 79 new lines.
- HO's owners missing "a quarter to a third" of first wishes: 24.1% and 33.7%.

**No rows found, so not confirmed:** staff sent home 23 to 26 of 29; the seeds 101 and 202 runs (their table is in the base's `PROGRESS.md`); the sample's 15 seconds, 3 MB and 39 equal tables.

## What a founder needs and the handoff does not say

1. **How thin the evidence is.** Nowhere does it say: 12 shops, mostly two seeds, each computed once, no interval.
2. **Shoppers never ask for something the shop does not carry (N-05).** That is the heart of the product's missed-demand idea, and this world cannot test it. The report says so. The handoff does not.
3. **The reserved real datasets were not compared with anything** (RP 422). "Not validated" does not tell a founder that a check was available and not made.
4. **What the simulated shops look like.** 5 and 6 of 12 lose money at cost, 8 and 10 of 12 at 26 weeks. The simulated shops are not healthy ones.
5. **A green suite proves little here.** 33 of 61 planted mistakes were caught by no test tried (N-88).
6. **The known fault in the stock test:** triple stock opens shops below zero (N-89).
7. **Where the evidence lives.** The saved rows are ignored by git and sit on one Mac. The four-shop dataset behind section 7 is in a scratch folder a restart can clear.
8. **What was still running, and a time.** It gives a date only, while results were landing every few minutes.
9. **Two staff figures.** The base's `CONSOLIDATION.md` says 61 of 65 shops gain. The handoff quotes 23 to 26 of 29 and omits "that pay wages".
