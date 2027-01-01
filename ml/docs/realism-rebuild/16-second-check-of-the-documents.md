# Independent check: seed 11, the owner's pay, the first day's money

Read at commit `f4f5d6a` of `jambo-sim-rebuild`. Nothing there was changed and no simulator was run. Scripts are in this folder: `lib.py`, `a.py` to `d.py`, and `cells.py`, which parses the report's own tables.

**Short answer.** The tables are right. The sentences drawn from them are often not. Six need changing before anyone relies on them (section 3, A to F). The plainest are C (on two seeds of three, more of the extra money stays in the bank than goes home with the owners) and D (on seeds 7 and 11, four shops move under both changes).

"Points" below are points of the control's sales. 05 is the report, 08 the handoff, 02 the issue list, 00 the checkpoint.

## 1. What was recomputed

- **Table cells: 353 recomputed, 353 match.** Seed 11 table 99; pay, first-day-money and supplier-credit rows 126; three-arm table 96; section 4d seed 11 rows 24; flat-markup seed 11 row 8.
- `paysame-11` equals `j-11` byte for byte.
- **Figures in sentences:** roughly a hundred checked by eye against script output, with no exact tally kept. Those that fail are in section 2.
- "How the shops stand", seed 11: every figure matches (-255% to +39%, middle -6%, 7 lose, US +7.9%, Canada -4.5%).
- Lowest balance within 500 dollars of zero: 2, 9 and 7 shops. Matches.

## 2. Mismatches

| # | Where | It says | I get | How |
| --- | --- | --- | --- | --- |
| 1 | 05 s.3 "Seed 11" intro and closures bullet; 00 Batch 15 ("53,000 to 104,000 a year"); 08 "Any closed-shop count" (same) | The closing shops take 55,000 and 84,000 and are among the smallest | 54,529 is **106 days** of sales for `store-1000002`, about 188,000 a year at that pace. Kept open (`fuller-11`) it takes **396,041** and is 7th smallest of 12. The other three stop at 319, 320 and 346 days | `sales` beside `days`; `fuller` rows |
| 2 | 05 s.3 Seed 11, six-week rule | "loses sold up, as on the other two seeds" | Seed 42 +0.1 and seed 7 0.0, 6 of 12 each. Only seed 11 loses. The same sentence ends "where it was even" | median `earned_sold_up`, `ws` |
| 3 | 05 s.3, sub-bullet 1 of the pay | "stopping the pay moves three shops ... The fuller bank moves five others" | Each moves **seven**. Four move under both: `store-1000002` (+11.7% / +33.6%), `store-11` (+5.9 / +103.4), `store-1000005` (+2.3 / +2.3), `store-4` (+0.8 / -0.2) | shops whose `units` change, seed 7 |
| 4 | 05 s.3, last bullet of "One thing" | Seed 42's edge shop closes "in 7 of these 16 runs" | **8 of 16**: nocount, noerr, cleanrec, anyday, nosupstock, nostaffcut, nomd, p110nomd. With `paykept`, 9 of 18 | `closed` |
| 5 | 08 "Advice that could hurt", item 5 | Six or eight weeks "sells 6 to 22% more pairs ... on every seed run" | Six weeks on the base's seed 11: **+4.1%** | median `units`, `ws-11` |
| 6 | 05 s.5, "A price is a decision", and the "Raise a price" row | On the base "no level earns more in more than 4 shops of 12"; a tenth on wins in 2 to 4, a quarter on in 0 to 3 | Seed 11: a tenth on 5 / 5 / 6, a quarter on 3 / 3 / 5. Section 5 was not updated; 08 was (2 to 6, 0 to 5) | `p110-11`, `p125-11` |
| 7 | 05 s.3 Seed 11, never marking down | On seeds 42 and 7 the gain was "2.1 to 4.8 points" | That is the arm with offers off too. With only markdowns off, seed 42 gives **1.7** and 2.0 | `nomd-42` |
| 8 | 05 under the flat-markup table; 08 item 3 | 8 shops of 12 on seed 42 | 8 / **7** / 8 (the table row is right) | `bflat-42` |

## 3. Overclaims and unsupported readings

### The six that matter

**A. "Staying open does not pay those four shops"** (05; 08 and N-99 say "5 to 169 points worse"). The sign depends on how leftover stock is valued:

| Shop | At cost | 26 weeks | Sold up |
| --- | ---: | ---: | ---: |
| seed 7 `store-10` | **+41.6** | -85.1 | -133.6 |
| seed 7 `store-11` | **+9.1** | -35.8 | -58.3 |
| seed 11 `store-1000002` | **+205.6** | -168.9 | -277.5 |
| seed 11 `store-8` | **+56.7** | -4.8 | -12.4 |

In fairness to the author: a closed shop is always valued as sold up, so the cost column flatters staying open, and the sold-up column, which is like for like, supports the sentence. But the documents should say the sign turns on this. The size is also inflated, because it divides by the sales of a cut-short year. The 168.9 is 23.3% of what that shop sells when it stays open. The documents give only the 26-week figure.

**B. "So what freeing cash is worth ... is nothing or less for most of them"** (08, "Cash as a limit"); **"stock that mostly does not pay back"** (08, assumption 3). True at 26 weeks, false at cost for the fuller bank. Of the 15 shop-runs it moves, 12 earn more at cost and 3 less; at 26 weeks 5 more and 10 less. Leaving out the four closing shops of A, it is 8 and 3 at cost. For the pay stopped, most lose either way (3 up and 12 down of 15, at cost and at 26 weeks).

**C. "much of the extra goes home"** (05; 08 "much of the extra money goes home with the owners"). Fuller bank against control, all shops, dollars:

| Seed | Extra taken by owners | Extra in the bank at year's end |
| --- | ---: | ---: |
| 42 | 227,000 | 2,442,000 |
| 7 | 571,000 | 1,282,000 |
| 11 | 827,000 | 532,000 |

On two seeds of three more stays in the bank than goes home. One shop is most of it on each (`store-4` 2.27 million, `store-1` 887,000). Also, "fuller" is not fuller everywhere: by the documents' own count 5 shops on seed 42 and 3 on seed 11 do not start with more.

**D. "The two changes move different shops"** (05; 00 Batch 16; N-99). Not fair as written.

| Seed | Pay only | First-day money only | Both |
| --- | ---: | ---: | ---: |
| 42 | 2 | 1 | 1 |
| 7 | 3 | 3 | **4** |
| 11 | 1 | 2 | **4** |

On seed 11 it is mostly the same shops. On seed 7 there is a partial split. "+16.8% is two groups of shops counted together" is not the whole story either: if each shop kept its larger single move, the middle would be +12.9%. The rest is the two changes working together (`store-3` +17.0% and 0.0% alone, +24.9% with both; `store-8` +31.1% and 0.0%, +44.1%). On seed 42 `store-10` moves only when both change.

**E. "A diagnostic changes each alone"; "stops only the pay".** The pay-stopped arm changes a second thing. At `7912a77`, `assembly_back_office.py` line 1837 drops "own pay" from the steps a struggling owner can take when `pay_cents == 0`, so that owner goes on to another step. The rows show it: seed 42's `store-1` took nothing in the control, so stopping its pay moves no money, yet it sells more at a discount (384 pairs against 331) and closes on day 352. By the code this is the only other use of `pay_cents` that affects a run, so it is the likely answer to "why was not traced". I read this; I did not run it.

**F. "stopping the pay saves none" / "no closing shop is saved"** (05, 08, N-99, Batches 15 and 16). For two of the four there was nothing to test: `store-10` (seed 7) and `store-1000002` (seed 11) took no pay, and their rows are identical to the control. The other two took 3,380 and 11,970, and closed 16 and 35 days later with the pay stopped. Fair wording: of two closing shops that paid an owner, neither was saved and both lasted longer.

### Middle-shop figures read as effects

- **"The middle result does not move on two seeds"** (08, N-99, Batch 15). It cannot move: only 3 and 5 shops of 12 change, so the median is zero whatever happens to them. Behind seed 11's 0.0 one shop loses 33.4 points (`store-7`); on seed 42 three shops move by -2.4, -3.1 and +6.6. The same goes for the fuller bank on seed 42 (2 shops change), and nearly so on seed 11 (6 change).
- **"what either change does to a typical shop, which is +1.6% and +1.2%"** (05). Five of 12 shops do not change at all, and the movers run from -0.2% to +103.8%. No shop is typical.
- **"Never marking down wins by less here"** (05; "Weaker on the third seed", Batch 15). True of the middle shop and the count. All shops together it gains 6.5 points at 26 weeks on seed 11, against 4.8 on seed 42 and 7.1 on seed 7. By currency (US / Canada): 2.3 / 8.2, 3.1 / 6.3, 1.7 / 8.5.
- **The six-week rule is "3.6 points behind sold up"** (05, 08). Middle shop only. All shops together it is 17.6 points ahead, mostly `store-0`; without that shop, still 4.0 ahead. By currency: US 6.3 behind, Canada 27.9 ahead.
- **"A tenth on ... the middle shop still loses"** is right, but all shops together gain on seed 11 (+1.2 / +0.3 / +0.9).

### The rule that buys what sold last month

- **"The rule that buys less beats the owner on two seeds of three"** (05, bold) has no condition. At cost on seed 11 it loses: -1.8, 5 shops of 12. 08 and section 4d do say "once the leftover is valued".
- On seed 7 all shops together lose by it at cost and at 26 weeks (-1.2, -0.8). On seed 11 the pooled gain at 26 weeks (+11.3) is one shop, `store-0`; without it, -0.5.
- **"Seed 11 ... says the same more sharply"** (05 s.4d). Not the same pattern. On seed 7 the rule loses in the four largest shops. On seed 11 it gains in the two largest (+4.1 and +53.7).
- Two of its 8 winning shops on seed 11 are the two that close in the control. One of them closes under the rule too, on day 123, and "gains" 44.9 points.
- **"Every benchmark is measured against an owner who loses to that"** (00 Batch 15). Not on seed 42, where the rule is 7.7 points behind at 26 weeks.

### Causes and strong words

- **"Which small shops close is set by how much money they are drawn with"** (N-99). Other things save them with the first day's money unchanged: the last-month rule keeps both seed 7 shops and seed 11's `store-8` open, and the six-week rule keeps `store-11` (seed 7) and `store-8` open. More money is enough to save them; it does not alone decide.
- **"Small shops do run dry ...; large ones hold money that has no use"** (08, assumption 3). That is seed 42. On seed 7 the largest shop (1.36 million) falls to 1,446 dollars and the fourth largest (597,000) to 0.03. On seed 11 the second largest (1.16 million) falls to 1.41 and the third (686,000) to 106. Only one shop on each of those seeds stays above 100,000.
- **"Closures are again the smallest shops"** (05). Besides row 1 above, the other two that close rank 6th and 8th smallest of 12.
- **"closes in 10 of 15 changed runs, whatever the change"** (08). Right for the first 15 runs, but it stays open in 5 of them, so the change does matter. Over all 31 changed base runs now saved it is 18.
- **"the middle result does not move"** without supplier credit on seed 11 (05). It moves +0.4 sold up, as the table shows.
- **"by 3.9% in the middle one"** (05, supplier credit). That is the middle of all 12 shops. Of the 9 that fall, the middle is 8.8%.
- **"2 to 20 times as much in most shops"** (08, Batch 15). By the report's own figures the middle shop of seed 42 gets 1.2 times, so it cannot hold there.

### Checked and fair

- A tenth off pays in 0 to 3 shops and a tenth on in 2 to 6, over three seeds.
- A quarter on every tag earns more in 0 to 5 shops, and the middle shop loses 2.5 to 8 points.
- The flat-markup plan is two-sided.
- The fuller bank keeps all four closing shops open.
- At 26 weeks, a shop given more stock by either change mostly earns less (19 of 26 cases).
- Store closures per run on seed 11 (9 and 11 of 12), and the third and fourth shops that close.

## 4. What could not be checked

- **The first day's money is not in the rows** (`opening_cents` is the same in every arm, so it is not the bank). Unchecked: 13,000 to 22,000; 17,000 and 12,000; 1.2 / 3.8 / 2.4 times; 12 to 21 times; about 15 times; 7, 12 and 9 shops. The "9% and 3%" do follow from 17,000 and 12,000.
- **Which shops close most, from every saved file of the seed** (control included):

| Seed | Shop | Closes in | Control sales (days open) |
| --- | --- | --- | --- |
| 42 | `store-1` | 20 of 35 | 104,104 (365; open in the control) |
| 7 | `store-10` | 28 of 32 | 58,572 (320) |
| 7 | `store-11` | 25 of 32 | 52,971 (346) |
| 11 | `store-1000002` | 13 of 15 | 54,529 (106) |
| 11 | `store-8` | 11 of 15 | 83,913 (319) |

  Seed 42's count includes two runs on the mended code; seed 11's includes the control's copy. "Close in most runs" holds. "Among the smallest" holds for four of the five.
- Figures from this lane's own line, the second audit and other lanes: not in this folder. The handoff section on the moved base was left out as asked.
- Sums over all shops add US and Canadian dollars. I split by currency where it mattered.
- Outside the brief: `docs/DECISIONS.md` line 241 in that tree still says the pay run "was mostly fuller banks", which Batch 16 took back.
